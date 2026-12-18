"""Provider-chain and fail-closed tests using mocked HTTP responses."""
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import httpx
import model


class Chunk:
    source = "01_Policy_Wording_Private_Car_v4.pdf, clause C2"
    text = "Own-damage claims must be intimated within 48 hours."


def completion(content):
    return httpx.Response(200, json={"choices": [{"message": {"content": content}}]}, request=httpx.Request("POST", "https://mock.invalid/chat/completions"))


class ModelResilience(unittest.TestCase):
    question = "How soon must an own-damage claim be reported?"
    expected = {"answer": "Within 48 hours.", "value": "48 hours", "sources": [Chunk.source], "refused": False}

    def run_chain(self, responses, chain=None, deadline=None, now=None):
        env = chain or "https://first.invalid/v1|first-model|NONE,https://second.invalid/v1|second-model|NONE"
        with patch.dict("os.environ", {"LLM_CHAIN": env}, clear=False), \
             patch("local_model.local_answer", return_value=None), \
             patch("model.httpx.post", side_effect=responses) as post:
            if now is None:
                result = model.answer_from_evidence(self.question, [Chunk()], deadline or model.time.monotonic() + 30)
            else:
                with patch("model.time.monotonic", return_value=now):
                    result = model.answer_from_evidence(self.question, [Chunk()], deadline or now + 30)
        return result, post

    def test_http_429_uses_next_configured_provider(self):
        rate_limited = httpx.Response(429, request=httpx.Request("POST", "https://first.invalid/v1/chat/completions"))
        answer, post = self.run_chain([rate_limited, completion(json.dumps(self.expected))])
        self.assertEqual(answer, self.expected)
        self.assertEqual(post.call_count, 2)

    def test_malformed_output_uses_next_provider_and_preserves_schema(self):
        answer, post = self.run_chain([completion("not JSON"), completion(json.dumps(self.expected))])
        self.assertEqual(answer, self.expected)
        self.assertEqual(post.call_count, 2)

    def test_null_content_uses_next_provider_without_crashing(self):
        empty = httpx.Response(200, json={"choices": [{"message": {"content": None}}]}, request=httpx.Request("POST", "https://mock.invalid/chat/completions"))
        answer, post = self.run_chain([empty, completion(json.dumps(self.expected))])
        self.assertEqual(answer, self.expected)
        self.assertEqual(post.call_count, 2)

    def test_null_content_from_all_providers_fails_closed(self):
        empty = httpx.Response(200, json={"choices": [{"message": {"content": None}}]}, request=httpx.Request("POST", "https://mock.invalid/chat/completions"))
        answer, post = self.run_chain([empty, empty])
        self.assertIsNone(answer)
        self.assertEqual(post.call_count, 2)

    def test_raw_not_found_sentinel_uses_application_fallback(self):
        sentinel = {"answer": "not_found", "value": "not_found", "sources": [], "refused": False}
        answer, post = self.run_chain([completion(json.dumps(sentinel))], chain="https://first.invalid/v1|first-model|NONE")
        self.assertIsNone(answer)
        self.assertEqual(post.call_count, 1)

    def test_provider_cannot_return_uncited_source(self):
        invalid = dict(self.expected, sources=["invented.pdf, clause X99"])
        answer, post = self.run_chain([completion(json.dumps(invalid)), completion(json.dumps(self.expected))])
        self.assertEqual(answer, self.expected)
        self.assertEqual(post.call_count, 2)

    def test_evidence_id_is_resolved_to_original_citation(self):
        answer, post = self.run_chain([completion(json.dumps(dict(self.expected, sources=["E1"])))])
        self.assertEqual(answer, self.expected)
        prompt = json.loads(post.call_args.kwargs["json"]["messages"][1]["content"])
        self.assertEqual(prompt["evidence"][0]["id"], "E1")

    def test_nemotron_uses_low_reasoning_and_larger_completion_budget(self):
        chain = "https://openrouter.ai/api/v1|nvidia/nemotron-3-ultra-550b-a55b:free|NONE"
        answer, post = self.run_chain([completion(json.dumps(dict(self.expected, sources=["E1"])))], chain=chain)
        self.assertEqual(answer, self.expected)
        request = post.call_args.kwargs["json"]
        self.assertEqual(request["reasoning"], {"effort": "low", "exclude": True})
        self.assertEqual(request["max_tokens"], 2000)

    def test_abstention_and_invalid_types_are_not_labeled_answers(self):
        chain = "https://first.invalid/v1|first-model|NONE"
        for invalid in (dict(self.expected, value="not_found"), dict(self.expected, answer=" "), dict(self.expected, sources=["E99"]), dict(self.expected, refused="false"), dict(self.expected, value={"bad":1})):
            with self.subTest(invalid=invalid):
                answer, _ = self.run_chain([completion(json.dumps(invalid))], chain=chain)
                self.assertIsNone(answer)

    def test_empty_chain_and_exhausted_deadline_fail_closed(self):
        with patch.dict("os.environ", {"LLM_CHAIN": ""}, clear=False), patch("local_model.local_answer", return_value=None), patch("model.httpx.post") as post:
            self.assertIsNone(model.answer_from_evidence(self.question, [Chunk()], model.time.monotonic() + 30))
            post.assert_not_called()
        with patch.dict("os.environ", {"LLM_CHAIN": "https://first.invalid/v1|first-model|NONE"}, clear=False), patch("local_model.local_answer", return_value=None), patch("model.time.monotonic", return_value=100), patch("model.httpx.post") as post:
            self.assertIsNone(model.answer_from_evidence(self.question, [Chunk()], 102))
            post.assert_not_called()

    def test_timeout_is_bounded_by_remaining_request_budget(self):
        with patch.dict("os.environ", {"LLM_CHAIN": "https://first.invalid/v1|first-model|NONE"}, clear=False), \
             patch("local_model.local_answer", return_value=None), \
             patch("model.time.monotonic", return_value=100), \
             patch("model.httpx.post", return_value=completion(json.dumps(self.expected))) as post:
            answer = model.answer_from_evidence(self.question, [Chunk()], 110)
        self.assertEqual(answer, self.expected)
        self.assertEqual(post.call_args.kwargs["timeout"], 9)


if __name__ == "__main__":
    unittest.main()
