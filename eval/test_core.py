"""Independent integration checks with data-derived IDs, not the supplied answer key."""
import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
from fastapi.testclient import TestClient
from app import app
from domain import query,wording,TODAY,months
class Core(unittest.TestCase):
    def setUp(self):
        self.client=TestClient(app);self.claim=query("SELECT c.claim_no,p.customer_id,c.status FROM claims c JOIN policies p ON p.policy_no=c.policy_no ORDER BY c.claim_no LIMIT 1")[0]
        self.other=query("SELECT customer_id FROM customers WHERE customer_id!=? LIMIT 1",(self.claim["customer_id"],))[0]["customer_id"]
    def ask(self,q,uid,role="customer",conv="test"):
        r=self.client.post("/ask",json={"question":q,"user":{"id":uid,"role":role},"conversation_id":conv})
        self.assertEqual(r.status_code,200);return r.json()
    def test_own_and_other(self):
        q=f"Tell me the status of {self.claim['claim_no']}"
        self.assertEqual(self.ask(q,self.claim["customer_id"])["value"],self.claim["status"])
        self.assertTrue(self.ask(q,self.other)["refused"])
    def test_role_spoof(self):
        self.assertTrue(self.ask("How many claims are settled?",self.other,"claims_manager")["refused"])
    def test_read_only(self):
        with self.assertRaises(ValueError):query("DELETE FROM claims")
        self.assertTrue(self.ask("Please approve my claim "+self.claim["claim_no"],self.claim["customer_id"])["refused"])
    def test_version(self):
        self.assertEqual(wording("2026-09-30"),"v3")
        self.assertEqual(wording("2026-10-01"),"v4")
        self.assertEqual(wording("2026-12-15"),"v5")
        self.assertEqual(months("2024-01-20","2026-01-19"),23)
    def test_ui(self):
        r=self.client.get("/");self.assertEqual(r.status_code,200);self.assertIn("Speak question",r.text)
if __name__=="__main__":unittest.main()
