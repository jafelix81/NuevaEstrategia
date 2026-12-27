#!/usr/bin/env python3
"""Capture a small, no-key Market History PIT/vintage diagnostic.

This is a source-feasibility collector, not a backtest. It deliberately calls
only documented /api/ free endpoints (never /query/), stores response bytes
immutably, and records our receipt clock separately from provider timestamps.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://getmarkethistory.com/api/v1"
USER_AGENT = "NuevaEstrategia-SmartMoneyResearch/Phase785 (internal research)"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def fetch(url: str) -> tuple[bytes, dict[str, str], str, int]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})

    with urllib.request.urlopen(request, timeout=45) as response:
        body = response.read()
        headers = {k.lower(): v for k, v in response.headers.items()}
        status = int(response.status)
    received_at = utc_now()  # local receipt clock, recorded after the response body is read
    return body, headers, received_at, status


def save_snapshot(root: Path, label: str, url: str, body: bytes,
                  headers: dict[str, str], receipt_at: str, status: int) -> dict:
    digest = hashlib.sha256(body).hexdigest()
    stem = f"{label}_{receipt_at.replace(':', '').replace('-', '')}"
    raw_path = root / f"{stem}.json"
    meta_path = root / f"{stem}.metadata.json"
    if raw_path.exists() or meta_path.exists():
        raise FileExistsError("Refusing to overwrite an existing capture")
    raw_path.write_bytes(body)
    metadata = {
        "label": label, "url": url, "http_status": status,
        "received_at_utc": receipt_at, "sha256": digest,
        "byte_length": len(body), "response_headers": headers,
        "collector": "phase785_market_history_pilot.py",
        "clock_semantics": "local receipt clock; not provider first-public time",
    }
    meta_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return metadata


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("data/market_history_pilot"))
    parser.add_argument("--ticker", default="AAPL")
    parser.add_argument("--start", help="YYYY-MM-DD; must be within the free two-year preview window")
    parser.add_argument("--end", help="YYYY-MM-DD")
    args = parser.parse_args()
    if bool(args.start) != bool(args.end):
        parser.error("--start and --end must be supplied together")
    ticker = args.ticker.upper()
    if not ticker.replace(".", "").replace("-", "").isalnum():
        parser.error("ticker contains unsupported characters")
    args.out.mkdir(parents=True, exist_ok=True)

    encoded = urllib.parse.quote(ticker, safe="")
    requests = [
        ("instrument_reference", f"{BASE}/stocks/us/{encoded}"),
        ("daily_bars", f"{BASE}/bars/stocks/us/{encoded}/1d" +
         (("?" + urllib.parse.urlencode({k: v for k, v in {"start": args.start, "end": args.end}.items() if v})) if args.start or args.end else "")),
        ("corporate_actions_fixed_sample", f"{BASE}/sample/corporate-actions/stocks/us/{encoded}"),
        ("corrections", f"{BASE}/corrections?" + urllib.parse.urlencode({"dataset": "stocks/us", "ticker": ticker, "limit": "100"})),
    ]

    manifest = {"started_at_utc": utc_now(), "ticker": ticker, "requests": [], "limitations": [
        "No-key daily preview is restricted to stocks/us and the last two years.",
        "Corporate actions use a fixed sample endpoint; it is not a complete historical action ledger.",
        "Corrections pagination is limited to the first 100 rows in this pilot.",
        "Local receipt time is not proof of the provider's original publication time.",
        "This convenience ticker is not a representative or survivor-free universe.",
        "No /query/ endpoint, API key, paid route, or adjusted-price series is used.",
    ]}
    for index, (label, url) in enumerate(requests):
        if index:
            time.sleep(30)
        body, headers, received_at, status = fetch(url)
        manifest["requests"].append(save_snapshot(args.out, label, url, body, headers, received_at, status))
    manifest["completed_at_utc"] = utc_now()
    manifest_path = args.out / f"manifest_{manifest['completed_at_utc'].replace(':', '').replace('-', '')}.json"
    if manifest_path.exists():
        raise FileExistsError("Refusing to overwrite manifest")
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"manifest": str(manifest_path), "captures": len(manifest["requests"]),
                      "sha256": [x["sha256"] for x in manifest["requests"]]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
