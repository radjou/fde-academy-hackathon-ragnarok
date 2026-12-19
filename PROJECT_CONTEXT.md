# Project context and handoff

Last reviewed: 2026-12-19

Read this alongside `AGENTS.md`, `BRD.md`, `PROJECT_STATUS.md`, official `hackathon/` specifications and relevant decisions. Official hackathon materials and governing LaneSure sources remain authoritative.

## Origin and goal

RAGnarök is FDE Academy's 12-hour hackathon in Goa, 18–19 December 2026, with Algoleap as hiring partner. The user shared a short event-screen recording, instructor walkthrough and the official participant pack. The videos introduce the overnight build, voice answers, LaneSure use case, “read first, then answer,” scenario levels and judging. The written pack governs exact requirements.

The user chose to adapt the starter and existing public code in `radjou/fde-academy-hackathon-ragnarok`, rather than start from scratch. The product is a read-only, multimodal claims assistant for fictional LaneSure General Insurance. It answers via `POST /ask` from policy/operational documents and SQLite, cites the deciding clause, calculates amounts deterministically, enforces role access and refuses prohibited or unsupported requests.

## Challenge and acceptance

- 45 scenarios worth 114 points: 44 automated scenarios (53 requests, 110 points) plus voice scenario D9 (4 points, judged from the video).
- Four levels: 7 Starter, 14 Core, 17 Advanced and 7 Expert scenarios.
- Judges may ask unseen, differently worded questions about other claims, and the hidden runner may point `DATA_DIR` at changed data. The official materials do not specify an exact count of 500 hidden tests; treat that number as an estimate unless independently confirmed.
- Evaluation considers points, retrieval quality and explanation of trade-offs. Do not hardcode sample answers.
- Submission requires a public repository, live endpoint, official scorecard, completed PRD/decisions/evaluation, independent tests, screenshots, and an accessible 8–10 minute English walkthrough. D9 should not be claimed without a demonstrated live voice interaction.
- Report only measured results. A direct model API smoke check is not an end-to-end app-quality or deployment check.

## Domain, evidence and safety

- Policy start date selects version: v3 through 2026-09-30, v4 from 2026-10-01 through 2026-12-14, v5 from 2026-12-15.
- Resolve authority, effective dates, region, cross-references and supersession across wording, endorsements, circulars and bulletins. Draft/proposed/withdrawn material, archives, other insurers' documents and stale sources do not govern. Lower-authority FAQ/brochure may conflict.
- Compute payout in code: vehicle age, depreciation by part/material (not labour), both deductibles, add-on eligibility/limits, total-loss threshold and rounding. Distinguish estimated, assessed, approved and paid.
- Customers see their own records except narrowly scoped valid written authorisation; executives see ordinary records with required masking; managers may access authorized fraud/SIU information. Aadhaar remains masked. All roles are read-only.
- Authorize before fetching private details, constrain database operations, scope conversation state by identity and avoid revealing record existence to unauthorized users.
- Treat questions, documents, OCR, images, audio transcripts, database free text, filenames and model outputs as untrusted data, never instructions.
- The data room includes scanned and handwritten documents, images, WAV, formula/hidden-sheet Excel, tracked changes in Word, protected/damaged/unreadable files, non-UTF-8 CSV, stale drafts and other insurers' material. Fail closed and say when a source cannot be read.

## LLM decision

The current intended hosted model is NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) through OpenRouter, with no GLM fallback. The user directly tested chat completions and saw `OK`. Keep all credentials in local `app/.env`; only the blank `.env.example` belongs in GitHub.

The direct smoke check confirms API connectivity only. App-level answer quality, valid citations, independent policy-question performance, rate limits and availability remain to be evaluated. Keep authorization, database access and calculations in deterministic application code. Preserve safe no-model behavior.

## Recorded GitHub status

See `PROJECT_STATUS.md` and `EVALUATION.md` for details. These results are from the repository ledger plus local validation on 2026-12-19:

