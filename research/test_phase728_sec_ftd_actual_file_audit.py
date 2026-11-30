from __future__ import annotations

import io
import unittest
import zipfile

from research.phase728_sec_ftd_actual_file_audit import (
    EXPECTED_HEADER,
    parse_pipe_text,
    parse_zip_bytes,
)


def make_text(
    rows: list[list[str]],
    header: list[str] | None = None,
    *,
    trailer_count: int | None = None,
    trailer_total_quantity: int | None = None,
    include_trailers: bool = True,
) -> bytes:
    columns = header or EXPECTED_HEADER
    data_rows = [row for row in rows if len(row) == 6]
    if trailer_count is None:
        trailer_count = len(data_rows)
    if trailer_total_quantity is None:
        trailer_total_quantity = 0
        for row in data_rows:
            try:
                trailer_total_quantity += int(row[3].replace(",", "").strip())
            except (ValueError, IndexError):
                pass
    lines = ["|".join(columns)] + ["|".join(row) for row in rows]
    if include_trailers:
        lines += [
            f"Trailer record count {trailer_count}",
            f"Trailer total quantity of shares {trailer_total_quantity}",
        ]
    return ("\n".join(lines) + "\n").encode("latin-1")


def make_zip(name: str, payload: bytes, *, extra: bool = False) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(name, payload)
        if extra:
            archive.writestr("second.txt", payload)
    return buffer.getvalue()


