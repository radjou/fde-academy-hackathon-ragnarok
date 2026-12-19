# Project status — live ledger


## Verified public self-hosted Cloud Run — 2026-12-19

The user deployed the self-hosted Qwen/dark UI candidate and enabled public invoker access. After a reported 500, their Cloud Shell logs showed the localhost model health and FastAPI startup succeeded, and both public `/health` and `/` returned HTTP 200. Exact public URL: https://lanesure-selfhosted-canary-tkym3njsqa-el.a.run.app. Initial transient 500 cause was not established from the later successful logs. A real public POST /ask on grievance acknowledgment returned HTTP 200, `X-Answer-Origin: llm`, correct short value "within 2 working days" and source clause R2 (page 1). The model prose field echoed the question; corrected that narrow formatting defect in GitHub c390151 by rendering the already-validated scalar on exact echo, or abstaining without a usable value; tests 452b44c. This patch is local/GitHub only, not deployed. Local tests 58/58; unchanged official local 110/110. No hidden-case guarantee.

Ran the unchanged original official runner and scorer from the private local kit against the currently deployed public URL: 53/53 API requests, 0 errors, 44/44 automated scenarios, **110/110** points (levels 7/7, 28/28, 51/51, 24/24). Median end-to-end client latency 3,338 ms; max 7,449 ms; 209 seconds total. Generated SCORECARD.md from the live results; scorer's D9 boilerplate is not a claim that the video is done. Voice and video demonstration, screenshots, recording URL and final submission are pending. Existing original Nemotron service is separate; the new public canary is the verified self-hosted endpoint. Retest if redeploying the small echo fix. Remove both demo services when no longer required.


## Combined dark UI and self-hosted deployment — 2026-12-19

User requested the dark UI be included with the self-hosted Qwen Cloud Run candidate. The deployment guide now downloads `app/static/index.html` as well as the model/backend at tested revision 01e5b4a. The dark ember design, role switcher, conversation ID, compact cleared composer, evidence source buttons and LLM-generated badge are retained. Corrected the grievance sample to an explicitly supported question; restored per-answer browser read-aloud, fixed recognition cleanup, locked role/identity while a request runs, and labelled synthetic role selection/speech limitations. UI integration surfaced a refusal gap for bulk/full Aadhaar requests: added a narrow deterministic guard before inference and a regression covering executive and manager, without changing the response body schema. 

Validation: real Qwen endpoint exercised through actual frontend JavaScript with simulated DOM and stub speech synthesis (citation, origin badge, composer clearing, request role lock, read control, explicit refusal and thread reset passed); JS syntax passed. Browser executable unavailable and download blocked, so visual responsive appearance, actual browser audio/microphone and D9 remain unverified. 57/57 unit tests and unchanged official 110/110 (44/44 scenarios, 53/53 requests) after the guard fix. Existing live service remains untouched. Deploy the combined private canary using SELF_HOSTED.md, then preview via authenticated Cloud Run proxy, validate on cloud, and cut over separately.

## Self-hosted Qwen3-4B candidate — 2026-12-19

User approved replacing OpenRouter after validation. Implemented `SELF_HOSTED_LLM=1` in `app/model.py` with a fixed private llama.cpp loopback endpoint, no API key, no hosted fallback or proxy, structured JSON and original evidence mapping. New `app/run_self_hosted.py` supervises local inference and the normal API; the deterministic service stays available if the model cannot start or exits. `Dockerfile.selfhosted` downloads pinned/checksummed Qwen3-4B Q4_K_M (2.497 GB) and llama.cpp b6500. Default Dockerfile and deployed service are unchanged pending cloud canary. Code and reproducible benchmark are in GitHub at c24c9cb; exact R/S clauses are derived from page text.

- Actual local Qwen inference through /ask, 8 CPU threads: 8/8 independent probes passed (6 grounded LLM answers with required clause/section and origin header, 2 unsupported prompts safely abstained with system origin). Median 15.10s; max 21.06s. Combined sampled process RSS about 4.85 GiB (model + API + supervisor, not peak/container limit). Initial eight-chunk trial passed answer content but was slower (22.92–45.89s for positives), with page-only citations for grievance/surveyor; four-chunk context and explicit clause splitting fixed this.
- Local regression suite 56/56; unchanged official scorer with self-hosted mode enabled 53/53 requests, 44/44 scenarios and 110/110. Logs show 8 model calls for 8 independent probes; official requests used deterministic paths. Separately official scorer with model disabled also returned 110/110. Missing-weight smoke test left /health available and returned safe system fallback. No Docker/cloud build, live cloud score, concurrency load, voice D9 or new UI deployment verified.
- Next: private Cloud Run canary using 8 vCPU, 8 GiB, concurrency 1, min 0/max 1, no mounted OpenRouter secret, existing private build inputs. See [SELF_HOSTED.md](SELF_HOSTED.md) for exact commands; preserve original service until cloud acceptance. Cloud compute/build/image storage consume credits; delete the new service independently when finished. Local evidence quality is encouraging, not a guarantee on hidden cases.


