# Evaluation ledger

## Official local API evaluation
Actual official scorer runs, unchanged questions and scoring script. These are **local** not deployed measurements.

| Build | Score | Notes |
|---|---:|---|
| Initial deterministic API | 78/110 | 53/53 requests answered |
| Reviewed scan evidence + temporal overrides + scoped authorization | 106/110 | 43/44 scenarios; 53/53 requests |
| Optional ASR/dense adapters + voice UI | 106/110 | 43/44 scenarios; no regression with optional models disabled |

Level 1 7/7; level 2 28/28; level 3 51/51; level 4 20/24. E5 remains unverified: no local Whisper weights or transcription available. Voice D9 not evaluated (4 possible points, live video required).

Remaining requirements: free LLM configuration, optional dense model benchmark, local ASR, live deployment, live scorecard, microphone/speech demonstration, required recording. Results do not establish hidden-question accuracy. Reviewed source annotations are tied to file hashes, not a scenario-key mapping, but changing the scans requires extraction/review again.

## Independent tests
Run `python -m unittest discover -s eval -p 'test_*.py' -v`. Five tests passed: own/other claim scope, role spoof denial, read-only enforcement and no approvals, policy date/age boundaries, and UI serving. Not exhaustive.

## Retrieval
Current actual implementation: authority-filtered BM25 + character TF-IDF fusion, optional locally prepared Sentence Transformers dense embeddings. Mandatory retrieval Recall@1, Recall@5 by modality and before/after ablation still to be measured; do not invent metrics. Note the limited data-driven authorization and scanned-policy corrections were independently read from sources, not the key.
