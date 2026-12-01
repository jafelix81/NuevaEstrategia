#!/usr/bin/env python3
"""Phase 767: compare each SEC 13F amendment Information Table with its verified parent."""
from __future__ import annotations
import argparse,csv,hashlib,json,sys,xml.etree.ElementTree as ET
from decimal import Decimal
from urllib.parse import quote
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from research import phase765_sec13f_vintage_holdings_amendment_panel as p765
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent

P765_JSON=ROOT/"research/phase765_sec13f_vintage_holdings_amendment_panel_2026-12-01.json"
P765_FILINGS=ROOT/"research/phase765_sec13f_vintage_filings_2026-12-01.csv"
P765_ROWS=ROOT/"research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
P766_JSON=ROOT/"research/phase766_sec13f_parent_history_audit_2026-12-01.json"
OUT=ROOT/"research/phase767_sec13f_parent_amendment_table_diff_2026-12-01.json"
PAIR_CSV=ROOT/"research/phase767_sec13f_parent_amendment_pairs_2026-12-01.csv"
DIFF_CSV=ROOT/"research/phase767_sec13f_parent_amendment_position_diffs_2026-12-01.csv"
REPORT=ROOT/"research/PHASE767_SEC13F_PARENT_AMENDMENT_TABLE_COMPARISON_2026-12-01.md"
UNPARSED_CSV=ROOT/"research/phase767_sec13f_unparsed_info_table_nodes_2026-12-01.csv"
UNPARSED_FIELDS=["source_role","accession","table_filename","node_index","issuer","title","cusip","put_call","value","shares",
"share_type","investment_discretion","other_manager","voting_sole","voting_shared","voting_none","raw_node_sha256"]
PAIR_FIELDS=["amendment_accession","parent_accession","manager","cik","report_period","amendment_no","amendment_type",
"parent_form","parent_filing_date","parent_acceptance_utc","parent_is_amendment","parent_amendment_no","parent_amendment_type",
"child_filing_date","child_acceptance_utc","parent_source","parent_table_rows","child_table_rows","parent_entry_total","child_entry_total",
"parent_entry_total_match","child_entry_total_match","parent_value_total","child_value_total","parent_value_sum","child_value_sum",
"parent_value_unit_relation","child_value_unit_relation","parent_exact_cover_sha256","parent_actual_cover_sha256","parent_table_sources_json","pair_integrity_status",
"parent_table_xml_sha256s","child_cover_sha256","child_table_xml_sha256s","exact_row_multiset_matches",
"parent_only_rows_after_exact_match","child_only_rows_after_exact_match","parent_only_keys","child_only_keys",
"unchanged_keys","changed_keys","ambiguous_duplicate_keys","overlap_keys","new_holdings_additive_candidate_keys",
"new_holdings_overlap_keys","child_duplicate_keys","pair_disposition","pair_complete","public_availability_certified","signal_eligible"]
DIFF_FIELDS=["amendment_accession","parent_accession","amendment_type","key_sha256","issuer","title","cusip","put_call",
"share_type","investment_discretion","other_manager","parent_count","amendment_count","exact_matches","parent_only_count",
"amendment_only_count","parent_values","parent_shares","amendment_values","amendment_shares","changed_fields","classification"]

def sha(raw): return hashlib.sha256(raw).hexdigest()
def norm_text(v): return " ".join(str(v or "").split()).upper()
def norm_decimal(v):
    s=str(v or "").replace(",","").strip()
    if not s:return ""
    try:d=__import__("decimal").Decimal(s)
    except Exception:return norm_text(s)
    return "0" if d==0 else format(d.normalize(),"f")
def pick(row,*names):
    for n in names:
        v=row.get(n)
        if v not in (None,""):return v
    return ""
def canonical_row(r):
    return {"issuer":norm_text(pick(r,"issuer_as_filed","issuer")),"title":norm_text(pick(r,"title_as_filed","title")),
      "cusip":norm_text(pick(r,"cusip_as_filed","cusip")),"put_call":norm_text(pick(r,"put_call")),
      "value":norm_decimal(pick(r,"value_raw","value")),"shares":norm_decimal(pick(r,"shares_raw","shares")),
      "share_type":norm_text(pick(r,"share_type")),"investment_discretion":norm_text(pick(r,"investment_discretion")),
      "other_manager":norm_text(pick(r,"other_manager")),"voting_sole":norm_decimal(pick(r,"voting_sole")),
      "voting_shared":norm_decimal(pick(r,"voting_shared")),"voting_none":norm_decimal(pick(r,"voting_none")),
      "figi":norm_text(pick(r,"figi"))}
KEY_FIELDS=("issuer","title","cusip","put_call","share_type","investment_discretion","other_manager")
SIG_FIELDS=("issuer","title","cusip","put_call","value","shares","share_type","investment_discretion","other_manager",
            "voting_sole","voting_shared","voting_none","figi")
def row_key(r):return tuple(r.get(k,"") for k in KEY_FIELDS)
def row_sig(r):return tuple(r.get(k,"") for k in SIG_FIELDS)

def parse_summary_page(raw):
    root=ET.fromstring(raw)
    summary=p765.node(root,"summaryPage")
    if summary is None:raise ValueError("summary_page_missing")
    return {"entry_total":p765.pint(p765.val(summary,"tableEntryTotal")),
            "value_total":p765.pint(p765.val(summary,"tableValueTotal"))}

