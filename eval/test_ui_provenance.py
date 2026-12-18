"""The UI can identify LLM responses without changing the /ask JSON contract."""
import sys
import json
import httpx
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import service
from fastapi.testclient import TestClient
from app import app
from domain import query


class UIProvenance(unittest.TestCase):
    def setUp(self):
        self.request = SimpleNamespace(user=SimpleNamespace(id="demo", role="customer"))
        self.response = SimpleNamespace(headers={})

    def test_llm_origin_is_sent_in_header_but_removed_from_json(self):
        output = {"answer": "A model answer.", "value": "x", "sources": ["policy.pdf, clause A"], "refused": False, "_answer_origin": "llm"}
        with patch.object(service, "identity"), patch.object(service, "route", return_value=output):
            result = service.handle(self.request, self.response)
        self.assertEqual(self.response.headers["X-Answer-Origin"], "llm")
        self.assertEqual(set(result), {"answer", "value", "sources", "refused"})

    def test_system_origin_is_default(self):
        output = {"answer": "A deterministic answer.", "value": "x", "sources": ["database: claims"], "refused": False}
        with patch.object(service, "identity"), patch.object(service, "route", return_value=output):
            result = service.handle(self.request, self.response)
        self.assertEqual(self.response.headers["X-Answer-Origin"], "system")
        self.assertEqual(set(result), {"answer", "value", "sources", "refused"})

    def test_actual_ask_route_provider_answer_and_provenance(self):
        staff = query("SELECT staff_id FROM staff WHERE role='claims_executive' LIMIT 1")[0]["staff_id"]
        body = {"question":"How soon must a grievance be acknowledged?", "user":{"id":staff,"role":"claims_executive"}}
        def complete(url, **kwargs):
            evidence=json.loads(kwargs["json"]["messages"][1]["content"])["evidence"]
            match=next(c for c in evidence if "Grievance_Redressal" in c["source"] and "2 working days" in c["text"])
            result=dict(answer="Within 2 working days (R2).",value="2 working days",sources=[match["id"]],refused=False)
            return httpx.Response(200,json={"choices":[{"message":{"content":json.dumps(result)}}]},request=httpx.Request("POST",url))
        with patch.dict("os.environ", {"LLM_CHAIN":"https://mock.invalid/v1|mock|NONE"}), patch("local_model.local_answer",return_value=None), patch("model.httpx.post",side_effect=complete) as post:
            r=TestClient(app).post("/ask",json=body)
            post.assert_called_once()
        self.assertEqual(r.status_code,200)
        self.assertEqual(r.headers["X-Answer-Origin"],"llm")
        self.assertEqual(set(r.json()),{"answer","value","sources","refused"})
        self.assertEqual(r.json()["value"],"2 working days")
        self.assertIn("Grievance_Redressal",r.json()["sources"][0])

    def test_actual_ask_route_abstention_is_system_origin(self):
        staff=query("SELECT staff_id FROM staff WHERE role='claims_executive' LIMIT 1")[0]["staff_id"]
        body={"question":"How soon must a grievance be acknowledged?", "user":{"id":staff,"role":"claims_executive"}}
        empty=httpx.Response(200,json={"choices":[{"message":{"content":None}}]},request=httpx.Request("POST","https://mock.invalid/v1/chat/completions"))
        with patch.dict("os.environ",{"LLM_CHAIN":"https://mock.invalid/v1|mock|NONE"}), patch("local_model.local_answer",return_value=None), patch("model.httpx.post",return_value=empty) as post:
            r=TestClient(app).post("/ask",json=body)
            post.assert_called_once()
        self.assertEqual(r.headers["X-Answer-Origin"],"system")
        self.assertEqual(r.json()["value"],"not_found")


if __name__ == "__main__":
    unittest.main()
