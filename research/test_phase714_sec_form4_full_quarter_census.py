import unittest

from research.phase714_sec_form4_full_quarter_census import (
    EXPECTED_ARCHIVES, expected_quarters, parse_archive_links, summarize, validate_result,
)

class Phase714Tests(unittest.TestCase):
    def _quarter(self, q, status="PASS_CORE_COHORT_INTEGRITY_AUXILIARY_WARNINGS", warnings=None):
        return {
            "quarter":q,
            "zip_bytes":10,
            "core_integrity":{"status":status,"issues":[],"warnings":warnings or ["duplicate_primary_keys:OWNER_SIGNATURE"]},
            "candidate":{
                "original_form4_table1_p_a_rows":100,
                "original_form4_table1_p_a_accessions":50,
                "static_f80_exact_symbol_rows":3,
                "multi_owner_accessions":4,
                "footnote_references":20,
                "footnote_references_resolved":20,
                "footnote_references_unresolved":0,
            },
            "owner_signature_auxiliary":{"duplicate_key_rows":2,"affected_accessions":1},
            "phase271_baseline":{"status":"NO_PRIOR_COMPARISON"},
        }

    def test_expected_archive_count_and_endpoints(self):
        quarters=expected_quarters()
        self.assertEqual(len(quarters),83)
        self.assertEqual(quarters[0],"2006Q1")
        self.assertEqual(quarters[-1],"2026Q3")
        self.assertEqual(EXPECTED_ARCHIVES,83)

    def test_expected_quarter_sequence_has_no_2026q4(self):
        quarters=expected_quarters()
        self.assertNotIn("2026Q4",quarters)
        self.assertEqual(quarters[-3:],["2026Q1","2026Q2","2026Q3"])

    def test_parse_relative_and_absolute_archive_links(self):
        html='''<a href="/files/structureddata/data/insider-transactions-data-sets/2006q1_form345.zip">2006 Q1</a>
        <a href="https://www.sec.gov/files/datastandardsinnovation/data/insider-transactions-data-sets/2026q3_form345.zip">2026 Q3</a>'''
        links=parse_archive_links(html,require_full=False)
        self.assertEqual([x[0] for x in links],["2006Q1","2026Q3"])
        self.assertTrue(links[0][1].startswith("https://www.sec.gov/"))

    def test_duplicate_same_archive_link_is_deduplicated(self):
        html='''<a href="/x/2006q1_form345.zip">A</a><a href="/x/2006q1_form345.zip">B</a>'''
        links=parse_archive_links(html,require_full=False)
        self.assertEqual(len(links),1)

    def test_conflicting_urls_for_same_quarter_fail_closed(self):
        html='''<a href="/x/2006q1_form345.zip">A</a><a href="/y/2006q1_form345.zip">B</a>'''
        with self.assertRaisesRegex(ValueError,"conflicting_archive_urls"):
            parse_archive_links(html,require_full=False)

    def test_full_listing_gate_rejects_partial_page(self):
        html='<a href="/x/2006q1_form345.zip">A</a>'
        with self.assertRaisesRegex(ValueError,"archive_listing_mismatch"):
            parse_archive_links(html,require_full=True)

    def test_full_83_quarter_aggregate(self):
        qs=[self._quarter(q) for q in expected_quarters()]
        result=summarize(qs,[],{"sha256":"x","bytes":1},{"A","B"})
        self.assertEqual(result["status"],"PASS_83_QUARTER_CENSUS_AUXILIARY_WARNINGS")
        self.assertEqual(result["summary"]["quarterly_sum_original_form4_table1_p_a_rows"],8300)
        self.assertEqual(result["summary"]["quarterly_sum_original_form4_table1_p_a_accessions"],4150)
        self.assertEqual(result["summary"]["static_f80_exact_symbol_candidate_rows"],249)
        self.assertEqual(result["summary"]["multi_owner_candidate_accessions"],332)
        self.assertEqual(result["summary"]["candidate_footnote_references_unresolved"],0)
        self.assertEqual(result["coverage"]["core_integrity_pass_quarters"],83)

    def test_partial_archive_census_is_incomplete(self):
        qs=[self._quarter(q) for q in expected_quarters()[:-1]]
        result=summarize(qs,[],{"sha256":"x","bytes":1},{"A","B"})
        self.assertEqual(result["status"],"INCOMPLETE_FULL_ARCHIVE_CENSUS")

    def test_core_quarantine_blocks_full_census_pass(self):
        qs=[self._quarter(q) for q in expected_quarters()]
        qs[5]=self._quarter(qs[5]["quarter"],status="QUARANTINE_CORE_SOURCE_SCHEMA_OR_KEY_INTEGRITY",warnings=[])
        result=summarize(qs,[],{"sha256":"x","bytes":1},{"A","B"})
        self.assertEqual(result["status"],"QUARANTINE_CORE_SOURCE_INTEGRITY")
        self.assertEqual(result["coverage"]["core_quarantine_quarters"],1)

    def test_no_alpha_or_production_admission(self):
        result={
            "phase":714,
            "controls":{
                "archive_publication_date_used_as_knowledge_time":False,
                "acceptance_datetime_certified":False,"first_public_receipt_certified":False,
                "historical_f80_membership_verified":False,"security_class_identity_verified":False,
                "owner_transaction_attribution_certified":False,"p_code_treated_as_open_market_proof":False,
                "returns_tested":False,"alpha_tested":False,"chronological_oos_tested":False,
                "bootstrap_loo_tested":False,"holdout_used":False,"signal_promoted":False,
                "production_changed":False,"f80_baseline_frozen":True,"data_spend_usd":0,
            },
        }
        validate_result(result)

if __name__ == "__main__":
    unittest.main()
