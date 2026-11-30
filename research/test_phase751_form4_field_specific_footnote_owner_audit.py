import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from research.phase751_form4_field_specific_footnote_owner_audit import (
    KNOWN_ORDER_INVERSION_ACCESSION,
    KNOWN_DIRECT_HOLDER_ACCESSION,
    classify_context,
    exact_sequence_match,
    order_invariant_name_match,
    parse_reporting_owners,
    parse_footnotes,
    field_footnote_groups,
    analyze_document,
    analyze_transaction,
    aggregate_field_metrics,
    read_artifact_json,
)

def bkf_fixture():
    return ET.fromstring("""
    <ownershipDocument>
      <schemaVersion>5.5</schemaVersion>
      <reportingOwner><reportingOwnerId><rptOwnerCik>0000000001</rptOwnerCik><rptOwnerName>BKF CAPITAL GROUP INC</rptOwnerName></reportingOwnerId></reportingOwner>
      <reportingOwner><reportingOwnerId><rptOwnerCik>0000000002</rptOwnerCik><rptOwnerName>BRONSON STEVEN N</rptOwnerName></reportingOwnerId></reportingOwner>
      <nonDerivativeTable>
        <nonDerivativeTransaction>
          <transactionAmounts>
            <transactionShares><value>100</value><footnoteId id="F1"/></transactionShares>
          </transactionAmounts>
          <postTransactionAmounts>
            <sharesOwnedFollowingTransaction><value>200</value><footnoteId id="F2"/></sharesOwnedFollowingTransaction>
          </postTransactionAmounts>
        </nonDerivativeTransaction>
      </nonDerivativeTable>
      <footnotes>
        <footnote id="F1">These shares were purchased by BKF Capital Group, Inc. in an open market transaction.</footnote>
        <footnote id="F2">Steven N. Bronson may be deemed the beneficial owner of the shares.</footnote>
      </footnotes>
      <remarks>Steven N. Bronson is also mentioned outside the transaction footnotes.</remarks>
      <ownerSignature><signatureName>Steven N. Bronson</signatureName></ownerSignature>
    </ownershipDocument>
    """)

def direct_holder_fixture():
    return ET.fromstring("""
    <ownershipDocument>
      <schemaVersion>5.5</schemaVersion>
      <reportingOwner><reportingOwnerId><rptOwnerCik>0000000001</rptOwnerCik><rptOwnerName>MARUBENI CORP /FI</rptOwnerName></reportingOwnerId></reportingOwner>
      <reportingOwner><reportingOwnerId><rptOwnerCik>0000000002</rptOwnerCik><rptOwnerName>Marubeni Aviation Corp</rptOwnerName></reportingOwnerId></reportingOwner>
      <reportingOwner><reportingOwnerId><rptOwnerCik>0000000003</rptOwnerCik><rptOwnerName>Marubeni Aviation Holding Cooperatief U.A.</rptOwnerName></reportingOwnerId></reportingOwner>
      <nonDerivativeTable>
        <nonDerivativeTransaction>
          <ownershipNature>
            <natureOfOwnership><value>Direct</value><footnoteId id="F2"/></natureOfOwnership>
          </ownershipNature>
        </nonDerivativeTransaction>
      </nonDerivativeTable>
      <footnotes><footnote id="F2">Shares are owned directly by Marubeni Aviation Holding Cooperatief U.A.</footnote></footnotes>
      <remarks>Other reporting persons may have indirect beneficial ownership.</remarks>
    </ownershipDocument>
    """)

class Phase751NameAndContextTests(unittest.TestCase):
    def test_name_order_inversion_is_matched(self):
        self.assertTrue(order_invariant_name_match("Steven N. Bronson may be deemed the beneficial owner.", "bronson steven n"))

    def test_exact_order_match_does_not_match_inverted_name(self):
        self.assertFalse(exact_sequence_match("Steven N. Bronson may be deemed the beneficial owner.", "bronson steven n"))

    def test_transaction_actor_context(self):
        self.assertIn("TRANSACTION_ACTOR", classify_context("These shares were purchased by BKF Capital Group, Inc."))

    def test_direct_holder_context(self):
        self.assertIn("DIRECT_HOLDER", classify_context("Shares are owned directly by the reporting person."))

    def test_beneficial_owner_context(self):
        self.assertIn("BENEFICIAL_OR_INDIRECT", classify_context("The reporting person may be deemed the beneficial owner."))

    def test_plan_context_is_separate(self):
        self.assertIn("PLAN_CONTEXT", classify_context("The sale was made under a previously adopted Rule 10b5-1 plan."))

