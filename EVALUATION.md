# Evaluation ledger

## Official local API evaluation
Actual official scorer runs, unchanged questions and scoring script. These are **local** not deployed measurements.

| Build | Score | Notes |
|---|---:|---|
| Initial deterministic API | 78/110 | 53/53 requests answered |
| Reviewed scan evidence + temporal overrides + scoped authorization | 106/110 | 43/44 scenarios; 53/53 requests |
| Optional ASR/dense adapters + voice UI | 106/110 | 43/44 scenarios; no regression with optional models disabled |
| Local Faster Whisper base.en, date extraction | 110/110 | 44/44 scenarios, 53/53 requests; median 3 ms |
| BGE ONNX enabled, local Qwen disabled | 110/110 | 44/44 scenarios, 53/53 requests; median 3 ms; cold index build 26.6s |

Level 1 7/7; level 2 28/28; level 3 51/51; level 4 24/24. E5 passed using offline ASR of the actual WAV, claim reference verification and year inferred from spoken weekday plus scenario date. Voice D9 not evaluated (4 possible points, live video required).

Remaining requirements: evaluate the configured OpenRouter free-model fallback chain on independent policy questions (small local Qwen test failed); live deployment, live scorecard, microphone/speech demonstration, required recording. The rotated OpenRouter key check succeeded locally and Nemotron 3 Ultra returned `OK` in a direct smoke request. Qwen3.8 returned HTTP 404, GLM-5.3 returned HTTP 429 and GLM-5.3-Flash returned HTTP 404. The successful smoke response does not establish answer quality or app-level integration. Results do not establish hidden-question accuracy. Reviewed source annotations are tied to file hashes, not a scenario-key mapping, but changing the scans requires extraction/review again.

## Independent tests
Run `python -m unittest discover -s eval -p 'test_*.py' -v`. Twenty-two test methods passed. Includes 4 audio provenance/date tests, 4 property/boundary groups, API-level generated checks over up to 100 actual synthetic claims, and a generated chatbot matrix with 300 owner/other-owner status paraphrase probes, 100 routed amount probes, 100 refusal probes, date/age/material/approval boundaries, malformed requests, unknown IDs and claim/session isolation. One paraphrase gap was found and fixed; all matrix tests passed after the fix. The official scorer was rerun: 110/110. This is not equivalent to all possible hidden judge cases.

## Retrieval: independent diagnostic benchmark (18 probes)

Command: `python eval/retrieval_benchmark.py`; set BGE_ONNX_DIR to a local BGE model directory and install optional ONNX dependencies to compare all three modes on the same queries. The benchmark matches file AND locator, not just a file or answer text. Each probe has one gold chunk. Prompts were written from independently inspected source clauses and rows, not the scorer key; this is a small diagnostic sample, not hidden judge performance. The index contains 519 chunks. For image probes the benchmark is an internal authorized-index test, not a public retrieval endpoint.

| Modality | n | BM25 R@1 / R@5 | BM25 + char TF-IDF R@1 / R@5 | + BGE dense R@1 / R@5 |
|---|---:|---:|---:|---:|
| Text PDF | 7 | 42.9% / 57.1% | 42.9% / 57.1% | 57.1% / 57.1% |
| Scanned PDF | 3 | 33.3% / 100% | 33.3% / 100% | 66.7% / 100% |
| Image | 2 | 0% / 100% | 0% / 100% | 0% / 100% |
| Spreadsheet | 3 | 0% / 66.7% | 0% / 100% | 0% / 100% |
| Word | 3 | 66.7% / 100% | 66.7% / 100% | 66.7% / 100% |
| **Overall** | **18** | **33.3% / 77.8%** | **33.3% / 83.3%** | **44.4% / 83.3%** |
| Median search latency, warmed index | | 1.00 ms | 2.10 ms | 13.64 ms |

Ablation: adding char-level retrieval improved R@5 by 5.6 percentage points (one additional spreadsheet probe); adding dense embeddings improved R@1 by 11.1 percentage points (two additional probes), with no top-5 gain over hybrid. Failures remain: exact PDF clause rank, image and spreadsheet rank-1. Don't overstate generalization. Dense first-request cold build took 26.6 s on the official run; local hash-keyed embedding cache implemented afterward to avoid repeated recomputation. The deployed baseline may omit optional BGE.

Audio is intentionally excluded from general retrieval. The separately authorized claim-scoped lookup matched the one supplied recording (1/1 at first retrieved record, also 1/1 within five); a mismatched reference and changes to source hash reject in independent tests. This is a different measurement from generic search and is not pooled with the 18 probes.

## Local model smoke test
Qwen2.5-0.5B-Instruct CT2 INT8 ran fully offline on CPU without API keys. On three independent policy questions it selected two wrong clauses and abstained once. A second relevance-check prompt did not fix those failures. The model adapter therefore remains opt-in, not a proven answer writer. Keep deterministic routes and no-model fallback for the 110-point baseline. Do not conflate successful inference with accurate answers.