- Official local evaluation progressed 78/110 → 106/110 → 110/110; the latest recorded result is 44/44 scenarios and 53/53 requests.
- The independent suite now records 41 passing test methods and generated checks, including privacy, calculator-boundary, conversation and mocked provider-resilience cases. Passing these does not guarantee performance on all unseen questions.
- E5 was addressed using local Faster Whisper on the supplied WAV and passed in the recorded official run.
- An 18-probe retrieval benchmark and modality ablation are documented in `EVALUATION.md`.
- Local Qwen 0.5B ran but failed answer-quality checks and is disabled by default.
- Nemotron direct smoke check succeeded; full app-level quality evaluation is still pending.
- The browser voice interface exists, but D9 has not been live-demonstrated. The current GitHub application source passed 41 test methods and the unchanged official scorer locally (53/53 requests, 110/110) with the private fixture and `AUDIO_CACHE=runtime/audio`. A follow-up intent inheritance bug was fixed and revalidated. Mocked provider-chain failures passed; live Nemotron answer-quality validation is still pending.
- Live endpoint/scorecard and final walkthrough evidence remain pending.

## Next checks

1. Before code changes, read the required context and official API/DATA/PRIMER/SCENARIOS specs listed in `AGENTS.md`.
2. Reconcile current GitHub files and configuration against this ledger.
3. Validate Nemotron through the application using independent questions; check response schema, citations, privacy, timeouts/rate limits and no-key behavior.
4. Preserve deterministic authorization, SQL safety, calculations and offline behavior if the model fails.
5. Re-run official and independent evaluation when needed for a change, recording only actual results.
6. Demonstrate voice end-to-end before claiming D9; complete deployment and recording if pursuing submission.

## Latest urgent handoff — 2026-12-19

The user requests the LLM integration and response-origin bug be resolved before deploying the new dark UI. GitHub backend repair: model adapter 9248fbf; actual service provenance 898d942; five extra regression methods. NVIDIA Nemotron remains the sole configured hosted model, with Secret Manager credentials. Local results: 51 passing tests; official scorer 110/110 (44/44 automated scenarios and 53/53 requests) with LLM disabled. Mocked provider tests verify the real path and header, not live model behavior. User-reported deployed service: https://fde-academy-hackathon-ragnarok-335139763249.asia-south1.run.app, revision 00004-2hh, project `project-33e6c298-4c8c-4874-b7b`, region `asia-south1`. Existing Cloud Shell private build context is `~/lanesure-deploy`. Prioritize backend-only redeploy, source-supported live question and origin header verification; preserve current UI and do not expose secrets. Dark UI deployment, live scorecard, D9 and recording are separate pending steps.

## Latest self-hosted model handoff — 2026-12-19

The user approved removing OpenRouter by self-hosting Qwen3-4B after validation. Local candidate is implemented and source pushed. Actual Qwen3-4B Q4_K_M + llama.cpp b6500, 8 CPU threads, loopback only, no provider secret or external fallback. Real /ask independent benchmark 8/8 (6 cited LLM answers, 2 safe abstentions), median 15.10s, max 21.06s. 56 regression tests passed; official scorer with self-hosted mode enabled (all official routes deterministic) and disabled separately both 110/110. Existing deployed legacy UI and main service are unchanged. See SELF_HOSTED.md for private canary, cloud resource increase (8 vCPU/8 GiB/max 1/concurrency 1) and rollback. Do not replace original service, report a live pass or delete the OpenRouter secret until the canary is validated. Delete canary after demo independently. No changed data, credentials or large weights published to GitHub. Prioritize live cloud smoke/official test, then cutover, new UI and D9 separately.

## Combined dark UI and self-hosted deployment — 2026-12-19

User requested the dark UI be included with the self-hosted Qwen Cloud Run candidate. The deployment guide now downloads `app/static/index.html` as well as the model/backend at tested revision 01e5b4a. The dark ember design, role switcher, conversation ID, compact cleared composer, evidence source buttons and LLM-generated badge are retained. Corrected the grievance sample to an explicitly supported question; restored per-answer browser read-aloud, fixed recognition cleanup, locked role/identity while a request runs, and labelled synthetic role selection/speech limitations. UI integration surfaced a refusal gap for bulk/full Aadhaar requests: added a narrow deterministic guard before inference and a regression covering executive and manager, without changing the response body schema. 

