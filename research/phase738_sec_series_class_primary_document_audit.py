#!/usr/bin/env python3
"""Bounded primary-document audit of SEC Series/Class identity evidence."""
from __future__ import annotations
import argparse, hashlib, html, json, re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from research import phase401_form144a_full_parent_identity_census as p401

PHASE = 738
SEC_ARCHIVES = "https://www.sec.gov/Archives/edgar/data"
MAX_INDEX_BYTES = 2_000_000
MAX_HEADER_BYTES = 2_000_000
MAX_DOCUMENT_BYTES = 8_000_000
MAX_DOCUMENTS_PER_ACCESSION = 6

ACCESSIONS = [
    {"accession":"0001193125-07-253283","archive_cik":"0001100663","role":"IGW_legacy_2007","form":"485BPOS"},
    {"accession":"0001193125-10-229629","archive_cik":"0001100663","role":"SOXX_public_2010","form":"497"},
    {"accession":"0001144204-14-059945","archive_cik":"0001579982","role":"ARK_four_class_2014","form":"485BPOS"},
    {"accession":"0001193125-15-262674","archive_cik":"0001064641","role":"XLRE_pre_effective_2015","form":"485APOS"},
    {"accession":"0001193125-15-338582","archive_cik":"0001064641","role":"XLRE_post_effective_2015","form":"485BPOS"},
    {"accession":"0001193125-15-339505","archive_cik":"0001064641","role":"XLRE_definitive_2015","form":"497"},
    {"accession":"0001683863-21-006059","archive_cik":"0001174610","role":"BITO_initial_2021","form":"497K"},
    {"accession":"0001683863-22-005107","archive_cik":"0001174610","role":"BITO_supplement_2022","form":"497K"},
    {"accession":"0001683863-23-008681","archive_cik":"0001174610","role":"BITO_header_ticker_2023","form":"497K"},
    {"accession":"0001193125-24-085612","archive_cik":"0001100663","role":"IEFA_IXUS_identity_2024","form":"N-CSRS"},
    {"accession":"0001410368-25-043505","archive_cik":"0001100663","role":"IEFA_identity_2025","form":"NPORT-P"},
]

TARGETS = {
    "IGW":{"cik":"0001100663","class_id":"C000012084","series_id":"S000004354","name_terms":["semiconductor index fund","semiconductor etf"],"identity_group":"IGW_SOXX"},
    "SOXX":{"cik":"0001100663","class_id":"C000012084","series_id":"S000004354","name_terms":["semiconductor etf","semiconductor sector index fund"],"identity_group":"IGW_SOXX"},
    "ARKK":{"cik":"0001579982","class_id":"C000133121","series_id":"S000042977","name_terms":["ark innovation etf"],"identity_group":"ARK"},
    "ARKG":{"cik":"0001579982","class_id":"C000133119","series_id":"S000042975","name_terms":["ark genomic revolution"],"identity_group":"ARK"},
    "ARKQ":{"cik":"0001579982","class_id":"C000133120","series_id":"S000042976","name_terms":["ark industrial innovation"],"identity_group":"ARK"},
    "ARKW":{"cik":"0001579982","class_id":"C000133122","series_id":"S000042978","name_terms":["ark web","ark next generation internet"],"identity_group":"ARK"},
    "XLRE":{"cik":"0001064641","class_id":"C000161049","series_id":"S000051152","name_terms":["real estate select sector spdr"],"identity_group":"XLRE"},
    "BITO":{"cik":"0001174610","class_id":"C000231184","series_id":"S000073908","name_terms":["bitcoin strategy etf"],"identity_group":"BITO"},
    "IEFA":{"cik":"0001100663","class_id":"C000119715","series_id":"S000038930","name_terms":["ishares core msci eafe"],"identity_group":"IEFA_IXUS"},
    "IXUS":{"cik":"0001100663","class_id":"C000119716","series_id":"S000038931","name_terms":["ishares core msci total international"],"identity_group":"IEFA_IXUS"},
}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")


def sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def compact_accession(accession: str) -> str:
    value = str(accession or "").strip()
    if not re.fullmatch(r"\d{10}-\d{2}-\d{6}", value):
        raise ValueError(f"invalid accession: {accession!r}")
    return value.replace("-","")


def accession_urls(archive_cik: str, accession: str) -> dict[str,str]:
    cik = str(archive_cik or "").strip()
    if not re.fullmatch(r"\d{10}",cik):
        raise ValueError(f"invalid archive CIK: {archive_cik!r}")
    compact = compact_accession(accession)
    base = f"{SEC_ARCHIVES}/{int(cik)}/{compact}"
    return {"base":base,"index_json":f"{base}/index.json","index_headers":f"{base}/{accession}-index-headers.html","header_sgml":f"{base}/{accession}.hdr.sgml"}


def fetch_sec(url: str, max_bytes: int) -> tuple[bytes,dict[str,Any]]:
    raw = p401.fetch_bytes(url,sec=True,timeout=60,retries=4)
    if len(raw) > max_bytes:
        raise ValueError(f"response_too_large:{len(raw)}>{max_bytes}")
    return raw,{"url":url,"retrieved_at_utc":utc_now(),"bytes":len(raw),"sha256":sha256(raw)}


def parse_index_json(raw: bytes, expected_form: str) -> list[dict[str,Any]]:
    payload = json.loads(raw.decode("utf-8","replace"))
    directory = payload.get("directory")
    if not isinstance(directory,dict) or not isinstance(directory.get("item"),list):
        raise ValueError("SEC index.json missing directory.item list")
    items = []
    for item in directory["item"]:
        if not isinstance(item,dict):
            continue
        name = str(item.get("name") or "").strip()
        if not name or name in {".",".."} or "/" in name or "\\" in name:
            continue
        try:
            size = int(item.get("size") or 0)
        except (TypeError,ValueError):
            size = 0
        items.append({"name":name,"type":str(item.get("type") or "").strip().upper(),"size":size})
    if not items:
        raise ValueError("SEC index.json contains no usable document items")
    expected = str(expected_form or "").strip().upper()
    text_items = [x for x in items if x["name"].lower().endswith((".htm",".html",".txt",".xml"))]
    text_items.sort(key=lambda x:(0 if x["type"]==expected else 1 if x["type"].startswith("EX-101") else 2 if x["type"].startswith("EX-99") else 3,x["size"] if x["size"] else 10**12,x["name"].lower()))
    return text_items[:MAX_DOCUMENTS_PER_ACCESSION]


def _tag_value(block: str, tag: str) -> str:
    match = re.search(rf"<{re.escape(tag)}>\s*([^<\r\n]+)",block,re.I)
    return html.unescape(match.group(1).strip()) if match else ""


