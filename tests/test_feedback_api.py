import os
import tempfile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
import feedback_memory as memory
from app import app

class HumanReviewApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            "FEEDBACK_DB_PATH": os.path.join(self.tmp.name, "feedback.sqlite3"),
            "FEEDBACK_REVIEW_TOKEN": "test-review-token",
        })
        self.env.start()
        self.client = TestClient(app)
        self.answer = {
            "answer": "The policy provides the cited benefit.",
            "value": None,
            "sources": ["policy.pdf, clause T1"],
            "refused": False,
        }
        self.answer_id = memory.remember_pending(
            "What does the policy say about towing?", "claims_executive",
            "ST-003", "test-conversation", "a" * 64, "retrieved evidence",
            self.answer,
        )

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def test_reviewer_token_is_required_for_queue_and_decision(self):
        self.assertEqual(self.client.get("/review/pending").status_code, 403)
        response = self.client.post(
            f"/review/{self.answer_id}",
            json={"decision": "approve", "reviewer_id": "reviewer-1"},
        )
        self.assertEqual(response.status_code, 403)
        self.assertIsNone(memory.lookup_approved(
            "What does the policy say about towing?", "claims_executive", "a" * 64
        )[0])

    def test_authorized_reviewer_can_list_and_approve(self):
        headers = {"X-Feedback-Review-Token": "test-review-token"}
        listed = self.client.get("/review/pending", headers=headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["items"][0]["answer"], self.answer)
        reviewed = self.client.post(
            f"/review/{self.answer_id}", headers=headers,
            json={"decision": "approve", "reviewer_id": "reviewer-1",
                  "note": "Checked source clause"},
        )
        self.assertEqual(reviewed.status_code, 200)
        self.assertEqual(reviewed.json()["status"], "approved")
        cached, _ = memory.lookup_approved(
            "What does the policy say about towing?", "claims_executive", "a" * 64
        )
        self.assertEqual(cached, self.answer)

if __name__ == "__main__":
    unittest.main()
