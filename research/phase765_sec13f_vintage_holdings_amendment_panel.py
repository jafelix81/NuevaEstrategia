#!/usr/bin/env python3
"""Phase 765: immutable SEC 13F filing vintages, amendment links and report-quarter eligibility."""
from __future__ import annotations
import argparse,csv,hashlib,json,re,sys,xml.etree.ElementTree as ET
from collections import Counter,defaultdict
from datetime import date,datetime,timedelta,timezone
from pathlib import Path
from urllib.parse import quote
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from research import phase401_form144a_full_parent_identity_census as transport
from research.phase614_sec_13f_first_seen_capture import configure_sec_user_agent
from research.phase700_sec13f_cusip_checkdigit_audit import classify_cusip
SOURCE=ROOT/"research/phase763_sec13f_acceptance_clock_filer_identity_2026-12-01.json"
OUT=ROOT/"research/phase765_sec13f_vintage_holdings_amendment_panel_2026-12-01.json"
FILINGS=ROOT/"research/phase765_sec13f_vintage_filings_2026-12-01.csv"
ROWS=ROOT/"research/phase765_sec13f_vintage_holdings_2026-12-01.csv"
CHAINS=ROOT/"research/phase765_sec13f_amendment_chains_2026-12-01.json"
REPORT=ROOT/"research/PHASE765_SEC13F_VINTAGE_HOLDINGS_AND_AMENDMENT_PANEL_AUDIT_2026-12-01.md"
ARCH="https://www.sec.gov/Archives/edgar/data";SUB="https://data.sec.gov/submissions";FORMS={"13F-HR","13F-HR/A"}
LISTS={
"2023Q1":"https://www.sec.gov/files/investment/13flist2023q1.txt","2023Q2":"https://www.sec.gov/files/investment/13flist2023q2.txt",
"2023Q3":"https://www.sec.gov/files/investment/13flist2023q3.txt","2023Q4":"https://www.sec.gov/files/investment/13flist2023q4.txt",
"2024Q1":"https://www.sec.gov/files/investment/13flist2024q1.txt","2024Q2":"https://www.sec.gov/files/investment/13flist2024q2.txt",
"2024Q3":"https://www.sec.gov/files/investment/13flist2024q3.txt","2024Q4":"https://www.sec.gov/files/investment/13flist2024q4.txt",
"2025Q1":"https://www.sec.gov/files/investment/13flist2025q1.txt","2025Q2":"https://www.sec.gov/files/investment/13flist2025q2.txt",
"2025Q3":"https://www.sec.gov/files/investment/13flist2025q3.pdf","2025Q4":"https://www.sec.gov/files/investment/13flist2025q4.txt",
"2026Q1":"https://www.sec.gov/files/investment/13flist2026q1.txt","2026Q2":"https://www.sec.gov/files/investment/13flist2026q2-txt.txt",
"2026Q3":"https://www.sec.gov/files/investment/13flist2026q3.txt"}
FF=["accession","form","cik","manager","file_number","cover_form","cover_cik","cover_period","summary_page_present","cover_validation_reasons","filing_date","report_period","report_quarter","acceptance_utc","first_seen_upper_utc","next_xnys_open_utc","amendment_no","amendment_type","cover_status","table_rows","table_entry_total_raw","table_entry_total","table_total_match","table_value_total_raw","table_value_total","table_value_sum","value_unit_check","table_xml_sha256s","list_status_counts","cusip_check_counts","parent_accession","parent_status","parent_candidate_count","chain_id","panel_rows","signal_rows","index_sha256","cover_sha256"]
RF=["accession","cik","manager","file_number","form","filing_date","report_period","report_quarter","acceptance_utc","first_seen_upper_utc","next_xnys_open_utc","amendment_no","amendment_type","parent_accession","parent_status","row_no","table_filename","table_sha256","cusip_as_filed","issuer_as_filed","title_as_filed","put_call","value_raw","shares_raw","share_type","investment_discretion","other_manager","voting_sole","voting_shared","voting_none","figi","cusip_check_digit","official_list_status","official_list_issuer","official_list_description","row_sha256","safe_after_upper_bound","panel_eligible","signal_eligible"]

