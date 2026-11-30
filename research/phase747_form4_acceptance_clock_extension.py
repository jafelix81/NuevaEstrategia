#!/usr/bin/env python3
"""Phase 747: acceptance-header and conservative XNYS clock extension for the frozen Phase 746 sample."""
from __future__ import annotations
import argparse, hashlib, json, re, time
from collections import Counter
from datetime import date, datetime, time as dtime, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo
import exchange_calendars as xcals
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from research import phase715_sec_form4_edgar_acceptance_header_pit_audit as p715
from research import phase716_form4_xnys_availability_clock as p716

RUN_ID=46478165613
ARTIFACT_ID=15407438094
ARTIFACT_SHA="4f0cc01e5e5e67f1c44f422815a793d84c46d6f03bac7b18dbdb7658e1a7a0ea"
MANIFEST_SHA="722b7241aca21eb53f7ec4987318c31372955e40b6701a3d91e6e5134e92cb52"
EXPECTED={"POSITIVE_OPEN_MARKET_LEXICAL":300,"CONTROL_BUY_WITHOUT_VENUE":120,"CONTROL_PRIVATE_PURCHASE":100,"CONTROL_MIXED_AMBIGUOUS":100}
PASS={"PASS_SAME_DATE"}
ET=ZoneInfo("America/New_York")
UTC=ZoneInfo("UTC")

def cik_norm(v):
    x=re.sub(r"\D","",str(v or ""))
    return x.lstrip("0") or "0"

def validate_url(r):
    u=urlparse(r["primary_submission_url"]); p=u.path.split("/")
    acc=r["accession"]
    if u.scheme!="https" or u.netloc!="www.sec.gov": raise ValueError("invalid_sec_host")
    if len(p)!=7 or p[1:4]!=["Archives","edgar","data"]: raise ValueError("invalid_sec_path")
    if p[4]!=cik_norm(r["issuer_cik"]): raise ValueError("issuer_cik_path_mismatch")
    if p[5]!="".join(c for c in acc if c.isdigit()) or p[6]!=acc+".txt": raise ValueError("accession_path_mismatch")

def validate_input(m, digest):
    if digest!=MANIFEST_SHA: raise ValueError("phase746_manifest_hash_mismatch")
    if m.get("phase")!=746 or m.get("status")!="PASS_PROBABILITY_SAMPLE_PRIMARY_ADJUDICATION": raise ValueError("phase746_source_not_accepted")
    rows=m.get("primary_results",[])
    if len(rows)!=620 or len({r.get("accession") for r in rows})!=620: raise ValueError("phase746_sample_count_or_duplicate")
    if dict(Counter(r.get("sample_role") for r in rows))!=EXPECTED: raise ValueError("phase746_role_counts_mismatch")
    for r in rows:
        if r.get("primary_status")!="MATCH_BULK_AND_PRIMARY_XML" or r.get("primary_bulk_exact_match") is not True: raise ValueError("phase746_primary_mismatch")
        for k in ("primary_submission_sha256","primary_xml_sha256"):
            if not re.fullmatch(r"[0-9a-f]{64}",str(r.get(k,""))): raise ValueError("invalid_source_hash")
        validate_url({"primary_submission_url":r["primary_submission_url"],"issuer_cik":r["issuer_cik"],"accession":r["accession"]})

def federal_holidays():
    holidays=set(USFederalHolidayCalendar().holidays(start="2006-01-01",end="2027-12-31").date)
    # Explicit EDGAR filing-closure days not represented by the recurring federal calendar.
    holidays.update({date(2007,1,2),date(2018,12,5),date(2018,12,24),date(2019,12,24),
        date(2020,12,24),date(2021,6,18),date(2021,12,24),date(2021,12,31),
        date(2024,12,24),date(2025,1,9),date(2025,12,24),date(2025,12,26)})
    return holidays

def is_sec_business_day(d, holidays):
    return d.weekday()<5 and d not in holidays

def next_sec_business_day(d, holidays):
    x=d+timedelta(days=1)
    while not is_sec_business_day(x,holidays): x+=timedelta(days=1)
    return x

def normalize_sample_filing_date(value):
    """Normalize Phase 746's filed-date representation without changing its calendar day."""
    s=str(value or "").strip()
    if not s:
        return None
    if re.fullmatch(r"\d{8}",s):
        try:
            return datetime.strptime(s,"%Y%m%d").date().isoformat()
        except ValueError:
            return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}",s):
        try:
            return date.fromisoformat(s).isoformat()
        except ValueError:
            return None
    for fmt in ("%d-%b-%Y","%d-%B-%Y"):
        try:
            return datetime.strptime(s,fmt).date().isoformat()
        except ValueError:
            pass
    return None


