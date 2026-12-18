# Architecture decisions

## ADR-001 — Deterministic calculations and access control
- Context: one-rupee tolerance and zero unauthorized disclosures.
- Options: model-generated SQL/math vs narrowly scoped SQL and Decimal functions.
- Chosen: scoped queries and deterministic calculation before any model call.
- Trade-off: explicit domain code and coverage maintenance; no arbitrary SQL.
- Revisit when: new supported query families justify verified SQL planning.

## ADR-002 — Evidence indexing separate from answer generation
- Context: 107 diverse files, multiple contracts, archived and adversarial documents.
- Options: full-context prompting vs authority-filtered clause retrieval.
- Chosen: separate ingestion and indexed chunks, with metadata and source locators.
- Trade-off: ingestion cost and metadata maintenance; measure Recall@1/5, before/after.
- Revisit when: retrieval failure breakdown identifies specific missing evidence.

## ADR-003 — Provider-neutral model adapter
- Context: free quotas, 60-second deadline, unreliable network.
- Options: one API, local-only, configured fallback chain.
- Chosen: explicit model chain, bounded deadline, deterministic paths for structured questions; no external access to restricted content.
- Trade-off: fallback responses may be less fluent; benchmark before final selection.
- Revisit when: model availability, latency and quality are measured.
