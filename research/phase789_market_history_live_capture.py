#!/usr/bin/env python3
"""Bounded, no-key live API capture. Raw responses are artifacts, never research inputs."""
import hashlib, json, os, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://getmarkethistory.com/api/v1"
OUT = Path("market-history-capture")
UA = "NuevaEstrategia-SmartMoneyResearch/Phase789 (+https://github.com/jafelix81/NuevaEstrategia)"
ASOF_START = os.environ.get("MH_START", "2026-12-22")
ASOF_END = os.environ.get("MH_END", "2026-12-23")
UNIVERSE_DAY = os.environ.get("MH_UNIVERSE_DAY", "2026-12-23")

def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00","Z")

def request(label, path, params):
    url = BASE + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept":"application/json"})
    started = now()
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            body=resp.read(); status=resp.status
            headers={k.lower():v for k,v in resp.headers.items()}
    except Exception as exc:
        body=str(exc).encode(); status=getattr(exc,"code",0) or 0; headers={}
    received=now()
    OUT.mkdir(parents=True, exist_ok=True)
    raw=OUT/(label+".response")
    raw.write_bytes(body)
    meta={"label":label,"url":url,"request_started_at_utc":started,
          "response_completed_at_utc":received,"http_status":status,
          "headers":headers,"byte_length":len(body),"sha256":hashlib.sha256(body).hexdigest(),
          "receipt_clock_semantics":"local runner receipt after full body read; not provider first-public time"}
    (OUT/(label+".metadata.json")).write_text(json.dumps(meta,indent=2,sort_keys=True)+"\n")
    parsed=None
    try: parsed=json.loads(body)
    except Exception: pass
    summary={"label":label,"status":status,"bytes":len(body),"sha256":meta["sha256"],
             "json":parsed is not None,"top_level_type":type(parsed).__name__ if parsed is not None else None}
    if status != 200 or parsed is None:
        summary["error_preview"]=body[:500].decode("utf-8","replace")
    return summary

def main():
    jobs=[
      ("universe", "/universe", {"dataset":"stocks/us","timeframe":"1d","start":UNIVERSE_DAY,"end":UNIVERSE_DAY,"limit":"25"}),
      ("daily_bars", "/bars/stocks/us/AAPL/1d", {"start":ASOF_START,"end":ASOF_END}),
      ("corporate_actions", "/corporate-actions", {"dataset":"stocks/us","ticker":"AAPL","start":ASOF_START,"end":ASOF_END,"limit":"100"}),
      ("corrections", "/corrections", {"dataset":"stocks/us","ticker":"AAPL","limit":"25"})
    ]
    results=[]
    for i,(label,path,params) in enumerate(jobs):
        if i: time.sleep(31)
        results.append(request(label,path,params))
    manifest={"capture_started_at_utc":now(),"requests":results,
      "scope":"free public /api/v1 only; no key, account, /query route, adjusted bars, bulk export or paid data",
      "limitations":["one-day universe is only a live endpoint smoke test, not historical survivor completeness",
      "runner receipt timestamps do not establish original bar publication time",
      "AAPL bars are schema/operations only; no returns or strategy test",
      "corrections pagination and complete corporate-action history are not established"]}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n")
    print(json.dumps(manifest,indent=2))
    if any(x["status"] != 200 or not x["json"] for x in results):
        raise SystemExit("One or more live public endpoints failed; raw response artifacts retained.")
if __name__=="__main__": main()
