#!/usr/bin/env python3
"""Authenticated, unbilled exact daily-bar universe count; no price bars are downloaded."""
import hashlib
import json
import os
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
# The API reference documents bars=1 as free and limits counted pages to 1,000.
LIMIT = 1000
MAX_PAGES = 100
OUT = Path("market-history-universe-census")
UA = "NuevaEstrategia-SmartMoneyResearch/Phase790 (+https://github.com/jafelix81/NuevaEstrategia)"
API_KEY = os.environ.get("MARKET_HISTORY_KEY", "").strip()

def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace("+00:00", "Z")

def get_page(after, page_no):
    params = {
        "dataset": DATASET, "timeframe": TIMEFRAME,
        "start": START, "end": END, "bars": "1", "limit": str(LIMIT),
    }
    if after:
        params["after"] = after
    url = BASE + "?" + urllib.parse.urlencode(params)
    if not API_KEY:
        raise RuntimeError("MARKET_HISTORY_KEY secret is required; the endpoint is unbilled but authenticated")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json", "Authorization": f"Bearer {API_KEY}"})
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
    instruments = payload["instruments"]
    if len(instruments) > LIMIT:
        raise RuntimeError(f"Page {page_no} exceeded requested counted-page limit")
    for row_no, instrument in enumerate(instruments, 1):
        bars = instrument.get("bars")
        if not isinstance(bars, int) or bars <= 0:
            raise RuntimeError(f"Missing/nonpositive exact bar count on page {page_no}, row {row_no}")
    return payload, {
        "page": page_no, "status": status, "rows": len(instruments),
        "bars_in_window": sum(x["bars"] for x in instruments),
        "bars_charged_estimate": sum(x.get("bars_charged", 0) for x in instruments),
        "sha256": digest, "next": payload.get("next"),
    }

def main():
    pages, rows, cursors = [], [], set()
    after = None
    for page_no in range(1, MAX_PAGES + 1):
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
        "start": START, "end": END, "bars_counting_enabled": True,
        "authentication": "Bearer API key; endpoint is documented free/unbilled",
        "page_limit": LIMIT, "max_pages": MAX_PAGES,
        "pages": pages, "page_count": len(pages), "instrument_count": len(rows),
        "total_daily_bars_in_window": sum(x["bars"] for x in rows),
        "estimated_export_bars_charged": sum(x.get("bars_charged", 0) for x in rows),
        "unique_symbol_id_count": len(set(ids)), "unique_symbol_key_count": len(set(symbols)),
        "missing_identity_or_span_rows": len(missing),
        "duplicate_symbol_ids": duplicate_ids, "duplicate_symbol_keys": duplicate_symbols,
        "all_ids_unique": len(ids) == len(set(ids)),
        "all_rows_have_identity_and_history_span": not missing,
        "all_rows_have_positive_exact_bar_count": all(isinstance(x.get("bars"), int) and x["bars"] > 0 for x in rows),
        "terminal_page_seen": bool(pages and not pages[-1]["next"]),
        "limitations": [
            "bars=1 counts exact daily bars in the requested window and drops instruments with no daily bar in that window; it does not prove complete historical listing coverage while provider departed-name backfill may be incomplete.",
            "Universe rows establish identity and first/last stored-bar spans, not immutable historical price vintages or complete delisting proceeds.",
            "No price bars, corporate-action history, billed bars query, export, or paid data were requested; API key is used only for authentication.",
            "Runner receipt timestamps bound our observation only; they are not provider first-public timestamps."
        ]
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
    print(json.dumps(manifest, indent=2, sort_keys=True))
    if (not manifest["terminal_page_seen"] or not manifest["all_ids_unique"]
            or not manifest["all_rows_have_identity_and_history_span"]
            or not manifest["all_rows_have_positive_exact_bar_count"]):
        raise SystemExit("Exact daily-bar universe census did not pass structural completeness gates")

if __name__ == "__main__":
    main()
