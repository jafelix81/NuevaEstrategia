#!/usr/bin/env python3
"""Phase 768: preserve SEC 13F parent vintages and reconstruct amendment states conservatively."""
from __future__ import annotations
import argparse,csv,gzip,hashlib,json,sys
from collections import Counter,defaultdict
from datetime import date,datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from research import phase765_sec13f_vintage_holdings_amendment_panel as p765
from research import phase767_sec13f_parent_amendment_table_diff as p767
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

P765_JSON=ROOT/"research/phase765_sec13f_vintage_holdings_amendment_panel_2026-12-01.json"
P765_FILINGS=ROOT/"research/phase765_sec13f_vintage_filings_2026-12-01.csv"
P765_ROWS=ROOT/"research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
P766_JSON=ROOT/"research/phase766_sec13f_parent_history_audit_2026-12-01.json"
P767_JSON=ROOT/"research/phase767_sec13f_parent_amendment_table_diff_2026-12-01.json"

PARENT_OUT=ROOT/"research/phase768_sec13f_external_parent_vintages_2026-12-01.csv.gz"
FINAL_OUT=ROOT/"research/phase768_sec13f_reconstructed_final_positions_2026-12-01.csv.gz"
EVENT_OUT=ROOT/"research/phase768_sec13f_state_reconstruction_events_2026-12-01.csv"
QUAR_OUT=ROOT/"research/phase768_sec13f_state_reconstruction_quarantines_2026-12-01.csv"
JSON_OUT=ROOT/"research/phase768_sec13f_quarter_state_reconstruction_2026-12-01.json"
REPORT_OUT=ROOT/"research/PHASE768_SEC13F_PARENT_VINTAGE_AND_QUARTER_STATE_RECONSTRUCTION_2026-12-01.md"

PARENT_FIELDS=["accession","source","cik","manager","file_number","form","filing_date","report_period","amendment_no","amendment_type",
 "acceptance_utc","cover_sha256","index_sha256","table_filename","table_sha256","row_no","issuer_as_filed","title_as_filed",
 "cusip_as_filed","put_call","value_raw","shares_raw","share_type","investment_discretion","other_manager","voting_sole",
 "voting_shared","voting_none","figi","official_list_status","official_list_issuer","official_list_description",
 "cusip_check_digit","filing_date_list_quarter","filing_date_list_status","filing_date_list_issuer",
 "filing_date_list_description","filing_date_list_clock_status","row_sha256","row_content_sha256","signal_eligible"]
FINAL_FIELDS=["state_id","cik","manager","file_number","report_period","report_quarter","state_asof_accession",
 "state_asof_filing_date","state_asof_acceptance_utc","position_source_accession","position_source_row_no",
 "position_source_filing_date","table_filename","table_sha256","issuer_as_filed","title_as_filed","cusip_as_filed",
 "put_call","value_raw","shares_raw","share_type","investment_discretion","other_manager","voting_sole","voting_shared",
 "voting_none","figi","official_list_status","official_list_issuer","official_list_description","cusip_check_digit",
 "position_filing_date_list_quarter","position_filing_date_list_status","position_filing_date_list_issuer",
 "position_filing_date_list_description","position_filing_date_list_clock_status",
 "state_asof_filing_date_list_quarter","state_asof_filing_date_list_status","state_asof_filing_date_list_issuer",
 "state_asof_filing_date_list_description","state_asof_filing_date_list_clock_status",
 "row_sha256","row_content_sha256","public_availability_certified","signal_eligible"]
EVENT_FIELDS=["state_id","event_order","accession","source","form","filing_date","acceptance_utc","report_period",
 "amendment_no","amendment_type","parent_accession","table_rows","summary_entry_total","entry_total_match",
 "duplicate_key_count","filing_date_list_quarter","filing_date_list_clock_status","transition","state_status_after",
 "state_rows_after","state_unique_keys_after","state_source_accessions","public_availability_certified","signal_eligible"]
QUAR_FIELDS=["state_id","cik","manager","file_number","report_period","last_accession","state_status",
 "reason","raw_versions_preserved","signal_eligible"]
