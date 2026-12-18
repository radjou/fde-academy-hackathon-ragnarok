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
Live URL, video and live evaluation pending; local evaluation is documented. See EVALUATION.md. No public test answers are embedded in runtime.

## Optional open-source extensions
See [OPEN_SOURCE.md](OPEN_SOURCE.md) for attribution and design choices. Install app/requirements-optional.txt separately if preparing local models. For the recording, obtain a CTranslate2-compatible Faster Whisper model locally, then run `python app/audio.py --model-dir /path/to/model`. Keep the generated hash-verified transcript cache private; set AUDIO_CACHE to its persisted directory at runtime. Enable local semantic retrieval with EMBEDDING_MODEL_DIR. Browser text and voice interface at `/`; voice depends on browser support and is not awarded until demonstrated.
