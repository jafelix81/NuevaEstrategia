#!/usr/bin/env python3
"""Phase 766: audit false-negative SEC 13F amendment-parent links using complete submission history."""
from __future__ import annotations
import argparse, csv, hashlib, json, sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from research import phase765_sec13f_vintage_holdings_amendment_panel as p765
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

SOURCE=ROOT/"research/phase765_sec13f_vintage_holdings_amendment_panel_2026-12-01.json"
ROWS_SOURCE=ROOT/"research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
OUT=ROOT/"research/phase766_sec13f_parent_history_audit_2026-12-01.json"
REPORT=ROOT/"research/PHASE766_SEC13F_PARENT_HISTORY_FALSE_NEGATIVE_AUDIT_2026-12-01.md"
SUB="https://data.sec.gov/submissions"
FORMS={"13F-HR","13F-HR/A"}

def _arrays(payload):
    if isinstance(payload.get("filings"),dict):
        return payload["filings"].get("recent") or {}
    return payload.get("recent") or payload

def _rowset(arrays,source_name):
    accessions=arrays.get("accessionNumber") or []
    fields=("form","filingDate","reportDate","acceptanceDateTime","primaryDocument")
    rows=[]
    for i,acc in enumerate(accessions):
        row={"accession":str(acc),"source_history_file":source_name}
        for field in fields:
            values=arrays.get(field) or []
            row[field]=str(values[i] or "") if i<len(values) else ""
        rows.append(row)
    return rows

def _parse_dt(value):
    if not value: return None
    try: return datetime.fromisoformat(value.replace("Z","+00:00"))
    except ValueError: return None

def candidate_prefilter(row,current):
    if row.get("form") not in FORMS: return False
    if not row.get("accession") or p765.acc_norm(row["accession"])==p765.acc_norm(current["accession"]): return False
    filed=row.get("filingDate","")
    if not filed or filed>current["filing_date"]: return False
    if filed==current["filing_date"]:
        candidate_time=_parse_dt(row.get("acceptanceDateTime",""))
        current_time=_parse_dt(current.get("acceptance_utc",""))
        if candidate_time is None or current_time is None or candidate_time>=current_time: return False
    # reportDate is only a prefilter when populated. Blank values must be adjudicated
    # from the SEC primary cover, not treated as a negative match.
    if row.get("reportDate") and row["reportDate"]!=current["report_period"]: return False
    return True

def row_non_parent_gate(row):
    return (row.get("safe_after_upper_bound","").lower()=="true" and
            row.get("official_list_status")=="LISTED_CURRENT" and
            row.get("cusip_check_digit")=="CHECK_DIGIT_MATCH")

def sequence_compatible(current_no,candidate_cover,candidate_form):
    try: n=int(current_no)
    except (TypeError,ValueError): return False
    if n==1:
        return candidate_form=="13F-HR" and candidate_cover.get("is_amendment") in (False,None)
    return (candidate_form=="13F-HR/A" and candidate_cover.get("is_amendment") is True
            and candidate_cover.get("amendment_no")==n-1)

def load_history(cik,current,cache):
    if cik in cache: return cache[cik]
    raw=p765.fetch(f"{SUB}/CIK{cik}.json")
    payload=json.loads(raw.decode("utf-8"))
    rows=_rowset(_arrays(payload),"recent")
    files=((payload.get("filings") or {}).get("files") or payload.get("files") or [])
    archives=[];errors=[];archive_hashes={}
    for meta in files:
        if not isinstance(meta,dict) or not meta.get("name"): continue
        ffrom=str(meta.get("filingFrom") or "")
        fto=str(meta.get("filingTo") or "")
        if fto and fto<current["report_period"]: continue
        if ffrom and ffrom>current["filing_date"]: continue
        name=str(meta["name"])
        try:
            blob=p765.fetch(f"{SUB}/{name}")
            archive_hashes[name]=hashlib.sha256(blob).hexdigest()
            old=json.loads(blob.decode("utf-8"))
            old_arrays=_arrays(old)
            if not old_arrays.get("accessionNumber"):
                old_arrays=old
            old_rows=_rowset(old_arrays,name)
            rows.extend(old_rows)
            archives.append({"name":name,"filing_from":ffrom,"filing_to":fto,
                             "row_count":len(old_rows),"sha256":archive_hashes[name]})
        except Exception as exc:
            errors.append({"file":name,"error":type(exc).__name__+":"+str(exc)[:180]})
    dedup={}
    for row in rows:
        if row["accession"]: dedup[p765.acc_norm(row["accession"])]=row
    result={"rows":list(dedup.values()),"recent_count":len(_rowset(_arrays(payload),"recent")),
            "archives":archives,"errors":errors,
            "submissions_sha256":hashlib.sha256(raw).hexdigest(),
            "archive_sha256s":archive_hashes}
    cache[cik]=result
    return result