def parse_header(text,r,cal):
    acc=p715._field(text,"ACCESSION NUMBER")
    form=p715._field(text,"CONFORMED SUBMISSION TYPE")
    filed=p715.normalize_date(p715._field(text,"FILED AS OF DATE") or "")
    sample_filed=normalize_sample_filing_date(r.get("filing_date"))
    change_raw=p715._field(text,"DATE AS OF CHANGE")
    if not change_raw:
        change_raw=p715._field(text,"DATE-OF-FILING-DATE-CHANGE")
    change=p715.normalize_date(change_raw or "")
    raw=p715._field(text,"ACCEPTANCE-DATETIME")
    acc_ok=bool(acc and re.sub(r"\D","",acc)==re.sub(r"\D","",r["accession"]))
    form_ok=form=="4"
    filed_ok=bool(sample_filed and filed==sample_filed)
    change_matches=bool(change and filed and change==filed)
    change_status=("MATCH" if change_matches else "INVALID" if change_raw and not change else "DIFFERS" if change else "NOT_REPORTED_OPTIONAL_FIELD")
    dt=None; utc=None; bucket=None; rule="UNRESOLVED"; status="HEADER_MISMATCH_OR_INVALID"
    if raw and re.fullmatch(r"\d{14}",raw):
        try:
            dt=datetime.strptime(raw,"%Y%m%d%H%M%S").replace(tzinfo=ET)
            utc=dt.astimezone(UTC).isoformat().replace("+00:00","Z")
            t=dt.time()
            bucket="PREMARKET" if t<dtime(9,30) else "REGULAR_HOURS" if t<dtime(16) else "AFTER_HOURS"
            fd=date.fromisoformat(sample_filed) if sample_filed else None
            h=federal_holidays()
            if fd is None:
                status="HEADER_MISMATCH_OR_INVALID"; rule="INVALID_SAMPLE_FILING_DATE"
            elif not is_sec_business_day(dt.date(),h):
                status="HEADER_MISMATCH_OR_INVALID"; rule="ACCEPTANCE_ON_NON_SEC_BUSINESS_DAY"
            elif dt.date()!=fd:
                # Regulation S-T's Form 4 exception is based on transmission
                # commencement, which is not present in the acceptance header.
                # Do not infer commencement from acceptance time.
                status="ACCEPTANCE_FILED_DATE_MISMATCH_UNRESOLVED"
                rule="ACCEPTANCE_DATE_DIFFERS_FROM_FILED_DATE; TRANSMISSION_COMMENCEMENT_UNOBSERVED"
            elif t>dtime(22,0):
                status="ACCEPTANCE_OUTSIDE_EDGAR_HOURS"
                rule="ACCEPTANCE_AFTER_2200_ET"
            elif change_raw and not change:
                status="MISSING_OR_INVALID_DATE_AS_OF_CHANGE"
                rule="DATE_AS_OF_CHANGE_INVALID"
            elif change and not change_matches:
                status="DATE_AS_OF_CHANGE_MISMATCH"
                rule="POST_ACCEPTANCE_CHANGE_REQUIRES_PAC_AUDIT"
            else:
                status="PASS_SAME_DATE"
                rule="ACCEPTANCE_FILED_DATE_MATCH; DATE_AS_OF_CHANGE_MATCH_OR_OPTIONAL_ABSENCE"
        except (ValueError,OverflowError):
            dt=None; utc=None
    if not acc_ok or not form_ok or not filed_ok:
        status="HEADER_MISMATCH_OR_INVALID"; rule="ACCESSION_FORM_OR_FILED_DATE_MISMATCH"
    elif dt is None:
        status="MISSING_OR_INVALID_ACCEPTANCE_DATETIME"; rule="MISSING_OR_INVALID_ACCEPTANCE_DATETIME"
    return {"header_accession":acc,"header_form_type":form,"header_filed_as_of_date":filed,"sample_filing_date_iso":sample_filed,
            "date_as_of_change_raw":change_raw,"date_as_of_change":change,
            "date_as_of_change_matches_filed_date":change_matches,
            "date_as_of_change_status":change_status,
            "acceptance_datetime_raw":raw,"acceptance_datetime_et":dt.isoformat() if dt else None,
            "acceptance_datetime_utc":utc,"acceptance_clock_bucket":bucket,
            "accession_match":acc_ok,"form_type_match":form_ok,"filed_date_match":filed_ok,
            "acceptance_date_matches_filed_date":bool(dt and sample_filed and dt.date().isoformat()==sample_filed),
            "acceptance_filed_date_rule":rule,"header_status":status}

