#!/usr/bin/env python3
"""Phase 739: separate submitted-document evidence from SEC index metadata."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from research import phase738_sec_series_class_primary_document_audit as p738

PHASE=739
MAX_INDEX_BYTES=2_000_000
MAX_HEADER_BYTES=2_000_000
MAX_DOCUMENT_BYTES=8_000_000

ACCESSIONS=[
 {"accession":"0001193125-07-253283","archive_cik":"0001100663","role":"IGW_legacy_2007","form":"485BPOS","primary_document":"d485bpos.txt"},
 {"accession":"0001193125-10-229629","archive_cik":"0001100663","role":"SOXX_public_2010","form":"497","primary_document":"d497.htm"},
 {"accession":"0001144204-14-059945","archive_cik":"0001579982","role":"ARK_four_class_2014","form":"485BPOS","primary_document":"v390897_485bpos.htm","supplemental_documents":["R1.htm"]},
 {"accession":"0001193125-15-262674","archive_cik":"0001064641","role":"XLRE_pre_effective_2015","form":"485APOS","primary_document":"d99362d485apos.htm"},
 {"accession":"0001193125-15-338582","archive_cik":"0001064641","role":"XLRE_post_effective_2015","form":"485BPOS","primary_document":"d79291d485bpos.htm"},
 {"accession":"0001193125-15-339505","archive_cik":"0001064641","role":"XLRE_definitive_2015","form":"497","primary_document":"d79599d497.htm"},
 {"accession":"0001683863-21-006052","archive_cik":"0001174610","role":"BITO_initial_2021_485BPOS","form":"485BPOS","primary_document":"f10028d1.htm"},
 {"accession":"0001683863-21-006059","archive_cik":"0001174610","role":"BITO_2021_497K_supplement","form":"497K","primary_document":"f10045d1.htm"},
 {"accession":"0001683863-22-005107","archive_cik":"0001174610","role":"BITO_2022_497K_supplement","form":"497K","primary_document":"f12515d1.htm"},
 {"accession":"0001683863-23-008681","archive_cik":"0001174610","role":"BITO_2023_header_ticker","form":"497K","primary_document":"f37231d1.htm"},
 {"accession":"0001193125-24-085612","archive_cik":"0001100663","role":"IEFA_IXUS_identity_2024","form":"N-CSRS","primary_document":"d731883dncsrs.htm"},
 {"accession":"0001410368-25-043505","archive_cik":"0001100663","role":"IEFA_identity_2025","form":"NPORT-P","primary_document":"primary_doc.xml"},
]


def utc_now()->str:
 return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00","Z")


def sha256(raw:bytes)->str:
 return hashlib.sha256(raw).hexdigest()


def parse_index_directory(raw:bytes)->dict[str,int|None]:
 payload=json.loads(raw.decode("utf-8","replace"))
 directory=payload.get("directory")
 if not isinstance(directory,dict) or not isinstance(directory.get("item"),list):
  raise ValueError("SEC index.json missing directory.item")
 out={}
 for item in directory["item"]:
  if not isinstance(item,dict):
   continue
  name=str(item.get("name") or "").strip()
  if not name or "/" in name or "\\" in name:
   continue
  try:
   size=int(item.get("size")) if item.get("size") not in (None,"") else None
  except (TypeError,ValueError):
   size=None
  out[name]=size
 return out


def select_submitted_documents(item:dict[str,Any],directory:dict[str,int|None])->list[dict[str,Any]]:
 selected=[("PRIMARY_DOCUMENT",item["primary_document"])]
 selected += [("SUPPLEMENTAL_SUBMITTED_DOCUMENT",x) for x in item.get("supplemental_documents",[])]
 out=[]
 seen=set()
 for role,name in selected:
  if name in seen:
   continue
  seen.add(name)
  if name not in directory:
   raise ValueError(f"configured_document_not_in_sec_index:{name}")
  out.append({"role":role,"name":name,"listed_size_bytes":directory[name]})
 return out


def deduplicate_header_records(records:list[dict[str,Any]])->list[dict[str,Any]]:
 out=[]
 seen=set()
 for row in records:
  key=tuple(row.get(k,"") for k in ("cik","series_id","class_id","ticker","series_name","class_name"))
  if key in seen:
   continue
  seen.add(key)
  out.append(row)
 return out


def body_matches_for_document(text:str,archive_cik:str)->dict[str,dict[str,Any]]:
 return {
  ticker:p738.body_identity_match(text,ticker,target["name_terms"])
  for ticker,target in p738.TARGETS.items()
  if target["cik"]==archive_cik
 }


def audit_accession(item:dict[str,Any],live:bool)->dict[str,Any]:
 urls=p738.accession_urls(item["archive_cik"],item["accession"])
 if not live:
  return {**item,"status":"NOT_FETCHED_OFFLINE","urls":urls}
 try:
  index_raw,index_meta=p738.fetch_sec(urls["index_json"],MAX_INDEX_BYTES)
  header_raw,header_meta,header_source=p738.fetch_header(urls,MAX_HEADER_BYTES)
  directory=parse_index_directory(index_raw)
  header=p738.parse_header(header_raw,item["accession"],item["archive_cik"])
  header["series_class_records"]=deduplicate_header_records(header["series_class_records"])
  selected=select_submitted_documents(item,directory)
 except Exception as exc:
  return {**item,"status":"ERROR","error_type":type(exc).__name__,"error":str(exc)[:300],"urls":urls}

 document_results=[]
 for doc in selected:
  result={**doc,"status":"PENDING","sha256":None,"submitted_document_matches":{}}
  size=doc.get("listed_size_bytes")
  if size is not None and size>MAX_DOCUMENT_BYTES:
   result["status"]="SKIPPED_SIZE_LIMIT"
   document_results.append(result)
   continue
  try:
   raw,meta=p738.fetch_sec(f"{urls['base']}/{doc['name']}",MAX_DOCUMENT_BYTES)
   text=p738.plain_text(raw)
   result.update({"status":"FETCHED","retrieved_at_utc":meta["retrieved_at_utc"],"actual_bytes":meta["bytes"],"sha256":meta["sha256"],"submitted_document_matches":body_matches_for_document(text,item["archive_cik"])})
  except Exception as exc:
   result.update({"status":"ERROR","error_type":type(exc).__name__,"error":str(exc)[:200]})
  document_results.append(result)

 aggregated={}
 for ticker,target in p738.TARGETS.items():
  if target["cik"]!=item["archive_cik"]:
   continue
  matches=[d.get("submitted_document_matches",{}).get(ticker,{}) for d in document_results]
  matched=[d["name"] for d in document_results if d.get("submitted_document_matches",{}).get(ticker,{}).get("same_context_match")]
  aggregated[ticker]={
   "ticker_present":any(x.get("ticker_present",False) for x in matches),
   "fund_name_term_present":any(x.get("fund_name_term_present",False) for x in matches),
   "same_context_match":bool(matched),
   "matched_submitted_documents":matched,
  }

 header_obs=p738.target_header_observations(header)
 document_ok=all(d["status"] in {"FETCHED","SKIPPED_SIZE_LIMIT"} for d in document_results)
 return {
  **item,"status":"FETCHED" if document_ok else "DOCUMENT_INCOMPLETE","urls":urls,
  "index_json":index_meta,"header_file":header_meta,"header_source":header_source,
  "header":{"accession_matches_expected":header["accession_matches_expected"],"acceptance_datetime_raw":header["acceptance_datetime_raw"],"acceptance_clock_status":header["acceptance_clock_status"],"header_target_cik_present":header["header_target_cik_present"],"series_class_record_count":len(header["series_class_records"]),"target_class_observations":header_obs},
  "submitted_documents":document_results,"submitted_document_matches":aggregated,
  "index_pages_included_in_submitted_document_matches":False,
  "first_seen_public_availability_certified":False,"effective_date_inferred_from_acceptance":False,
 }


def build_manifest(live:bool,run_id:str,rows:list[dict[str,Any]])->dict[str,Any]:
 header_rows=[]
 for row in rows:
  for obs in row.get("header",{}).get("target_class_observations",[]):
   header_rows.append({**obs,"accession":row.get("accession")})
  # target_header_observations may contain duplicate source rows in older headers;
  # accession-level adjudication below is deduplicated regardless.
  header_rows=list({(x.get("accession"),x.get("ticker_target"),x.get("series_id"),x.get("class_id")):x for x in header_rows}.values())
  iefa=p738.adjudicate_iefa_crosswalk(header_rows)
 bito={
  "initial_2021_485BPOS_body_explicit":any(x.get("role")=="BITO_initial_2021_485BPOS" and x.get("submitted_document_matches",{}).get("BITO",{}).get("same_context_match") for x in rows),
  "2021_497K_body_explicit":any(x.get("role")=="BITO_2021_497K_supplement" and x.get("submitted_document_matches",{}).get("BITO",{}).get("same_context_match") for x in rows),
  "2022_body_explicit":any(x.get("role")=="BITO_2022_497K_supplement" and x.get("submitted_document_matches",{}).get("BITO",{}).get("same_context_match") for x in rows),
  "2023_header_ticker_present":any(x.get("role")=="BITO_2023_header_ticker" and any(y.get("ticker_target")=="BITO" and y.get("header_ticker")=="BITO" for y in x.get("header",{}).get("target_class_observations",[])) for x in rows),
 }
 fetched=sum(x.get("status")=="FETCHED" for x in rows)
 complete=live and fetched==len(ACCESSIONS) and all(x.get("header",{}).get("accession_matches_expected",False) for x in rows)
 return {
  "phase":PHASE,"audit_timestamp_utc":utc_now(),"run_id":str(run_id),"mode":"LIVE" if live else "OFFLINE",
  "status":"COMPLETE" if complete else "PREPARED_OR_INCOMPLETE","accession_count":len(rows),"accessions_fetched":fetched,
  "all_accession_headers_match_expected":bool(complete),"ieFA_ixus_primary_source_crosswalk":iefa,"bito_primary_document_evidence":bito,
  "accessions":rows,
  "guardrails":{"submitted_document_matches_exclude_index_pages":True,"no_prices_or_returns_downloaded":True,"no_historical_f80_membership_inferred":True,"no_row_level_ticker_effective_date_inferred":True,"acceptance_is_not_first_seen":True,"first_seen_public_availability_certified":False,"no_signal_or_strategy_change":True,"no_paid_data_or_vendor_contact":True},
 }


def main()->int:
 parser=argparse.ArgumentParser()
 parser.add_argument("--live",action="store_true")
 parser.add_argument("--output",default="phase739_manifest.json")
 parser.add_argument("--run-id",default="")
 args=parser.parse_args()
 rows=[audit_accession(x,args.live) for x in ACCESSIONS]
 manifest=build_manifest(args.live,args.run_id,rows)
 output=Path(args.output)
 output.parent.mkdir(parents=True,exist_ok=True)
 output.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
 print(json.dumps({"phase":PHASE,"status":manifest["status"],"accession_count":manifest["accession_count"],"accessions_fetched":manifest["accessions_fetched"],"ieFA_ixus_primary_source_crosswalk":manifest["ieFA_ixus_primary_source_crosswalk"],"bito_primary_document_evidence":manifest["bito_primary_document_evidence"],"manifest_sha256":sha256(output.read_bytes())},indent=2,sort_keys=True))
 return 0

if __name__=="__main__":
 raise SystemExit(main())