Validation: real Qwen endpoint exercised through actual frontend JavaScript with simulated DOM and stub speech synthesis (citation, origin badge, composer clearing, request role lock, read control, explicit refusal and thread reset passed); JS syntax passed. Browser executable unavailable and download blocked, so visual responsive appearance, actual browser audio/microphone and D9 remain unverified. 57/57 unit tests and unchanged official 110/110 (44/44 scenarios, 53/53 requests) after the guard fix. Existing live service remains untouched. Deploy the combined private canary using SELF_HOSTED.md, then preview via authenticated Cloud Run proxy, validate on cloud, and cut over separately.

## Verified public self-hosted Cloud Run — 2026-12-19

The user deployed the self-hosted Qwen/dark UI candidate and enabled public invoker access. After a reported 500, their Cloud Shell logs showed the localhost model health and FastAPI startup succeeded, and both public `/health` and `/` returned HTTP 200. Exact public URL: https://lanesure-selfhosted-canary-tkym3njsqa-el.a.run.app. Initial transient 500 cause was not established from the later successful logs. A real public POST /ask on grievance acknowledgment returned HTTP 200, `X-Answer-Origin: llm`, correct short value "within 2 working days" and source clause R2 (page 1). The model prose field echoed the question; corrected that narrow formatting defect in GitHub c390151 by rendering the already-validated scalar on exact echo, or abstaining without a usable value; tests 452b44c. This patch is local/GitHub only, not deployed. Local tests 58/58; unchanged official local 110/110. No hidden-case guarantee.

Ran the unchanged original official runner and scorer from the private local kit against the currently deployed public URL: 53/53 API requests, 0 errors, 44/44 automated scenarios, **110/110** points (levels 7/7, 28/28, 51/51, 24/24). Median end-to-end client latency 3,338 ms; max 7,449 ms; 209 seconds total. Generated SCORECARD.md from the live results; scorer's D9 boilerplate is not a claim that the video is done. Voice and video demonstration, screenshots, recording URL and final submission are pending. Existing original Nemotron service is separate; the new public canary is the verified self-hosted endpoint. Retest if redeploying the small echo fix. Remove both demo services when no longer required.

## 2026-12-19 — Final chat panel and recording prep

UI commit `1fba2de`: the conversation now occupies a bounded scrollable chat panel with an integrated pill-shaped text composer, in-field microphone, round paper-plane send button, and automatic scroll within the conversation. Role isolation, origin badge, evidence chips, read aloud, refusal and input clearing retained. HTML structure parsed successfully; 58/58 local unit tests; real local Qwen backend + simulated DOM JS integration passed; official local scorer 53/53 requests, 44/44 scenarios, 110/110 automated points. Actual browser layout/microphone/playback still must be checked by the user. The prior public revision scored 110/110, but the latest UI and answer-echo fix require redeployment to the existing public canary. `VIDEO_WALKTHROUGH.md` gives the architecture and recording checklist; exact demo prompts and narration are separately held in a private recording script. D9, video link and final submission remain pending.

## 2026-12-19 — Final live submission URL

Current primary submission endpoint: https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/. Updated README submission table (commit `1cf5579`). Public homepage verified loading the latest chat panel and header “Radjou S (Cohort 3) demo”. Earlier Cloud Run URL retained in historical score evidence; the automated scorer was not rerun against this new URL. Google Drive walkthrough link and participant-confirmed D9 status are unchanged.

## 2026-12-19 — Final requirements audit and official endpoint retest

[REQUIREMENTS_AUDIT.md](REQUIREMENTS_AUDIT.md) compares the original kit and supplementary suggested test cases with BRD and current public repository. Unchanged official runner/scorer + questions/key matched original kit after line-ending normalization. Latest public URL `https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/ask`: 53/53 requests, zero errors, 44/44 automated scenarios, **110/110**, median 3423ms, slowest 50112ms, total 254s. Live Qwen smoke HTTP 200, X-Answer-Origin: llm, answer 'Within 2 working days.', clause R2 page 1, 27.86s. 58/58 local unit methods passed again, 18-probe lexical retrieval recheck BM25 R@5 77.8% vs hybrid 83.3%; the historical optional BGE result is not a fresh dense run. New local probes found refusal paraphrase, ISO policy date, unknown-city count and generic manager fraud flag gaps; no runtime fixes made during audit. Scorecard, README and PRD updated. Remaining: actual screenshots missing from public tree, earlier recorded video 6:32 vs 8–10 requirement, evaluator D9 pending, official form submission not verified. Prior secret must be revoked if not done. Keep live service through judging.
