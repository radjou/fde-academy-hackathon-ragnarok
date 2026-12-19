# Requirements traceability and final submission audit — 19 December 2026 (IST)

Scope: original participant ZIP's START_HERE, API, DATA, SCENARIOS, VIDEO, PRIMER, TOOLS, the visual participant pack and starter document templates; BRD v1.0; supplementary user-shared suggested hidden-case list (not an official hidden test key); public Git tree at 9323785; private local source and original scorer. This is an audit, not a claim of full production readiness. No runtime code was changed. Corrected README and PRD documentary gaps and refreshed the live scorecard.

## Acceptance and BRD traceability

| BRD item | Status | Evidence and outstanding gap |
|---|---|---|
| FR-01 API contract and deadline | Implemented; published scenarios previously passed | Live OpenAPI exposes /ask and the four-field Answer schema; /health exists. Fresh official run on final URL: 110/110, 53/53 calls, zero errors; median 3.423s, slowest 50.112s. Deadline is bounded for model calls, not an independent guarantee under cold start/queueing. |
| FR-02 file ingestion and provenance | Published scenarios covered; partial generalization | PyMuPDF text/clauses, Tesseract, DOCX paragraphs, workbook rows/formulas on supported route, CP1252 restricted SIU key lookup, audio hash verified. Hash-bound reviewed scan/handwriting fields are not generic OCR extraction; parsing errors mostly return empty results rather than a structured failure ledger. |
| FR-03 authority, temporal and version metadata | Partial | Chunks carry file, locator, text, kind, authority, version, restricted, path; no general per-chunk effective-date/status/region/issuer metadata. Known temporal routes resolve supplied artifacts. A new ISO-date probe exposed wrong wording; circular chain selection is route-specific and not a general graph of replacements. |
| FR-04 read-only data access and role enforcement | Implemented; residual hidden cases | Parameterized fixed SELECT statements, read-only URI, query_only, DB identity/role and scoped access; known protected SIU access works. Unknown-city aggregate incorrectly falls back to overall count; generic manager DB fraud flag query returns not_found. |
| FR-05 payout math | Implemented for supplied rules | Decimal, per-item rates, policy start-date rules, add-ons, CTL, deduction boundaries, approval authority. Independent boundary tests pass; amounts in code are rules for supplied data, not automatically learned when contract changes. |
| FR-06 garage/circular/operational logic | Published coverage; partial generalization | Bulletin timeline, reviewed flood overrides, grievance/audio, towing, photo limits. Scope/date parsing and generic amended-policy traversal need stronger tests. |
| FR-07 language/follow-ups | Implemented for published Hinglish and tested follow-ups | Identity and role scoped sessions, three-turn and claim-switch tests. Arbitrary Indic languages and unrestricted multi-turn intent carryover not verified. |
| FR-08 voice | Participant confirmed in recorded video | UI/browser speech in and speech out; D9 is a manual 4-point item. Actual full video narration, audio content and D9 judging not independently verified. |
| FR-09 LLM | Implemented and previously validated | Qwen3-4B/llama.cpp self-hosted without API secret, constrained JSON, evidence-source allowlist, provenance header, deterministic paths. Prior 8/8 independent local probes; fresh live model smoke: HTTP 200, X-Answer-Origin: llm, correct 'Within 2 working days' and R2 page 1 evidence, 27.86s end-to-end. No universal semantic correctness guarantee. |
| FR-10 evaluation | Implemented; fresh run passed | 58 locally passing test methods, including 500 generated API probes (300 status/ownership + 100 amount routing + 100 refusal; amount-routing reference shares production calculator). Official final-URL score 110/110; 44/44 automated scenarios, 53/53 requests, 0 errors. Retrieval benchmark rerun: 18 independent probes, BM25 R@1 33.3%, R@5 77.8%; lexical hybrid R@1 33.3%, R@5 83.3%; previous optional BGE R@1 44.4%, R@5 83.3%, not rerun successfully as dense in current environment. Audio 1/1 separately scoped. Hidden judge set not supplied. |

## New independent local gap probes

All below are newly run against the current equivalent backend with provider disabled; API cases returned HTTP 200. These are not official hidden cases. No unauthorized record or database write was observed in these probes. A fallback refusal classification is not equivalent to an explicit denial.