def clean(v):return " ".join(str(v or "").split())
def lname(t):return str(t).rsplit("}",1)[-1].lower()
def node(p,n):
    if p is None:return None
    return next((x for x in p.iter() if lname(x.tag)==n.lower()),None)
def val(p,n):
    x=node(p,n);return clean(x.text if x is not None else "")
def cik_norm(v):
    d=re.sub(r"\D","",str(v or ""));return d.zfill(10) if d else ""
def acc_norm(v):return re.sub(r"\D","",str(v or ""))
def qtr(p):
    d=date.fromisoformat(str(p)[:10]);q={(3,31):1,(6,30):2,(9,30):3,(12,31):4}.get((d.month,d.day))
    if not q:raise ValueError("not_quarter_end:"+str(p))
    return f"{d.year}Q{q}"
def qend(q):
    m=re.fullmatch(r"(\d{4})Q([1-4])",q)
    if not m:raise ValueError("bad_quarter")
    y,n=int(m.group(1)),int(m.group(2));mo,dy={1:(3,31),2:(6,30),3:(9,30),4:(12,31)}[n]
    return f"{y:04d}-{mo:02d}-{dy:02d}"
def pint(v):
    try:return int(re.sub(r"[,\s]","",str(v or "")))
    except ValueError:return None
def pbool(v):
    s=clean(v).lower()
    return True if s in {"true","1","yes"} else False if s in {"false","0","no"} else None
def norm_date(v):
    raw=clean(v)
    if not raw:return None
    for fmt in ("%Y-%m-%d","%m-%d-%Y","%m/%d/%Y"):
        try:return datetime.strptime(raw,fmt).date().isoformat()
        except ValueError:pass
    return None
def norm_form(v):return re.sub(r"\\s+","",clean(v).upper())
def fetch(url):return transport.fetch_bytes(url,sec=True,timeout=60,retries=4)
def parse_cover(raw):
    root=ET.fromstring(raw)
    header=node(root,"headerData")
    filer_info=node(header,"filerInfo")
    filer=node(filer_info,"filer")
    credentials=node(filer,"credentials")
    cover=node(root,"coverPage")
    summary=node(root,"summaryPage")
    manager=node(cover,"filingManager")
    period=val(filer_info,"periodOfReport") or val(cover,"reportCalendarOrQuarter")
    entry_raw=clean(val(summary,"tableEntryTotal"))
    value_raw=clean(val(summary,"tableValueTotal"))
    return {"form":norm_form(val(header,"submissionType")),"cik":cik_norm(val(credentials,"cik")),
      "manager":val(manager,"name"),"file_number":val(cover,"form13FFileNumber"),
      "period":norm_date(period),"is_amendment":pbool(val(cover,"isAmendment")),
      "amendment_no":pint(val(cover,"amendmentNo")),"amendment_type":val(cover,"amendmentType").upper(),
      "summary_page_present":summary is not None,"entry_total_raw":entry_raw,"entry_total":pint(entry_raw),
      "value_total_raw":value_raw,"value_total":pint(value_raw)}
def parse_table(raw):
    root=ET.fromstring(raw);out=[]
    for n in root.iter():
        if lname(n.tag)!="infotable":continue
        va=node(n,"votingAuthority")
        r={"issuer":val(n,"nameOfIssuer"),"title":val(n,"titleOfClass"),"cusip":val(n,"cusip").upper(),
          "put_call":val(n,"putCall").upper(),"value":val(n,"value"),"shares":val(n,"sshPrnamt"),
          "share_type":val(n,"sshPrnamtType"),"investment_discretion":val(n,"investmentDiscretion"),
          "other_manager":val(n,"otherManager"),"voting_sole":val(va,"sole"),"voting_shared":val(va,"shared"),
          "voting_none":val(va,"none"),"figi":val(n,"figi")}
        if r["issuer"] or r["title"] or r["cusip"]:out.append(r)
    return out
def parse_index(raw):
    a=json.loads(raw.decode("utf-8")).get("directory",{}).get("item",[])
    if not isinstance(a,list):raise ValueError("bad_sec_index_json")
    return [x for x in a if isinstance(x,dict) and x.get("name")]
