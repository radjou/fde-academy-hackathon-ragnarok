# LaneSure Claims Intelligence

Built for FDE Academy RAGnarök, Goa, 18–19 December 2026. Fictional synthetic data only.

| Submission item | Status |
|---|---|
| Live self-hosted demo | [https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/](https://lanesure-selfhosted-canary-335139763249.asia-south1.run.app/) |
| Official automated score | [110/110 live](SCORECARD.md) |
| Walkthrough video | [Watch the recorded walkthrough (Google Drive)](https://drive.google.com/drive/folders/1TYaGRW0q6DgScQltuKhyJAD_Jkuw6juz) |
| D9 voice demo | Included in the walkthrough video (participant-confirmed; evaluator review pending) |

Start with [BRD.md](BRD.md), [AGENTS.md](AGENTS.md) and [PROJECT_STATUS.md](PROJECT_STATUS.md). The official kit specifications belong in hackathon/. The public repository is source-only: obtain the original participant kit separately, then place its data/, scenarios/, hackathon/ and tools/ directories locally. Keep the supplied record data, reviewed source annotations and transcription cache private. Set REVIEWED_EVIDENCE_PATH to the private annotations JSON. Without the reviewed annotation file, source-dependent features fail closed and the published local score is not reproducible. Never upload these private inputs to a public repository.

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
Live public self-hosted URL verified; official live score 110/110. Walkthrough video uploaded; D9 remains subject to evaluator review; see [SCORECARD.md](SCORECARD.md). Voice input/output demonstration is included in the submitted recording, as confirmed by the participant. See [DEPLOYMENT.md](DEPLOYMENT.md) for private build-context setup. See EVALUATION.md. No public test answers are embedded in runtime.

## Optional open-source extensions
See [OPEN_SOURCE.md](OPEN_SOURCE.md) for attribution and design choices. Install app/requirements-optional.txt separately if preparing local models. For the recording, obtain a CTranslate2-compatible Faster Whisper model locally, then run `python app/audio.py --model-dir /path/to/model`. Keep the generated hash-verified transcript cache private; set AUDIO_CACHE to its persisted directory at runtime. Enable local semantic retrieval with EMBEDDING_MODEL_DIR. Browser text and voice interface at `/`; voice depends on browser support and is not awarded until demonstrated.

Local model options: `BGE_ONNX_DIR` points to a local BGE-small-en-v1.5 ONNX model directory; `LOCAL_LLM_DIR` points to a Qwen2.5 CT2 INT8 model directory. Qwen 0.5B ran but did not meet answer-quality checks, so keep disabled for the contest baseline. See EVALUATION.md for actual independent measurements and OPEN_SOURCE.md for attribution. Offline ASR also requires FFmpeg.

### Optional OpenRouter LLM

The configured hosted LLM is NVIDIA Nemotron 3 Ultra (`nvidia/nemotron-3-ultra-550b-a55b:free`) through OpenRouter's free endpoint. Copy `app/.env.example` to `app/.env`; keep both `LLM_CHAIN` and `OPENROUTER_API_KEY` there. The key is read only by the optional generic-evidence answer path; deterministic claim authorization, database access, and payout calculations remain in application code. The direct Nemotron smoke request returned `OK`; independent answer-quality checks remain pending. Free endpoint availability and rate limits can change.

To prepare public model weights separately (no API credentials required), install the optional requirements and use `python tools/prepare_local_models.py --asr --dense`. Run `python app/audio.py --model-dir models/whisper-base-en`; set `BGE_ONNX_DIR=models/bge-small-en` for dense search. The optional experimental `--llm` downloads a model that did not pass our independent answer checks.

## Optional self-hosted Qwen3-4B

The locally validated CPU-only model candidate runs without OpenRouter via llama.cpp on private loopback. See [SELF_HOSTED.md](SELF_HOSTED.md) for local and private cloud-canary setup and [EVALUATION.md](EVALUATION.md) for measured 8/8 model probes, 58 passing local unit tests and 110/110 official automated points. The public self-hosted candidate is now validated at 110/110 live; the old hosted service remains separate. Latest question-echo fix and contained conversation/composer UI are in GitHub (UI `1fba2de`), not yet deployed. Latest local validation: 58/58 unit tests and 110/110 automated points. See [VIDEO_WALKTHROUGH.md](VIDEO_WALKTHROUGH.md) for the architecture diagram and recording checklist. The walkthrough is linked in the submission table; the Drive folder and playback were verified; D9 is included in the video per participant confirmation, and judging remains pending.