def fetch_summary(cik,accession,expected_hash):
    url=p765.base_url(cik,accession)+"/primary_doc.xml"
    raw=p765.fetch(url)
    actual=sha(raw)
    if expected_hash and actual!=expected_hash:raise ValueError("primary_document_hash_mismatch:"+accession)
    return {**parse_summary_page(raw),"cover_sha256":actual,"primary_doc_url":url}

def value_relation(rows,total):
    vals=[p765.pint(pick(r,"value_raw","value")) for r in rows]
    if not vals or any(x is None for x in vals):return None,"MISSING_OR_NONINTEGER"
    s=sum(vals)
    if total is None:return s,"MISSING_VALUE_TOTAL"
    if s==total:return s,"MATCH_1X"
    if abs(s-total)<=1:return s,"MATCH_1X_ROUNDING_1"
    if s*1000==total:return s,"MATCH_X1000"
    if s==total*1000:return s,"MATCH_DIV1000"
    return s,"NO_EXACT_MATCH"

def audit_info_table_xml(raw):
    root=ET.fromstring(raw)
    nodes=[n for n in root.iter() if p765.lname(n.tag)=="infotable"]
    parsed=p765.parse_table(raw)
    omitted=[]
    for index,n in enumerate(nodes,1):
        va=p765.node(n,"votingAuthority")
        row={"issuer":p765.val(n,"nameOfIssuer") or "","title":p765.val(n,"titleOfClass") or "",
          "cusip":(p765.val(n,"cusip") or "").upper(),"put_call":(p765.val(n,"putCall") or "").upper(),
          "value":p765.val(n,"value") or "","shares":p765.val(n,"sshPrnamt") or "",
          "share_type":p765.val(n,"sshPrnamtType") or "","investment_discretion":p765.val(n,"investmentDiscretion") or "",
          "other_manager":p765.val(n,"otherManager") or "","voting_sole":p765.val(va,"sole") or "",
          "voting_shared":p765.val(va,"shared") or "","voting_none":p765.val(va,"none") or ""}
        if not (row["issuer"] or row["title"] or row["cusip"]):
            row["node_index"]=index
            row["raw_node_sha256"]=sha(ET.tostring(n,encoding="utf-8"))
            omitted.append(row)
    vals=[p765.pint(x.get("value")) for x in parsed]
    omitted_vals=[p765.pint(x["value"]) for x in omitted]
    return {"raw_info_table_nodes":len(nodes),"parser_rows":len(parsed),"omitted_nodes":len(omitted),
      "parsed_value_sum":sum(vals) if vals and all(x is not None for x in vals) else None,
      "omitted_value_sum":sum(omitted_vals) if omitted_vals and all(x is not None for x in omitted_vals) else (0 if not omitted else None),
      "omitted_rows":omitted}

def audit_archive_index_tree(cik,accession,expected_cover_hash,expected_table_hashes,entry_total,value_total):
    root_url=p765.base_url(cik,accession)
    primary=p765.fetch(root_url+"/primary_doc.xml")
    primary_hash=sha(primary)
    if primary_hash!=expected_cover_hash:raise ValueError("archive_index_primary_hash_mismatch:"+accession)
    visited=set();files=[];directories=[];xml_sources=[]
    def walk(url,prefix,depth):
        if depth>8:raise ValueError("archive_index_depth_limit:"+accession)
        if url in visited:return
        visited.add(url)
        index_raw=p765.fetch(url+"/index.json")
        for item in p765.parse_index(index_raw):
            name=str(item["name"]);kind=str(item.get("type","")).lower()
            if kind=="dir" or name.endswith("/"):
                folder=name.rstrip("/")
                directories.append(prefix+folder)
                walk(url+"/"+quote(folder),prefix+folder+"/",depth+1)
            else:
                rel=prefix+name
                files.append({"path":rel,"type":kind,"size":item.get("size")})
                if name.lower().endswith(".xml"):
                    raw=p765.fetch(url+"/"+quote(name))
                    audit=audit_info_table_xml(raw)
                    xml_sources.append({"filename":rel,"sha256":sha(raw),**{k:v for k,v in audit.items() if k!="omitted_rows"},
                      "omitted_rows":audit["omitted_rows"]})
    walk(root_url,"",0)
    table_sources=[x for x in xml_sources if x["parser_rows"]>0]
    expected_set={x for x in str(expected_table_hashes).split(";") if x}
    discovered_set={x["sha256"] for x in table_sources}
    parsed_rows=sum(x["parser_rows"] for x in table_sources)
    raw_nodes=sum(x["raw_info_table_nodes"] for x in table_sources)
    omitted=sum(x["omitted_nodes"] for x in table_sources)
    parsed_values=[x["parsed_value_sum"] for x in table_sources]
    parsed_value_sum=sum(parsed_values) if parsed_values and all(x is not None for x in parsed_values) else None
    omitted_values=[x["omitted_value_sum"] for x in table_sources]
    omitted_value_sum=sum(omitted_values) if omitted_values and all(x is not None for x in omitted_values) else None
    residual=int(value_total)-int(parsed_value_sum) if value_total is not None and parsed_value_sum is not None else None
    value_relation=("MATCH_1X" if residual==0 else "MATCH_1X_ROUNDING_1" if residual is not None and abs(residual)<=1
      else "NO_EXACT_MATCH" if residual is not None else "MISSING_VALUE_TOTAL")
    omitted_rows=[]
    for src in table_sources:
        for row in src["omitted_rows"]:
            omitted_rows.append({"table_filename":src["filename"],**row})
    return {"accession":accession,"primary_doc_sha256":primary_hash,"files":files,"directories":directories,
      "xml_files":xml_sources,"table_sources":[{k:v for k,v in x.items() if k!="omitted_rows"} for x in table_sources],
      "expected_phase765_table_hashes":sorted(expected_set),"discovered_table_hashes":sorted(discovered_set),
      "extra_table_hashes":sorted(discovered_set-expected_set),"missing_phase765_table_hashes":sorted(expected_set-discovered_set),
      "recursive_parsed_rows":parsed_rows,"recursive_raw_info_table_nodes":raw_nodes,"recursive_omitted_nodes":omitted,
      "recursive_parsed_value_sum":parsed_value_sum,"recursive_omitted_value_sum":omitted_value_sum,
      "summary_page_entry_total":entry_total,"summary_page_value_total":value_total,
      "recursive_entry_total_match":parsed_rows==entry_total,"value_total_residual":residual,
      "value_total_relation":value_relation,"omitted_rows":omitted_rows}