## Immediate Nemotron and response-origin repair — 2026-12-19

- User-reported Cloud Run revision `fde-academy-hackathon-ragnarok-00004-2hh` was deployed successfully in `asia-south1`. Its environment selects only NVIDIA Nemotron via OpenRouter and uses a Secret Manager reference; the user has intentionally not deployed the dark UI yet.
- Repaired the missing `_answer_origin` marker in the actual model-return branch of `app/service.py` (commit 898d942). The API emits `X-Answer-Origin: llm` only for a validated model result; rule/database/fallback responses remain `system`. The official four-field JSON contract is unchanged.
- Updated `app/model.py` (commit 9248fbf) to ask for compact evidence IDs and resolve them to original citations, validate response types and reject raw abstention sentinels. For OpenRouter Nemotron only, use low reasoning effort, exclude reasoning from visible text, allow a 2,000-token completion and bound the provider request by the remaining deadline. Existing null-response/HTTP error diagnostics and safe fallback remain. This is a mitigation for possible reasoning-budget exhaustion, not a confirmed diagnosis of the live provider.
- Local independent suite: 51/51 test methods passed, including actual /ask route integration using mocked provider HTTP replies. Unchanged official scorer with LLM disabled: 53/53 requests, 44/44 automated scenarios, 110/110. Live provider output, model answer accuracy, live UI badge, live scorecard and voice D9 remain unverified.
- Next: deploy only backend files from the repaired GitHub revision into the existing private Cloud Shell build context (retain data, audio cache and legacy UI), then check a source-supported independent grievance acknowledgment question and inspect the response header and citation. Do not treat a speculative overdue-grievance escalation question as proof of a model failure: the policy conditions matter. Keep the model optional and never badge a fallback as generated.

## Current phase
Tested local prototype using official participant kit. Account radjou, target public repository fde-academy-hackathon-ragnarok. AGENTS.md is committed remotely. Public source-only synchronization verified (commit 2a208a1); private participant data and source-derived annotations are excluded from public Git. Baseline 78/110, improved to 106/110, now 110/110; 53/53 requests, 44/44 automated scenarios (110/110). Local Faster Whisper and BGE ONNX actually verified. Local Qwen 0.5B inference worked but answer quality failed independent checks; disabled by default. Voice UI implemented, not live-demonstrated.

OpenRouter is configured as the optional LLM provider with NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) as the only hosted model. The user confirmed the rotated local key is accepted and a direct Nemotron chat-completion smoke request returned `OK`. Independent answer quality and live integration remain unvalidated. The first Cloud Run generic RAG request reached OpenRouter but returned `message.content: null`; the old parser called `.strip()` and raised `AttributeError`. Updated `app/model.py` to validate the completion shape, skip null/empty text, and fail closed/continue the configured chain; added regression tests for both fallback and all-empty responses. Local suite passes 43 tests. GitHub source updated in commits `decab8a` and `b141cda`. The currently deployed Cloud Run revision still needs redeployment before retesting Nemotron. Keep the model optional until it passes independent checks; deterministic claim logic and no-model fallback remain in place.

Added an original inline SVG robot mascot to the existing LaneSure UI, styled to match its teal and light palette. It has listening, thinking, answering, uncertain, and speaking expressions; it does not replace the evidence citations or LLM disclosure. Local suite: 45 tests pass.

User's latest screenshot still showed the legacy light UI and raw `not_found` text, so that run did not verify the dark UI. Added model normalization so raw `answer: not_found` is rejected in favor of the normal application fallback; regression coverage added. Local test suite now passes 46 tests. The source folder used for Cloud Run needs the latest GitHub files pulled before redeployment.

Implemented the requested dark LaneSure claims-desk UI: pure black canvas, ember/amber agent orb, responsive role switcher and conversation ID, sample prompts, structured answer/value/refusal/masking cards, copyable citations, LLM origin badge, latency, and push-to-talk voice composer. The question field clears on send and auto-sizes. Kept the existing `/ask` four-field response contract. All 45 local tests pass; responsive layout has not yet been browser-checked after deployment.

