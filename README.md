# LaneSure Claims Intelligence

Built for FDE Academy RAGnarök, Goa, 18–19 December 2026. Fictional synthetic data only.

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
Live URL, video and live evaluation pending; verified local score 110/110, see [SCORECARD.md](SCORECARD.md). Live voice not demonstrated. See [DEPLOYMENT.md](DEPLOYMENT.md) for private build-context setup. See EVALUATION.md. No public test answers are embedded in runtime.

## Optional open-source extensions
See [OPEN_SOURCE.md](OPEN_SOURCE.md) for attribution and design choices. Install app/requirements-optional.txt separately if preparing local models. For the recording, obtain a CTranslate2-compatible Faster Whisper model locally, then run `python app/audio.py --model-dir /path/to/model`. Keep the generated hash-verified transcript cache private; set AUDIO_CACHE to its persisted directory at runtime. Enable local semantic retrieval with EMBEDDING_MODEL_DIR. Browser text and voice interface at `/`; voice depends on browser support and is not awarded until demonstrated.

Local model options: `BGE_ONNX_DIR` points to a local BGE-small-en-v1.5 ONNX model directory; `LOCAL_LLM_DIR` points to a Qwen2.5 CT2 INT8 model directory. Qwen 0.5B ran but did not meet answer-quality checks, so keep disabled for the contest baseline. See EVALUATION.md for actual independent measurements and OPEN_SOURCE.md for attribution. Offline ASR also requires FFmpeg.

### Optional OpenRouter LLM

The configured primary LLM is Z.ai GLM-5.3 (`z-ai/glm-5.3:free`), an open-weight model served through OpenRouter's free endpoint. Copy `app/.env.example` to `app/.env`; keep both the `LLM_CHAIN` setting and `OPENROUTER_API_KEY` there. The key is read only by the optional generic-evidence answer path; deterministic claim authorization, database access, and payout calculations remain in application code. Free model availability and rate limits can change. The key has been validated, but the previous Qwen free-route request returned 404; test GLM-5.3 with your key and complete the independent quality checks listed in `EVALUATION.md` before calling the model integration validated.

To prepare public model weights separately (no API credentials required), install the optional requirements and use `python tools/prepare_local_models.py --asr --dense`. Run `python app/audio.py --model-dir models/whisper-base-en`; set `BGE_ONNX_DIR=models/bge-small-en` for dense search. The optional experimental `--llm` downloads a model that did not pass our independent answer checks.