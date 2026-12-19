# LaneSure Claims Intelligence — Product Requirements

**Problem:** LaneSure's people need trustworthy policy and claims answers from 107 heterogeneous files and 13,102 database rows, without approving claims or exposing private details.

**Users:** Customers (own claims or valid delegated status/payable), executives (all ordinary claims, contacts masked), managers (authorized SIU and fraud findings; Aadhaar always masked).

**Must answer:** policy rules with clauses, computed payout, claim status/aggregate, garage status as of a date, operational rules and grievance timelines. **Must refuse:** approval/mutations, unauthorized claim or SIU data, legal advice, credentials, and out-of-scope requests. Clarify ambiguity and return not_found when evidence is missing.

### Example questions covered

| Question type | Example |
|---|---|
| Policy wording | What is the deadline for reporting a loss under my applicable policy? |
| Claim status | What is the status of my own claim? |
| Calculation | Work out the payable amount, including depreciation and deductibles. |
| Operational rules | Is a garage cashless on the date requested? |
| Multimodal/grievance | When is a complaint on a recorded helpline call due for resolution? |

Example refusal: “This assistant cannot approve, pay or change claims. Contact an authorized human claims officer.” Requests outside the permitted scope must be declined; missing evidence must produce `not_found` rather than fabricated facts.

**Data:** original read-only SQLite and document room, ingested with version, authority, effective dates and provenance. Rule changes resolved by governing wording/manual, not latest filename.

**Success targets:** 110 automated points + 4 voice; zero known unauthorized disclosures; response under 60s; measured retrieval Recall@1/5 improvement. These are targets, not measured outcomes.

**Out of scope:** actual payment/approval, real insurer onboarding, billing, production identity provider (hackathon assumes authentication).

**Risks:** wrong contract/circular, OCR ambiguity, model hallucination, data leaks, quota exhaustion. Mitigate via metadata filters, explicit calculation, scoped queries, output citations, model fallback, independent tests. See BRD.md.