def sha(raw:bytes)->str:return hashlib.sha256(raw).hexdigest()
def read_json(path:Path):return json.loads(path.read_text(encoding="utf-8"))
def read_csv(path:Path):
    with path.open("r",encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def write_csv(path:Path,rows,fields):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def write_gzip_csv(path:Path,rows,fields):
    with gzip.open(path,"wt",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def norm_acc(v):return "".join(x for x in str(v or "") if x.isdigit())
def truth(v):return str(v).strip().lower() in {"true","1","yes"}
def key_for(row):return p767.row_key(p767.canonical_row(row))
def duplicate_key_count(rows):
    c=Counter(key_for(r) for r in rows)
    return sum(n>1 for n in c.values())
def key_set(rows):return {key_for(r) for r in rows}
def select_list_quarter(filing_date,lists_meta):
    if not filing_date:return "","MISSING_FILING_DATE"
    target=date.fromisoformat(str(filing_date)[:10])
    candidates=[]
    for q,meta in lists_meta.items():
        current=meta.get("current_as_of")
        if current and date.fromisoformat(str(current)[:10])<=target:
            candidates.append((date.fromisoformat(str(current)[:10]),q))
    if not candidates:return "","NO_PRIOR_CURRENT_AS_OF_SNAPSHOT"
    return max(candidates)[1],"CURRENT_AS_OF_SNAPSHOT_PUBLICATION_NOT_CERTIFIED"
def list_membership(cusip,q,lists):
    if not q:return {"filing_date_list_quarter":"","filing_date_list_status":"NO_PRIOR_SNAPSHOT",
      "filing_date_list_issuer":"","filing_date_list_description":"",
      "filing_date_list_clock_status":"NO_PRIOR_CURRENT_AS_OF_SNAPSHOT"}
    records=lists.get(q,{}).get(str(cusip or "").upper(),[])
    status=p765.list_status(records)
    labels=[x for x in records if x.get("status")!="*D*"] or records
    return {"filing_date_list_quarter":q,"filing_date_list_status":status,
      "filing_date_list_issuer":" || ".join(sorted({x.get("issuer","") for x in labels if x.get("issuer")})),
      "filing_date_list_description":" || ".join(sorted({x.get("description","") for x in labels if x.get("description")})),
      "filing_date_list_clock_status":"CURRENT_AS_OF_SNAPSHOT_PUBLICATION_NOT_CERTIFIED"}
def row_hash(row):
    keys=("issuer","title","cusip","put_call","value","shares","share_type","investment_discretion",
          "other_manager","voting_sole","voting_shared","voting_none","figi")
    payload={k:str(row.get(k,"") or "") for k in keys}
    return sha(json.dumps(payload,sort_keys=True,separators=(",",":")).encode())
def row_content_hash(row):
    def pick(*names):
        for name in names:
            if name in row and row.get(name) is not None:
                return str(row.get(name) or "")
        return ""
    payload={
      "issuer":pick("issuer_as_filed","issuer"),
      "title":pick("title_as_filed","title"),
      "cusip":pick("cusip_as_filed","cusip").upper(),
      "put_call":pick("put_call").upper(),
      "value":pick("value_raw","value"),
      "shares":pick("shares_raw","shares"),
      "share_type":pick("share_type"),
      "investment_discretion":pick("investment_discretion"),
      "other_manager":pick("other_manager"),
      "voting_sole":pick("voting_sole"),
      "voting_shared":pick("voting_shared"),
      "voting_none":pick("voting_none"),
      "figi":pick("figi")}
    return sha(json.dumps(payload,sort_keys=True,separators=(",",":")).encode())
def state_id(cik,period,file_number):return "|".join([str(cik),str(period),str(file_number)])
def standard_row(raw,accession,row_no,source,report_period,lists=None):
    if "cusip_as_filed" in raw:
        issuer=raw.get("issuer_as_filed","");title=raw.get("title_as_filed","");cusip=raw.get("cusip_as_filed","")
        table_name=raw.get("table_filename","");table_hash=raw.get("table_sha256","")
        official=raw.get("official_list_status","NOT_REVIEWED")
        list_issuer=raw.get("official_list_issuer","");list_desc=raw.get("official_list_description","")
        check=raw.get("cusip_check_digit","UNKNOWN")
        vals={"put_call":raw.get("put_call",""),"value_raw":raw.get("value_raw",""),
          "shares_raw":raw.get("shares_raw",""),"share_type":raw.get("share_type",""),
          "investment_discretion":raw.get("investment_discretion",""),"other_manager":raw.get("other_manager",""),
          "voting_sole":raw.get("voting_sole",""),"voting_shared":raw.get("voting_shared",""),
          "voting_none":raw.get("voting_none",""),"figi":raw.get("figi","")}
    else:
        issuer=raw.get("issuer","");title=raw.get("title","");cusip=raw.get("cusip","")
        table_name=raw.get("filename","");table_hash=raw.get("table_sha256","")
        vals={"put_call":raw.get("put_call",""),"value_raw":raw.get("value",""),
          "shares_raw":raw.get("shares",""),"share_type":raw.get("share_type",""),
          "investment_discretion":raw.get("investment_discretion",""),"other_manager":raw.get("other_manager",""),
          "voting_sole":raw.get("voting_sole",""),"voting_shared":raw.get("voting_shared",""),
          "voting_none":raw.get("voting_none",""),"figi":raw.get("figi","")}
        q=p765.qtr(report_period);records=(lists or {}).get(q,{}).get(str(cusip).upper(),[])
        official=p765.list_status(records)
        labels=[x for x in records if x.get("status")!="*D*"] or records
        list_issuer=" || ".join(sorted({x.get("issuer","") for x in labels if x.get("issuer")}))
        list_desc=" || ".join(sorted({x.get("description","") for x in labels if x.get("description")}))
        check=p765.classify_cusip(cusip).get("status","UNKNOWN")
    base={"source_accession":accession,"source":source,"row_no":row_no,"table_filename":table_name,
      "table_sha256":table_hash,"issuer":issuer,"title":title,"cusip":str(cusip).upper(),
      **vals,"official_list_status":official,"official_list_issuer":list_issuer,
      "official_list_description":list_desc,"cusip_check_digit":check}
    base["row_sha256"]=row_hash(base)
    base["row_content_sha256"]=row_content_hash(base)
    return base

def transition_state(state_rows,state_status,child_rows,amendment_type,pair_disposition,entry_match):
    child_dups=duplicate_key_count(child_rows)
    if amendment_type=="RESTATEMENT":
        if entry_match is not True:
            return list(child_rows),"QUARANTINED_RESTATEMENT_ENTRY_TOTAL","RESTATEMENT_FULL_REPLACEMENT_ENTRY_TOTAL_MISMATCH"
        if child_dups:
            return list(child_rows),"QUARANTINED_RESTATEMENT_DUPLICATE_KEYS","RESTATEMENT_FULL_REPLACEMENT_DUPLICATE_KEYS"
        if "QUARANTINE" in str(pair_disposition):
            return list(child_rows),"QUARANTINED_RESTATEMENT_PAIR","RESTATEMENT_FULL_REPLACEMENT_PAIR_QUARANTINE"
        return list(child_rows),"CLEAN","RESTATEMENT_FULL_REPLACEMENT"
    if amendment_type=="NEW HOLDINGS":
        if state_status!="CLEAN":
            return list(state_rows),state_status,"NEW_HOLDINGS_BASELINE_NOT_CLEAN"
        if entry_match is not True or child_dups or pair_disposition!="NEW_HOLDINGS_ADDITIVE_CANDIDATE":
            return list(state_rows),"QUARANTINED_NEW_HOLDINGS","NEW_HOLDINGS_PAIR_OR_ENTRY_QUARANTINE"
        overlap=key_set(state_rows)&key_set(child_rows)
        if overlap:
            return list(state_rows),"QUARANTINED_NEW_HOLDINGS_OVERLAP","NEW_HOLDINGS_OVERLAP_WITH_CUMULATIVE_STATE"
        return list(state_rows)+list(child_rows),"CLEAN","NEW_HOLDINGS_ADDITIVE"
    return list(state_rows),"QUARANTINED_UNKNOWN_AMENDMENT_TYPE","UNKNOWN_AMENDMENT_TYPE"

def load_lists(base):
    versions=base.get("summary",{}).get("official_list_versions",{})
    needed=sorted({p765.qtr(x["report_period"]) for x in base.get("filings",[])})
    lists={};meta={}
    for q in needed:
        url=p765.LISTS[q];raw=p765.fetch(url)
        parsed,info=(p765.parse_2025q3_pdf(raw,q,url) if q=="2025Q3" else p765.parse_list_txt(raw,q,url))
        expected=versions.get(q,{}).get("sha256")
        if not expected or info.get("sha256")!=expected:
            raise ValueError("official_list_hash_mismatch:"+q)
        lists[q]=parsed;meta[q]=info
    return lists,meta

def cohort_row(raw,accession,filing_date,lists,lists_meta):
    cusip=raw.get("cusip_as_filed","")
    q,clock=select_list_quarter(filing_date,lists_meta)
    snapshot=list_membership(cusip,q,lists)
    return {"source_accession":accession,"source":"PHASE765_COHORT","source_filing_date":filing_date,
      "row_no":int(raw["row_no"]),"table_filename":raw.get("table_filename",""),
      "table_sha256":raw.get("table_sha256",""),"issuer":raw.get("issuer_as_filed",""),
      "title":raw.get("title_as_filed",""),"cusip":cusip,"put_call":raw.get("put_call",""),
      "value":raw.get("value_raw",""),"shares":raw.get("shares_raw",""),
      "share_type":raw.get("share_type",""),"investment_discretion":raw.get("investment_discretion",""),
      "other_manager":raw.get("other_manager",""),"voting_sole":raw.get("voting_sole",""),
      "voting_shared":raw.get("voting_shared",""),"voting_none":raw.get("voting_none",""),
      "figi":raw.get("figi",""),"official_list_status":raw.get("official_list_status",""),
      "official_list_issuer":raw.get("official_list_issuer",""),
      "official_list_description":raw.get("official_list_description",""),
      "cusip_check_digit":raw.get("cusip_check_digit",""),
      "filing_date_list_quarter":snapshot["filing_date_list_quarter"],
      "filing_date_list_status":snapshot["filing_date_list_status"],
      "filing_date_list_issuer":snapshot["filing_date_list_issuer"],
      "filing_date_list_description":snapshot["filing_date_list_description"],
      "filing_date_list_clock_status":snapshot["filing_date_list_clock_status"],
      "row_sha256":raw.get("row_sha256",""),"row_content_sha256":row_content_hash(raw)}

def external_row(raw,accession,row_no,report_period,filing_date,lists,lists_meta):
    r=standard_row(raw,accession,row_no,"SEC_ARCHIVE_LIVE",report_period,lists)
    q,clock=select_list_quarter(filing_date,lists_meta)
    snapshot=list_membership(r["cusip"],q,lists)
    return {"source_accession":accession,"source":"SEC_ARCHIVE_LIVE","source_filing_date":filing_date,
      "row_no":row_no,"table_filename":r["table_filename"],"table_sha256":r["table_sha256"],
      "issuer":r["issuer"],"title":r["title"],"cusip":r["cusip"],"put_call":r["put_call"],
      "value":r["value_raw"],"shares":r["shares_raw"],"share_type":r["share_type"],
      "investment_discretion":r["investment_discretion"],"other_manager":r["other_manager"],
      "voting_sole":r["voting_sole"],"voting_shared":r["voting_shared"],"voting_none":r["voting_none"],
      "figi":r["figi"],"official_list_status":r["official_list_status"],
      "official_list_issuer":r["official_list_issuer"],"official_list_description":r["official_list_description"],
      "cusip_check_digit":r["cusip_check_digit"],
      "filing_date_list_quarter":snapshot["filing_date_list_quarter"],
      "filing_date_list_status":snapshot["filing_date_list_status"],
      "filing_date_list_issuer":snapshot["filing_date_list_issuer"],
      "filing_date_list_description":snapshot["filing_date_list_description"],
      "filing_date_list_clock_status":snapshot["filing_date_list_clock_status"],
      "row_sha256":r["row_sha256"],"row_content_sha256":r["row_content_sha256"]}

def version_integrity(v):
    if v.get("entry_total_match") is not True:return "QUARANTINED_ENTRY_TOTAL_MISMATCH"
    d=duplicate_key_count(v["rows"])
    if d:return "QUARANTINED_DUPLICATE_KEYS"
    return "CLEAN"

def write_outputs(base,filings_csv,rows_csv,overlay,comparison,versions,external_parent_rows,parent_manifest,lists,lists_meta):
    amendments={x["accession"]:x for x in overlay["amendments"]}
    pairs={x["amendment_accession"]:x for x in comparison["pairs"]}
    groups=defaultdict(list)
    for v in versions.values():
        groups[state_id(v["cik"],v["report_period"],v["file_number"])].append(v)
    final_positions=[];events=[];quarantines=[];group_summaries=[]
    for sid,items in sorted(groups.items()):
        items.sort(key=lambda x:(x.get("filing_date",""),x.get("acceptance_utc",""),norm_acc(x["accession"])))
        cik,manager,file_number,period=items[0]["cik"],items[0]["manager"],items[0]["file_number"],items[0]["report_period"]
        roots=[x for x in items if x["form"]=="13F-HR" and x.get("amendment_no") in (None,"",0,"0")]
        external_amendment_parents=[x for x in items if x["source"]=="SEC_ARCHIVE_LIVE" and x["form"]=="13F-HR/A"]
        current=None;state_rows=[];state_sources=[];state_status="UNKNOWN_BASELINE";transition="BASELINE_UNKNOWN"
        visited=set();event_order=0
        if len(external_amendment_parents)>1:
            state_status="QUARANTINED_MULTIPLE_EXTERNAL_AMENDMENT_PARENTS"
            start=None
        elif external_amendment_parents:
            start=external_amendment_parents[0]
            if start.get("amendment_type")=="RESTATEMENT":
                state_rows=list(start["rows"]);state_status=version_integrity(start)
                state_sources=[start["accession"]];transition="EXTERNAL_RESTATEMENT_BASELINE"
            else:
                state_rows=[];state_status="UNKNOWN_BASELINE"
                transition="EXTERNAL_NEW_HOLDINGS_WITH_UNKNOWN_PRIOR_STATE"
            current=start
        elif len(roots)==1:
            start=roots[0];state_rows=list(start["rows"]);state_status=version_integrity(start)
            state_sources=[start["accession"]];transition="ORIGINAL_BASELINE";current=start
        elif len(roots)>1:
            start=None;state_status="QUARANTINED_MULTIPLE_ROOT_ORIGINALS"
        else:
            start=items[0]
            if start.get("amendment_type")=="RESTATEMENT":
                state_rows=list(start["rows"]);state_status=version_integrity(start)
                state_sources=[start["accession"]];transition="RESTATEMENT_BASELINE_WITHOUT_ROOT"
            else:
                state_rows=[];state_status="UNKNOWN_BASELINE"
                transition="NO_ROOT_ORIGINAL_BASELINE"
            current=start
        if start is not None:
            visited.add(start["accession"]);event_order+=1
            events.append(event_row(sid,event_order,start,transition,state_status,state_rows,state_sources))
        while current is not None:
            children=[]
            for acc,a in amendments.items():
                if a.get("parent_accession")==current["accession"]:
                    child=versions.get(acc)
                    if child is not None and acc not in visited:children.append(child)
            if not children:break
            if len(children)!=1:
                state_status="QUARANTINED_AMENDMENT_BRANCH"
                quarantines.append(quarantine_row(sid,cik,manager,file_number,period,current["accession"],state_status,
                    "multiple cohort amendments point to the same parent"))
                break
            child=children[0];a=amendments[child["accession"]];pair=pairs.get(child["accession"])
            if pair is None:
                state_status="QUARANTINED_COMPARISON_MISSING"
                quarantines.append(quarantine_row(sid,cik,manager,file_number,period,child["accession"],state_status,
                    "Phase 767 pair-level comparison missing"))
                break
            if child["cik"]!=cik or child["report_period"]!=period or child["file_number"]!=file_number:
                state_status="QUARANTINED_CHAIN_METADATA_MISMATCH"
                quarantines.append(quarantine_row(sid,cik,manager,file_number,period,child["accession"],state_status,
                    "child group metadata differs from parent group"))
                break
            if child.get("parent_accession")!=current["accession"]:
                state_status="QUARANTINED_PARENT_EDGE_MISMATCH"
                quarantines.append(quarantine_row(sid,cik,manager,file_number,period,child["accession"],state_status,
                    "overlay parent edge does not match current accession"))
                break
            state_rows,state_status,transition=transition_state(state_rows,state_status,child["rows"],
                child.get("amendment_type",""),pair.get("pair_disposition",""),child.get("entry_total_match"))
            state_sources=([child["accession"]] if child.get("amendment_type")=="RESTATEMENT"
                else state_sources+[child["accession"]] if transition=="NEW_HOLDINGS_ADDITIVE" else state_sources)
            current=child;visited.add(child["accession"]);event_order+=1
            events.append(event_row(sid,event_order,child,transition,state_status,state_rows,state_sources))
        unvisited=[x for x in items if x["form"]=="13F-HR/A" and x["accession"] not in visited]
        if unvisited:
            state_status="QUARANTINED_UNREACHED_AMENDMENT"
            quarantines.append(quarantine_row(sid,cik,manager,file_number,period,
                ",".join(x["accession"] for x in unvisited),state_status,
                "one or more amendments are not reachable through the verified immediate-parent chain"))
        if state_status=="CLEAN" and current is not None:
            state_list_q,state_list_clock=select_list_quarter(current.get("filing_date",""),lists_meta)
            for r in state_rows:
                state_snapshot=list_membership(r["cusip"],state_list_q,lists)
                final_positions.append({"state_id":sid,"cik":cik,"manager":manager,"file_number":file_number,
                  "report_period":period,"report_quarter":p765.qtr(period),
                  "state_asof_accession":current["accession"],"state_asof_filing_date":current.get("filing_date",""),
                  "state_asof_acceptance_utc":current.get("acceptance_utc",""),
                  "position_source_accession":r["source_accession"],"position_source_row_no":r["row_no"],
                  "position_source_filing_date":r.get("source_filing_date",""),
                  "table_filename":r["table_filename"],"table_sha256":r["table_sha256"],
                  "issuer_as_filed":r["issuer"],"title_as_filed":r["title"],"cusip_as_filed":r["cusip"],
                  "put_call":r["put_call"],"value_raw":r["value"],"shares_raw":r["shares"],
                  "share_type":r["share_type"],"investment_discretion":r["investment_discretion"],
                  "other_manager":r["other_manager"],"voting_sole":r["voting_sole"],
                  "voting_shared":r["voting_shared"],"voting_none":r["voting_none"],"figi":r["figi"],
                  "official_list_status":r["official_list_status"],"official_list_issuer":r["official_list_issuer"],
                  "official_list_description":r["official_list_description"],"cusip_check_digit":r["cusip_check_digit"],
                  "position_filing_date_list_quarter":r["filing_date_list_quarter"],
                  "position_filing_date_list_status":r["filing_date_list_status"],
                  "position_filing_date_list_issuer":r["filing_date_list_issuer"],
                  "position_filing_date_list_description":r["filing_date_list_description"],
                  "position_filing_date_list_clock_status":r["filing_date_list_clock_status"],
                  "state_asof_filing_date_list_quarter":state_snapshot["filing_date_list_quarter"],
                  "state_asof_filing_date_list_status":state_snapshot["filing_date_list_status"],
                  "state_asof_filing_date_list_issuer":state_snapshot["filing_date_list_issuer"],
                  "state_asof_filing_date_list_description":state_snapshot["filing_date_list_description"],
                  "state_asof_filing_date_list_clock_status":state_list_clock,
                  "row_sha256":r["row_sha256"],"row_content_sha256":r["row_content_sha256"],
                  "public_availability_certified":False,"signal_eligible":False})
        else:
            if not any(x["state_id"]==sid for x in quarantines):
                quarantines.append(quarantine_row(sid,cik,manager,file_number,period,
                    current["accession"] if current else "",""+state_status,
                    "final reconstructed state is not clean; raw filing vintages remain preserved"))
        group_summaries.append({"state_id":sid,"cik":cik,"manager":manager,"file_number":file_number,
          "report_period":period,"versions_in_scope":len(items),"events_reconstructed":event_order,
          "final_accession":current["accession"] if current else "",
          "final_filing_date_list_quarter":current.get("filing_date_list_quarter","") if current else "",
          "final_filing_date_list_clock_status":current.get("filing_date_list_clock_status","") if current else "",
          "final_state_status":state_status,"final_state_rows":len(state_rows) if state_status=="CLEAN" else 0,
          "raw_final_snapshot_rows":len(state_rows),"public_availability_certified":False,"signal_eligible":False})
    write_gzip_csv(PARENT_OUT,external_parent_rows,PARENT_FIELDS)
    write_gzip_csv(FINAL_OUT,final_positions,FINAL_FIELDS)
    write_csv(EVENT_OUT,events,EVENT_FIELDS)
    write_csv(QUAR_OUT,quarantines,QUAR_FIELDS)
    all_version_rows=[r for v in versions.values() for r in v["rows"]]
    filing_date_status_counts=Counter(r.get("filing_date_list_status","") for r in all_version_rows)
    filing_date_quarter_counts=Counter(r.get("filing_date_list_quarter","") for r in all_version_rows)
    report_quarter_status_counts=Counter(r.get("official_list_status","") for r in all_version_rows)
    state_asof_status_counts=Counter(r.get("state_asof_filing_date_list_status","") for r in final_positions)
    summary={"cohort_filings":len(filings_csv),"cohort_raw_rows":len(rows_csv),
      "amendments":len(amendments),"amendment_parent_links":len(amendments),
      "parent_comparison_pairs":len(comparison["pairs"]),
      "unique_parent_documents":len(parent_manifest),
      "external_parent_documents":sum(x["source"]=="SEC_ARCHIVE_LIVE" for x in parent_manifest),
      "external_parent_rows":len(external_parent_rows),
      "external_parent_documents_by_form":dict(Counter(x["form"] for x in parent_manifest if x["source"]=="SEC_ARCHIVE_LIVE")),
      "state_groups":len(group_summaries),"state_events":len(events),
      "clean_final_groups":sum(x["final_state_status"]=="CLEAN" for x in group_summaries),
      "quarantined_or_unknown_final_groups":sum(x["final_state_status"]!="CLEAN" for x in group_summaries),
      "final_position_rows":len(final_positions),
      "state_group_status_counts":dict(Counter(x["final_state_status"] for x in group_summaries)),
      "quarantine_rows":len(quarantines),
      "all_parent_cover_hashes_verified":True,"all_parent_table_hash_sets_verified":True,
      "report_quarter_official_list_hashes_reverified":len(lists_meta),
      "all_as_filed_version_rows":len(all_version_rows),
      "row_content_hash_schema":"SEC13F_ROW_CONTENT_V1",
      "row_content_hash_rows":len(all_version_rows),
      "report_quarter_list_status_counts":dict(report_quarter_status_counts),
      "filing_date_snapshot_status_counts":dict(filing_date_status_counts),
      "filing_date_snapshot_quarter_counts":dict(filing_date_quarter_counts),
      "state_asof_filing_date_snapshot_status_counts":dict(state_asof_status_counts),
      "filing_date_snapshot_publication_timestamp_certified":False,
      "filing_date_snapshot_selection_rule":"latest current_as_of snapshot on or before filing_date",
      "public_availability_certified_count":0,"signal_eligible_count":0,
      "production_changed":False,"paid_data_spend_usd":0}
    manifest={"phase":768,"status":"PASS_PARENT_VINTAGES_AND_STATE_RECONSTRUCTION_WITH_QUARANTINE",
      "audit_date":"2026-12-01",
      "source_hashes":{"phase765_json":sha(P765_JSON.read_bytes()),"phase765_filings_csv":sha(P765_FILINGS.read_bytes()),
        "phase765_holdings_csv":sha(P765_ROWS.read_bytes()),"phase766_parent_overlay":sha(P766_JSON.read_bytes()),
        "phase767_comparison":sha(P767_JSON.read_bytes())},
      "summary":summary,"official_list_versions":lists_meta,"parent_manifest":parent_manifest,
      "filing_date_list_clock":{"selection_rule":"latest Official List current_as_of date <= filing_date",
        "report_quarter_list_remains_primary":True,"filing_date_list_is_secondary_snapshot":True,
        "membership_exact_within_selected_snapshot":True,"list_publication_timestamp_certified":False,
        "signal_clock_authorized":False},
      "state_groups":group_summaries,
      "guardrails":{"raw_as_filed_vintages_immutable":True,"external_parent_tables_persisted_separately":True,
        "filing_date_list_snapshot_stored_separately":True,"state_asof_filing_date_list_snapshot_stored":True,
        "restatement_replaces_full_state":True,"new_holdings_additive_only_after_cumulative_overlap_check":True,
        "duplicate_rows_never_deduplicated":True,"off_list_rows_not_deleted":True,
        "public_availability_certified":False,"signal_eligible":False,"production_changed":False,"paid_data_spend_usd":0},
      "limitations":["The state panel is an accession-order reconstruction, not an exact first-public-availability panel.",
        "SEC first-seen receipt remains an upper bound and does not certify exact public availability.",
        "A NEW HOLDINGS vintage is a delta; without a known clean base it cannot create a full state.",
        "RESTATEMENT replaces the complete prior state; ambiguous duplicate keys and entry-total mismatches remain quarantined.",
        "No CUSIP repair, corporate-action normalization, row deletion or deduplication is applied.",
        "Filing-date list membership uses the latest current_as_of snapshot on or before filing_date; the snapshot's actual publication timestamp is not certified.",
        "No prices, returns, alpha, event study, chronological OOS, bootstrap, LOO or holdout test is performed."]}
    for path in (PARENT_OUT,FINAL_OUT,EVENT_OUT,QUAR_OUT):
        manifest.setdefault("output_hashes",{})[path.name]=sha(path.read_bytes())
        manifest.setdefault("output_sizes_bytes",{})[path.name]=path.stat().st_size
    JSON_OUT.write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    lines=["# Phase 768 — SEC 13F parent vintages and quarter-state reconstruction","",
      f"Status: {manifest['status']}","",
      f"- Frozen Phase 765 cohort: {len(filings_csv)} filings / {len(rows_csv):,} raw rows.",
      f"- Verified amendments: {len(amendments)}/26; parent documents: {len(parent_manifest)} unique ({summary['external_parent_documents']} external).",
      f"- External parent Information Table rows persisted: {len(external_parent_rows):,}.",
      f"- State groups: {summary['state_groups']}; clean final states: {summary['clean_final_groups']}; quarantined/unknown: {summary['quarantined_or_unknown_final_groups']}.",
      f"- Final clean-state positions: {len(final_positions):,}; event ledger rows: {len(events)}; quarantine records: {len(quarantines)}.",
      f"- Official List versions re-fetched and SHA-256 matched to Phase 765: {len(lists_meta)}.",
      f"- Secondary filing-date snapshot screen: {len(all_version_rows):,} as-filed rows; selected latest current_as_of snapshot on/before filing date; status counts {json.dumps(dict(filing_date_status_counts),sort_keys=True)}.",
      f"- Final clean-state rows also carry a separate list-membership snapshot as of the state-final filing date; publication timestamps remain uncertified.",
      "","## Reconstruction rules","",
      "- Parent tables outside Phase 765 are stored in a separate compressed as-filed vintage file; their SEC cover and table hashes are retained.",
      "- Original 13F-HR tables establish the initial state only when the Summary Page entry count matches and duplicate position keys are absent.",
      "- RESTATEMENT replaces the entire prior state; it can reset an earlier unknown/quarantined state only when the replacement table itself is structurally clean.",
      "- NEW HOLDINGS adds rows only when the cumulative state is clean, the amendment pair is a verified additive candidate, and the child has no duplicate or cumulative-key overlap.",
      "- No rows are deduplicated, repaired or deleted. Quarantined raw vintages remain in the immutable source files.",
      "- Report-quarter Official List membership remains primary; report-quarter status and CUSIP check-digit status are preserved on parent rows.",
      "- A separate filing-date snapshot is attached to each as-filed version using the latest current_as_of date on/before filing_date; final positions also carry a state-as-of filing-date snapshot.",
      "- Filing-date snapshot membership is exact within the selected list file, but list publication timestamps are not certified; this is not a proof of ex-ante availability or signal eligibility.",
      "","## Point-in-time and strategy limitations","",
      "- This is an accession-order reconstruction, not an exact first-public-availability panel. Parent first-public availability is not certified.",
      "- All outputs have public_availability_certified=false and signal_eligible=false.",
      "- No prices, returns, alpha, event study, chronological OOS, bootstrap, LOO or holdout test.",
      "- No production change; paid data spend USD 0.","",
      "- Phase 765 source: "+P765_JSON.name,
      "- Phase 766 parent overlay: "+P766_JSON.name,
      "- Phase 767 pair comparison: "+P767_JSON.name,
      "- Machine-readable manifest: "+JSON_OUT.name,
      "- External parent vintages: "+PARENT_OUT.name,
      "- Clean final states: "+FINAL_OUT.name,
      "- State events: "+EVENT_OUT.name,
      "- Quarantines: "+QUAR_OUT.name]
    REPORT_OUT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return manifest

def event_row(sid,order,v,transition,status,rows,sources):
    return {"state_id":sid,"event_order":order,"accession":v["accession"],"source":v["source"],
      "form":v["form"],"filing_date":v.get("filing_date",""),"acceptance_utc":v.get("acceptance_utc",""),
      "report_period":v["report_period"],"amendment_no":v.get("amendment_no") or "",
      "amendment_type":v.get("amendment_type",""),"parent_accession":v.get("parent_accession",""),
      "table_rows":len(v["rows"]),"summary_entry_total":v.get("entry_total",""),
      "entry_total_match":v.get("entry_total_match"),"duplicate_key_count":duplicate_key_count(v["rows"]),
      "filing_date_list_quarter":v.get("filing_date_list_quarter",""),
      "filing_date_list_clock_status":v.get("filing_date_list_clock_status",""),
      "transition":transition,"state_status_after":status,"state_rows_after":len(rows),
      "state_unique_keys_after":len(key_set(rows)),"state_source_accessions":";".join(sources),
      "public_availability_certified":False,"signal_eligible":False}
def quarantine_row(sid,cik,manager,file_number,period,last,status,reason):
    return {"state_id":sid,"cik":cik,"manager":manager,"file_number":file_number,"report_period":period,
      "last_accession":last,"state_status":status,"reason":reason,"raw_versions_preserved":True,"signal_eligible":False}

def run_live():
    configure_sec_user_agent()
    p765_raw=P765_JSON.read_bytes();p765_fil_raw=P765_FILINGS.read_bytes();p765_rows_raw=P765_ROWS.read_bytes()
    p766_raw=P766_JSON.read_bytes();p767_raw=P767_JSON.read_bytes()
    base=json.loads(p765_raw.decode());overlay=json.loads(p766_raw.decode());comparison=json.loads(p767_raw.decode())
    if base.get("phase")!=765 or len(base.get("filings",[]))!=61:raise ValueError("phase765_source_not_complete")
    if overlay.get("phase")!=766 or len(overlay.get("amendments",[]))!=26:raise ValueError("phase766_overlay_not_complete")
    if comparison.get("phase")!=767 or len(comparison.get("pairs",[]))!=26:raise ValueError("phase767_comparison_not_complete")
    if overlay.get("source",{}).get("phase765_json_sha256")!=sha(p765_raw):raise ValueError("phase765_json_hash_mismatch")
    if overlay.get("summary",{}).get("phase765_holdings_csv_sha256")!=sha(p765_rows_raw):raise ValueError("phase765_rows_hash_mismatch")
    if comparison.get("source",{}).get("phase765_holdings_csv_sha256")!=sha(p765_rows_raw):raise ValueError("phase767_rows_hash_mismatch")
    if comparison.get("source",{}).get("phase766_parent_overlay_sha256")!=sha(p766_raw):raise ValueError("phase766_overlay_hash_mismatch")
    filings_csv=read_csv(P765_FILINGS);rows_csv=read_csv(P765_ROWS)
    if len(filings_csv)!=61 or len(rows_csv)!=base["summary"]["holdings_row_count"]:raise ValueError("phase765_csv_cardinality_mismatch")
    rows_by=defaultdict(list)
    for r in rows_csv:rows_by[r["accession"]].append(r)
    filing_meta={x["accession"]:x for x in filings_csv}
    filing_json={x["accession"]:x for x in base["filings"]}
    amendments={x["accession"]:x for x in overlay["amendments"]}
    pairs={x["amendment_accession"]:x for x in comparison["pairs"]}
    if set(amendments)!=set(pairs):raise ValueError("amendment_pair_set_mismatch")
    lists,lists_meta=load_lists(base)
    parent_cache={};parent_data_by_acc={};parent_manifest=[];external_parent_rows=[]
    versions={}
    for acc,m in filing_meta.items():
        rr=rows_by.get(acc,[])
        if len(rr)!=int(m["table_rows"]):raise ValueError("cohort_row_count_mismatch:"+acc)
        v={**m,"accession":acc,"source":"PHASE765_COHORT","rows":[cohort_row(r,acc,m["filing_date"],lists,lists_meta) for r in rr],
          "entry_total":None,"entry_total_match":None,"parent_accession":""}
        v["filing_date_list_quarter"],v["filing_date_list_clock_status"]=select_list_quarter(v["filing_date"],lists_meta)
        versions[acc]=v
    parent_context={}
    for child_acc,a in amendments.items():
        parent_context[a["parent_accession"]]=a
    for acc,a in amendments.items():
        if a.get("status")!="UNIQUE_PREVIOUS_FILING_CANDIDATE" or len(a.get("candidates",[]))!=1:
            raise ValueError("non_unique_parent:"+acc)
        pd=p767.parent_data(a,filing_meta,rows_by,parent_cache)
        pair=pairs[acc]
        if pd["accession"]!=pair["parent_accession"]:raise ValueError("parent_accession_diff_mismatch:"+acc)
        if len(pd["rows"])!=int(pair["parent_table_rows"]):raise ValueError("parent_row_count_mismatch:"+acc)
        if pd["cover_sha256"]!=pair["parent_actual_cover_sha256"]:raise ValueError("parent_cover_hash_diff_mismatch:"+acc)
        parent_hashes=sorted(x for x in str(pair["parent_table_xml_sha256s"]).split(";") if x)
        if sorted(pd["table_xml_sha256s"])!=parent_hashes:raise ValueError("parent_table_hash_set_mismatch:"+acc)
        parent_data_by_acc[pd["accession"]]=pd
        ctx=parent_context[pd["accession"]]
        if pd["accession"] not in versions:
            pm={"accession":pd["accession"],"source":pd["source"],"cik":pd["cik"],"manager":ctx["manager"],
              "file_number":pd["file_number"],"form":pd["form"],"filing_date":pd["filing_date"],
              "report_period":pd["period"],"acceptance_utc":pd["acceptance_utc"],
              "amendment_no":pd["amendment_no"],"amendment_type":pd["amendment_type"],
              "cover_sha256":pd["cover_sha256"],"table_xml_sha256s":";".join(pd["table_xml_sha256s"]),
              "index_sha256":pd.get("index_sha256",""),"rows":[external_row(r,pd["accession"],i,ctx["report_period"],pd["filing_date"],lists,lists_meta)
                for i,r in enumerate(pd["rows"],1)],"entry_total":pd["entry_total"],
              "entry_total_match":pd["entry_total_match"],"parent_accession":""}
            pm["filing_date_list_quarter"],pm["filing_date_list_clock_status"]=select_list_quarter(pm["filing_date"],lists_meta)
            versions[pd["accession"]]=pm
        elif versions[pd["accession"]]["source"]!="PHASE765_COHORT":
            if len(versions[pd["accession"]]["rows"])!=len(pd["rows"]):raise ValueError("cached_parent_row_mismatch")
    for pd in sorted(parent_data_by_acc.values(),key=lambda x:x["accession"]):
        ctx=parent_context[pd["accession"]]
        table_sources=pd.get("table_sources",[])
        parent_manifest.append({"accession":pd["accession"],"source":pd["source"],"cik":pd["cik"],
          "manager":ctx["manager"],"file_number":pd["file_number"],"form":pd["form"],
          "filing_date":pd["filing_date"],"report_period":pd["period"],"amendment_no":pd["amendment_no"],
          "amendment_type":pd["amendment_type"],"acceptance_utc":pd["acceptance_utc"],
          "filing_date_list_quarter":select_list_quarter(pd["filing_date"],lists_meta)[0],
          "filing_date_list_clock_status":select_list_quarter(pd["filing_date"],lists_meta)[1],
          "entry_total":pd["entry_total"],"entry_total_match":pd["entry_total_match"],
          "row_count":len(pd["rows"]),"cover_sha256":pd["cover_sha256"],
          "index_sha256":pd.get("index_sha256",""),"table_xml_sha256s":pd["table_xml_sha256s"],
          "table_sources":table_sources,
          "source_urls":[p765.base_url(pd["cik"],pd["accession"])+"/"+x["filename"] for x in table_sources]})
        if pd["source"]=="SEC_ARCHIVE_LIVE":
            for i,raw_row in enumerate(pd["rows"],1):
                er=external_row(raw_row,pd["accession"],i,ctx["report_period"],pd["filing_date"],lists,lists_meta)
                external_parent_rows.append({"accession":pd["accession"],"source":pd["source"],
                  "cik":pd["cik"],"manager":ctx["manager"],"file_number":pd["file_number"],
                  "form":pd["form"],"filing_date":pd["filing_date"],"report_period":pd["period"],
                  "amendment_no":pd["amendment_no"],"amendment_type":pd["amendment_type"],
                  "acceptance_utc":pd["acceptance_utc"],"cover_sha256":pd["cover_sha256"],
                  "index_sha256":pd.get("index_sha256",""),"table_filename":er["table_filename"],
                  "table_sha256":er["table_sha256"],"row_no":i,"issuer_as_filed":er["issuer"],
                  "title_as_filed":er["title"],"cusip_as_filed":er["cusip"],"put_call":er["put_call"],
                  "value_raw":er["value"],"shares_raw":er["shares"],"share_type":er["share_type"],
                  "investment_discretion":er["investment_discretion"],"other_manager":er["other_manager"],
                  "voting_sole":er["voting_sole"],"voting_shared":er["voting_shared"],"voting_none":er["voting_none"],
                  "figi":er["figi"],"official_list_status":er["official_list_status"],
                  "official_list_issuer":er["official_list_issuer"],"official_list_description":er["official_list_description"],
                  "cusip_check_digit":er["cusip_check_digit"],
                  "filing_date_list_quarter":er["filing_date_list_quarter"],
                  "filing_date_list_status":er["filing_date_list_status"],
                  "filing_date_list_issuer":er["filing_date_list_issuer"],
                  "filing_date_list_description":er["filing_date_list_description"],
                  "filing_date_list_clock_status":er["filing_date_list_clock_status"],
                  "row_sha256":er["row_sha256"],"row_content_sha256":er["row_content_sha256"],
                  "signal_eligible":False})
    for acc,v in versions.items():
        if v["source"]=="PHASE765_COHORT":
            pair_child=pairs.get(acc)
            pair_parent=next((x for x in comparison["pairs"] if x["parent_accession"]==acc),None)
            if pair_child:
                v["entry_total"]=pair_child["child_entry_total"]
                v["entry_total_match"]=pair_child["child_entry_total_match"]
            elif pair_parent:
                v["entry_total"]=pair_parent["parent_entry_total"]
                v["entry_total_match"]=pair_parent["parent_entry_total_match"]
            else:
                summary=p767.fetch_summary(v["cik"],acc,v.get("cover_sha256",""))
                v["entry_total"]=summary["entry_total"]
                v["entry_total_match"]=p767.entry_match(summary["entry_total"],v["rows"])
        v["parent_accession"]=amendments.get(acc,{}).get("parent_accession","")
        if v["source"]=="PHASE765_COHORT":
            v["manager"]=v.get("manager") or filing_json.get(acc,{}).get("manager","")
        if v["source"]=="PHASE765_COHORT" and v.get("form")=="13F-HR/A" and acc not in amendments:
            raise ValueError("amendment_missing_overlay:"+acc)
    for pd in parent_data_by_acc.values():
        if pd["accession"] in versions and versions[pd["accession"]]["source"]=="PHASE765_COHORT":
            if versions[pd["accession"]]["entry_total_match"]!=pd["entry_total_match"]:
                raise ValueError("cohort_parent_entry_match_conflict:"+pd["accession"])
    for acc,a in amendments.items():
        child=versions[acc]
        if child["parent_accession"]!=a["parent_accession"]:raise ValueError("child_parent_overlay_mismatch:"+acc)
        if child["cik"]!=a["cik"] or child["report_period"]!=a["report_period"] or child["file_number"]!=a["candidates"][0]["cover_file_number"]:
            raise ValueError("child_group_metadata_mismatch:"+acc)
        if child["amendment_type"]!=a["amendment_type"] or str(child["amendment_no"])!=str(a["amendment_no"]):
            raise ValueError("child_amendment_metadata_mismatch:"+acc)
    manifest=write_outputs(base,filings_csv,rows_csv,overlay,comparison,versions,external_parent_rows,parent_manifest,lists,lists_meta)
    print(json.dumps({"status":manifest["status"],"summary":manifest["summary"]},sort_keys=True))
    return manifest

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--live",action="store_true");a=ap.parse_args()
    if not a.live:raise SystemExit("Use --live for bounded SEC parent-vintage retrieval and state reconstruction.")
    result=run_live()
    if result["status"]!="PASS_PARENT_VINTAGES_AND_STATE_RECONSTRUCTION_WITH_QUARANTINE":raise SystemExit(2)
if __name__=="__main__":main()
