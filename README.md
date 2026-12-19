# LaneSure Claims Intelligence

Built for FDE Academy RAGnarök, Goa, 18–19 December 2026. Fictional synthetic data only.

An evidence-grounded, read-only motor-claims assistant for customers, Claims Executives and Claims Managers.

| Submission item | Status |
|---|---|
| Live self-hosted demo | [https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/](https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/) |
| API + Swagger | [POST /ask](https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/ask) · [Interactive docs](https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/docs) |
| Official automated score | [110/110 live — final URL](SCORECARD.md) |
| Walkthrough video | [Watch the recorded walkthrough (Google Drive)](https://drive.google.com/drive/folders/1TYaGRW0q6DgScQltuKhyJAD_Jkuw6juz) |
| D9 voice demo | Included in the walkthrough video (participant-confirmed; evaluator review pending) |
| Participant | Radjou S (Cohort 3) — [@radjou](https://github.com/radjou) |

Start with [BRD.md](BRD.md), [AGENTS.md](AGENTS.md) and [PROJECT_STATUS.md](PROJECT_STATUS.md). The official kit specifications belong in hackathon/. The public repository is source-only: obtain the original participant kit separately, then place its data/, scenarios/, hackathon/ and tools/ directories locally. Keep the supplied record data, reviewed source annotations and transcription cache private. Set REVIEWED_EVIDENCE_PATH to the private annotations JSON. Without the reviewed annotation file, source-dependent features fail closed and the published local score is not reproducible. Never upload these private inputs to a public repository.

## What it does

- **Policy evidence:** “What is the reporting deadline?” — returns the applicable policy version and a deciding clause.
- **Claim computations:** “Work out the payable amount under the policy terms.” — computes depreciation and deductibles using read-only claim records and deterministic rules.
- **Authorized multimodal answers:** “When is a complaint from a recorded helpline call due for resolution?” — uses the verified transcript and grievance policy, while refusing requests beyond authorized claims access.

## How it works

![LaneSure Claims Intelligence architecture diagram](docs/lanesure-architecture.webp)

The request flow verifies the demo identity and role, then routes claim lookups and payout calculations to read-only database queries and deterministic rules. Policy questions use retrieved, cited passages with the self-hosted Qwen3-4B model to write an evidence-grounded response. Users can type or speak a question and optionally hear the response read aloud.

[Detailed architecture and recording walkthrough](VIDEO_WALKTHROUGH.md).

## Build milestones

| Milestone | Measured result |
|---|---|
| Initial deterministic baseline | 78/110 |
| Reviewed scan evidence, scope and policy dates | 106/110 |
| Local audio transcription and date extraction | 110/110 |
| Self-hosted Qwen and public Cloud Run | 110/110 live |
| Final URL revalidation | 110/110, 53/53 requests; 58/58 local test methods |

## Built with

Python 3.12, FastAPI/Uvicorn, read-only SQLite, PyMuPDF, Tesseract, python-docx, openpyxl, scikit-learn lexical hybrid search, Faster Whisper/FFmpeg, optional BGE ONNX, Qwen3-4B GGUF with llama.cpp, browser Web Speech and speechSynthesis, Docker, Google Cloud Run, GitHub, and ChatGPT for coding assistance and test review. See [OPEN_SOURCE.md](OPEN_SOURCE.md).

## Run locally
```bash
pip install -r app/requirements.txt
python app/app.py
```
POST /ask and Swagger /docs on 127.0.0.1:8000. Configure free providers with app/.env.example; never commit a key.

## Evaluate
```bash
python tools/runner.py --url http://127.0.0.1:8000/ask --questions scenarios/questions.jsonl --out answers.jsonl
python tools/score.py --scorecard SCORECARD.md
```
Latest public self-hosted URL verified; official live score 110/110, 53/53 requests, zero errors (median 3.42s, max 50.11s). Walkthrough video uploaded; D9 remains subject to evaluator review; see [SCORECARD.md](SCORECARD.md). Voice input/output demonstration is included in the submitted recording, as confirmed by the participant. See [DEPLOYMENT.md](DEPLOYMENT.md) for private build-context setup. See EVALUATION.md. No public test answers are embedded in runtime.

## Optional open-source extensions
See [OPEN_SOURCE.md](OPEN_SOURCE.md) for attribution and design choices. Install app/requirements-optional.txt separately if preparing local models. For the recording, obtain a CTranslate2-compatible Faster Whisper model locally, then run `python app/audio.py --model-dir /path/to/model`. Keep the generated hash-verified transcript cache private; set AUDIO_CACHE to its persisted directory at runtime. Enable local semantic retrieval with EMBEDDING_MODEL_DIR. Browser text and voice interface at `/`; voice depends on browser support and is not awarded until demonstrated.

Local model options: `BGE_ONNX_DIR` points to a local BGE-small-en-v1.5 ONNX model directory; `LOCAL_LLM_DIR` points to a Qwen2.5 CT2 INT8 model directory. Qwen 0.5B ran but did not meet answer-quality checks, so keep disabled for the contest baseline. See EVALUATION.md for actual independent measurements and OPEN_SOURCE.md for attribution. Offline ASR also requires FFmpeg.

## Open-source Qwen3-4B and voice

LaneSure runs the open-source Qwen3-4B model locally inside the Cloud Run service using llama.cpp, with no OpenRouter or Nemotron dependency. The model is used for evidence-grounded answers to policy and claims questions after the application retrieves relevant document passages; authorization checks, database lookups and payout calculations stay in deterministic application code. Users can enter questions by typing or using audio input through the browser microphone. They can also select **Read aloud** to hear the assistant’s answer.

## Optional self-hosted Qwen3-4B

The locally validated CPU-only model candidate runs without OpenRouter via llama.cpp on private loopback. See [SELF_HOSTED.md](SELF_HOSTED.md) for local and private cloud-canary setup and [EVALUATION.md](EVALUATION.md) for measured 8/8 model probes, 58 passing local unit tests and 110/110 official automated points. The public self-hosted candidate is now validated at 110/110 live; the old hosted service remains separate. Latest UI is visible on the final public URL; the official scorer was rerun against that URL. Latest local validation: 58/58 unit tests and 110/110 automated points. See [VIDEO_WALKTHROUGH.md](VIDEO_WALKTHROUGH.md) for the architecture diagram and recording checklist. The walkthrough is linked in the submission table; the Drive folder and playback were verified; D9 is included in the video per participant confirmation, and judging remains pending. The previous observed recording length was 6:32; the brief requests 8–10 minutes. See the [requirements audit](REQUIREMENTS_AUDIT.md) for remaining gaps.


## Optional human review and feedback memory

The optional HITL path records safe, cited generic model answers in a separate feedback database for review. A human must approve an entry before reuse, and reuse requires the same question, role, and retrieved-evidence fingerprint. It does not alter the four-field /ask response or claims database. The feature is disabled by default. See [HITL_FEEDBACK.md](HITL_FEEDBACK.md) for configuration, reviewer endpoints, privacy boundaries, and Cloud Run persistence notes.
