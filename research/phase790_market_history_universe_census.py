#!/usr/bin/env python3
"""Free no-key, paginated historical US-equity universe census; no price bars are downloaded."""
import hashlib
import json
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://getmarkethistory.com/api/v1/universe"
DATASET = "stocks/us"
TIMEFRAME = "1d"
START = "2016-01-01"
END = "2026-12-24"
LIMIT = 20000
OUT = Path("market-history-universe-census")
UA = "NuevaEstrategia-SmartMoneyResearch/Phase790 (+https://github.com/jafelix81/NuevaEstrategia)"

def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def get_page(after, page_no):
    params = {"dataset": DATASET, "timeframe": TIMEFRAME, "start": START, "end": END, "limit": str(LIMIT)}
    if after:
        params["after"] = after
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    started = now()
    with urllib.request.urlopen(req, timeout=120) as resp:
        body = resp.read()
        status = resp.status
        headers = {k.lower(): v for k, v in resp.headers.items()}
    completed = now()
    digest = hashlib.sha256(body).hexdigest()
    OUT.mkdir(parents=True, exist_ok=True)
    stem = f"page_{page_no:03d}"
    (OUT / f"{stem}.response.json").write_bytes(body)
    (OUT / f"{stem}.metadata.json").write_text(json.dumps({
        "url": url, "request_started_at_utc": started,
        "response_completed_at_utc": completed, "http_status": status,
        "headers": headers, "byte_length": len(body), "sha256": digest,
        "receipt_clock_semantics": "local runner receipt; not provider first-public time"
    }, indent=2, sort_keys=True) + "\n")
    payload = json.loads(body)
    if status != 200 or not isinstance(payload, dict) or not isinstance(payload.get("instruments"), list):
        raise RuntimeError(f"Unexpected universe response on page {page_no}: HTTP {status}")
    return payload, {"page": page_no, "status": status, "rows": len(payload["instruments"]),
                     "sha256": digest, "next": payload.get("next")}

def main():
    pages, rows, cursors = [], [], set()
    after = None
    for page_no in range(1, 10):
        payload, meta = get_page(after, page_no)
        pages.append(meta)
        rows.extend(payload["instruments"])
        nxt = payload.get("next")
        if not nxt:
            break
        if nxt in cursors or nxt == after:
            raise RuntimeError(f"Pagination cursor repeated: {nxt}")
        cursors.add(nxt)
        after = nxt
    else:
        raise RuntimeError("Page cap reached before terminal page; census incomplete")

    ids = [str(x.get("symbol_id")) for x in rows]
    symbols = [str(x.get("symbol")) for x in rows]
    missing = [i for i, x in enumerate(rows) if not x.get("symbol_id") or not x.get("symbol") or not x.get("first") or not x.get("last")]
    duplicate_ids = sorted(x for x, n in Counter(ids).items() if n > 1)
    duplicate_symbols = sorted(x for x, n in Counter(symbols).items() if n > 1)
    manifest = {
        "captured_at_utc": now(), "dataset": DATASET, "timeframe": TIMEFRAME,
        "start": START, "end": END, "page_limit": LIMIT,
        "pages": pages, "page_count": len(pages), "instrument_count": len(rows),
        "unique_symbol_id_count": len(set(ids)), "unique_symbol_key_count": len(set(symbols)),
        "missing_identity_or_span_rows": len(missing),
        "duplicate_symbol_ids": duplicate_ids, "duplicate_symbol_keys": duplicate_symbols,
        "all_ids_unique": len(ids) == len(set(ids)),
        "all_rows_have_identity_and_history_span": not missing,
        "terminal_page_seen": bool(pages and not pages[-1]["next"]),
        "limitations": [
            "This is a catalogue census of instruments with at least one daily bar in the requested window; it is not proof that every historical listing is present while provider departed-name backfill may be incomplete.",
            "Universe rows establish identity and first/last stored-bar spans, not price-vintage PIT availability or complete delisting proceeds.",
            "No price bars, corporate-action history, API key, account, billed query, export, or paid data were requested.",
            "Runner receipt timestamps bound our observation only; they are not provider first-public timestamps."
        ]
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    if not manifest["terminal_page_seen"] or not manifest["all_ids_unique"] or not manifest["all_rows_have_identity_and_history_span"]:
        raise SystemExit("Universe census did not pass structural completeness gates")

if __name__ == "__main__":
    main()