Latest user-reported run returned the safe not-found fallback; the exact grievance query retrieves the grievance policy in local retrieval. Updated the question input to clear immediately on send and auto-size to content. Increased the hosted completion budget to 800 tokens and added redacted Cloud Run diagnostics for missing provider config, HTTP errors, empty content/finish reason, invalid JSON, and failed citation validation. Local suite: 45 tests pass. Live Nemotron output remains unverified until redeploy and a successful response.

LLM answer provenance is exposed through the `X-Answer-Origin` response header; the UI labels only model-generated answers while preserving the four-field `/ask` JSON contract and showing citations underneath. Local validation after this change: 45 tests pass. The new provenance UI is committed to GitHub; Cloud Run still needs redeployment for the live site to show the badge.

## Required final checks
- [x] Read-only claim API, role/privacy and calculator (published scenarios; production auth still out of scope)
- [x] Document ingestion and lexical hybrid retrieval (dense optional, benchmarked)
- [x] Authority and date rules, advanced scanned modalities (human-reviewed source annotations validated with SHA-256)
- [x] Audio ASR: Faster Whisper base.en prepared local hash-verified transcript; E5 passed
- [ ] Reliable free/open LLM validated for unseen policy answers (Nemotron direct API smoke passed; mocked provider-chain 429/malformed-output behavior passed; live app-level Nemotron answer quality remains pending; local Qwen 0.5B failed)
- [ ] Voice demo; page supports browser speech I/O on compatible browsers
- [x] Official local score and independent regression tests (110/110, 41 test methods; generated chatbot matrix (300 status/ownership, 100 payable routing, 100 refusals) and official scorer rerun 110/110; five added security regressions passed for phone/email masking, Aadhaar redaction, survey-note prompt injection, SQL-shaped claim input, and identity-role mismatch)
- [x] Recall@1/@5 by modality + measured ablation (18 probes; audio separate)
- [x] Public GitHub source-only repository synchronized (private kit excluded)
- [x] Live endpoint deployed (user-reported revision 00004-2hh)
- [ ] Live scorecard and repaired Nemotron verification
- [ ] Evidence/screen recording + submission

Additional validation on 2026-12-19: the current GitHub application source passed all 41 local test methods and the unchanged official runner/scorer (53/53 requests; 110/110) against the private fixture. The offline recording transcript cache was supplied through `AUDIO_CACHE=runtime/audio`. Five security regressions, six independent calculator boundary tests, three conversation/identity tests and five mocked model-resilience tests were added. One follow-up intent inheritance gap was found and fixed in `app/service.py`. These results do not establish hidden-set or live endpoint performance.

The official runner was rerun after the follow-up fix: 53/53 requests and 110/110 automated points. D9 remains unverified, and model-provider tests were mocked rather than live OpenRouter calls.

## Cloud Run preparation — 2026-12-19
- Created a private deployment archive, `LaneSure_Cloud_Run_Deploy.zip`, from the participant deployment fixture with refreshed application source. It preserves synthetic data and the prepared `runtime/audio` cache, and excludes the API key, answer key, scenarios, evaluation harness, local models and developer tools.
- Corrected `.gcloudignore` so Cloud Build keeps the private `data/` and `runtime/audio/` inputs while excluding secret and evaluation files. The earlier `#!include:.gitignore` pattern would have omitted those required runtime inputs.
- Corrected `.dockerignore` to exclude evaluation assets and set the Docker default to the single requested hosted model, Nemotron. Runtime credentials are injected from Secret Manager.
- Current public GitHub commits: `.gcloudignore` c3789de, `.dockerignore` 91a2ff6, Dockerfile 6fe4524.
- Historical preparation note superseded: the user has deployed Cloud Run successfully. The live endpoint scorecard, repaired Nemotron validation, voice demo and recording remain pending. Never request or store the OpenRouter key in chat or GitHub.

## 2026-12-19 — Final chat panel and recording prep