def parse_list_txt(raw,q,url):
    lines=raw.decode("utf-8-sig",errors="replace").splitlines()
    if len(lines)<8000:raise ValueError("short_official_list:"+q)
    out=defaultdict(list)
    for i,line in enumerate(lines,1):
        if len(line)<70:continue
        c=line[:9].strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{9}",c):continue
        s=line[67:70].strip().upper()
        if s not in {"","*A*","*D*"}:raise ValueError(f"bad_list_status:{q}:{i}:{s}")
        out[c].append({"status":s,"issuer":clean(line[10:40]),"description":clean(line[40:67]),"line":i})
    if len(out)<7000:raise ValueError("low_unique_official_list:"+q)
    return dict(out),{"url":url,"source_type":"TXT","bytes":len(raw),"lines":len(lines),"unique_cusips":len(out),
      "sha256":hashlib.sha256(raw).hexdigest(),"current_as_of":qend(q),"exact_initial_publication_timestamp_certified":False}
def parse_2025q3_pdf(raw,q,url):
    from pypdf import PdfReader
    import io
    reader=PdfReader(io.BytesIO(raw));pages=[]
    for p in reader.pages:
        try:pages.append(p.extract_text(extraction_mode="layout") or "")
        except TypeError:pages.append(p.extract_text() or "")
    full="\n".join(pages);out=defaultdict(list);parsed=0
    for pn,pg in enumerate(pages,1):
        for line in pg.splitlines():
            line=" ".join(line.split());m=re.match(r"^([A-Z0-9]{6})\s*([A-Z0-9]{2})\s*([A-Z0-9])\s+(.*)$",line)
            if not m:continue
            c=m.group(1)+m.group(2)+m.group(3);rest=m.group(4).strip()
            if rest.startswith("*"):rest=rest[1:].strip()
            sm=re.search(r"\s+(ADDED|DELETED)\s*$",rest,re.I);s=""
            if sm:s="*A*" if sm.group(1).upper()=="ADDED" else "*D*";rest=rest[:sm.start()].strip()
            if re.search(r"\b(CALL|PUT)\s*$",rest,re.I):continue
            if rest:out[c].append({"status":s,"issuer":rest,"description":"","page":pn});parsed+=1
    cur=re.search(r"This list is current as of\s+([A-Za-z]+\s+\d{1,2},\s+\d{4})",full,re.I)
    rd=re.search(r"Run Date:\s*(\d{1,2}/\d{1,2}/\d{4})",full,re.I);rt=re.search(r"Run Time:\s*(\d{1,2}:\d{2})",full,re.I)
    yq=re.search(r"Year:\s*(\d{4})\s+Qtr:\s*(\d+)",full,re.I)
    cv=datetime.strptime(cur.group(1),"%B %d, %Y").date().isoformat() if cur else None
    dv=datetime.strptime(rd.group(1),"%m/%d/%Y").date().isoformat() if rd else None;tv=rt.group(1) if rt else None
    if not yq or (yq.group(1),yq.group(2))!=("2025","3") or (cv,dv,tv)!=("2025-09-30","2025-10-01","10:03"):
        raise ValueError("2025q3_pdf_cover_mismatch")
    if len(out)<8000:raise ValueError("2025q3_pdf_unique_count_low")
    return dict(out),{"url":url,"source_type":"PDF","bytes":len(raw),"pages":len(pages),"parsed_rows":parsed,
      "unique_cusips":len(out),"sha256":hashlib.sha256(raw).hexdigest(),"current_as_of":cv,"run_date":dv,"run_time":tv,
      "exact_initial_publication_timestamp_certified":False}
def list_status(records):
    if not records:return "NOT_LISTED_AS_FILED"
    a=any(x.get("status")!="*D*" for x in records);d=any(x.get("status")=="*D*" for x in records)
    return "LIST_STATUS_CONFLICT" if a and d else "DELETED_AS_OF_LIST" if d else "LISTED_CURRENT"
