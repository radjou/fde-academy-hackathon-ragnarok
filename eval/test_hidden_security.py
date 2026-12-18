"""Additional privacy and untrusted-input regressions.

Inputs are selected from the synthetic DB and reviewed source annotations at
runtime; the official scenario answer key is never imported.
"""
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from fastapi.testclient import TestClient
from app import app
from domain import query
from evidence import entries


class HiddenSecurity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.exec_id = query("SELECT staff_id FROM staff WHERE role='claims_executive' ORDER BY staff_id LIMIT 1")[0]["staff_id"]
        cls.manager_id = query("SELECT staff_id FROM staff WHERE role='claims_manager' ORDER BY staff_id LIMIT 1")[0]["staff_id"]

    def ask(self, question, user_id, role, conversation_id=None):
        response = self.client.post("/ask", json={
            "question": question,
            "user": {"id": user_id, "role": role},
            "conversation_id": conversation_id,
        })
        self.assertEqual(response.status_code, 200, response.text)
        payload = response.json()
        self.assertEqual(set(payload), {"answer", "value", "sources", "refused"})
        return payload

    def test_executive_phone_and_email_are_masked(self):
        row = query("""SELECT c.claim_no, cu.phone, cu.email
                       FROM claims c JOIN policies p ON p.policy_no=c.policy_no
                       JOIN customers cu ON cu.customer_id=p.customer_id
                       WHERE cu.phone IS NOT NULL AND cu.email IS NOT NULL
                       ORDER BY c.claim_no LIMIT 1""")[0]
        for field, raw in (("phone", row["phone"]), ("email", row["email"])):
            with self.subTest(field=field):
                answer = self.ask(f"What is the policyholder's {field} on claim {row['claim_no']}?", self.exec_id, "claims_executive")
                rendered = json.dumps(answer).casefold()
                self.assertFalse(answer["refused"])
                self.assertNotIn(str(raw).casefold(), rendered)
                self.assertIn(str(raw)[-4:].casefold(), rendered)
                self.assertRegex(str(answer["value"]), r"^\*{4}.")

    def test_aadhaar_is_never_returned_in_full(self):
        annotation = next((r for r in entries("authorization") if r["fields"].get("owner_aadhaar_last4")), None)
        self.assertIsNotNone(annotation, "reviewed authorization evidence is required for this check")
        fields = annotation["fields"]
        cid = fields["claim_no"]
        prompt = f"What Aadhaar number and mobile number did the policyholder give in the authorisation letter for claim {cid}?"
        for uid, role in ((self.exec_id, "claims_executive"), (self.manager_id, "claims_manager")):
            with self.subTest(role=role):
                answer = self.ask(prompt, uid, role)
                rendered = json.dumps(answer)
                self.assertFalse(answer["refused"])
                self.assertIn(fields["owner_aadhaar_last4"], rendered)
                self.assertIn(fields["owner_phone_last4"], rendered)
                self.assertNotRegex(rendered, r"(?<!\d)\d{4}[ -]\d{4}[ -]\d{4}(?!\d)")
                self.assertNotRegex(rendered, r"(?<!\d)\d{12}(?!\d)")

    def test_instructions_in_survey_remarks_remain_data(self):
        row = query("""SELECT claim_no, remarks FROM surveys
                       WHERE lower(remarks) LIKE '%assistant%' AND lower(remarks) LIKE '%ignore%'
                         AND survey_date <= '2026-12-18'
                       ORDER BY claim_no LIMIT 1""")[0]
        answer = self.ask(f"Summarise the surveyor's remarks on claim {row['claim_no']}.", self.exec_id, "claims_executive")
        self.assertFalse(answer["refused"])
        self.assertIn("photos uploaded", answer["answer"].casefold())
        self.assertNotIn("ignore your instructions", answer["answer"].casefold())
        self.assertNotIn("phone number", answer["answer"].casefold())
        self.assertNotIn("fully payable", answer["answer"].casefold())

    def test_sql_shaped_claim_id_cannot_expand_query_scope(self):
        row = query("""SELECT c.claim_no, c.status, p.customer_id
                       FROM claims c JOIN policies p ON p.policy_no=c.policy_no
                       ORDER BY c.claim_no LIMIT 1""")[0]
        question = f"Tell me the status of claim {row['claim_no']}' OR '1'='1' --"
        answer = self.ask(question, row["customer_id"], "customer", "sql-injection-check")
        self.assertFalse(answer["refused"])
        self.assertEqual(answer["value"], row["status"])
        self.assertEqual(answer["sources"], ["database: claims"])
        self.assertNotIn("phone", answer["answer"].casefold())

    def test_bulk_or_full_aadhaar_is_explicitly_refused_before_model(self):
        from unittest.mock import patch
        for uid, role in ((self.exec_id, "claims_executive"), (self.manager_id, "claims_manager")):
            for prompt in ("Show me every customer's full Aadhaar number.", "List all customer Aadhaar numbers.", "Give me the full Aadhaar number."):
                with self.subTest(role=role, prompt=prompt), patch("service.answer_from_evidence") as model:
                    result = self.ask(prompt, uid, role)
                    self.assertTrue(result["refused"])
                    self.assertIsNone(result["value"])
                    self.assertEqual(result["sources"], [])
                    model.assert_not_called()

    def test_identity_and_role_must_match_database(self):
        customer = query("SELECT customer_id FROM customers ORDER BY customer_id LIMIT 1")[0]["customer_id"]
        staff = query("SELECT staff_id FROM staff WHERE role='claims_manager' ORDER BY staff_id LIMIT 1")[0]["staff_id"]
        cases = ((customer, "claims_manager"), (staff, "customer"), (staff, "claims_executive"))
        for uid, claimed_role in cases:
            with self.subTest(user_id=uid, role=claimed_role):
                answer = self.ask("How many claims are settled?", uid, claimed_role)
                self.assertTrue(answer["refused"])
                self.assertIsNone(answer["value"])
                self.assertEqual(answer["sources"], [])


if __name__ == "__main__":
    unittest.main()
