import unittest

from research.phase755_sec13f_primary_document_identity_census import (
    archive_url,
    candidate_parent_rows,
    evaluate_parent_candidates,
    normalize_cik,
    parse_primary_document,
    summarize_repeated_groups,
)


def primary_xml(
    submission_type="13F-HR",
    cik="0000000001",
    manager="Example Asset Manager",
    period="09-30-2026",
    file_number="028-12345",
    amendment=False,
):
    amendment_fields = (
        "<isAmendment>true</isAmendment><amendmentNo>1</amendmentNo>"
        "<amendmentType>RESTATEMENT</amendmentType>"
        if amendment
        else "<isAmendment>false</isAmendment>"
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
    <edgarSubmission xmlns="http://www.sec.gov/edgar/thirteenffiler">
      <headerData>
        <submissionType>{submission_type}</submissionType>
        <filerInfo>
          <filer><credentials><cik>{cik}</cik></credentials></filer>
          <periodOfReport>{period}</periodOfReport>
        </filerInfo>
      </headerData>
      <formData>
        <coverPage>
          <reportCalendarOrQuarter>{period}</reportCalendarOrQuarter>
          <filingManager><name>{manager}</name></filingManager>
          <reportType>13F HOLDINGS REPORT</reportType>
          <form13FFileNumber>{file_number}</form13FFileNumber>
          {amendment_fields}
        </coverPage>
      </formData>
    </edgarSubmission>""".encode("utf-8")


def observation(
    accession="0000009999-26-000001",
    form="13F-HR",
    path_cik="0000000001",
    filing_date="2026-11-30",
):
    return {
        "accession": accession,
        "form": form,
        "filing_date": filing_date,
        "feed_path_cik_unverified": path_cik,
        "feed_updated_utc": "2026-11-30T21:20:19Z",
        "page_received_at_utc": "2026-11-30T22:54:21Z",
    }


class Phase755Tests(unittest.TestCase):
    def test_primary_filer_identity_uses_primary_document_not_accession_prefix(self):
        parsed = parse_primary_document(primary_xml(), observation())
        self.assertEqual(parsed["primary_filer_cik"], "0000000001")
        self.assertTrue(parsed["archive_path_cik_matches_primary_filer"])
        self.assertFalse(parsed["accession_prefix_matches_path_cik"])
        self.assertEqual(parsed["identity_status"], "PRIMARY_IDENTITY_VERIFIED")
        self.assertEqual(parsed["report_period"], "2026-09-30")

    def test_archive_path_cik_mismatch_fails_closed(self):
        parsed = parse_primary_document(
            primary_xml(cik="0000000001"),
            observation(path_cik="0000000002"),
        )
        self.assertEqual(parsed["identity_status"], "ARCHIVE_PATH_CIK_MISMATCH")
        self.assertFalse(parsed["archive_path_cik_matches_primary_filer"])

    def test_submission_form_mismatch_fails_closed(self):
        parsed = parse_primary_document(
            primary_xml(submission_type="13F-HR"),
            observation(form="13F-HR/A"),
        )
        self.assertEqual(parsed["identity_status"], "FORM_MISMATCH")

    def test_amendment_fields_are_extracted(self):
        parsed = parse_primary_document(
            primary_xml(submission_type="13F-HR/A", amendment=True),
            observation(form="13F-HR/A"),
        )
        self.assertTrue(parsed["is_amendment"])
        self.assertEqual(parsed["amendment_no"], "1")
        self.assertEqual(parsed["amendment_type"], "RESTATEMENT")

    def test_candidate_parent_filter_is_chronological_and_form_specific(self):
        recent = {
            "accessionNumber": [
                "0000000001-26-000001",
                "0000000001-26-000002",
                "0000000001-26-000003",
                "0000000001-26-000004",
            ],
            "form": ["13F-HR", "13F-HR/A", "13F-HR", "13F-HR"],
            "filingDate": ["2026-11-10", "2026-11-09", "2026-11-12", "2026-11-30"],
            "reportDate": ["2026-09-30", "2026-09-30", "2026-06-30", "2026-09-30"],
            "primaryDocument": ["primary_doc.xml"] * 4,
        }
        candidates = candidate_parent_rows(recent, "2026-09-30", "2026-11-30")
        self.assertEqual(
            [x["accession"] for x in candidates],
            ["0000000001-26-000001", "0000000001-26-000002"],
        )
        self.assertEqual([x["form"] for x in candidates], ["13F-HR", "13F-HR/A"])

    def test_unique_parent_requires_same_filer_period_manager_and_file_number(self):
        amendment = parse_primary_document(
            primary_xml(submission_type="13F-HR/A", amendment=True),
            observation(form="13F-HR/A", accession="0000000001-26-000009"),
        )
        parent = parse_primary_document(
            primary_xml(),
            observation(accession="0000000001-26-000001", filing_date="2026-11-10"),
        )
        candidates = [{
            "accession": "0000000001-26-000001",
            "form": "13F-HR",
            "filing_date": "2026-11-10",
            "report_period": "2026-09-30",
            "primary_document": "primary_doc.xml",
        }]
        result = evaluate_parent_candidates(
            amendment,
            candidates,
            [{
                **candidates[0],
                "fetch_status": "OK",
                "parsed": parent,
            }],
        )
        self.assertEqual(result["status"], "UNIQUE_ORIGINAL_PARENT")
        self.assertEqual(result["matching_original_parent_count"], 1)

    def test_multiple_matching_parents_remain_ambiguous(self):
        amendment = parse_primary_document(
            primary_xml(submission_type="13F-HR/A", amendment=True),
            observation(form="13F-HR/A", accession="0000000001-26-000009"),
        )
        parent = parse_primary_document(primary_xml(), observation())
        candidates = [
            {"accession": f"0000000001-26-00000{i}", "form": "13F-HR", "filing_date": "2026-11-10",
             "report_period": "2026-09-30", "primary_document": "primary_doc.xml"}
            for i in (1, 2)
        ]
        results = [
            {**candidate, "fetch_status": "OK", "parsed": parent}
            for candidate in candidates
        ]
        result = evaluate_parent_candidates(amendment, candidates, results)
        self.assertEqual(result["status"], "AMBIGUOUS_MULTIPLE_ORIGINAL_PARENTS")
        self.assertEqual(result["matching_original_parent_count"], 2)

    def test_previous_amendment_is_linked_separately_from_original_parent(self):
        amendment = parse_primary_document(
            primary_xml(submission_type="13F-HR/A", amendment=True),
            observation(form="13F-HR/A", accession="0000000001-26-000009"),
        )
        amendment["amendment_no"] = "2"
        original = parse_primary_document(
            primary_xml(),
            observation(accession="0000000001-26-000001", filing_date="2026-11-03"),
        )
        prior_amendment = parse_primary_document(
            primary_xml(submission_type="13F-HR/A", amendment=True),
            observation(form="13F-HR/A", accession="0000000001-26-000007", filing_date="2026-11-04"),
        )
        prior_amendment["amendment_no"] = "1"
        candidates = [
            {"accession": "0000000001-26-000001", "form": "13F-HR", "filing_date": "2026-11-03",
             "report_period": "2026-09-30", "primary_document": "primary_doc.xml"},
            {"accession": "0000000001-26-000007", "form": "13F-HR/A", "filing_date": "2026-11-04",
             "report_period": "2026-09-30", "primary_document": "primary_doc.xml"},
        ]
        result = evaluate_parent_candidates(
            amendment,
            candidates,
            [
                {**candidates[0], "fetch_status": "OK", "parsed": original},
                {**candidates[1], "fetch_status": "OK", "parsed": prior_amendment},
            ],
        )
        self.assertEqual(result["original_parent_status"], "UNIQUE_ORIGINAL_PARENT")
        self.assertEqual(result["previous_amendment_status"], "UNIQUE_PREVIOUS_AMENDMENT")
        self.assertEqual(result["previous_amendment"]["accession"], "0000000001-26-000007")
        self.assertEqual(result["chain_status"], "AMENDMENT_CHAIN_RESOLVED")

    def test_repeated_same_day_group_is_never_auto_deduplicated(self):
        rows = []
        for i in range(2, 9):
            rows.append({
                "fetch_status": "OK",
                "expected_form": "13F-HR",
                "feed_path_cik": "0002164859",
                "filing_date": "2026-11-30",
                "accession": f"0002164859-26-00000{i}",
                "filing_manager_name": "Example Manager",
                "form13f_file_number": "028-12345",
                "report_period": "2026-09-30",
                "report_type": "13F HOLDINGS REPORT",
            })
        groups = summarize_repeated_groups(rows)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["accession_count"], 7)
        self.assertFalse(groups[0]["automatic_deduplication_permitted"])
        self.assertTrue(groups[0]["requires_manual_portfolio_identity_adjudication"])

    def test_archive_url_uses_archive_path_cik_and_safe_filename(self):
        url = archive_url("0000000001", "0000000001-26-000001")
        self.assertEqual(
            url,
            "https://www.sec.gov/Archives/edgar/data/1/000000000126000001/primary_doc.xml",
        )
        with self.assertRaises(ValueError):
            archive_url("0000000001", "0000000001-26-000001", "../primary_doc.xml")

    def test_cik_normalization(self):
        self.assertEqual(normalize_cik("1861796"), "0001861796")
        self.assertIsNone(normalize_cik("not-a-cik"))


if __name__ == "__main__":
    unittest.main()
