"""Offline tests for the Phase 785 immutable snapshot writer."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from phase785_market_history_free_pit_pilot import save_snapshot


class SnapshotWriterTests(unittest.TestCase):
    def test_writes_exact_bytes_and_sha256(self):
        body = b'{"rows":[{"ticker":"AAPL"}]}'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            metadata = save_snapshot(root, "bars", "https://example.invalid", body,
                                     {"content-type": "application/json"}, "2026-12-17T12:00:00Z", 200)
            raw = next(root.glob("bars_*.json"))
            meta = next(root.glob("bars_*.metadata.json"))
            self.assertEqual(raw.read_bytes(), body)
            self.assertEqual(metadata["sha256"], hashlib.sha256(body).hexdigest())
            self.assertEqual(json.loads(meta.read_text())["received_at_utc"], "2026-12-17T12:00:00Z")

    def test_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = (root, "bars", "https://example.invalid", b"{}", {}, "2026-12-17T12:00:00Z", 200)
            save_snapshot(*args)
            with self.assertRaises(FileExistsError):
                save_snapshot(*args)


if __name__ == "__main__":
    unittest.main()
