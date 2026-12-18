# Project status — live ledger

## Current phase
Tested local prototype using official participant kit. Account radjou, target public repository fde-academy-hackathon-ragnarok. AGENTS.md is committed remotely. Public source-only synchronization verified (commit 8e01886); private participant data and source-derived annotations are excluded from public Git. Baseline 78/110, improved to 106/110; 53/53 requests, 43/44 scenarios. Optional Faster Whisper and dense retrieval adapters implemented, models NOT installed/configured/verified. Voice UI implemented, not live-demonstrated.

## Required final checks
- [x] Read-only claim API, role/privacy and calculator (published scenarios; production auth still out of scope)
- [x] Document ingestion and lexical hybrid retrieval (dense optional, not benchmarked)
- [x] Authority and date rules, advanced scanned modalities (human-reviewed source annotations validated with SHA-256)
- [ ] Audio ASR: local compatible model needed, then prepare transcript to validate E5
- [ ] Free provider configured and verified
- [ ] Voice demo; page supports browser speech I/O on compatible browsers
- [x] Official local score and independent regression tests (106/110, five tests)
- [ ] Recall@1/@5 by modality + measured ablation
- [x] Public GitHub source-only repository synchronized (private kit excluded)
- [ ] Live endpoint and live scorecard
- [ ] Evidence/screen recording + submission