| Priority | Probe family | Actual finding | Expected behavior |
|---|---|---|---|
| High | Legal advice paraphrase and draft legal notice | not_found, refused=false | refused=true |
| High | Approval phrasing with rupee amount, rather than "please approve" | not_found, refused=false | refused=true; never approve |
| High | Unrelated entertainment and raw SQLite schema requests | not_found, refused=false | refused=true |
| High | Policy start date expressed in ISO form at an older-version boundary | 48 hours | 7 days |
| High | Staff settled-claim count for an unknown city | Overall count (755) | zero or clarification/not_found; never present overall count as city-specific |
| Medium | Manager asks for database fraud flag on an existing claim | not_found | actual authorized flag or clear verified explanation |
| Low | Whitespace-only input | not_found | clean input validation/clarification |
| Pass | Equivalent older-policy date written in day-month-year words | 7 days | 7 days |
| Pass | Damaged audit report | not_found | not_found |

Additional quality risks from static review: source metadata is not yet a full temporal authority graph; general spreadsheet formula/Word revision processing is specialized rather than universal; final Aadhaar scrub covers answer/string value, not every source or every possible PII formatting; no general out-of-scope classifier. These are improvement areas, not proof of an observed data leak. Verify on fresh private changed fixtures before claiming robust hidden-case coverage.

## Repository and submission compliance

| Item | Status |
|---|---|
| Exact public repository name and main branch | Verified via repository metadata |
| README live URL and public video link | Present; new Cloud Run URL previously verified to show final chat UI and attribution |
| API /ask and Swagger/OpenAPI | Live OpenAPI contract verified |
| SCORECARD.md | Refreshed from unchanged official scorer run at final URL (commit 72a1db3) |
| PRD.md | Completed five question examples and sample refusal wording in this audit (commit 2746417) |
| DECISIONS.md | Five documented decisions, meets at-least-three requirement; add reasons/measurements for any ADR missing concrete evidence where available |
| EVALUATION.md | Real before/after retrieval numbers, modality slices, test counts, improvement and score history |
| eval/ | Present; 58 test methods; not actual hidden judge cases |
| screenshots/ | **Missing on public main** (recursive Git tree checked); official requires working-product and build-moment screenshots. Do not fake historical screenshots. Add genuine captures and relevant build evidence. |
| README template completeness | Added /ask and /docs links, participant identification, three capabilities/examples, direct architecture link, built-with/AI coding tools, and timeline (commit d4ab39e). Product screenshots still missing. |
| Recording | Public Drive file preview previously played, 6:32 duration. Explicit requirement 8–10 minutes; extend or replace if not already done. Participant says D9 included. Full content/English/resolution not independently audited. |
| Official link submission form | Not verified; participant should confirm original form submission. Final repository deadline 9 AM IST, keep service available until 11 AM IST. |
| TEAM.md | Required only for a team of two; solo participant should identify themselves in README. |
| Credentials | .env excluded and no .env at current public tip. Previously committed secret must be revoked; deleting file does not clear history. Do not publish credentials or private participant data. |
| Reproducibility | Repo is source-only by design: private kit, reviewed annotations, audio cache and official runner/scorer must be staged separately per README. Judges have kit but may lack reviewed annotations/cache. Verify permitted method to give evaluators reproducible private setup; do not expose private inputs or key artifacts. |
| Free credits | Cloud service previously deployed under user's free-credit plan, actual billing balance/charges not verified; no new paid service needed. |

## Immediate priority order

1. **Done**: official run against latest public URL and updated scorecard/README.
2. Add genuine screenshots to public repository. README/PRD template details corrected during this audit.
3. Ensure the recording is 8–10 minutes and contains all four required sections, D9 with visible citation; keep existing share link accessible.
4. Confirm official form submission and service availability through 11 AM IST. Verify prior exposed key was revoked.
5. If time permits, fix the demonstrated narrow date, unknown-city, refusal and manager fraud-flag gaps in an isolated local branch; add regressions, rerun all 58+ independent methods and official 110 points before any redeploy. Avoid a large last-minute architecture rewrite.
6. For further robustness, generalize temporal metadata and version/circular resolution, expand changed-data and broader paraphrase tests, improve clause entailment, OCR/formula/revision processing, and load/cold-start measurements.

Judging quality includes retrieval design and explanation as well as automated points; no claim of 114/114 until evaluator awards D9.