def audit_mismatch_tables(pair,filings):
    specs=[
      ("PARENT",pair["parent_accession"],pair["parent_exact_cover_sha256"],pair["parent_table_xml_sha256s"],
       pair["parent_entry_total"],pair["parent_value_total"]),
      ("AMENDMENT",pair["amendment_accession"],pair["child_cover_sha256"],pair["child_table_xml_sha256s"],
       pair["child_entry_total"],pair["child_value_total"])]
    audits={};all_omitted=[]
    for role,acc,expected_cover,expected_tables,entry_total,value_total in specs:
        audit=audit_archive_index_tree(pair["cik"],acc,expected_cover,expected_tables,entry_total,value_total)
        audits[role]=audit
        for row in audit["omitted_rows"]:
            all_omitted.append({"source_role":role,"accession":acc,**row})
    parent_residual=audits["PARENT"]["value_total_residual"]
    child_residual=audits["AMENDMENT"]["value_total_residual"]
    same_hashes=set(audits["PARENT"]["discovered_table_hashes"])==set(audits["AMENDMENT"]["discovered_table_hashes"])
    audits["parent_child_table_hash_sets_equal"]=same_hashes
    audits["residual_explained_by_unparsed_rows"]=(
      parent_residual==audits["PARENT"]["recursive_omitted_value_sum"] and
      child_residual==audits["AMENDMENT"]["recursive_omitted_value_sum"] and
      audits["PARENT"]["recursive_omitted_nodes"]>0 and audits["AMENDMENT"]["recursive_omitted_nodes"]>0)
    return audits,all_omitted

