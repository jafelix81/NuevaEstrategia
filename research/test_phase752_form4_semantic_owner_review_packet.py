import json
import unittest

from research.phase752_form4_semantic_owner_review_packet import (
    owner_labels_in_text,
    semantic_evidence_for_text,
    semantic_evidence_is_allowlisted,
    transaction_actor_owner_labels,
)


class Phase752StructuredEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.owners = [
            {
                "name_raw": "Alexandra Example",
                "name_norm": "alexandra example",
                "cik": "0000123456",
            },
            {
                "name_raw": "Robert Sample",
                "name_norm": "robert sample",
                "cik": "0000654321",
            },
        ]

    def test_reversed_owner_name_order_remains_candidate_only(self):
        raw = "Example, Alexandra, purchased the securities."
        self.assertEqual(owner_labels_in_text(raw, self.owners), ["OWNER_1"])
        evidence = semantic_evidence_for_text(raw, self.owners)
        self.assertEqual(evidence[0]["candidate_owner_labels"], ["OWNER_1"])
        self.assertFalse(any("assignment" in str(x).casefold() for x in evidence))

    def test_cik_match_is_candidate_only(self):
        raw = "Reporting person CIK 0000654321 has voting power."
        self.assertEqual(owner_labels_in_text(raw, self.owners), ["OWNER_2"])

    def test_shared_surname_or_unrelated_token_is_not_a_full_name_match(self):
        raw = "The Example Family Trust purchased securities for Alexandra's account."
        self.assertEqual(owner_labels_in_text(raw, self.owners), [])

    def test_actor_phrase_and_owner_candidate_are_sentence_scoped(self):
        raw = (
            "The securities were purchased by Alexandra Example. "
            "Robert Sample may be deemed a beneficial owner."
        )
        evidence = semantic_evidence_for_text(raw, self.owners)
        self.assertEqual(len(evidence), 2)
        self.assertEqual(evidence[0]["candidate_owner_labels"], ["OWNER_1"])
        self.assertEqual(evidence[0]["transaction_actor_owner_candidates"], ["OWNER_1"])
        self.assertIn("TRANSACTION_ACTOR", evidence[0]["context_flags"])
        self.assertEqual(evidence[1]["candidate_owner_labels"], ["OWNER_2"])
        self.assertEqual(evidence[1]["transaction_actor_owner_candidates"], [])
        self.assertIn("BENEFICIAL_OR_INDIRECT", evidence[1]["context_flags"])

    def test_transaction_actor_candidate_requires_owner_in_by_slot(self):
        self.assertEqual(
            transaction_actor_owner_labels(
                "The securities were purchased by Alexandra Example.", self.owners
            ),
            ["OWNER_1"],
        )
        self.assertEqual(
            transaction_actor_owner_labels(
                "The securities were purchased by Acme Holdings LLC for Alexandra Example.",
                self.owners,
            ),
            [],
        )
        self.assertEqual(
            transaction_actor_owner_labels(
                "The securities were not purchased by Alexandra Example.", self.owners
            ),
            [],
        )

    def test_issuer_and_other_entity_names_never_enter_evidence(self):
        raw = (
            "Alexandra Example purchased 120 shares of Acme Holdings LLC "
            "for the benefit of the Sample Family Trust."
        )
        evidence = semantic_evidence_for_text(raw, self.owners)
        serialized = json.dumps(evidence).casefold()
        for forbidden in (
            "alexandra", "example", "acme", "holdings", "sample family trust",
            "120", "shares", "0000123456",
        ):
            self.assertNotIn(forbidden, serialized)
        self.assertTrue(semantic_evidence_is_allowlisted(evidence))

    def test_packet_evidence_contains_no_free_text_field(self):
        evidence = semantic_evidence_for_text(
            "The shares are directly held by Alexandra Example as trustee.",
            self.owners,
        )
        for item in evidence:
            self.assertEqual(
                set(item),
                {"sentence_index", "candidate_owner_labels", "transaction_actor_owner_candidates", "role_phrases", "context_flags"},
            )
            self.assertTrue(semantic_evidence_is_allowlisted([item]))

    def test_allowlist_rejects_unexpected_text_field(self):
        evidence = [{
            "sentence_index": 1,
            "candidate_owner_labels": ["OWNER_1"],
            "transaction_actor_owner_candidates": [],
            "role_phrases": ["purchased"],
            "context_flags": ["TRANSACTION_ACTOR"],
            "text": "raw source text",
        }]
        self.assertFalse(semantic_evidence_is_allowlisted(evidence))

    def test_allowlist_rejects_unknown_owner_label_and_role(self):
        bad_owner = [{
            "sentence_index": 1,
            "candidate_owner_labels": ["Alexandra Example"],
            "transaction_actor_owner_candidates": [],
            "role_phrases": ["purchased"],
            "context_flags": [],
        }]
        bad_role = [{
            "sentence_index": 1,
            "candidate_owner_labels": [],
            "transaction_actor_owner_candidates": [],
            "role_phrases": ["Acme Holdings"],
            "context_flags": [],
        }]
        self.assertFalse(semantic_evidence_is_allowlisted(bad_owner))
        self.assertFalse(semantic_evidence_is_allowlisted(bad_role))


if __name__ == "__main__":
    unittest.main()
