# Project status — live ledger

## Current phase
Tested local prototype using official participant kit. Account radjou, target public repository fde-academy-hackathon-ragnarok. AGENTS.md is committed remotely. Public source-only synchronization verified (commit 2a208a1); private participant data and source-derived annotations are excluded from public Git. Baseline 78/110, improved to 106/110, now 110/110; 53/53 requests, 44/44 scenarios. Local Faster Whisper and BGE ONNX actually verified. Local Qwen 0.5B inference worked but answer quality failed independent checks; disabled by default. Voice UI implemented, not live-demonstrated.

OpenRouter is configured as the primary optional LLM provider using Qwen3.8 27B (`qwen/qwen3.8-27b:free`), currently listed by OpenRouter as free and open-weight. The user's API key has not been supplied to the app environment, so no live API request or answer-quality evaluation has been performed. Keep this model optional until it passes the independent checks; deterministic claim logic and no-model fallback remain in place.

## Required final checks
- [x] Read-only claim API, role/privacy and calculator (published scenarios; production auth still out of scope)
- [x] Document ingestion and lexical hybrid retrieval (dense optional, benchmarked)
- [x] Authority and date rules, advanced scanned modalities (human-reviewed source annotations validated with SHA-256)
- [x] Audio ASR: Faster Whisper base.en prepared local hash-verified transcript; E5 passed
- [ ] Reliable free/open LLM validated for unseen policy answers (OpenRouter Qwen3.8 27B configured; awaiting local key and independent evaluation; local Qwen 0.5B failed)
- [ ] Voice demo; page supports browser speech I/O on compatible browsers
- [x] Official local score and independent regression tests (110/110, 22 test methods; generated chatbot matrix (300 status/ownership, 100 payable routing, 100 refusals) and official scorer rerun 110/110)
- [x] Recall@1/@5 by modality + measured ablation (18 probes; audio separate)
- [x] Public GitHub source-only repository synchronized (private kit excluded)
- [ ] Live endpoint and live scorecard (private build context prepared; hosting account needed)
- [ ] Evidence/screen recording + submission