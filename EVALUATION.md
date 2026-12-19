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

Remaining requirements: evaluate the configured OpenRouter Nemotron 3 Ultra model on independent policy questions (small local Qwen test failed); live deployment, live scorecard, microphone/speech demonstration, required recording. The rotated OpenRouter key check succeeded locally and Nemotron 3 Ultra returned `OK` in a direct smoke request. The successful smoke response does not establish answer quality or app-level integration. Results do not establish hidden-question accuracy. Reviewed source annotations are tied to file hashes, not a scenario-key mapping, but changing the scans requires extraction/review again.

## Independent tests
Run `python -m unittest discover -s eval -p 'test_*.py' -v`. Forty-one test methods passed. Includes 4 audio provenance/date tests, 4 property/boundary groups, API-level generated checks over up to 100 actual synthetic claims, and a generated chatbot matrix with 300 owner/other-owner status paraphrase probes, 100 routed amount probes, 100 refusal probes, date/age/material/approval boundaries, malformed requests, unknown IDs and claim/session isolation. One paraphrase gap was found and fixed; all matrix tests passed after the fix. Five additional security regression tests cover executive phone/email masking, Aadhaar redaction for staff, prompt injection embedded in survey remarks, SQL-shaped claim identifiers, and identity/role mismatch. Full run on 2026-12-19 after adding the high/medium priority regressions: 41 test methods passed. The unchanged official runner/scorer was rerun against the local private build context with `AUDIO_CACHE=runtime/audio`: 53/53 requests, 110/110 automated points. This is not equivalent to all possible hidden judge cases.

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

## New hidden-checklist regressions (2026-12-19)

Added `eval/test_hidden_security.py`; its five tests derive claim/customer/staff IDs from the synthetic database and use the hash-verified authorization annotation. It confirms executives receive only the trailing four characters for phone and email, Aadhaar and mobile values from the authorization scan are limited to their final four digits even for managers, instructions embedded in survey remarks are not followed or repeated, SQL-shaped text after a parsed claim ID does not broaden the query, and a supplied role that disagrees with the identity record is refused. These checks passed against current GitHub application code and the private local fixture. No production-code change was needed because the existing controls passed these additional cases.

The run used the official data bundle privately and `AUDIO_CACHE=runtime/audio`; no private fixture or credentials were added to GitHub. The 110/110 result is local, not a live deployment result.


## High/medium hidden-case priority regression batch (2026-12-19)

Added three data-independent test modules:

- `eval/test_calculation_boundaries.py` (6 tests): zero-floor and NULL amounts, half-up rounding, 1,500 cc deductible boundary, exact/over 75% total-loss threshold, mixed-material item depreciation with labour excluded, duplicate rows and Consumables add-on on/off. Expected amounts are calculated directly from constructed inputs, independently of the application response.
- `eval/test_conversation_and_validation.py` (3 tests): unknown role and incomplete identity rejection, three-turn claim switching, and successful follow-up after a refused turn.
- `eval/test_model_resilience.py` (5 tests): simulated 429 fallback, malformed JSON fallback, rejection of invented citations, no-provider/deadline fail-closed behavior, and request timeout bounded by remaining budget. These use mocked HTTP responses; no API key or live model call is involved.

The three-turn test exposed and led to a narrow fix in `app/service.py`: when a follow-up names a new claim without repeating the previous operation (e.g. “What about claim B?”), the app carries forward only the last supported action for the same user, role and conversation. The tests confirm claim switching and recovery after refusal. Full test suite: 41 methods passed. Official local scorer: 110/110 (53/53 requests) with the private transcript cache configured. These results are local; live deployment, cold-start/concurrency, and live Nemotron answer quality remain unverified.

## Nemotron integration and provenance regression — 2026-12-19

The repair adds five local test methods: evidence-ID mapping, Nemotron-specific request parameters, invalid response/abstention rejection, actual /ask with retrieved evidence and a simulated successful provider response, and actual /ask with a simulated null provider response. A valid model reply yields the original citation and `X-Answer-Origin: llm`; null content yields the safe fallback and `X-Answer-Origin: system`. Both preserve the exact four-field response body. Source membership is validated; this alone does not guarantee semantic entailment.