def value_check(rows,total,total_raw=""):
    vals=[pint(x.get("value")) for x in rows]
    if not vals or any(x is None for x in vals):return None,"MISSING_OR_NONINTEGER_TABLE_VALUE"
    s=sum(vals)
    if total is None:return s,"NONINTEGER_COVER_TOTAL" if clean(total_raw) else "MISSING_COVER_TOTAL"
    return s,"MATCH_1X" if s==total else "MATCH_X1000" if s*1000==total else "MATCH_DIV1000" if s==total*1000 else "NO_EXACT_MATCH"
def next_open(upper,cal):
    import pandas as pd
    instant=datetime.fromisoformat(upper.replace("Z","+00:00")).astimezone(timezone.utc)
    for session in cal.sessions_in_range(pd.Timestamp(instant.date()-timedelta(days=1)),pd.Timestamp(instant.date()+timedelta(days=14))):
        op=cal.session_open(session).to_pydatetime()
        if op.tzinfo is None:op=op.replace(tzinfo=timezone.utc)
        op=op.astimezone(timezone.utc)
        if op>instant:return op.replace(microsecond=0).isoformat().replace("+00:00","Z")
    raise ValueError("no_xnys_open_after_upper_bound")
def safe_path(v):
    s=str(v or "primary_doc.xml").replace("\\","/")
    if s.startswith("/") or ".." in s.split("/") or not re.fullmatch(r"[A-Za-z0-9._/-]+",s):raise ValueError("unsafe_primary_path")
    return s
def base_url(cik,acc):return f"{ARCH}/{int(cik_norm(cik))}/{acc_norm(acc)}"
def fetch_docs(e):
    b=base_url(e["verified_filer_cik"],e["accession"]);idx=fetch(b+"/index.json");docs={};errors=[]
    for item in parse_index(idx):
        name=str(item["name"]);kind=str(item.get("type","")).lower()
        if kind=="dir" or name.endswith("/"):
            folder=b+"/"+quote(name.rstrip("/"))
            try:
                for sub in parse_index(fetch(folder+"/index.json")):
                    sn=str(sub["name"])
                    if sn.lower().endswith(".xml"):docs[name.rstrip("/")+"/"+sn]=fetch(folder+"/"+quote(sn))
            except Exception as ex:errors.append(name+":"+type(ex).__name__)
        elif name.lower().endswith(".xml") and not name.lower().endswith("/primary_doc.xml"):
            try:docs[name]=fetch(b+"/"+quote(name))
            except Exception as ex:errors.append(name+":"+type(ex).__name__)
    # Phase 755 established root primary_doc.xml as the canonical cover source.
    # submissions.primaryDocument may point to an XSL path and is not used here.
    primary="primary_doc.xml"
    if primary not in docs:docs[primary]=fetch(b+"/"+primary)
    cover=parse_cover(docs[primary]);rows=[];sources=[]
    for name,raw in docs.items():
        try:r=parse_table(raw)
        except ET.ParseError:errors.append(name+":XML_PARSE_ERROR");continue
        if r:
            h=hashlib.sha256(raw).hexdigest();sources.append({"filename":name,"sha256":h,"rows":len(r)})
            rows.extend([{**x,"filename":name,"table_sha256":h} for x in r])
    return cover,rows,sources,errors,hashlib.sha256(idx).hexdigest(),hashlib.sha256(docs[primary]).hexdigest()
def submission_rows(payload):
    recent=(payload.get("filings") or {}).get("recent") or {};acc=recent.get("accessionNumber") or []
    fields=["form","filingDate","reportDate","acceptanceDateTime","primaryDocument"]
    return [{"accession":a,**{f:(recent.get(f) or [""]*len(acc))[i] for f in fields}} for i,a in enumerate(acc)]