class Phase751FieldSpecificTests(unittest.TestCase):
    def test_field_paths_preserve_xml_field(self):
        root = bkf_fixture()
        owners = parse_reporting_owners(root)
        footnotes = parse_footnotes(root)
        tx = next(x for x in root.iter() if x.tag == "nonDerivativeTransaction")
        groups, unresolved = field_footnote_groups(tx, footnotes)
        self.assertEqual(unresolved, 0)
        self.assertIn("transactionAmounts.transactionShares", groups)
        self.assertIn("postTransactionAmounts.sharesOwnedFollowingTransaction", groups)

    def test_bkf_purchase_actor_and_beneficial_owner_are_separated(self):
        result = analyze_document(bkf_fixture())
        self.assertEqual(result["reporting_owner_count"], 2)
        self.assertEqual(result["transaction_actor_unique_candidate_fields"], 1)
        self.assertEqual(result["beneficial_or_indirect_ambiguous_fields"], 0)
        self.assertEqual(result["transactions"][0]["beneficial_or_indirect_ambiguous_field_count"], 0)
        tx = result["transactions"][0]
        self.assertTrue(tx["row_level_order_sensitive_false_unique"])
        actor = next(x for x in tx["fields"] if "transactionShares" in x["field_path"])
        beneficial = next(x for x in tx["fields"] if "postTransactionAmounts" in x["field_path"])
        self.assertEqual(actor["combined_order_invariant_owner_match_count"], 1)
        self.assertIn("TRANSACTION_ACTOR", actor["context_flags"])
        self.assertEqual(beneficial["combined_order_invariant_owner_match_count"], 1)
        self.assertIn("BENEFICIAL_OR_INDIRECT", beneficial["context_flags"])

    def test_direct_holder_field_is_not_transaction_actor(self):
        result = analyze_document(direct_holder_fixture())
        self.assertEqual(result["reporting_owner_count"], 3)
        self.assertEqual(result["direct_holder_unique_candidate_fields"], 1)
        self.assertEqual(result["transaction_actor_unique_candidate_fields"], 0)
        field = result["transactions"][0]["fields"][0]
        self.assertIn("ownershipNature", field["field_path"])
        self.assertIn("DIRECT_HOLDER", field["context_flags"])
        self.assertEqual(field["combined_order_invariant_owner_match_count"], 1)

    def test_remarks_and_signature_names_are_not_used(self):
        root = bkf_fixture()
        owners = parse_reporting_owners(root)
        footnotes = parse_footnotes(root)
        tx = next(x for x in root.iter() if x.tag == "nonDerivativeTransaction")
        result = analyze_transaction(tx, owners, footnotes, 1)
        self.assertTrue(result["row_level_order_sensitive_false_unique"])
        # The only matching evidence comes from transaction-linked footnotes;
        # remarks/signature text is outside the transaction subtree and ignored.
        self.assertEqual(result["transaction_actor_unique_candidate_field_count"], 1)

    def test_unresolved_footnote_reference_is_counted(self):
        root = ET.fromstring("""
        <ownershipDocument>
          <reportingOwner><reportingOwnerId><rptOwnerCik>0000000001</rptOwnerCik><rptOwnerName>Jane Doe</rptOwnerName></reportingOwnerId></reportingOwner>
          <nonDerivativeTable><nonDerivativeTransaction><transactionAmounts><transactionShares><footnoteId id="F404"/></transactionShares></transactionAmounts></nonDerivativeTransaction></nonDerivativeTable>
          <footnotes/>
        </ownershipDocument>
        """)
        owners = parse_reporting_owners(root)
        footnotes = parse_footnotes(root)
        tx = next(x for x in root.iter() if x.tag == "nonDerivativeTransaction")
        result = analyze_transaction(tx, owners, footnotes, 1)
        self.assertEqual(result["unresolved_footnote_reference_count"], 1)
        self.assertEqual(result["field_count_with_footnotes"], 0)

    def test_aggregate_separates_actor_and_beneficial_candidate_fields(self):
        metrics = aggregate_field_metrics([analyze_document(bkf_fixture())])
        self.assertEqual(metrics["transaction_rows_with_actor_unique_candidate"], 1)
        self.assertEqual(metrics["transaction_rows_with_actor_and_beneficial_unique_candidates"], 1)
        self.assertEqual(metrics["beneficial_or_indirect_unique_candidate_fields"], 1)

    def test_aggregate_counts_direct_holder_candidates_separately(self):
        metrics = aggregate_field_metrics([analyze_document(direct_holder_fixture())])
        self.assertEqual(metrics["transaction_rows_with_direct_holder_unique_candidate"], 1)
        self.assertEqual(metrics["transaction_rows_with_actor_unique_candidate"], 0)

    def test_no_owner_assignment_is_created(self):
        result = analyze_document(bkf_fixture())
        self.assertFalse(result["owner_assignment_performed"])
        self.assertNotIn("assigned_owner", result)
        self.assertFalse(result["multi_owner_lines_admitted"])

    def test_no_names_ciks_or_footnote_text_persist(self):
        result = analyze_document(bkf_fixture())
        rendered = json.dumps(result)
        for forbidden in ("BKF CAPITAL", "BRONSON", "Steven N.", "0000000001", "purchased by"):
            self.assertNotIn(forbidden, rendered)

    def test_known_accessions_are_fixed_regression_targets(self):
        self.assertEqual(KNOWN_ORDER_INVERSION_ACCESSION, "0001144692-12-000017")
        self.assertEqual(KNOWN_DIRECT_HOLDER_ACCESSION, "0000899243-15-004270")

class Phase751ArtifactTests(unittest.TestCase):
    def test_extracted_artifact_json_is_accepted_by_manifest_hash(self):
        import hashlib
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            payload = b'{"phase": 750, "status": "PASS_PHASE750_SOURCE_AND_OWNER_AUDIT"}'
            path.write_bytes(payload)
            result = read_artifact_json(path, "0" * 64, hashlib.sha256(payload).hexdigest())
            self.assertEqual(result["phase"], 750)

    def test_artifact_hash_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "x.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("summary.json", "{}")
            with self.assertRaises(ValueError):
                read_artifact_json(path, "0" * 64, "0" * 64)

if __name__ == "__main__":
    unittest.main()