UI commit `1fba2de`: the conversation now occupies a bounded scrollable chat panel with an integrated pill-shaped text composer, in-field microphone, round paper-plane send button, and automatic scroll within the conversation. Role isolation, origin badge, evidence chips, read aloud, refusal and input clearing retained. HTML structure parsed successfully; 58/58 local unit tests; real local Qwen backend + simulated DOM JS integration passed; official local scorer 53/53 requests, 44/44 scenarios, 110/110 automated points. Actual browser layout/microphone/playback still must be checked by the user. The prior public revision scored 110/110, but the latest UI and answer-echo fix require redeployment to the existing public canary. `VIDEO_WALKTHROUGH.md` gives the architecture and recording checklist; exact demo prompts and narration are separately held in a private recording script. D9, video link and final submission remain pending.

## 2026-12-19 — Recording uploaded

User supplied their Google Drive recording folder: https://drive.google.com/drive/folders/1TYaGRW0q6DgScQltuKhyJAD_Jkuw6juz. Added link to the submission table in README (commit `12363a7`). Verified in a signed-out browser: folder shows `Radjou - FDE Ragnoark Video.mp4` (31.3 MB); preview playback progresses and reports duration **6:32**. Official video guidance requires 8–10 minutes, so the current upload is below the stated minimum. Recommend replacing/extending the video before final submission; do not claim full D9 demonstration verified because content was not reviewed. Final submission itself is not confirmed.

## 2026-12-19 — Demo attribution

Added `Radjou S (Cohort 3) demo` next to LaneSure – Claims Desk in the top bar, with responsive wrapping (UI commit `ee96ea9`). Verified the committed HTML. Requires redeployment to the existing self-hosted service; no backend or scoring logic changed.

## 2026-12-19 — D9 recording confirmation

Participant confirmed the voice demonstration is included in the uploaded walkthrough video. README now records D9 as included in the recording, awaiting evaluator review. No separate recording is needed for D9. Automated score remains 110/110, with up to 4 additional D9 points subject to judging; the assistant has not independently reviewed the entire video.

## 2026-12-19 — Final live submission URL

Current primary submission endpoint: https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/. Updated README submission table (commit `1cf5579`). Public homepage verified loading the latest chat panel and header “Radjou S (Cohort 3) demo”. Earlier Cloud Run URL retained in historical score evidence; the automated scorer was not rerun against this new URL. Google Drive walkthrough link and participant-confirmed D9 status are unchanged.

## 2026-12-19 — Final requirements audit and official endpoint retest

[REQUIREMENTS_AUDIT.md](REQUIREMENTS_AUDIT.md) compares the original kit and supplementary suggested test cases with BRD and current public repository. Unchanged official runner/scorer + questions/key matched original kit after line-ending normalization. Latest public URL `https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/ask`: 53/53 requests, zero errors, 44/44 automated scenarios, **110/110**, median 3423ms, slowest 50112ms, total 254s. Live Qwen smoke HTTP 200, X-Answer-Origin: llm, answer 'Within 2 working days.', clause R2 page 1, 27.86s. 58/58 local unit methods passed again, 18-probe lexical retrieval recheck BM25 R@5 77.8% vs hybrid 83.3%; the historical optional BGE result is not a fresh dense run. New local probes found refusal paraphrase, ISO policy date, unknown-city count and generic manager fraud flag gaps; no runtime fixes made during audit. Scorecard, README and PRD updated. Remaining: actual screenshots missing from public tree, earlier recorded video 6:32 vs 8–10 requirement, evaluator D9 pending, official form submission not verified. Prior secret must be revoked if not done. Keep live service through judging.


## 2026-12-19 — Optional HITL feedback memory (PR branch)

Core implementation is now merged to main via PR #1; no Cloud Run deployment was made. Generic, cited LLM answers can be captured as pending in a separate SQLite store, with question, role, synthetic requester/conversation metadata, retrieved evidence excerpts/citations, and a context hash. A requester can mark helpful or needs review; this does not grant approval. Reviewer-only endpoints require FEEDBACK_REVIEW_TOKEN. Only a human-approved answer with the same normalized question, role, and exact retrieval-context hash can bypass the model. Claim-specific requests, detected PII-bearing questions, refused/not-found/uncited answers are not eligible. The optional store fails open and remains disabled by default. The four-field /ask response schema and claims DB are unchanged.

Validation: 8/8 feedback-store/reviewer-API tests passed; Python compilation and the UI JavaScript syntax check passed. The official runner returned 53/53 requests and the scorer returned 110/110 with the local private fixture and prepared audio-transcript cache; no LLM credentials were configured. This confirms the default-disabled feedback path does not regress the scored deterministic/audio scenarios; it does not test live LLM answer quality. Cloud Run persistence is not configured: container and /tmp storage are ephemeral, and durable use needs a supported single-writer store or Cloud SQL migration. 