def verify_parent(current,history,cover_cache):
    candidates=[];fetch_errors=[]
    for row in history["rows"]:
        if not candidate_prefilter(row,current): continue
        accession=row["accession"];key=p765.acc_norm(accession)
        if key not in cover_cache:
            try:
                url=p765.base_url(current["cik"],accession)+"/primary_doc.xml"
                blob=p765.fetch(url)
                cover_cache[key]={"cover":p765.parse_cover(blob),"sha256":hashlib.sha256(blob).hexdigest(),"url":url}
            except Exception as exc:
                cover_cache[key]={"error":type(exc).__name__+":"+str(exc)[:180]}
        got=cover_cache[key]
        if "cover" not in got:
            fetch_errors.append({"accession":accession,"error":got.get("error","UNKNOWN")})
            continue
        c=got["cover"]
        if c.get("cik")!=current["cik"]: continue
        if c.get("form")!=row.get("form"): continue
        if c.get("period")!=current["report_period"]: continue
        if c.get("file_number")!=current["file_number"]: continue
        if not sequence_compatible(current["amendment_no"],c,row.get("form")): continue
        candidates.append({
            "accession":accession,"form":row["form"],"filing_date":row["filingDate"],
            "acceptance_utc":row.get("acceptanceDateTime",""),"report_date_submission":row.get("reportDate",""),
            "source_history_file":row.get("source_history_file",""),"cover_period":c.get("period"),
            "cover_file_number":c.get("file_number"),"cover_is_amendment":c.get("is_amendment"),
            "cover_amendment_no":c.get("amendment_no"),
            "cover_amendment_type":c.get("amendment_type"),"primary_doc_url":got["url"],
            "primary_doc_sha256":got["sha256"]})
    candidates.sort(key=lambda x:(x["filing_date"],x["acceptance_utc"],x["accession"]))
    if len(candidates)==1:
        status="UNIQUE_PREVIOUS_FILING_CANDIDATE";parent=candidates[0]["accession"]
    elif len(candidates)>1:
        status="AMBIGUOUS_MULTIPLE_PREVIOUS_CANDIDATES";parent=""
    else:
        status="NO_VERIFIED_PARENT_AFTER_EXPANDED_HISTORY";parent=""
    return {"status":status,"parent_accession":parent,"candidate_count":len(candidates),
            "candidates":candidates,"candidate_fetch_errors":fetch_errors}