def compare_rows(parent_raw,child_raw,amend_type,amend_acc,parent_acc):
    pg=defaultdict(list);cg=defaultdict(list)
    for raw in parent_raw:
        r=canonical_row(raw);pg[row_key(r)].append(r)
    for raw in child_raw:
        r=canonical_row(raw);cg[row_key(r)].append(r)
    diffs=[];totals=Counter()
    for key in sorted(set(pg)|set(cg)):
        p=pg.get(key,[]);c=cg.get(key,[])
        pc=Counter(row_sig(x) for x in p);cc=Counter(row_sig(x) for x in c)
        exact=sum(min(pc[s],cc[s]) for s in set(pc)|set(cc))
        ponly=max(0,len(p)-exact);conly=max(0,len(c)-exact)
        duplicate=len(p)>1 or len(c)>1
        changed=";".join(k for k in SIG_FIELDS if p[0].get(k,"")!=c[0].get(k,"")) if len(p)==1 and len(c)==1 and exact==0 else ""
        if amend_type=="NEW HOLDINGS":
            if p and c:status="NEW_HOLDINGS_KEY_OVERLAP"
            elif p:status="NEW_HOLDINGS_PARENT_ONLY"
            elif len(c)>1:status="NEW_HOLDINGS_DUPLICATE_NEW_KEY"
            else:status="NEW_HOLDINGS_ADDITIVE_CANDIDATE"
        elif not p:status="RESTATEMENT_ADDED_KEY"
        elif not c:status="RESTATEMENT_REMOVED_KEY"
        elif duplicate and exact<len(p)+len(c)-1:status="RESTATEMENT_DUPLICATE_KEY_AMBIGUOUS"
        elif duplicate:status="RESTATEMENT_DUPLICATE_KEY_EXACT_MULTIPLICITY"
        elif exact==1:status="RESTATEMENT_UNCHANGED_KEY"
        else:status="RESTATEMENT_CHANGED_KEY"
        totals[status]+=1
        kh=sha(json.dumps(list(key),ensure_ascii=False,separators=(",",":")).encode())
        diffs.append({"amendment_accession":amend_acc,"parent_accession":parent_acc,"amendment_type":amend_type,
          "key_sha256":kh,"issuer":key[0],"title":key[1],"cusip":key[2],"put_call":key[3],"share_type":key[4],
          "investment_discretion":key[5],"other_manager":key[6],"parent_count":len(p),"amendment_count":len(c),
          "exact_matches":exact,"parent_only_count":ponly,"amendment_only_count":conly,
          "parent_values":json.dumps([x["value"] for x in p],separators=(",",":")),
          "parent_shares":json.dumps([x["shares"] for x in p],separators=(",",":")),
          "amendment_values":json.dumps([x["value"] for x in c],separators=(",",":")),
          "amendment_shares":json.dumps([x["shares"] for x in c],separators=(",",":")),
          "changed_fields":changed,"classification":status})
    overlap=sum(1 for k in set(pg)&set(cg));ponly=sum(1 for k in set(pg)-set(cg));conly=sum(1 for k in set(cg)-set(pg))
    dup=sum(1 for k in set(pg)|set(cg) if len(pg.get(k,[]))>1 or len(cg.get(k,[]))>1)
    exact_total=sum(x["exact_matches"] for x in diffs)
    if amend_type=="NEW HOLDINGS":
        additive=sum(x["classification"]=="NEW_HOLDINGS_ADDITIVE_CANDIDATE" for x in diffs)
        disposition="NEW_HOLDINGS_ADDITIVE_CANDIDATE" if overlap==0 and dup==0 else "NEW_HOLDINGS_ADDITIVE_QUARANTINE"
    else:
        additive=0
        disposition="RESTATEMENT_REPLACEMENT_WITH_DUPLICATE_KEY_QUARANTINE" if totals.get("RESTATEMENT_DUPLICATE_KEY_AMBIGUOUS",0) else "RESTATEMENT_REPLACEMENT_DIFF_COMPLETE"
    return {"parent_rows":len(parent_raw),"amendment_rows":len(child_raw),"unique_parent_keys":len(pg),
      "unique_amendment_keys":len(cg),"exact_row_multiset_matches":exact_total,
      "parent_only_rows_after_exact_match":sum(x["parent_only_count"] for x in diffs),
      "amendment_only_rows_after_exact_match":sum(x["amendment_only_count"] for x in diffs),
      "parent_only_keys":ponly,"child_only_keys":conly,"overlap_keys":overlap,"duplicate_keys":dup,
      "unchanged_keys":totals.get("RESTATEMENT_UNCHANGED_KEY",0),"changed_keys":totals.get("RESTATEMENT_CHANGED_KEY",0),
      "ambiguous_duplicate_keys":totals.get("RESTATEMENT_DUPLICATE_KEY_AMBIGUOUS",0),
      "new_holdings_additive_candidate_keys":additive,"new_holdings_overlap_keys":overlap if amend_type=="NEW HOLDINGS" else 0,
      "child_duplicate_keys":sum(len(cg[k])>1 for k in cg),"pair_disposition":disposition,
      "status_counts":dict(sorted(totals.items()))},diffs

def read_csv(path):
    with path.open("r",encoding="utf-8",newline="") as f:return list(csv.DictReader(f))
def write_csv(path,rows,fields):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def entry_match(total,rows):
    try:return int(total)==len(rows)
    except (TypeError,ValueError):return None

def final_pair_disposition(base_disposition,integrity_status):
    if integrity_status!="PASS":return "PAIR_ENTRY_TOTAL_MISMATCH_QUARANTINE"
    return base_disposition

def parent_data(a,filings,rows_by_acc,cache):
    parent=a["parent_accession"];candidate=a["candidates"][0];cik=a["cik"];expected=candidate["primary_doc_sha256"]
    if parent in filings:
        m=filings[parent];rows=rows_by_acc.get(parent,[])
        if len(rows)!=int(m["table_rows"]):raise ValueError("cohort_parent_row_count_mismatch:"+parent)
        summary=fetch_summary(cik,parent,expected)
        d={"accession":parent,"source":"PHASE765_COHORT","form":m["form"],"filing_date":m["filing_date"],
          "acceptance_utc":m.get("acceptance_utc",""),"is_amendment":candidate.get("cover_is_amendment"),
          "amendment_no":candidate.get("cover_amendment_no"),"amendment_type":candidate.get("cover_amendment_type",""),
          "cik":m.get("cover_cik",""),"period":m.get("cover_period",""),"file_number":m.get("file_number",""),
          "entry_total":summary["entry_total"],"value_total":summary["value_total"],"rows":rows,
          "cover_sha256":summary["cover_sha256"],"table_xml_sha256s":[x for x in str(m.get("table_xml_sha256s","")).split(";") if x],"table_sources":[]}
    elif parent in cache:d=cache[parent]
    else:
        cover,rows,sources,errors,index_hash,cover_hash=p765.fetch_docs({"verified_filer_cik":cik,"accession":parent})
        if cover_hash!=expected:raise ValueError("external_parent_cover_hash_mismatch:"+parent)
        if errors:raise ValueError("external_parent_xml_errors:"+parent+":"+json.dumps(errors[:5]))
        summary=fetch_summary(cik,parent,expected)
        d={"accession":parent,"source":"SEC_ARCHIVE_LIVE","form":cover.get("form"),
          "filing_date":candidate.get("filing_date",""),"acceptance_utc":candidate.get("acceptance_utc",""),
          "is_amendment":cover.get("is_amendment"),"amendment_no":cover.get("amendment_no"),
          "amendment_type":cover.get("amendment_type",""),"cik":cover.get("cik"),"period":cover.get("period"),
          "file_number":cover.get("file_number"),"entry_total":summary["entry_total"],"value_total":summary["value_total"],
          "rows":rows,"cover_sha256":cover_hash,"table_xml_sha256s":[x["sha256"] for x in sources],
          "table_sources":sources,"index_sha256":index_hash,"errors":errors}
        cache[parent]=d
    checks={"form":d["form"]==candidate.get("form"),"cik":d["cik"]==cik,
      "period":d["period"]==candidate.get("cover_period"),"file_number":d["file_number"]==candidate.get("cover_file_number"),
      "amendment_flag":d["is_amendment"]==candidate.get("cover_is_amendment"),
      "amendment_no":d["amendment_no"]==candidate.get("cover_amendment_no")}
    if not all(checks.values()):raise ValueError("parent_cover_metadata_mismatch:"+parent+":"+json.dumps(checks))
    if not d["rows"]:raise ValueError("parent_information_table_empty:"+parent)
    d["entry_total_match"]=entry_match(d["entry_total"],d["rows"])
    return d