def parse_header(raw: bytes, expected_accession: str, expected_cik: str) -> dict[str,Any]:
    text = html.unescape(raw.decode("utf-8","replace"))
    acceptance = _tag_value(text,"ACCEPTANCE-DATETIME")
    filed_raw = _tag_value(text,"FILED-AS-OF-DATE")
    accession = _tag_value(text,"ACCESSION-NUMBER")
    form = _tag_value(text,"CONFORMED-SUBMISSION-TYPE")
    records = []
    entry_blocks = re.findall(r"<ENTRY>(.*?)</ENTRY>",text,re.I|re.S)
    for entry in entry_blocks:
        cik_value = _tag_value(entry,"OWNER-CIK") or _tag_value(entry,"CIK")
        cik = cik_value.zfill(10) if cik_value else ""
        for series in re.findall(r"<SERIES>(.*?)</SERIES>",entry,re.I|re.S):
            series_id = _tag_value(series,"SERIES-ID")
            series_name = _tag_value(series,"SERIES-NAME")
            series_cik = _tag_value(series,"OWNER-CIK") or _tag_value(series,"CIK") or cik
            for cls in re.findall(r"<CLASS-CONTRACT>(.*?)</CLASS-CONTRACT>",series,re.I|re.S):
                ticker = _tag_value(cls,"CLASS-CONTRACT-TICKER-SYMBOL") or _tag_value(cls,"TICKER-SYMBOL")
                records.append({"cik":series_cik.zfill(10) if series_cik else "","series_id":series_id,"series_name":series_name,"class_id":_tag_value(cls,"CLASS-CONTRACT-ID"),"class_name":_tag_value(cls,"CLASS-CONTRACT-NAME"),"ticker":ticker.upper()})
    if not records:
        for series in re.findall(r"<SERIES>(.*?)</SERIES>",text,re.I|re.S):
            series_id = _tag_value(series,"SERIES-ID")
            series_name = _tag_value(series,"SERIES-NAME")
            for cls in re.findall(r"<CLASS-CONTRACT>(.*?)</CLASS-CONTRACT>",series,re.I|re.S):
                cik_value = _tag_value(series,"OWNER-CIK") or _tag_value(series,"CIK") or _tag_value(text,"OWNER-CIK") or _tag_value(text,"CIK")
                ticker = _tag_value(cls,"CLASS-CONTRACT-TICKER-SYMBOL") or _tag_value(cls,"TICKER-SYMBOL")
                records.append({"cik":cik_value.zfill(10) if cik_value else "","series_id":series_id,"series_name":series_name,"class_id":_tag_value(cls,"CLASS-CONTRACT-ID"),"class_name":_tag_value(cls,"CLASS-CONTRACT-NAME"),"ticker":ticker.upper()})
    return {
        "accession_matches_expected":accession==expected_accession,
        "form":form,"filed_as_of_date":filed_raw,"acceptance_datetime_raw":acceptance,
        "acceptance_clock_status":"OFFSET_FREE_SEC_ACCEPTANCE_CLOCK" if re.fullmatch(r"\d{14}",acceptance) else "ACCEPTANCE_UNKNOWN",
        "expected_archive_cik":expected_cik,"header_target_cik_present":any(x["cik"]==expected_cik for x in records),
        "series_class_records":records,
    }


def fetch_header(urls: dict[str,str], max_bytes: int) -> tuple[bytes,dict[str,Any],str]:
    try:
        raw,meta=fetch_sec(urls["index_headers"],max_bytes)
        return raw,meta,"INDEX_HEADERS_HTML"
    except HTTPError as exc:
        if exc.code!=404:
            raise
    raw,meta=fetch_sec(urls["header_sgml"],max_bytes)
    return raw,meta,"HDR_SGML_FALLBACK"


