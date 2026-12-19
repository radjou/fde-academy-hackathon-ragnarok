import os
import tempfile
import unittest
from unittest.mock import patch

import feedback_memory as memory

class FeedbackMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "review", "memory.sqlite3")
        self.env = patch.dict(os.environ, {"FEEDBACK_DB_PATH": self.path})
        self.env.start()
        self.question = "What does the policy say about towing?"
        self.context_hash = "a" * 64
        self.context = '[{"source":"policy.pdf, clause T1","text":"Towing benefit ..."}]'
        self.answer = {
            "answer": "The wording provides a towing benefit.",
            "value": None,
            "sources": ["policy.pdf, clause T1"],
            "refused": False,
        }

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_pending_answer_is_not_reused_until_approved(self):
        answer_id = memory.remember_pending(self.question, "claims_executive", "ST-003", "test-conversation",
                                            self.context_hash, self.context, self.answer)
        self.assertIsNotNone(answer_id)
        self.assertEqual(memory.pending_items()[0]["answer"], self.answer)
        self.assertEqual(memory.lookup_approved(self.question, "claims_executive",
                                                self.context_hash), (None, None))
        self.assertTrue(memory.review_answer(answer_id, "approve", "reviewer-1"))
        self.assertEqual(memory.lookup_approved(self.question, "claims_executive",
                                                self.context_hash), (self.answer, answer_id))

    def test_reuse_requires_exact_question_role_and_evidence(self):
        answer_id = memory.remember_pending(self.question, "claims_executive", "ST-003",
                                            "test-conversation", self.context_hash, self.context, self.answer)
        memory.review_answer(answer_id, "approve", "reviewer-1")
        self.assertIsNone(memory.lookup_approved("How does towing work?", "claims_executive",
                                                 self.context_hash)[0])
        self.assertIsNone(memory.lookup_approved(self.question, "claims_manager",
                                                 self.context_hash)[0])
        self.assertIsNone(memory.lookup_approved(self.question, "claims_executive",
                                                 "b" * 64)[0])

    def test_rejected_and_user_flagged_answers_are_not_reused(self):
        answer_id = memory.remember_pending(self.question, "claims_executive", "ST-003",
                                            "test-conversation", self.context_hash, self.context, self.answer)
        memory.review_answer(answer_id, "approve", "reviewer-1")
        self.assertFalse(memory.record_user_feedback(answer_id, "ST-OTHER", False, "Please check clause"))
        self.assertTrue(memory.record_user_feedback(answer_id, "ST-003", False, "Please check clause"))
        self.assertIsNone(memory.lookup_approved(self.question, "claims_executive",
                                                 self.context_hash)[0])
        memory.review_answer(answer_id, "reject", "reviewer-2")
        self.assertIsNone(memory.lookup_approved(self.question, "claims_executive",
                                                 self.context_hash)[0])

    def test_sensitive_or_record_specific_question_is_not_saved(self):
        self.assertIsNone(memory.remember_pending("What is CL-26-004802 status?",
            "claims_executive", "ST-003", "test-conversation", self.context_hash, self.context, self.answer))
        self.assertIsNone(memory.remember_pending("Call me at +91 9876543210",
            "claims_executive", "ST-003", "test-conversation", self.context_hash, self.context, self.answer))


    def test_context_fingerprint_covers_complete_retrieved_text(self):
        original = {"source": "policy.pdf", "text": "x" * 1600 + "first"}
        changed = {"source": "policy.pdf", "text": "x" * 1600 + "second"}
        self.assertNotEqual(memory.evidence_snapshot([original])[0],
                            memory.evidence_snapshot([changed])[0])

    def test_disabled_memory_is_a_noop(self):
        with patch.dict(os.environ, {"FEEDBACK_DB_PATH": ""}):
            self.assertFalse(memory.enabled())
            self.assertEqual(memory.lookup_approved(self.question, "claims_executive",
                                                    self.context_hash), (None, None))

if __name__ == "__main__":
    unittest.main()