def resolve_parent(f,cohort,hist,cover_cache):
    if not f["is_amendment"]:return "","ROOT_ORIGINAL",0
    cik,period,num,ano=f["cik"],f["report_period"],f["file_number"],f["amendment_no"]
    if not num:return "","MISSING_FILE_NUMBER",0
    if cik not in hist:hist[cik]=submission_rows(json.loads(fetch(f"{SUB}/CIK{cik}.json").decode("utf-8")))
    cur=(f["filing_date"],f["acceptance_utc"] or "");candidates=[]
    for r in hist[cik]:
        if r["form"] not in FORMS or r["reportDate"]!=period or acc_norm(r["accession"])==acc_norm(f["accession"]):continue
        if (r["filingDate"],r["acceptanceDateTime"])>=cur:continue
        key=acc_norm(r["accession"])
        if key in cohort:cv=cohort[key]["cover"]
        else:
            if key not in cover_cache:
                
                try:cover_cache[key]=parse_cover(fetch(base_url(cik,r["accession"])+"/primary_doc.xml"))
                except Exception:cover_cache[key]=None
            cv=cover_cache[key]
        if not cv or cv["file_number"]!=num:continue
        pn=cv["amendment_no"];pa=cv["is_amendment"]
        expected=(r["form"]=="13F-HR" and pa is False) if ano==1 else ((pa is True and pn==ano-1) if ano and ano>1 else True)
        if expected:candidates.append(r["accession"])
    if len(candidates)==1:return candidates[0],"UNIQUE_PREVIOUS_FILING_CANDIDATE",1
    if candidates:return candidates[-1],"AMBIGUOUS_MULTIPLE_PREVIOUS_CANDIDATES",len(candidates)
    return "","NO_MATCHING_PRIOR_FILING_CANDIDATE",0
def panel_ok(cov,clock,ls,cs,amend,parent,atype):
    if not (cov and clock and ls=="LISTED_CURRENT" and cs=="CHECK_DIGIT_MATCH"):return False
    return (parent=="UNIQUE_PREVIOUS_FILING_CANDIDATE" and atype in {"RESTATEMENT","NEW HOLDINGS"}) if amend else True