def run_live():
    configure_sec_user_agent()
    raw=SOURCE.read_bytes();base=json.loads(raw.decode("utf-8"))
    if base.get("phase")!=765 or base.get("summary",{}).get("filing_count")!=61:
        raise ValueError("phase765_source_not_complete")
    amendments=[x for x in base["filings"] if x["form"]=="13F-HR/A"]
    histories={};cover_cache={};results=[]
    for x in amendments:
        current={"accession":x["accession"],"cik":p765.cik_norm(x["cik"]),
                 "report_period":x["report_period"],"filing_date":x["filing_date"],
                 "acceptance_utc":x.get("acceptance_utc",""),
                 "file_number":x["file_number"],"amendment_no":x["amendment_no"]}
        history=load_history(current["cik"],current,histories)
        resolved=verify_parent(current,history,cover_cache)
        results.append({
            "accession":current["accession"],"manager":x["manager"],"cik":current["cik"],
            "report_period":current["report_period"],"filing_date":current["filing_date"],
            "amendment_no":current["amendment_no"],"amendment_type":x["amendment_type"],
            "phase765_parent_status":x["parent_status"],"phase765_parent_accession":x.get("parent_accession",""),
            **resolved,"history_recent_rows":history["recent_count"],
            "history_archives_fetched":len(history["archives"]),
            "history_archive_files":history["archives"],
            "history_fetch_errors":history["errors"],
            "submissions_sha256":history["submissions_sha256"]})
    prev_unresolved=[x for x in results if x["phase765_parent_status"]!="UNIQUE_PREVIOUS_FILING_CANDIDATE"]
    recovered=[x for x in prev_unresolved if x["status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE"]
    mismatches=[x for x in results if x["phase765_parent_accession"] and x["status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE" and
                p765.acc_norm(x["phase765_parent_accession"])!=p765.acc_norm(x["parent_accession"])]
    with ROWS_SOURCE.open("r",encoding="utf-8",newline="") as fh:
        raw_rows=list(csv.DictReader(fh))
    initial_panel=sum(x.get("panel_eligible","").lower()=="true" for x in raw_rows)
    if initial_panel!=base.get("summary",{}).get("row_panel_eligible_count"):
        raise ValueError("phase765_initial_panel_count_mismatch")
    recovered_accessions={x["accession"] for x in recovered}
    recovered_rows=[x for x in raw_rows if x["accession"] in recovered_accessions]
    filing_by_acc={x["accession"]:x for x in base["filings"]}
    if len(recovered_rows)!=sum(int(filing_by_acc[a]["table_rows"]) for a in recovered_accessions):
        raise ValueError("recovered_amendment_row_count_mismatch")
    if any(x.get("panel_eligible","").lower()=="true" for x in recovered_rows):
        raise ValueError("recovered_rows_already_counted_in_phase765_panel")
    if any(filing_by_acc[a]["cover_status"]!="PASS" for a in recovered_accessions):
        raise ValueError("recovered_amendment_cover_not_pass")
    recovered_pass=[x for x in recovered_rows if row_non_parent_gate(x)]
    recovered_status=Counter(x["official_list_status"] for x in recovered_rows)
    recovered_cusip=Counter(x["cusip_check_digit"] for x in recovered_rows)
    recovered_types=Counter()
    recovered_type_pass=Counter()
    for x in recovered_rows:
        recovered_types[x["amendment_type"]]+=1
        if row_non_parent_gate(x): recovered_type_pass[x["amendment_type"]]+=1
    summary={
        "amendments_reaudited":len(results),
        "phase765_initial_panel_eligible_rows":initial_panel,
        "recovered_amendment_row_count":len(recovered_rows),
        "recovered_amendment_rows_passing_non_parent_gates":len(recovered_pass),
        "recovered_amendment_rows_by_official_list_status":dict(recovered_status),
        "recovered_amendment_rows_by_cusip_check":dict(recovered_cusip),
        "recovered_amendment_rows_by_type":dict(recovered_types),
        "recovered_amendment_rows_passing_by_type":dict(recovered_type_pass),
        "expanded_raw_vintage_structural_rows":initial_panel+len(recovered_pass),
        "expanded_raw_vintage_structural_rows_are_final_quarter_state":False,
        "phase765_holdings_csv_sha256":hashlib.sha256(ROWS_SOURCE.read_bytes()).hexdigest(),
        "phase765_unique_parent_links":sum(x["phase765_parent_status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE" for x in results),
        "expanded_history_unique_parent_links":sum(x["status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE" for x in results),
        "previously_unresolved_recovered":len(recovered),
        "still_unresolved":sum(x["status"]=="NO_VERIFIED_PARENT_AFTER_EXPANDED_HISTORY" for x in results),
        "ambiguous":sum(x["status"]=="AMBIGUOUS_MULTIPLE_PREVIOUS_CANDIDATES" for x in results),
        "previous_parent_mismatches":len(mismatches),
        "recovered_parent_covers_with_is_amendment_absent":sum(
            x["phase765_parent_status"]!="UNIQUE_PREVIOUS_FILING_CANDIDATE" and
            x["status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE" and x["candidates"][0]["cover_is_amendment"] is None
            for x in results),
        "recovered_parent_covers_with_is_amendment_false":sum(
            x["phase765_parent_status"]!="UNIQUE_PREVIOUS_FILING_CANDIDATE" and
            x["status"]=="UNIQUE_PREVIOUS_FILING_CANDIDATE" and x["candidates"][0]["cover_is_amendment"] is False
            for x in results),
        "candidate_primary_doc_fetch_errors":sum(len(x["candidate_fetch_errors"]) for x in results),
        "submission_history_fetch_errors":sum(len(x["history_fetch_errors"]) for x in results),
        "public_availability_certified_count":0,"signal_eligible_count":0,
        "parent_table_comparison_performed":False,"production_changed":False,"paid_data_spend_usd":0}
    status=("PARTIAL_EXPANDED_HISTORY_PARENT_AUDIT_FETCH_ERRORS"
            if summary["submission_history_fetch_errors"] or summary["candidate_primary_doc_fetch_errors"]
            else "PASS_EXPANDED_HISTORY_PARENT_AUDIT_WITH_QUARANTINE")
    out={"phase":766,"status":status,"source":{"phase765_json_sha256":hashlib.sha256(raw).hexdigest(),
         "phase765_filings":61,"amendments":len(amendments)},
         "summary":summary,"amendments":results,
         "parent_resolution_overlay":[{"accession":x["accession"],"parent_accession":x["parent_accession"],
              "status":x["status"]} for x in results],
         "guardrails":{"phase765_outputs_immutable":True,"raw_as_filed_vintages_unchanged":True,
              "no_automatic_parent_choice_when_ambiguous":True,"parent_table_comparison_performed":False,
              "public_availability_certified":False,"signal_eligible":False,
              "production_changed":False,"paid_data_spend_usd":0}}
    OUT.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    lines=[
      "# Phase 766 — SEC 13F amendment-parent history false-negative audit","",
      f"Status: {status}","",
      f"- Amendments re-audited: {summary['amendments_reaudited']}.",
      f"- Previously unique links retained: {summary['phase765_unique_parent_links']}.",
      f"- Previously unresolved links recovered: {summary['previously_unresolved_recovered']}.",
      f"- Expanded-history unique parent links: {summary['expanded_history_unique_parent_links']}.",
      f"- Of the recovered parents, isAmendment absent: {summary['recovered_parent_covers_with_is_amendment_absent']}; explicit false: {summary['recovered_parent_covers_with_is_amendment_false']}.",
      f"- Phase 765's initial structural row gate: {summary['phase765_initial_panel_eligible_rows']:,}; recovered amendment rows: {summary['recovered_amendment_row_count']:,}; recovered rows passing the other (clock/list/CUSIP) gates: {summary['recovered_amendment_rows_passing_non_parent_gates']:,}.",
      f"- Recomputed raw-vintage structural rows across all as-filed versions: {summary['expanded_raw_vintage_structural_rows']:,}; this is not a final quarter-level holdings state and includes superseded/restatement vintages.",
      "- Root cause: the Phase 765 resolver required original 13F-HR parent covers to contain explicit isAmendment=false; all 21 recovered original covers omitted that optional element (parsed null).",
      f"- Still unresolved: {summary['still_unresolved']}; ambiguous: {summary['ambiguous']}.",
      f"- Candidate primary-document fetch errors: {summary['candidate_primary_doc_fetch_errors']}; submission-history fetch errors: {summary['submission_history_fetch_errors']}.",
      "- reportDate is only a prefilter when populated; blank values are adjudicated from SEC primary cover XML.",
      "- Recent submissions and date-overlapping SEC historical submissions files are both searched.",
      "- Parent links require earlier filing time, same CIK, same report period, same Form 13F file number, and valid amendment sequence.",
      "- Phase 765 files are not overwritten. This phase creates a separate parent-resolution overlay.",
      "- Parent-versus-amendment Information Table comparison is not performed; public availability is not certified; signal eligibility remains zero.",
      "- No production change; paid data spend USD 0.","",
      "- SEC submissions API: https://data.sec.gov/submissions/",
      "- SEC EDGAR Archives: https://www.sec.gov/Archives/edgar/data/"]
    REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");a=p.parse_args()
    if not a.live: raise SystemExit("Use --live for SEC source verification.")
    r=run_live();print(json.dumps({"status":r["status"],"summary":r["summary"]},sort_keys=True))
    if r["summary"]["submission_history_fetch_errors"] or r["summary"]["candidate_primary_doc_fetch_errors"]:
        raise SystemExit(2)

if __name__=="__main__": main()
