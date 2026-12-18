"""The UI can identify LLM responses without changing the /ask JSON contract."""
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import service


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


if __name__ == "__main__":
    unittest.main()