def write_csv(path,items,fields):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(items)
def run_live():
    configure_sec_user_agent()
    import exchange_calendars as xcals
    raw=SOURCE.read_bytes();src=json.loads(raw.decode("utf-8"))
    if src.get("status")!="PASS_ALL_EVENTS_RECONCILED" or len(src.get("events",[]))!=63:raise ValueError("phase763_source_not_complete")
    events=[e for e in src["events"] if e["form"] in FORMS]
    if len(events)!=61:raise ValueError("unexpected_13f_hr_count")
    qs=sorted({qtr(e["report_period"]) for e in events});lists={};lm={}
    for q in qs:
        u=LISTS[q];b=fetch(u);lists[q],lm[q]=parse_2025q3_pdf(b,q,u) if q=="2025Q3" else parse_list_txt(b,q,u)
    cal=xcals.get_calendar("XNYS");parsed=[]
    for e in events:
        c,rs,srcs,errs,ih,ch=fetch_docs(e);q=qtr(e["report_period"])
        amend=c["is_amendment"];ano=c["amendment_no"];atype=c["amendment_type"]
        reasons=[]
        if c["cik"]!=cik_norm(e["verified_filer_cik"]):reasons.append("CIK_MISMATCH")
        if c["form"]!=norm_form(e["form"]):reasons.append("FORM_MISMATCH")
        if c["period"]!=e["report_period"]:reasons.append("REPORT_PERIOD_MISMATCH")
        if not c["file_number"]:reasons.append("MISSING_FORM13F_FILE_NUMBER")
        if e["form"]=="13F-HR/A" and amend is not True:reasons.append("AMENDMENT_FLAG_MISMATCH")
        if e["form"]=="13F-HR" and amend is True:reasons.append("ORIGINAL_FLAG_MISMATCH")
        cov=not reasons
        safe=next_open(e["knowledge_interval_upper_bound_utc"],cal)
        vs,vu=value_check(rs,c["value_total"],c["value_total_raw"])
        parsed.append({"event":e,"cover":c,"rows":rs,"sources":srcs,"errors":errs,"index_hash":ih,"cover_hash":ch,
          "quarter":q,"cover_ok":cov,"cover_reasons":reasons,"is_amendment":bool(amend),"amendment_no":ano,"amendment_type":atype,
          "safe":safe,"value_sum":vs,"value_unit":vu,"entry_match":c["entry_total"]==len(rs) if c["entry_total"] is not None else None})
    cohort={acc_norm(x["event"]["accession"]):x for x in parsed};hist={};cover_cache={}
    for x in parsed:
        e=x["event"]
        x["parent"],x["parent_status"],x["parent_count"]=resolve_parent({
          "accession":e["accession"],"cik":e["verified_filer_cik"],"report_period":e["report_period"],
          "filing_date":e["filing_date"],"acceptance_utc":e["acceptance_datetime_utc"],
          "is_amendment":x["is_amendment"],"amendment_no":x["amendment_no"],
          "file_number":x["cover"]["file_number"]},cohort,hist,cover_cache)
        x["chain_id"]="|".join([cik_norm(e["verified_filer_cik"]),e["report_period"],x["cover"]["file_number"] or "UNKNOWN"])
    fs=[];hs=[]
    for x in parsed:
        e,c=x["event"],x["cover"];clock=bool(e["event_metadata_interval_bounded"] and x["safe"]);panel=0
        lc,cc=Counter(),Counter()
        for n,r in enumerate(x["rows"],1):
            cu=r["cusip"];recs=lists[x["quarter"]].get(cu,[]);ls=list_status(recs);cs=classify_cusip(cu).get("status","UNKNOWN")
            labels=[z for z in recs if z.get("status")!="*D*"] or recs
            issuer=" || ".join(sorted({z.get("issuer","") for z in labels if z.get("issuer")}))
            desc=" || ".join(sorted({z.get("description","") for z in labels if z.get("description")}))
            ok=panel_ok(x["cover_ok"],clock,ls,cs,x["is_amendment"],x["parent_status"],x["amendment_type"]);panel+=int(ok);lc[ls]+=1;cc[cs]+=1
            fp={k:r.get(k) for k in ["issuer","title","cusip","put_call","value","shares","share_type","investment_discretion","other_manager","voting_sole","voting_shared","voting_none","figi"]}
            hs.append({"accession":e["accession"],"cik":e["verified_filer_cik"],"manager":c["manager"],"file_number":c["file_number"],
              "form":e["form"],"filing_date":e["filing_date"],"report_period":e["report_period"],"report_quarter":x["quarter"],
              "acceptance_utc":e["acceptance_datetime_utc"],"first_seen_upper_utc":e["knowledge_interval_upper_bound_utc"],
              "next_xnys_open_utc":x["safe"],"amendment_no":x["amendment_no"],"amendment_type":x["amendment_type"],
              "parent_accession":x["parent"],"parent_status":x["parent_status"],"row_no":n,
              "table_filename":r["filename"],"table_sha256":r["table_sha256"],"cusip_as_filed":cu,
              "issuer_as_filed":r["issuer"],"title_as_filed":r["title"],"put_call":r["put_call"],
              "value_raw":r["value"],"shares_raw":r["shares"],"share_type":r["share_type"],
              "investment_discretion":r["investment_discretion"],"other_manager":r["other_manager"],
              "voting_sole":r["voting_sole"],"voting_shared":r["voting_shared"],"voting_none":r["voting_none"],"figi":r["figi"],
              "cusip_check_digit":cs,"official_list_status":ls,"official_list_issuer":issuer,"official_list_description":desc,
              "row_sha256":hashlib.sha256(json.dumps(fp,sort_keys=True).encode()).hexdigest(),
              "safe_after_upper_bound":clock,"panel_eligible":ok,"signal_eligible":False})
        fs.append({"accession":e["accession"],"form":e["form"],"cik":e["verified_filer_cik"],"manager":c["manager"],
          "file_number":c["file_number"],"filing_date":e["filing_date"],"report_period":e["report_period"],"report_quarter":x["quarter"],
          "acceptance_utc":e["acceptance_datetime_utc"],"first_seen_upper_utc":e["knowledge_interval_upper_bound_utc"],
          "next_xnys_open_utc":x["safe"],"amendment_no":x["amendment_no"],"amendment_type":x["amendment_type"],
          "cover_status":"PASS" if x["cover_ok"] else "FAIL","cover_form":c["form"],"cover_cik":c["cik"],"cover_period":c["period"],"cover_validation_reasons":";".join(x["cover_reasons"]),"table_rows":len(x["rows"]),
          "summary_page_present":c["summary_page_present"],
          "table_entry_total_raw":c["entry_total_raw"],"table_entry_total":c["entry_total"],"table_total_match":x["entry_match"],
          "table_value_total_raw":c["value_total_raw"],"table_value_total":c["value_total"],"table_value_sum":x["value_sum"],
          "value_unit_check":x["value_unit"],
          "table_xml_sha256s":";".join(z["sha256"] for z in x["sources"]),
          "list_status_counts":json.dumps(dict(lc),sort_keys=True),"cusip_check_counts":json.dumps(dict(cc),sort_keys=True),
          "parent_accession":x["parent"],"parent_status":x["parent_status"],"parent_candidate_count":x["parent_count"],
          "chain_id":x["chain_id"],"panel_rows":panel,"signal_rows":0,"index_sha256":x["index_hash"],"cover_sha256":x["cover_hash"]})
    groups=defaultdict(list)
    for f in fs:groups[f["chain_id"]].append(f)
    chains=[]
    for key,items in sorted(groups.items()):
        items.sort(key=lambda z:(z["filing_date"],z["acceptance_utc"],z["accession"]))
        chains.append({"chain_id":key,"cik":items[0]["cik"],"manager":items[0]["manager"],
          "report_period":items[0]["report_period"],"file_number":items[0]["file_number"],
          "cohort_accessions_in_order":[z["accession"] for z in items],
          "parent_links":[{"accession":z["accession"],"parent":z["parent_accession"],"status":z["parent_status"]} for z in items if z["amendment_no"] is not None]})
    amendments=[x for x in fs if x["amendment_no"] is not None];pc=Counter(x["parent_status"] for x in amendments)
    summary={"filing_count":len(fs),"cover_pass_count":sum(x["cover_status"]=="PASS" for x in fs),
      "information_table_pass_count":sum(x["table_rows"]>0 for x in fs),"holdings_row_count":len(hs),
      "unique_as_filed_cusips":len({x["cusip_as_filed"] for x in hs}),"official_list_count":len(lm),
      "amendment_count":len(amendments),"amendment_type_counts":dict(Counter(x["amendment_type"] or "BLANK" for x in amendments)),
      "parent_resolution_counts":dict(pc),"unique_parent_candidate_count":pc.get("UNIQUE_PREVIOUS_FILING_CANDIDATE",0),
      "unresolved_parent_count":len(amendments)-pc.get("UNIQUE_PREVIOUS_FILING_CANDIDATE",0),
      "official_list_status_counts":dict(Counter(x["official_list_status"] for x in hs)),
      "cusip_check_digit_counts":dict(Counter(x["cusip_check_digit"] for x in hs)),
      "row_panel_eligible_count":sum(x["panel_eligible"] for x in hs),"public_availability_certified_count":0,
      "signal_eligible_count":0,"table_entry_total_mismatch_count":sum(x["table_total_match"] is False for x in fs),
      "summary_page_present_count":sum(bool(x["cover"]["summary_page_present"]) for x in parsed),
      "cover_entry_total_present_count":sum(bool(x["cover"]["entry_total_raw"]) for x in parsed),
      "cover_value_total_present_count":sum(bool(x["cover"]["value_total_raw"]) for x in parsed),
      "value_unit_check_counts":dict(Counter(x["value_unit"] for x in parsed)),
      "value_total_no_exact_match_count":sum(x["value_unit"]=="NO_EXACT_MATCH" for x in parsed),
      "value_total_missing_count":sum(x["value_unit"]=="MISSING_COVER_TOTAL" for x in parsed),
      "value_total_noninteger_count":sum(x["value_unit"]=="NONINTEGER_COVER_TOTAL" for x in parsed),
      "official_list_versions":lm}
    status="PASS_COHORT_PARSED_WITH_PARENT_QUARANTINE" if summary["cover_pass_count"]==61 and summary["information_table_pass_count"]==61 else "PARTIAL_COHORT_QUARANTINED"
    result={"phase":765,"audit_date":datetime.now(timezone.utc).date().isoformat(),"status":status,
      "source":{"phase763_json_sha256":hashlib.sha256(raw).hexdigest(),"phase763_events":63,"target_filings":61},
      "summary":summary,"filings":fs,"amendment_chains":chains,
      "limitations":["First-seen receipt is an upper bound, not exact first public availability.",
       "Parent candidates use SEC submissions recent history plus primary cover file numbers; unresolved links remain quarantined.",
       "Parent-versus-amendment Information Table comparison is not performed in this phase.",
       "Raw CUSIPs and filing vintages remain immutable; no repair, deduplication or row deletion.",
       "No prices, returns, alpha, chronological OOS, bootstrap, LOO or holdout test."],
      "guardrails":{"all_vintages_preserved":True,"report_quarter_official_list_primary":True,
       "first_seen_upper_bound_used":True,"public_availability_certified":False,"signal_eligible":False,
       "production_changed":False,"paid_data_spend_usd":0}}
    write_csv(FILINGS,fs,FF);write_csv(ROWS,hs,RF);CHAINS.write_text(json.dumps(chains,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    OUT.write_text(json.dumps(result,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    lines=["# Phase 765 — SEC 13F filing-vintage and amendment-chain panel audit","",f"Status: {status}","",
      f"- Filings parsed: {summary['filing_count']}/61; covers passed: {summary['cover_pass_count']}/61; Information Tables: {summary['information_table_pass_count']}/61.",
      f"- As-filed rows: {summary['holdings_row_count']:,}; distinct CUSIPs: {summary['unique_as_filed_cusips']:,}; Official List versions: {summary['official_list_count']}.",
      f"- Summary Pages present: {summary['summary_page_present_count']}/61; cover entry totals: {summary['cover_entry_total_present_count']}/61; cover value totals: {summary['cover_value_total_present_count']}/61.",
      f"- Cover value/table-sum diagnostics: {json.dumps(summary['value_unit_check_counts'],sort_keys=True)}; no unit scaling is applied.",
      f"- Amendments: {summary['amendment_count']}; unique parent candidates: {summary['unique_parent_candidate_count']}; unresolved: {summary['unresolved_parent_count']}.",
      f"- Bounded panel-eligible rows: {summary['row_panel_eligible_count']:,}; signal-eligible rows: 0; public-availability-certified rows: 0.",
      "","## Controls","",
      "- All original and amended vintages are preserved separately; no CUSIP repair, deduplication, row deletion or amendment overwrite.",
      "- Report-quarter Official List is applied to raw CUSIPs. 2025Q3 uses the PDF because Phase 758 found the TXT endpoint duplicated 2025Q1.",
      "- First-seen receipt is an upper bound; the next XNYS open after it is the conservative daily-bar gate. Exact first-public time remains uncertified.",
      "- Parent links require same CIK, report period, Form 13F file number, prior sequence and earlier filing time. Unresolved links remain quarantined.",
      "- Raw values/shares are retained; cover-total reconciliation is diagnostic only. Parent-table comparison and corporate-action normalization remain separate gates.",
      "- No prices, returns, alpha or OOS testing. No production change; paid data USD 0.","",
      "- SEC Official List archive: https://www.sec.gov/rules-regulations/staff-guidance/official-list-section-13f-securities",
      "- SEC Form 13F FAQ: https://www.sec.gov/rules-regulations/staff-guidance/frequently-asked-questions-about-form-13f",
      "- Phase 763 source SHA-256: "+result["source"]["phase763_json_sha256"]]
    REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
    return result
def write_csv(path,items,fields):
    with path.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(items)
def main():
    p=argparse.ArgumentParser();p.add_argument("--live",action="store_true");a=p.parse_args()
    if not a.live:raise SystemExit("Use --live for bounded SEC retrieval.")
    r=run_live();print(json.dumps({"status":r["status"],"summary":r["summary"]},sort_keys=True))
    if r["status"]!="PASS_COHORT_PARSED_WITH_PARENT_QUARANTINE":raise SystemExit(2)
if __name__=="__main__":main()
