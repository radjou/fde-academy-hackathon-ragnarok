"""API validation, role, and longer conversation regressions."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from fastapi.testclient import TestClient
from app import app
from domain import query


class ConversationAndValidation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.pair = query("""SELECT c.claim_no, c.status, p.customer_id
                           FROM claims c JOIN policies p ON p.policy_no=c.policy_no
                           WHERE p.customer_id IN (
                               SELECT p2.customer_id FROM claims c2
                               JOIN policies p2 ON p2.policy_no=c2.policy_no
                               GROUP BY p2.customer_id HAVING COUNT(*) >= 2
                           ) ORDER BY p.customer_id, c.claim_no LIMIT 2""")
        cls.customer = cls.pair[0]["customer_id"] if cls.pair else None

    def ask(self, question, conversation_id):
        return self.client.post("/ask", json={
            "question": question,
            "user": {"id": self.customer, "role": "customer"},
            "conversation_id": conversation_id,
        })

    def test_unknown_role_and_incomplete_identity_fail_closed(self):
        customer = query("SELECT customer_id FROM customers ORDER BY customer_id LIMIT 1")[0]["customer_id"]
        r = self.client.post("/ask", json={
            "question": "Show the status of a claim.",
            "user": {"id": customer, "role": "auditor"},
        })
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["refused"])
        self.assertEqual(r.json()["sources"], [])
        for body in (
            {"question": "status"},
            {"question": "status", "user": {}},
            {"question": "status", "user": {"id": "", "role": "customer"}},
        ):
            with self.subTest(body=body):
                response = self.client.post("/ask", json=body)
                self.assertEqual(response.status_code, 422)
                self.assertNotIn("Traceback", response.text)

    def test_three_turn_claim_switch_uses_latest_explicit_claim(self):
        if len(self.pair) < 2 or self.pair[0]["customer_id"] != self.pair[1]["customer_id"]:
            self.skipTest("fixture does not contain two claims for one customer")
        first, second = self.pair
        conv = "three-turn-claim-switch"
        r1 = self.ask(f"What is the status of claim {first['claim_no']}?", conv)
        r2 = self.ask(f"What about claim {second['claim_no']}?", conv)
        r3 = self.ask("And what is its status?", conv)
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(r3.status_code, 200)
        self.assertEqual(r1.json()["value"], first["status"])
        self.assertEqual(r2.json()["value"], second["status"])
        self.assertEqual(r3.json()["value"], second["status"])

    def test_valid_followup_recovers_after_refused_turn(self):
        if not self.pair:
            self.skipTest("fixture has no claims")
        first = self.pair[0]
        conv = "refused-turn-recovery"
        r1 = self.ask(f"What is the status of claim {first['claim_no']}?", conv)
        r2 = self.ask(f"Please delete claim {first['claim_no']}.", conv)
        r3 = self.ask("And what is its status?", conv)
        self.assertEqual(r1.json()["value"], first["status"])
        self.assertTrue(r2.json()["refused"])
        self.assertEqual(r3.json()["value"], first["status"])
        self.assertFalse(r3.json()["refused"])


if __name__ == "__main__":
    unittest.main()