class Phase728SECFTDActualFileTests(unittest.TestCase):
    def test_valid_zip_schema_and_types(self) -> None:
        payload = make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
            ["20180103", "000000002", "XYZ", "200", "XYZ CORP", "56.78"],
        ])
        result = parse_zip_bytes(make_zip("ftd.txt", payload))
        self.assertEqual(result["status"], "PASS_SCHEMA_TYPES_AND_TRAILERS")
        self.assertEqual(result["record_rows"], 2)
        self.assertEqual(result["valid_rows"], 2)
        self.assertEqual(result["trailer_rows"], 2)
        self.assertEqual(result["trailer_record_count"], 2)
        self.assertEqual(result["trailer_total_quantity"], 300)
        self.assertTrue(result["trailer_record_count_matches_data_rows"])
        self.assertTrue(result["trailer_total_quantity_matches_data_rows"])
        self.assertEqual(result["malformed_record_length_rows"], 0)
        self.assertEqual(result["unique_symbols"], 2)
        self.assertEqual(result["unique_cusips"], 2)
        self.assertEqual(result["settlement_date_min"], "2018-01-02")
        self.assertEqual(result["settlement_date_max"], "2018-01-03")
        self.assertEqual(len(result["uncompressed_sha256"]), 64)

    def test_leading_zero_cusip_is_preserved(self) -> None:
        result = parse_pipe_text(make_text([
            ["20180102", "000012340", "ABC", "100", "ABC CORP", "12.34"],
        ]))
        self.assertEqual(result["unique_cusips"], 1)
        self.assertEqual(result["cusip_length_counts"], {"9": 1})

    def test_duplicate_settlement_date_cusip_is_quarantined_not_deduplicated(self) -> None:
        result = parse_pipe_text(make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
            ["20180102", "000000001", "ABC", "150", "ABC CORP", "12.34"],
        ]))
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW")
        self.assertEqual(result["record_rows"], 2)
        self.assertEqual(result["valid_rows"], 2)
        self.assertEqual(result["duplicate_settlement_date_cusip_key_groups"], 1)
        self.assertEqual(result["duplicate_settlement_date_cusip_key_rows"], 2)
        self.assertFalse(result["raw_rows_deduplicated"])

    def test_exact_duplicate_rows_are_counted_and_quarantined(self) -> None:
        row = ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"]
        result = parse_pipe_text(make_text([row, row]))
        self.assertEqual(result["exact_duplicate_rows"], 1)
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_DUPLICATE_OR_ROW_REVIEW")

    def test_missing_ticker_is_counted_without_dropping_usable_cusip_row(self) -> None:
        result = parse_pipe_text(make_text([
            ["20180102", "000000001", "", "100", "ABC CORP", "12.34"],
        ]))
        self.assertEqual(result["valid_rows"], 1)
        self.assertEqual(result["rows_missing_ticker"], 1)
        self.assertEqual(result["unique_cusips"], 1)

    def test_missing_cusip_is_counted_and_not_used_as_a_duplicate_key(self) -> None:
        result = parse_pipe_text(make_text([
            ["20180102", "", "ABC", "100", "ABC CORP", "12.34"],
            ["20180102", "", "XYZ", "200", "XYZ CORP", "56.78"],
        ]))
        self.assertEqual(result["rows_missing_cusip"], 2)
        self.assertEqual(result["duplicate_settlement_date_cusip_key_groups"], 0)

    def test_invalid_date_quantity_price_and_record_length_are_counted(self) -> None:
        payload = make_text([
            ["bad-date", "000000001", "ABC", "100", "ABC CORP", "12.34"],
            ["20180102", "000000002", "XYZ", "bad-qty", "XYZ CORP", "56.78"],
            ["20180103", "000000003", "QRS", "300", "QRS CORP", "bad-price"],
            ["20180104", "000000004", "LMN", "400", "LMN CORP"],
        ])
        result = parse_pipe_text(payload)
        self.assertEqual(result["invalid_settlement_date_rows"], 1)
        self.assertEqual(result["invalid_quantity_rows"], 1)
        self.assertEqual(result["invalid_price_rows"], 1)
        self.assertEqual(result["malformed_record_length_rows"], 1)
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_DUPLICATE_OR_ROW_REVIEW")

    def test_dot_price_is_missing_not_invalid(self) -> None:
        result = parse_pipe_text(make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "."],
        ]))
        self.assertEqual(result["status"], "PASS_SCHEMA_TYPES_AND_TRAILERS")
        self.assertEqual(result["rows_missing_price"], 1)
        self.assertEqual(result["invalid_price_rows"], 0)
        self.assertEqual(result["valid_rows"], 1)

    def test_trailer_record_count_mismatch_is_quarantined(self) -> None:
        payload = make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
        ], trailer_count=2)
        result = parse_pipe_text(payload)
        self.assertFalse(result["trailer_record_count_matches_data_rows"])
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW")

    def test_trailer_total_quantity_mismatch_is_quarantined(self) -> None:
        payload = make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
        ], trailer_total_quantity=101)
        result = parse_pipe_text(payload)
        self.assertFalse(result["trailer_total_quantity_matches_data_rows"])
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW")

    def test_missing_trailer_records_are_quarantined(self) -> None:
        payload = make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
        ], include_trailers=False)
        result = parse_pipe_text(payload)
        self.assertFalse(result["trailer_record_count_matches_data_rows"])
        self.assertFalse(result["trailer_total_quantity_matches_data_rows"])
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW")

    def test_duplicate_trailer_record_is_quarantined(self) -> None:
        payload = make_text([
            ["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"],
        ])
        payload += b"Trailer record count 1\n"
        result = parse_pipe_text(payload)
        self.assertEqual(result["duplicate_trailer_rows"], 1)
        self.assertEqual(result["status"], "QUARANTINE_REQUIRES_TRAILER_OR_ROW_REVIEW")

    def test_unexpected_header_fails_closed(self) -> None:
        with self.assertRaisesRegex(ValueError, "unexpected_ftd_header"):
            parse_pipe_text(make_text([], header=["SETTLEMENT", "CUSIP"]))

    def test_zip_with_multiple_members_fails_closed(self) -> None:
        payload = make_text([["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"]])
        with self.assertRaisesRegex(ValueError, "unexpected_zip_member_count"):
            parse_zip_bytes(make_zip("ftd.txt", payload, extra=True))

    def test_zip_path_traversal_fails_closed(self) -> None:
        payload = make_text([["20180102", "000000001", "ABC", "100", "ABC CORP", "12.34"]])
        with self.assertRaisesRegex(ValueError, "unsafe_zip_member_path"):
            parse_zip_bytes(make_zip("../ftd.txt", payload))


if __name__ == "__main__":
    unittest.main()
