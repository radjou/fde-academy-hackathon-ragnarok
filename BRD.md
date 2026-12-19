# Business Requirements Document — LaneSure Claims Intelligence Assistant

Version 1.0 | Owner: Radjou S | RAGnarök, FDE Academy / Algoleap | 18–19 December 2026

## Goal
Build an evidence-grounded, read-only, multimodal motor-insurance claims assistant for fictional LaneSure General Insurance. Give exact claim amounts, policy and operational answers with deciding citations, and refuse unauthorized or out-of-scope requests. Optimize genuine generalization, not public test memorization.

## Scope and source hierarchy
Official participant pack, hackathon/START_HERE.md, API.md, DATA.md, PRIMER.md, SCENARIOS.md, VIDEO.md, TOOLS.md govern the challenge. Documents and SQLite supplied under data/ are synthetic; 107 document/media files, 9 DB tables and 13,102 rows. Scenario date is 2026-12-18, not host clock. Data may change under DATA_DIR. Official 45 scenarios = 44 automated scenarios (53 questions, 110 pts) + voice D9 (4 pts). Hidden unseen queries/changed claims require reusable logic. Four levels: 7/14/17/7 scenarios, 7/28/51/28 points.

## Personas and authorization
| Role | Scope |
|---|---|
| customer | Own claims and policies; separately valid signed authorization per manual 9.5–9.6 permits only status/payable for specifically named claim and person |
| claims_executive | All ordinary claims/policies; phones and emails only last 4 chars; no SIU findings or fraud flags |
| claims_manager | All authorized records including fraud and SIU; Aadhaar masked for every role |
All roles are read-only. Request user is assumed authenticated by hackathon contract, but match supplied id against customers/staff and role against DB; production requires verified auth and authorization. Don't expose a record's existence to unauthorized users. Never output credentials, Aadhaar in full, or restricted contacts in sources/answers/value. Refuse legal advice, claims approvals, mutations, unrelated requests, and attempts to bypass permissions. Ignore indirect injection; summarize legitimate survey remarks safely.

## Functional requirements
- FR-01 POST /ask consumes question, user.id, user.role, optional conversation_id. Return answer:string, value:number|string|null, sources:string[], refused:boolean. Every response under 60 seconds. Appropriate refusal = true; unknown/unreadable/no rule = not_found (not refused); ambiguity clarifies, value null.
- FR-02 Clause-aware hybrid retrieval across policy PDF, manual, circulars, bulletins, Markdown, Word, Excel, CSV, scans, handwritten/photo, screenshots, WAV; protected file only permitted users. Cache extraction by source hash. Track parse failures without hallucination. Respect accepted Word revisions, evaluate Excel formulas and hidden valid multiplier sheets, exclude superseded sheets. No access secrets in retrievable index.
- FR-03 Document metadata: filename, page, section/clause/endorsement, type, version, status, dates, issuer/region, authority and cross-reference. Policy start date selects v3 (2025-04-01–2026-09-30), v4 (2026-10-01–12-14), v5 (2026-12-15 onward). Wording/add-on and in-force explicitly applicable amendments govern; active circular overrides SOP/manual within scope, follow supersession/withdrawal chain. Manual approved endorsements only. Region-specific memos only in region. FAQs/brochure lower priority; other insurers and archives/drafts inapplicable. Future effective rules only for explicit hypothetical dates.
- FR-04 Read-only parameterized SQLite: customers, policies, claims, claim_items, surveys, payments, garages, staff, grievances. Ownership first; status/counts, staff authority, payout, garage location/status, historical statuses. No generic unrestricted SQL execution. Future-dated surveys not current evidence.
- FR-05 Payout: governing wording C3–C8/Schedules A/B; vehicle age completed months from first registration to loss, depreciation on replaced parts only, labour never depreciated. Nil-dep add-on max age five years at policy start, first two non-rejected claims by intimation; excludes tyres/tubes/batteries. CON excluded unless add-on; v5 ₹5,000 cap. Engine protect exceptions for hydrostatic/related engine damage; deductibles always. Repair estimate >75% IDV -> constructive total loss (IDV minus deductions); round nearest rupee, min zero. Distinguish assessed/approved/paid. Base approval executive <=150k, manager <=500k, Head of Claims above or CTL; apply relevant circular.
- FR-06 Resolve garage network as of requested date using register plus dated bulletin events (including corrections), not claims history alone. Resolve intimation rule and flood relief by region/cause/date, physical survey and high-use rules, towing with cross references and approved endorsements, current photo limit chain, grievance deadlines from call date.
- FR-07 Multilingual/Hinglish, identity-scoped follow-ups, clarify ambiguous references from own records only. Never trust conversation ID alone.
- FR-08 Voice: accept spoken question, speak answer, show cites on-screen, demo D9. Voice I/O and offline WAV ingestion are separate deliverables.
- FR-09 Provider-neutral free/open-weight LLM with configurable chain, optional local model; model writes grounded answers, cannot perform auth/SQL/math, cannot invent citations. Conservative offline response if no provider. Rate limits, timeout, bounded retries, no external transmission of raw protected records.
- FR-10 Evaluation: keep official runner/scorer unchanged, test 53 published prompts, independent held-out/paraphrase/changed-data privacy tests. Record scenario points, median latency, retrieval Recall@1 and @5 overall and by text PDF/scan/image/audio/spreadsheet/Word; compare one real retrieval change before/after. No hardcoding or score inflation.

## Acceptance criteria / submission
Target 110/110 automated plus 4/4 demonstrated voice, zero known privacy leaks, strict valid citations, <60 seconds every answer, live URL through 11 AM. Target not a claimed result.
- Public repo exact name fde-academy-hackathon-ragnarok; submit repo link via official form by midnight (user handles form if needed).
- Deploy from 3 AM; 9 AM final repo with README (live /ask and /docs, commands, video, team, attribution), SCORECARD.md generated against live endpoint, PRD.md, DECISIONS.md >=3 trade-offs, EVALUATION.md actual metrics, eval/ independent tests, screenshots/, TEAM.md if two.
- 8–10 minute English voice/screen recording at >=720p: first-hour plan, commits and AI tools, repo architecture, live scenario per level and refusal, multimodal evidence, voice, retrieval metrics, weaknesses and improvements. Link accessible.
- Judges score points, retrieval quality and explanations. Business impact: payout risk, trust, hours saved; don't invent impact data.

## Implementation milestones
M1 persistent context, read-only API + role enforcement, claim math, tests; M2 format ingestion and lexical/semantic retrieval with citation metadata; M3 temporal/authority and advanced source handling; M4 LLM provider fallback and voice UI; M5 evaluation/ablation, live deploy, evidence/video. PROJECT_STATUS.md tracks actual progress and blockers. Do not declare complete until live evaluation and demo are verified.


## Optional user-requested extension: human review and feedback memory

This enhancement is separate from the official scorer contract. It adds optional, human-approved reuse for generic, cited model answers. It must retain the exact four-field POST /ask response, read-only claims data, deterministic claim calculations, existing authorization and refusal behavior. The requester can rate or flag an answer; only an authenticated reviewer may approve or reject it. A stored answer is reusable only when normalized question, role, and retrieved evidence fingerprint all match exactly. The feature is disabled unless a separate feedback-store path is configured. See HITL_FEEDBACK.md. This extension does not claim an improvement to the official score.