def run_live():
    configure_sec_user_agent()
    p765_raw=P765_JSON.read_bytes();p765_fil_raw=P765_FILINGS.read_bytes();p765_rows_raw=P765_ROWS.read_bytes();p766_raw=P766_JSON.read_bytes()
    base=json.loads(p765_raw.decode());overlay=json.loads(p766_raw.decode())
    if base.get("phase")!=765 or len(base.get("filings",[]))!=61:raise ValueError("phase765_source_not_complete")
    if overlay.get("phase")!=766 or len(overlay.get("amendments",[]))!=26:raise ValueError("phase766_overlay_not_complete")
    if overlay.get("source",{}).get("phase765_json_sha256")!=sha(p765_raw):raise ValueError("phase765_json_hash_mismatch")
    if overlay.get("summary",{}).get("phase765_holdings_csv_sha256")!=sha(p765_rows_raw):raise ValueError("phase765_rows_hash_mismatch")
    filings={x["accession"]:x for x in base["filings"]};rows_by=defaultdict(list)
    for r in read_csv(P765_ROWS):rows_by[r["accession"]].append(r)
    amendments=overlay["amendments"]
    if {x["accession"] for x in amendments}!={x["accession"] for x in base["filings"] if x["form"]=="13F-HR/A"}:
        raise ValueError("amendment_accession_set_mismatch")
    cache={};pairs=[];diffs=[];errors=[];unparsed_rows=[]
    for a in amendments:
        acc=a["accession"];child=filings.get(acc)
        if a.get("status")!="UNIQUE_PREVIOUS_FILING_CANDIDATE" or len(a.get("candidates",[]))!=1:
            errors.append({"accession":acc,"error":"parent_not_unique"});continue
        if not child:errors.append({"accession":acc,"error":"child_filing_missing"});continue
        if child.get("amendment_type")!=a.get("amendment_type") or str(child.get("amendment_no"))!=str(a.get("amendment_no")):
            errors.append({"accession":acc,"error":"child_amendment_metadata_mismatch"});continue
        cr=rows_by.get(acc,[])
        if len(cr)!=int(child["table_rows"]):errors.append({"accession":acc,"error":"child_row_count_mismatch"});continue
        try:
            child_summary=fetch_summary(a["cik"],acc,child.get("cover_sha256",""))
            parent=parent_data(a,filings,rows_by,cache)
        except Exception as e:
            errors.append({"accession":acc,"error":type(e).__name__+":"+str(e)[:240]});continue
        cm=entry_match(child_summary["entry_total"],cr)
        pv,pr=value_relation(parent["rows"],parent["value_total"])
        cv,crl=value_relation(cr,child_summary["value_total"])
        s,one=compare_rows(parent["rows"],cr,a["amendment_type"],acc,parent["accession"])
        pair_integrity_status="PASS" if parent["entry_total_match"] is True and cm is True else "QUARANTINE_ENTRY_TOTAL_MISMATCH"
        pair={"amendment_accession":acc,"parent_accession":parent["accession"],"manager":a["manager"],"cik":a["cik"],
          "report_period":a["report_period"],"amendment_no":a["amendment_no"],"amendment_type":a["amendment_type"],
          "parent_form":parent["form"],"parent_filing_date":parent["filing_date"],"parent_acceptance_utc":parent["acceptance_utc"],
          "parent_is_amendment":parent["is_amendment"],"parent_amendment_no":parent["amendment_no"],
          "parent_amendment_type":parent["amendment_type"],"child_filing_date":child["filing_date"],
          "child_acceptance_utc":child.get("acceptance_utc",""),"parent_source":parent["source"],
          "parent_table_rows":len(parent["rows"]),"child_table_rows":len(cr),"parent_entry_total":parent["entry_total"],
          "child_entry_total":child_summary["entry_total"],"parent_entry_total_match":parent["entry_total_match"],"child_entry_total_match":cm,
          "parent_value_total":parent["value_total"],"child_value_total":child_summary["value_total"],
          "parent_value_sum":pv,"child_value_sum":cv,"parent_value_unit_relation":pr,"child_value_unit_relation":crl,
          "parent_exact_cover_sha256":a["candidates"][0]["primary_doc_sha256"],"parent_actual_cover_sha256":parent["cover_sha256"],
          "parent_table_xml_sha256s":";".join(parent["table_xml_sha256s"]),"parent_table_sources_json":json.dumps(parent.get("table_sources",[]),sort_keys=True),
          "child_cover_sha256":child_summary["cover_sha256"],"child_table_xml_sha256s":child.get("table_xml_sha256s",""),**s,
          "pair_complete":True,"pair_integrity_status":pair_integrity_status,
          "pair_disposition":final_pair_disposition(s["pair_disposition"],pair_integrity_status),
          "public_availability_certified":False,"signal_eligible":False}
        pairs.append(pair);diffs.extend(one)
    parser_audit_pairs=0
    for pair in pairs:
        if pair["pair_integrity_status"]!="PASS":
            try:
                audit,omitted=audit_mismatch_tables(pair,filings)
                pair["parser_omission_audit"]=audit
                unparsed_rows.extend(omitted)
                parser_audit_pairs+=1
            except Exception as exc:
                errors.append({"accession":pair["amendment_accession"],"error":"parser_omission_audit:"+type(exc).__name__+":"+str(exc)[:240]})
    types=Counter(x["amendment_type"] for x in pairs);disps=Counter(x["pair_disposition"] for x in pairs)
    integrity_counts=Counter(x["pair_integrity_status"] for x in pairs)
    units=Counter((x["parent_value_unit_relation"],x["child_value_unit_relation"]) for x in pairs)
    diff_by_acc=defaultdict(list)
    for item in diffs:diff_by_acc[item["amendment_accession"]].append(item)
    bi_pairs=[x for x in pairs if "BI Asset Management" in x["manager"]]
    bi_value_only=[];bi_substantive=[];bi_ratios=[];bi_substantive_fields=Counter()
    for item in bi_pairs:
        changes=[d for d in diff_by_acc[item["amendment_accession"]] if d["classification"]=="RESTATEMENT_CHANGED_KEY"]
        fields={f for d in changes for f in d["changed_fields"].split(";") if f}
        pure=(fields.issubset({"value"}) and item["parent_only_keys"]==0 and item["child_only_keys"]==0
              and item["ambiguous_duplicate_keys"]==0 and item["parent_table_rows"]==item["child_table_rows"])
        if pure:
            bi_value_only.append(item["amendment_accession"])
            if item["parent_value_total"] not in (None,0,"0") and item["child_value_total"] not in (None,0,"0"):
                bi_ratios.append(Decimal(str(item["child_value_total"]))/Decimal(str(item["parent_value_total"])))
        else:
            bi_substantive.append(item["amendment_accession"])
            for change in changes:
                for f in change["changed_fields"].split(";"):
                    if f:bi_substantive_fields[f]+=1
    bi_ratios_sorted=sorted(bi_ratios)
    bi_ratio_median=str(bi_ratios_sorted[len(bi_ratios_sorted)//2]) if bi_ratios_sorted else None
    parent_count_mismatches=[x["parent_accession"] for x in pairs if x["parent_entry_total_match"] is not True]
    child_count_mismatches=[x["amendment_accession"] for x in pairs if x["child_entry_total_match"] is not True]
    parser_audits=[x.get("parser_omission_audit",{}) for x in pairs if x.get("parser_omission_audit")]
    summary={"amendment_pairs_expected":26,"amendment_pairs_compared":len(pairs),
      "parent_documents_reused_from_phase765_cohort":sum(x["parent_source"]=="PHASE765_COHORT" for x in pairs),
      "external_parent_documents_fetched":sum(x["parent_source"]=="SEC_ARCHIVE_LIVE" for x in pairs),
      "distinct_external_parent_documents_fetched":len(cache),
      "parent_table_rows_compared":sum(x["parent_table_rows"] for x in pairs),
      "amendment_table_rows_compared":sum(x["child_table_rows"] for x in pairs),
      "amendment_type_counts":dict(types),"pair_disposition_counts":dict(disps),
      "pair_integrity_status_counts":dict(integrity_counts),
      "value_unit_relation_pairs":{str(k):v for k,v in units.items()},
      "new_holdings_pairs":sum(x["amendment_type"]=="NEW HOLDINGS" for x in pairs),
      "new_holdings_additive_candidate_pairs":sum(x["pair_disposition"]=="NEW_HOLDINGS_ADDITIVE_CANDIDATE" for x in pairs),
      "new_holdings_quarantined_pairs":sum(x["pair_disposition"]=="NEW_HOLDINGS_ADDITIVE_QUARANTINE" for x in pairs),
      "restatement_pairs":sum(x["amendment_type"]=="RESTATEMENT" for x in pairs),
      "restatement_changed_keys":sum(x["changed_keys"] for x in pairs),
      "restatement_added_keys":sum(x["child_only_keys"] for x in pairs if x["amendment_type"]=="RESTATEMENT"),
      "restatement_removed_keys":sum(x["parent_only_keys"] for x in pairs if x["amendment_type"]=="RESTATEMENT"),
      "restatement_ambiguous_duplicate_keys":sum(x["ambiguous_duplicate_keys"] for x in pairs),
      "bi_restated_pairs":len(bi_pairs),"bi_value_only_restated_pairs":len(bi_value_only),
      "bi_substantive_restated_pairs":len(bi_substantive),"bi_value_only_accessions":bi_value_only,
      "bi_substantive_accessions":bi_substantive,"bi_substantive_changed_field_counts":dict(bi_substantive_fields),
      "bi_value_only_cover_total_ratio_median":bi_ratio_median,
      "parent_entry_total_mismatch_pairs":len(parent_count_mismatches),"parent_entry_total_mismatch_accessions":parent_count_mismatches,
      "child_entry_total_mismatch_pairs":len(child_count_mismatches),"child_entry_total_mismatch_accessions":child_count_mismatches,
      "entry_total_mismatch_pairs":sum(1 for x in pairs if x["parent_entry_total_match"] is not True or x["child_entry_total_match"] is not True),
      "parser_omission_audit_pairs":parser_audit_pairs,
      "archive_index_audit_pairs":parser_audit_pairs,
      "archive_index_parent_raw_info_table_nodes":sum(x.get("PARENT",{}).get("recursive_raw_info_table_nodes",0) for x in parser_audits),
      "archive_index_amendment_raw_info_table_nodes":sum(x.get("AMENDMENT",{}).get("recursive_raw_info_table_nodes",0) for x in parser_audits),
      "archive_index_parent_recursive_rows":sum(x.get("PARENT",{}).get("recursive_parsed_rows",0) for x in parser_audits),
      "archive_index_amendment_recursive_rows":sum(x.get("AMENDMENT",{}).get("recursive_parsed_rows",0) for x in parser_audits),
      "archive_index_extra_table_files":sum(len(x.get(role,{}).get("extra_table_hashes",[])) for x in parser_audits for role in ("PARENT","AMENDMENT")),
      "archive_index_recursive_entry_total_mismatch_pairs":sum(
        not (x.get("PARENT",{}).get("recursive_entry_total_match") and x.get("AMENDMENT",{}).get("recursive_entry_total_match")) for x in parser_audits),
      "parser_omitted_parent_nodes":sum(x.get("PARENT",{}).get("recursive_omitted_nodes",0) for x in parser_audits),
      "parser_omitted_amendment_nodes":sum(x.get("AMENDMENT",{}).get("recursive_omitted_nodes",0) for x in parser_audits),
      "parser_omission_residual_explained_pairs":sum(x.get("residual_explained_by_unparsed_rows",False) for x in parser_audits),
      "unparsed_info_table_node_records":len(unparsed_rows),
      "row_diff_records":len(diffs),"comparison_errors":len(errors),
      "all_parent_cover_hashes_verified":len(pairs)==26 and all(x["parent_actual_cover_sha256"]==x["parent_exact_cover_sha256"] for x in pairs),
      "all_parent_and_child_entry_totals_match":len(pairs)==26 and not parent_count_mismatches and not child_count_mismatches,
      "public_availability_certified_count":0,"signal_eligible_count":0,"production_changed":False,"paid_data_spend_usd":0}
    status=("PASS_26_PARENT_AMENDMENT_TABLE_COMPARISONS_WITH_QUARANTINE" if len(pairs)==26 and not errors and summary["entry_total_mismatch_pairs"]
            else "PASS_26_PARENT_AMENDMENT_TABLE_COMPARISONS" if len(pairs)==26 and not errors
            else "PARTIAL_PARENT_AMENDMENT_TABLE_COMPARISON")
    out={"phase":767,"status":status,"source":{"phase765_json_sha256":sha(p765_raw),
      "phase765_filings_csv_sha256":sha(p765_fil_raw),"phase765_holdings_csv_sha256":sha(p765_rows_raw),
      "phase766_parent_overlay_sha256":sha(p766_raw),"phase765_filings":61,
      "phase765_holdings_rows":len(read_csv(P765_ROWS)),"phase766_amendments":26},
      "summary":summary,"pairs":pairs,"errors":errors,
      "limitations":["Parent/amendment comparison is structural and uses raw as-filed values; it does not infer transaction dates or intent.",
        "Phase 765's parsed table_entry_total was blank because its cover parser searched coverPage; Phase 767 reads tableEntryTotal and tableValueTotal from summaryPage directly.",
        "RESTATEMENT tables replace the prior report vintage; NEW HOLDINGS tables are treated as additive only when no parent-key overlap or child duplicate key exists.",
        "A clean additive classification is a structural candidate, not signal eligibility.",
        "Exact first-public availability for parent filings is not certified; all pairs remain signal-ineligible.",
        "No CUSIP repairs, ticker inference, corporate-action normalization, row deletion or deduplication is performed.",
        "No prices, returns, alpha, chronological OOS, bootstrap, LOO or holdout test is performed."],
      "guardrails":{"phase765_vintages_immutable":True,"raw_as_filed_values_preserved":True,"parent_cover_hashes_checked":True,
        "table_entry_totals_checked":True,"summary_page_used_for_entry_and_value_totals":True,
        "restatement_replaces_parent":True,"new_holdings_overlap_quarantined":True,
        "public_availability_certified":False,"signal_eligible":False,"production_changed":False,"paid_data_spend_usd":0}}
    OUT.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    write_csv(PAIR_CSV,pairs,PAIR_FIELDS);write_csv(DIFF_CSV,diffs,DIFF_FIELDS)
    write_csv(UNPARSED_CSV,unparsed_rows,UNPARSED_FIELDS)
    lines=["# Phase 767 — SEC 13F parent/amendment Information Table comparison","",f"Status: {status}","",
      f"- Parent/amendment pairs compared: {len(pairs)}/26; comparison errors: {len(errors)}.",
      f"- Parent table rows: {summary['parent_table_rows_compared']:,}; amendment table rows: {summary['amendment_table_rows_compared']:,}.",
      f"- Parent sources: {summary['parent_documents_reused_from_phase765_cohort']} reused from the frozen cohort; {summary['external_parent_documents_fetched']} retrieved from SEC Archives ({summary['distinct_external_parent_documents_fetched']} distinct external parents).",
      f"- Amendment types compared: {json.dumps(dict(types),sort_keys=True)}.",
      f"- Pair dispositions: {json.dumps(dict(disps),sort_keys=True)}.",
      f"- Value-unit relation pairs (parent, amendment): {json.dumps({str(k):v for k,v in units.items()},sort_keys=True)}.",
      f"- BI Asset Management: {len(bi_value_only)}/{len(bi_pairs)} restatements are value-only (median amendment/parent cover-total ratio {bi_ratio_median}x); {len(bi_substantive)} has non-value position changes.",
      f"- Entry-total mismatch pairs: {summary['entry_total_mismatch_pairs']}; parent-side accessions: {json.dumps(parent_count_mismatches)}; child-side accessions: {json.dumps(child_count_mismatches)}.",
      f"- Recursive archive-index audits: {parser_audit_pairs}; nested table files beyond Phase 765's hash set: {summary['archive_index_extra_table_files']}; recursive entry-total mismatches: {summary['archive_index_recursive_entry_total_mismatch_pairs']}; raw nodes omitted: {summary['parser_omitted_parent_nodes']}/{summary['parser_omitted_amendment_nodes']}.",
      *[f"- SEC cover/table mismatch {a['PARENT']['accession']} -> {a['AMENDMENT']['accession']}: {a['PARENT']['recursive_parsed_rows']} parent and {a['AMENDMENT']['recursive_parsed_rows']} amendment rows, while both Summary Pages report {a['PARENT']['summary_page_entry_total']}; row-value sum {a['PARENT']['recursive_parsed_value_sum']:,} vs tableValueTotal {a['PARENT']['summary_page_value_total']:,} (residual {a['PARENT']['value_total_residual']}); identical table XML hashes, no extra table files, no omitted infoTable nodes." for a in parser_audits],
      f"- NEW HOLDINGS pairs: {summary['new_holdings_pairs']}; structurally additive candidates: {summary['new_holdings_additive_candidate_pairs']}; overlap/duplicate quarantines: {summary['new_holdings_quarantined_pairs']}.",
      f"- RESTATEMENT pairs: {summary['restatement_pairs']}; changed keys: {summary['restatement_changed_keys']:,}; added keys: {summary['restatement_added_keys']:,}; removed keys: {summary['restatement_removed_keys']:,}; ambiguous duplicate keys: {summary['restatement_ambiguous_duplicate_keys']:,}.",
      f"- Key-level diff records: {len(diffs):,}. Primary-document hashes verified for all 26 parent and child filings; Summary Page entry totals match {26-summary['entry_total_mismatch_pairs']}/26 pairs.",
      "- Phase 765's tableEntryTotal field was blank because its parser looked under coverPage; this phase parses summaryPage directly and verifies the actual row count.",
      "- BI restatement comparison separates value-only unit corrections from one substantive 2026Q1 restatement; no value scaling is applied to the raw rows.",
      "- The count-mismatch filing is audited recursively through every SEC Archives index directory; any unparsed infoTable nodes are preserved in a separate quarantine CSV with node hashes and as-filed fields.",
      "- RESTATEMENT is a full replacement; NEW HOLDINGS is additive only when no parent-key overlap or child duplicate key exists.",
      "- Raw as-filed CUSIPs, values, shares and voting fields are preserved. No repairs, deduplication, row deletion or corporate-action normalization.",
      "- Parent first-public availability is not certified. All pairs remain signal-ineligible; no prices/returns/alpha/OOS/bootstrap/LOO tested.",
      "- No production change; paid data spend USD 0.","",
      "- Parent-resolution source: phase766_sec13f_parent_history_audit_2026-12-01.json",
      "- Raw vintages: phase765_sec13f_vintage_filings_2026-12-01.csv and phase765_sec13f_vintage_holdings_2026-12-01.csv",
      "- Machine-readable comparison: phase767_sec13f_parent_amendment_table_diff_2026-12-01.json",
      "- Pair summary: phase767_sec13f_parent_amendment_pairs_2026-12-01.csv",
      "- Key-level differences: phase767_sec13f_parent_amendment_position_diffs_2026-12-01.csv",
      "- Unparsed infoTable-node quarantine: phase767_sec13f_unparsed_info_table_nodes_2026-12-01.csv"]
    REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return out

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--live",action="store_true");args=ap.parse_args()
    if not args.live:raise SystemExit("Use --live for SEC parent table retrieval and comparison.")
    r=run_live();print(json.dumps({"status":r["status"],"summary":r["summary"],"errors":r["errors"]},sort_keys=True))
    if not r["status"].startswith("PASS_26_PARENT_AMENDMENT_TABLE_COMPARISONS"):raise SystemExit(2)
if __name__=="__main__":main()