def plain_text(raw: bytes) -> str:
    text = raw.decode("utf-8","replace")
    text = re.sub(r"(?is)<(script|style)\b.*?</\1\s*>"," ",text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>"," ",text)).strip().lower()


def body_identity_match(text: str,ticker: str,name_terms: list[str],max_distance: int=2500) -> dict[str,Any]:
    ticker = ticker.lower()
    ticker_positions = [m.start() for m in re.finditer(rf"(?<![a-z0-9]){re.escape(ticker)}(?![a-z0-9])",text)]
    best = None
    for term in name_terms:
        positions = [m.start() for m in re.finditer(re.escape(term.lower()),text)]
        for tp in ticker_positions:
            for np in positions:
                distance = abs(tp-np)
                if best is None or distance<best:
                    best = distance
    return {"ticker_present":bool(ticker_positions),"fund_name_term_present":best is not None,"same_context_match":best is not None and best<=max_distance,"nearest_ticker_name_char_distance":best}


def target_header_observations(header: dict[str,Any]) -> list[dict[str,Any]]:
    out = []
    for record in header.get("series_class_records",[]):
        for ticker,target in TARGETS.items():
            if record.get("cik")==target["cik"] and record.get("class_id")==target["class_id"]:
                out.append({"ticker_target":ticker,"cik":record.get("cik"),"class_id":record.get("class_id"),"series_id":record.get("series_id"),"header_ticker":record.get("ticker") or None,"expected_series_id":target["series_id"],"series_id_matches_current_primary_crosswalk":record.get("series_id")==target["series_id"],"header_ticker_matches_target":record.get("ticker")==ticker})
    return out


def classify_xlre_pre_effective(text: str,role: str) -> dict[str,bool]:
    lowered = text.lower()
    return {"subject_to_completion_language":"subject to completion" in lowered,"rule_485a_75_days_language":bool(re.search(r"75\s+days\s+after\s+filing",lowered)),"is_pre_effective_candidate_by_role":role=="XLRE_pre_effective_2015"}


def adjudicate_iefa_crosswalk(header_observations: list[dict[str,Any]]) -> dict[str,Any]:
    by_accession = {}
    for row in header_observations:
        if row.get("ticker_target") in {"IEFA","IXUS"}:
            by_accession.setdefault(str(row.get("accession") or ""),{})[str(row["ticker_target"])]=str(row.get("series_id") or "")
    iefa_accessions = {acc for acc,m in by_accession.items() if m.get("IEFA")=="S000038930"}
    ixus_accessions = {acc for acc,m in by_accession.items() if m.get("IXUS")=="S000038931"}
    paired_accessions = {acc for acc,m in by_accession.items() if m.get("IEFA")=="S000038930" and m.get("IXUS")=="S000038931"}
    confirmed = len(iefa_accessions)>=2 and len(ixus_accessions)>=1 and len(paired_accessions)>=1
    return {"expected_mapping":{"IEFA":"S000038930","IXUS":"S000038931"},"iefa_accessions_supporting_pair":len(iefa_accessions),"ixus_accessions_supporting_pair":len(ixus_accessions),"independent_accessions_with_both_pairs":len(paired_accessions),"phase735_iefa_expected_series_id_was_misassigned_to_ixus":confirmed,"status":"PRIMARY_SOURCE_CROSSWALK_CORRECTION_SUPPORTED" if confirmed else "UNRESOLVED"}


def audit_accession(item: dict[str,str],live: bool) -> dict[str,Any]:
    accession = item["accession"]
    urls = accession_urls(item["archive_cik"],accession)
    if not live:
        return {**item,"status":"NOT_FETCHED_OFFLINE","urls":urls}
    try:
        index_raw,index_meta = fetch_sec(urls["index_json"],MAX_INDEX_BYTES)
        header_raw,header_meta,header_source = fetch_header(urls,MAX_HEADER_BYTES)
        header = parse_header(header_raw,accession,item["archive_cik"])
    except Exception as exc:
        return {**item,"status":"ERROR","error_type":type(exc).__name__,"error":str(exc)[:300],"urls":urls}
    documents = parse_index_json(index_raw,item["form"])
    doc_results = []
    for doc in documents:
        result = {"name":doc["name"],"type":doc["type"],"listed_size_bytes":doc["size"],"fetched":False,"skip_reason":"","sha256":None,"body_matches":{},"xlre_pre_effective_flags":{}}
        if doc["size"] and doc["size"]>MAX_DOCUMENT_BYTES:
            result["skip_reason"]="DOCUMENT_SIZE_LIMIT"
            doc_results.append(result)
            continue
        try:
            raw,meta = fetch_sec(f"{urls['base']}/{doc['name']}",MAX_DOCUMENT_BYTES)
            text = plain_text(raw)
            result.update({"fetched":True,"retrieved_at_utc":meta["retrieved_at_utc"],"actual_bytes":meta["bytes"],"sha256":meta["sha256"]})
            for ticker,target in TARGETS.items():
                if target["cik"]==item["archive_cik"]:
                    result["body_matches"][ticker]=body_identity_match(text,ticker,target["name_terms"])
            result["xlre_pre_effective_flags"]=classify_xlre_pre_effective(text,item["role"])
        except Exception as exc:
            result["skip_reason"]=f"FETCH_OR_PARSE_ERROR:{type(exc).__name__}"
        doc_results.append(result)
    body_matches = {}
    for ticker,target in TARGETS.items():
        if target["cik"] != item["archive_cik"]:
            continue
        matches = [doc.get("body_matches",{}).get(ticker,{}) for doc in doc_results]
        matched_docs = [doc.get("name") for doc in doc_results if doc.get("body_matches",{}).get(ticker,{}).get("same_context_match")]
        body_matches[ticker] = {
            "ticker_present": any(x.get("ticker_present",False) for x in matches),
            "fund_name_term_present": any(x.get("fund_name_term_present",False) for x in matches),
            "same_context_match": bool(matched_docs),
            "matched_documents": matched_docs,
        }
    return {
        **item,"status":"FETCHED","urls":urls,"index_json":index_meta,"index_headers":header_meta,
        "header":{"source":header_source,"accession_matches_expected":header["accession_matches_expected"],"form":header["form"],"filed_as_of_date":header["filed_as_of_date"],"acceptance_datetime_raw":header["acceptance_datetime_raw"],"acceptance_clock_status":header["acceptance_clock_status"],"header_target_cik_present":header["header_target_cik_present"],"target_class_observations":target_header_observations(header),"series_class_record_count":len(header["series_class_records"])},
        "documents":doc_results,"body_matches":body_matches,"first_seen_public_availability_certified":False,"effective_date_inferred_from_acceptance":False,
    }


def build_manifest(live: bool,run_id: str,rows: list[dict[str,Any]]) -> dict[str,Any]:
    header_rows = []
    for row in rows:
        for observation in row.get("header",{}).get("target_class_observations",[]):
            header_rows.append({**observation,"accession":row.get("accession")})
    iefa = adjudicate_iefa_crosswalk(header_rows)
    bito = {
        "initial_2021_body_explicit":any(x.get("role")=="BITO_initial_2021" and x.get("body_matches",{}).get("BITO",{}).get("same_context_match") for x in rows),
        "2022_body_explicit":any(x.get("role")=="BITO_supplement_2022" and x.get("body_matches",{}).get("BITO",{}).get("same_context_match") for x in rows),
        "2023_header_ticker_present":any(x.get("role")=="BITO_header_ticker_2023" and any(y.get("ticker_target")=="BITO" and y.get("header_ticker")=="BITO" for y in x.get("header",{}).get("target_class_observations",[])) for x in rows),
    }
    fetched = sum(x.get("status")=="FETCHED" for x in rows)
    complete = live and fetched==len(ACCESSIONS) and all(x.get("header",{}).get("accession_matches_expected",False) for x in rows)
    return {
        "phase":PHASE,"audit_timestamp_utc":utc_now(),"run_id":str(run_id),"mode":"LIVE" if live else "OFFLINE",
        "status":"COMPLETE" if complete else "PREPARED_OR_INCOMPLETE","accession_count":len(rows),"accessions_fetched":fetched,
        "all_accession_headers_match_expected":bool(complete),"ieFA_ixus_primary_source_crosswalk":iefa,"bito_header_vs_body":bito,"accessions":rows,
        "guardrails":{"no_prices_or_returns_downloaded":True,"no_historical_f80_membership_inferred":True,"no_row_level_ticker_effective_date_inferred":True,"acceptance_is_not_first_seen":True,"first_seen_public_availability_certified":False,"no_signal_or_strategy_change":True,"no_paid_data_or_vendor_contact":True},
    }


def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("--live",action="store_true")
    parser.add_argument("--output",default="phase738_manifest.json")
    parser.add_argument("--run-id",default="")
    args=parser.parse_args()
    rows=[audit_accession(item,args.live) for item in ACCESSIONS]
    manifest=build_manifest(args.live,args.run_id,rows)
    output=Path(args.output)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"phase":PHASE,"status":manifest["status"],"accession_count":manifest["accession_count"],"accessions_fetched":manifest["accessions_fetched"],"ieFA_ixus_primary_source_crosswalk":manifest["ieFA_ixus_primary_source_crosswalk"],"bito_header_vs_body":manifest["bito_header_vs_body"],"manifest_sha256":sha256(output.read_bytes())},indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
