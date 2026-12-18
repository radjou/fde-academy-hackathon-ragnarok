# Project status — live ledger

## Current phase
Tested local prototype using official participant kit. Account radjou, target public repository fde-academy-hackathon-ragnarok. AGENTS.md is committed remotely. Public source-only synchronization verified (commit 2a208a1); private participant data and source-derived annotations are excluded from public Git. Baseline 78/110, improved to 106/110, now 110/110; 53/53 requests, 44/44 scenarios. Local Faster Whisper and BGE ONNX actually verified. Local Qwen 0.5B inference worked but answer quality failed independent checks; disabled by default. Voice UI implemented, not live-demonstrated.

OpenRouter is configured as the optional LLM provider with a free open-weight fallback chain: NVIDIA Nemotron 3 Ultra, Z.ai GLM-5.3, then GLM-5.3-Flash. The user confirmed the rotated local key is accepted and a direct Nemotron chat-completion smoke request returned `OK`. Qwen3.8 returned 404, GLM-5.3 returned 429, and GLM-5.3-Flash returned 404 in the same checks. Independent answer quality and integration through the app remain unvalidated. Keep the model optional until it passes independent checks; deterministic claim logic and no-model fallback remain in place.

## Required final checks
- [x] Read-only claim API, role/privacy and calculator (published scenarios; production auth still out of scope)
- [x] Document ingestion and lexical hybrid retrieval (dense optional, benchmarked)
- [x] Authority and date rules, advanced scanned modalities (human-reviewed source annotations validated with SHA-256)
- [x] Audio ASR: Faster Whisper base.en prepared local hash-verified transcript; E5 passed
- [ ] Reliable free/open LLM validated for unseen policy answers (OpenRouter fallback chain configured; completions and independent evaluation pending; local Qwen 0.5B failed)
- [ ] Voice demo; page supports browser speech I/O on compatible browsers
- [x] Official local score and independent regression tests (110/110, 22 test methods; generated chatbot matrix (300 status/ownership, 100 payable routing, 100 refusals) and official scorer rerun 110/110)
- [x] Recall@1/@5 by modality + measured ablation (18 probes; audio separate)
- [x] Public GitHub source-only repository synchronized (private kit excluded)
- [ ] Live endpoint and live scorecard (private build context prepared; hosting account needed)
- [ ] Evidence/screen recording + submission