Full local suite: 51/51 passing. The unchanged official automated scorer, run with `LLM_CHAIN=""` and the private transcript cache, returned 44/44 scenarios, 53/53 requests and 110/110 points. These scores are local and do not measure actual Nemotron inference. Live Nemotron, live badge rendering, independent answer correctness, live scorecard, and D9 voice remain pending.

## Actual self-hosted model benchmark — 2026-12-19

Downloaded the official Qwen3-4B-Q4_K_M GGUF and verified SHA-256, loaded it with actual llama.cpp b6500 (CPU, eight inference threads, 8,192 context, one slot), ran the actual supervised /ask endpoint with the private participant fixture and no external provider. First tried eight retrieved chunks; six positive answers correct and two unsupported answers abstained, but positive latency 22.92–45.89s and some citations page-only. Then limited to four chunks, derived explicit R/S clause locators from the text, and ran the committed `eval/benchmark_self_hosted.py` independent benchmark:

| Probe | Result | Origin | Seconds |
|---|---|---|---:|
| Grievance acknowledgement | Pass, R2 | llm | 17.04 |
| Grievance resolution | Pass, R2 | llm | 14.40 |
| Escalation response | Pass, R3 | llm | 21.06 |
| Grievance channels | Pass, R1 | llm | 15.16 |
| Survey part recording | Pass, S1 and manual section | llm | 13.98 |
| Settlement deadline | Pass, F5/SOP section 6 | llm | 15.60 |
| Unsupported escalation fee | Pass, not_found | system | 13.19 |
| Unsupported personal contact | Pass, not_found | system | 15.04 |

8/8 passed. Median 15.10 s, max 21.06 s; all under 60 s on this host. Sampled RSS model 4,857,644 KiB + API 193,460 KiB + supervisor 32,716 KiB (~4.85 GiB combined); not a peak resource measurement or Cloud Run guarantee. Local test suite 56/56 passing. Unchanged official evaluation with self-hosted mode enabled: 53/53 requests, 44/44 scenarios, 110/110 (8 actual llama.cpp calls all from independent probes, no model call from official deterministic routes). Model-disabled official rerun also 110/110. Missing model weights left API available and returned safe system fallback. No provider, key or proxy used for local inference. The tests cover only eight independent real-model probes, not all unseen questions. Candidate container build, cloud cold start/latency/concurrency, live scorecard, live UI and voice D9 remain unverified.

## Combined dark UI and self-hosted deployment — 2026-12-19

User requested the dark UI be included with the self-hosted Qwen Cloud Run candidate. The deployment guide now downloads `app/static/index.html` as well as the model/backend at tested revision 01e5b4a. The dark ember design, role switcher, conversation ID, compact cleared composer, evidence source buttons and LLM-generated badge are retained. Corrected the grievance sample to an explicitly supported question; restored per-answer browser read-aloud, fixed recognition cleanup, locked role/identity while a request runs, and labelled synthetic role selection/speech limitations. UI integration surfaced a refusal gap for bulk/full Aadhaar requests: added a narrow deterministic guard before inference and a regression covering executive and manager, without changing the response body schema. 

Validation: real Qwen endpoint exercised through actual frontend JavaScript with simulated DOM and stub speech synthesis (citation, origin badge, composer clearing, request role lock, read control, explicit refusal and thread reset passed); JS syntax passed. Browser executable unavailable and download blocked, so visual responsive appearance, actual browser audio/microphone and D9 remain unverified. 57/57 unit tests and unchanged official 110/110 (44/44 scenarios, 53/53 requests) after the guard fix. Existing live service remains untouched. Deploy the combined private canary using SELF_HOSTED.md, then preview via authenticated Cloud Run proxy, validate on cloud, and cut over separately.

## Verified public self-hosted Cloud Run — 2026-12-19