def fetch_one(r,ua,cal):
    validate_url({"primary_submission_url":r["primary_submission_url"],"issuer_cik":r["issuer_cik"],"accession":r["accession"]})
    out={k:r.get(k) for k in ("accession","quarter","issuer_cik","issuer_symbol_as_reported","filing_date","sample_role","sample_bucket","sampling_stratum","inclusion_probability","sampling_weight","primary_submission_url")}
    out["expected_submission_sha256"]=r["primary_submission_sha256"]
    out["expected_xml_sha256"]=r["primary_xml_sha256"]
    for attempt in range(1,4):
        req=Request(r["primary_submission_url"],headers={"User-Agent":ua,"Accept":"text/plain,*/*"})
        try:
            started=datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00","Z")
            with urlopen(req,timeout=45) as resp:
                status=getattr(resp,"status",200); payload=resp.read()
            received=datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00","Z")
            digest=hashlib.sha256(payload).hexdigest()
            out.update({"http_status":status,"response_bytes":len(payload),"response_sha256":digest,"retrieval_started_utc":started,"retrieval_received_utc":received,"attempts":attempt})
            if status!=200:
                out["header_status"]="HTTP_ERROR"
                if status in (429,500,502,503,504) and attempt<3: time.sleep(2*attempt); continue
                return out
            if digest!=r["primary_submission_sha256"]:
                out["header_status"]="SUBMISSION_HASH_MISMATCH"; return out
            out.update(parse_header(payload.decode("utf-8","replace"),r,cal))
            if out["header_status"] in PASS:
                m=p716.map_acceptance_to_xnys(out["acceptance_datetime_utc"],cal)
                filed_iso=normalize_sample_filing_date(r.get("filing_date"))
                if filed_iso is None: raise ValueError("invalid_sample_filing_date_after_header_pass")
                filed_end=datetime.combine(date.fromisoformat(filed_iso),dtime(23,59,59),tzinfo=ET)
                f=p716.map_acceptance_to_xnys(filed_end.astimezone(UTC).isoformat(),cal)
                out.update({"event_only_next_xnys_open_session":m["event_only_next_xnys_open_session"],
                    "event_only_next_xnys_open_at_utc":m["event_only_next_xnys_open_at_utc"],
                    "first_completed_daily_bar_session":m["first_completed_daily_bar_session"],
                    "first_completed_daily_bar_close_at_utc":m["first_completed_daily_bar_close_at_utc"],
                    "daily_bar_signal_next_xnys_open_session":m["daily_bar_signal_next_xnys_open_session"],
                    "daily_bar_signal_next_xnys_open_at_utc":m["daily_bar_signal_next_xnys_open_at_utc"],
                    "daily_bar_signal_open_wait_minutes":m["daily_bar_signal_open_wait_minutes"],
                    "filing_date_end_next_xnys_open_session":f["event_only_next_xnys_open_session"],
                    "filing_date_end_next_xnys_open_at_utc":f["event_only_next_xnys_open_at_utc"],
                    "conservative_daily_bar_entry_open_session":max(m["daily_bar_signal_next_xnys_open_session"],f["event_only_next_xnys_open_session"]),
                    "conservative_daily_bar_entry_open_at_utc":max(m["daily_bar_signal_next_xnys_open_at_utc"],f["event_only_next_xnys_open_at_utc"]),
                    "entry_clock_is_certified_public_availability":False,"entry_clock_is_guaranteed_fill":False})
            return out
        except HTTPError as e:
            out.update({"http_status":e.code,"header_status":"HTTP_ERROR","attempts":attempt})
            if e.code in (429,500,502,503,504) and attempt<3: time.sleep(2*attempt); continue
            return out
        except (URLError,TimeoutError,OSError) as e:
            out.update({"http_status":None,"header_status":f"NETWORK_ERROR:{type(e).__name__}","attempts":attempt})
            if attempt<3: time.sleep(2*attempt); continue
            return out
    return out

