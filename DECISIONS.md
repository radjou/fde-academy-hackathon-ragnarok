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

## ADR-004 — Offline local speech and embedding inference

- Local Faster Whisper and FFmpeg decode the actual WAV; SHA-256 binds cache to source and claim reference plus spoken date must match. Recompute grievance days from the source policy. No raw call transcript enters general retrieval or public Git.
- BGE ONNX improves rank-1 on the small independent corpus; optional cached CPU inference avoids external document transmission. The lexical hybrid remains suitable for resource-limited deployment.
- The Qwen 0.5B inference test failed independent accuracy review. Do not enable it as a default answer path merely to claim model usage. The local adapter renders exact evidence excerpts only, but selection can still be wrong.

## ADR-005 — Self-hosted model candidate, isolated cutover

The user approved replacing the hosted model with Qwen3-4B Q4_K_M, if validated. llama.cpp b6500 runs on private loopback in the candidate container; the forced local mode ignores every hosted provider and proxy. A failed local model keeps deterministic service available. Use short, structured output and exact evidence IDs. Trade-off: no external quota or per-token fee, but roughly 4.85 GiB sampled combined local RSS across the optimized model, API and supervisor, CPU inference latency, and increased cloud compute cost. Retain the deployed OpenRouter version unchanged until a private cloud canary passes the independent and official evaluation; no fallback to OpenRouter inside the self-hosted mode. See SELF_HOSTED.md.