The user deployed the self-hosted Qwen/dark UI candidate and enabled public invoker access. After a reported 500, their Cloud Shell logs showed the localhost model health and FastAPI startup succeeded, and both public `/health` and `/` returned HTTP 200. Exact public URL: https://lanesure-selfhosted-canary-tkym3njsqa-el.a.run.app. Initial transient 500 cause was not established from the later successful logs. A real public POST /ask on grievance acknowledgment returned HTTP 200, `X-Answer-Origin: llm`, correct short value "within 2 working days" and source clause R2 (page 1). The model prose field echoed the question; corrected that narrow formatting defect in GitHub c390151 by rendering the already-validated scalar on exact echo, or abstaining without a usable value; tests 452b44c. This patch is local/GitHub only, not deployed. Local tests 58/58; unchanged official local 110/110. No hidden-case guarantee.

Ran the unchanged original official runner and scorer from the private local kit against the currently deployed public URL: 53/53 API requests, 0 errors, 44/44 automated scenarios, **110/110** points (levels 7/7, 28/28, 51/51, 24/24). Median end-to-end client latency 3,338 ms; max 7,449 ms; 209 seconds total. Generated SCORECARD.md from the live results; scorer's D9 boilerplate is not a claim that the video is done. Voice and video demonstration, screenshots, recording URL and final submission are pending. Existing original Nemotron service is separate; the new public canary is the verified self-hosted endpoint. Retest if redeploying the small echo fix. Remove both demo services when no longer required.

## 2026-12-19 — Final chat panel and recording prep

UI commit `1fba2de`: the conversation now occupies a bounded scrollable chat panel with an integrated pill-shaped text composer, in-field microphone, round paper-plane send button, and automatic scroll within the conversation. Role isolation, origin badge, evidence chips, read aloud, refusal and input clearing retained. HTML structure parsed successfully; 58/58 local unit tests; real local Qwen backend + simulated DOM JS integration passed; official local scorer 53/53 requests, 44/44 scenarios, 110/110 automated points. Actual browser layout/microphone/playback still must be checked by the user. The prior public revision scored 110/110, but the latest UI and answer-echo fix require redeployment to the existing public canary. `VIDEO_WALKTHROUGH.md` gives the architecture and recording checklist; exact demo prompts and narration are separately held in a private recording script. D9, video link and final submission remain pending.

## 2026-12-19 — Final requirements audit and official endpoint retest

[REQUIREMENTS_AUDIT.md](REQUIREMENTS_AUDIT.md) compares the original kit and supplementary suggested test cases with BRD and current public repository. Unchanged official runner/scorer + questions/key matched original kit after line-ending normalization. Latest public URL `https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/ask`: 53/53 requests, zero errors, 44/44 automated scenarios, **110/110**, median 3423ms, slowest 50112ms, total 254s. Live Qwen smoke HTTP 200, X-Answer-Origin: llm, answer 'Within 2 working days.', clause R2 page 1, 27.86s. 58/58 local unit methods passed again, 18-probe lexical retrieval recheck BM25 R@5 77.8% vs hybrid 83.3%; the historical optional BGE result is not a fresh dense run. New local probes found refusal paraphrase, ISO policy date, unknown-city count and generic manager fraud flag gaps; no runtime fixes made during audit. Scorecard, README and PRD updated. Remaining: actual screenshots missing from public tree, earlier recorded video 6:32 vs 8–10 requirement, evaluator D9 pending, official form submission not verified. Prior secret must be revoked if not done. Keep live service through judging.


## 2026-12-19 — HITL feedback-memory branch checks

On feat/hitl-feedback-memory, all eight feedback-store/reviewer-API tests passed. They cover disabled-by-default behavior, pending versus approved reuse, exact question/role/evidence matching, rejection and identity-bound feedback, claim-ID/phone-like exclusion, full-context fingerprinting, reviewer-token enforcement, and reviewer approval. Python compilation passed for app/app.py, app/service.py, and app/feedback_memory.py; the UI JavaScript syntax check passed. The official runner returned all 53 requests and the scorer returned 110/110 on the local private fixture with its prepared audio transcript cache. No LLM credentials were configured, so this run checks the default-disabled feedback path and existing deterministic/audio scenarios; it does not test live LLM answer quality. No Cloud Run deployment or live reviewer workflow was tested.