def run_live(m,ua):
    cal=xcals.get_calendar("XNYS",start="2001-01-01",end="2027-12-31")
    audit=p716.audit_calendar(cal)
    extra={"2006-07-04":not cal.is_session(pd.Timestamp("2006-07-04")),
           "2012-10-29":not cal.is_session(pd.Timestamp("2012-10-29")),
           "2012-10-30":not cal.is_session(pd.Timestamp("2012-10-30")),
           "2018-12-05":not cal.is_session(pd.Timestamp("2018-12-05")),
           "2025-01-09":not cal.is_session(pd.Timestamp("2025-01-09"))}
    audit["extended_historical_checks"]=extra
    audit["status"]="PASS" if audit["status"]=="PASS" and all(extra.values()) else "REVIEW"
    results=[]
    for i,r in enumerate(m["primary_results"]):
        if i: time.sleep(1.1)
        x=fetch_one(r,ua,cal); results.append(x)
        print(f"PHASE747_RESULT {i+1}/620 {r['accession']} {x.get('header_status')}",flush=True)
    statuses=Counter(x.get("header_status","MISSING") for x in results)
    buckets=Counter(x.get("acceptance_clock_bucket") for x in results if x.get("acceptance_clock_bucket"))
    waits=sorted(float(x["daily_bar_signal_open_wait_minutes"]) for x in results if x.get("daily_bar_signal_open_wait_minutes") is not None)
    roles={}
    for role in EXPECTED:
        g=[x for x in results if x["sample_role"]==role]
        roles[role]={"sampled":len(g),"hash_matches":sum(x.get("response_sha256")==x.get("expected_submission_sha256") for x in g),
                     "headers_passed":sum(x.get("header_status") in PASS for x in g),
                     "status_counts":dict(Counter(x.get("header_status","MISSING") for x in g))}
    good=sum(x.get("header_status") in PASS for x in results)
    hashes=sum(x.get("response_sha256")==x.get("expected_submission_sha256") for x in results)
    mapped=sum("conservative_daily_bar_entry_open_at_utc" in x for x in results)
    status="PASS_PHASE747_ACCEPTANCE_AND_XNYS_MAPPING" if len(results)==620 and good==620 and hashes==620 and mapped==620 and audit["status"]=="PASS" else "QUARANTINE_OR_PARTIAL_PHASE747"
    return {"phase":747,"generated_utc":datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00","Z"),"status":status,
        "source":{"phase746_run_id":RUN_ID,"phase746_artifact_id":ARTIFACT_ID,"phase746_artifact_zip_sha256":ARTIFACT_SHA,"phase746_manifest_sha256":MANIFEST_SHA,"sample_total":620,"sample_role_counts":EXPECTED},
        "calendar_audit":audit,"coverage":{"selected_accessions":len(results),"retrieved_submissions":sum(x.get("http_status")==200 for x in results),
        "submission_hash_matches":hashes,"acceptance_headers_passed":good,"mapped_daily_bar_entry_clocks":mapped,
        "status_counts":dict(statuses),"acceptance_clock_buckets":dict(buckets),"role_coverage":roles,
        "daily_bar_signal_open_wait_minutes":{"count":len(waits),"median":waits[len(waits)//2] if waits else None,"p90":waits[int(.9*(len(waits)-1))] if waits else None,"max":waits[-1] if waits else None}},
        "filings":results,"controls":{"first_public_receipt_certified":False,"acceptance_time_assumed_to_equal_first_public_time":False,
        "daily_bar_next_open_is_a_guaranteed_fill":False,"historical_f80_membership_verified":False,"effective_dated_security_class_identity_verified":False,
        "transaction_owner_attribution_certified":False,"discretionary_intent_verified":False,"p_code_treated_as_exchange_execution_proof":False,
        "same_day_intraday_use_authorized":False,"returns_tested":False,"alpha_tested":False,"chronological_oos_tested":False,
        "bootstrap_loo_tested":False,"holdout_used":False,"signal_promoted":False,"production_changed":False,
        "f80_baseline_frozen":True,"data_spend_usd":0,"raw_submission_text_persisted":False,"raw_xml_persisted":False,
        "footnote_text_persisted":False,"owner_names_persisted":False}}

def validate_result(r):
    if r.get("phase")!=747 or len(r.get("filings",[]))!=620 or len({x.get("accession") for x in r["filings"]})!=620: raise ValueError("phase747_sample_output_invalid")
    c=r.get("controls",{})
    forbidden=("first_public_receipt_certified","acceptance_time_assumed_to_equal_first_public_time","daily_bar_next_open_is_a_guaranteed_fill",
      "historical_f80_membership_verified","effective_dated_security_class_identity_verified","transaction_owner_attribution_certified","discretionary_intent_verified",
      "p_code_treated_as_exchange_execution_proof","same_day_intraday_use_authorized","returns_tested","alpha_tested","chronological_oos_tested",
      "bootstrap_loo_tested","holdout_used","signal_promoted","production_changed")
    if any(c.get(k) for k in forbidden) or c.get("data_spend_usd")!=0 or not c.get("f80_baseline_frozen"): raise ValueError("phase747_guardrail_violation")

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--live",action="store_true"); ap.add_argument("--input",required=True,type=Path); ap.add_argument("--output",required=True,type=Path); a=ap.parse_args()
    if not a.live: raise SystemExit("explicit --live required")
    raw=a.input.read_bytes(); digest=hashlib.sha256(raw).hexdigest()
    if digest!=MANIFEST_SHA: raise SystemExit("Phase746 manifest hash mismatch")
    m=json.loads(raw); validate_input(m,digest)
    from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
    result=run_live(m,configure_sec_user_agent()); result["source"]["phase746_manifest_sha256"]=digest
    validate_result(result); a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps({"phase":747,"status":result["status"],"coverage":result["coverage"]},sort_keys=True),flush=True)
    if result["status"]!="PASS_PHASE747_ACCEPTANCE_AND_XNYS_MAPPING": raise SystemExit("Phase747 gate failed; inspect artifact")

if __name__=="__main__": main()
