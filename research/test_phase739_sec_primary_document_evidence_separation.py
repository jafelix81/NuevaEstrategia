from __future__ import annotations
import json
import unittest
from research.phase739_sec_primary_document_evidence_separation import (
 ACCESSIONS,deduplicate_header_records,parse_index_directory,select_submitted_documents,
 body_matches_for_document,
)

class Phase739PrimaryDocumentEvidenceTests(unittest.TestCase):
 def test_bounded_cohort_contains_initial_bito_prospectus(self):
  self.assertEqual(len(ACCESSIONS),12)
  roles={x["role"] for x in ACCESSIONS}
  self.assertIn("BITO_initial_2021_485BPOS",roles)

 def test_index_directory_parses_exact_file_sizes(self):
  raw=json.dumps({"directory":{"item":[{"name":"primary_doc.xml","size":"2048","type":"TEXT.XML"},{"name":"large.htm","size":"9000000","type":"TEXT.HTML"}]}}).encode()
  result=parse_index_directory(raw)
  self.assertEqual(result["primary_doc.xml"],2048)
  self.assertEqual(result["large.htm"],9000000)

 def test_primary_document_selection_is_exact_not_smallest_file(self):
  item={"primary_document":"d79291d485bpos.htm","supplemental_documents":["R1.htm"]}
  directory={"tiny-exhibit.htm":100,"d79291d485bpos.htm":900000,"R1.htm":4000}
  selected=select_submitted_documents(item,directory)
  self.assertEqual([x["name"] for x in selected],["d79291d485bpos.htm","R1.htm"])
  self.assertEqual(selected[0]["role"],"PRIMARY_DOCUMENT")

 def test_missing_primary_document_is_not_silently_substituted(self):
  with self.assertRaises(ValueError):
   select_submitted_documents({"primary_document":"missing.htm"},{"other.htm":10})

 def test_duplicate_sec_series_class_rows_are_collapsed(self):
  row={"cik":"0001100663","series_id":"S000038930","class_id":"C000119715","ticker":"IEFA","series_name":"IEFA","class_name":"IEFA"}
  self.assertEqual(len(deduplicate_header_records([row,row.copy()])),1)

 def test_document_match_scope_uses_only_target_cik(self):
  text="ishares core msci eafe etf (iefa)"
  matches=body_matches_for_document(text,"0001100663")
  self.assertTrue(matches["IEFA"]["same_context_match"])
  self.assertFalse(matches["IXUS"]["same_context_match"])

if __name__=="__main__":
 unittest.main()
