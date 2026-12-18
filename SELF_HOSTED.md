# Optional self-hosted Qwen3-4B

The default Dockerfile remains unchanged until a cloud canary has passed. This alternative runs official Apache-2.0 Qwen3-4B GGUF Q4_K_M weights (2,497,280,256 bytes) with llama.cpp b6500 on CPU. Both download artifacts are pinned/checksummed in `Dockerfile.selfhosted`. No model binary, credentials, private participant data or reviewed annotations are added to Git.

## Architecture and safety

- The supervisor starts llama.cpp at `127.0.0.1:8081` and LaneSure's existing API at the Cloud Run `PORT`. The model port is never public. The model has one concurrent slot and 8,192 tokens of context; the application sends at most four retrieved chunks and asks for a short JSON answer.
- `SELF_HOSTED_LLM=1` forces the loopback URL and ignores the hosted chain, legacy local selector and proxy environment. No OpenRouter API secret is needed. Rule/DB paths remain unchanged. Provider failure yields the system fallback; model process failure does not stop the API. Do not treat source membership as proof of semantic correctness.
- Exact R/S clause identifiers are derived from source text when present in grievance or surveyor page chunks. Other sources retain their original clause, section or page locators. The same strict four-key API and `X-Answer-Origin` header remain.
- CPU inference is not unlimited in throughput. Configure one request at a time for the initial canary; concurrent traffic can queue. The model is substantially larger than the old 2 GiB deployment.

## Local reproduction

Download the pinned official binary and model from the URLs in `Dockerfile.selfhosted`, verify both SHA-256 hashes, and unpack the llama.cpp binary archive. Use the private participant fixture and installed Python requirements. Set `LLAMA_SERVER` to the extracted `llama-server` path, `LLAMA_MODEL` to the GGUF path, and `LLAMA_THREADS=8`. Then:

```bash
PORT=8007 AUDIO_CACHE=runtime/audio python app/run_self_hosted.py
```

From a second terminal on that same host:

```bash
python eval/benchmark_self_hosted.py --staff-id ST-003
node eval/check_ui_dom.cjs
python tools/runner.py --url http://127.0.0.1:8007/ask --questions scenarios/questions.jsonl --out /tmp/qwen-answers.jsonl
python tools/score.py --key scenarios/key.jsonl --answers /tmp/qwen-answers.jsonl
```

The real-model benchmark checks answer content, exact clause/section (where defined), response origin and abstention. The official runner remains unchanged and targets the normal API, not model-specific questions.

## Cloud Run canary (do not overwrite live service yet)

The existing private source context `~/lanesure-deploy` contains synthetic data and cached audio. Copy it into a new folder. Download the tested backend, dark-mode UI, and candidate Dockerfile from the same GitHub revision. In Cloud Shell:

```bash
(
set -e
cd ~
CANARY="$HOME/lanesure-selfhosted-$(date +%s)"
cp -a "$HOME/lanesure-deploy" "$CANARY"
cd "$CANARY"
REV=01e5b4a4937cacf9b877419c0dc403c343fbee58
BASE="https://raw.githubusercontent.com/radjou/fde-academy-hackathon-ragnarok/$REV"
mkdir -p app/static
for F in app/app.py app/model.py app/service.py app/run_self_hosted.py app/static/index.html Dockerfile.selfhosted; do
  curl -fsSL --retry 2 "$BASE/$F" -o "$F"
done
cp Dockerfile.selfhosted Dockerfile
# Only the copied context is modified; do not bake local credentials into an image.
rm -f app/.env

gcloud run deploy lanesure-selfhosted-canary \
  --source . \
  --project project-33e6c298-4c8c-4874-b7b \
  --region asia-south1 \
  --no-allow-unauthenticated \
  --service-account=lanesure-run@project-33e6c298-4c8c-4874-b7b.iam.gserviceaccount.com \
  --min 0 --max 1 --cpu 8 --memory 8Gi --concurrency 1 --timeout 60s \
  --set-env-vars="AUDIO_CACHE=/srv/runtime/audio,SELF_HOSTED_LLM=1,LLAMA_THREADS=8"
)
```

The new service is private, scales to zero, and uses no OpenRouter secret. Image download/build may take multiple minutes. This is a proposed cloud configuration, not a measured cloud memory or latency result. Cloud Run compute, build and image storage consume credits; inspect billing and stop unused services. GPU is not required for the CPU candidate.

Test the canary in Cloud Shell using the same demo identity (the active gcloud account needs Cloud Run Invoker access):

```bash
URL=$(gcloud run services describe lanesure-selfhosted-canary --region asia-south1 --project project-33e6c298-4c8c-4874-b7b --format='value(status.url)')
curl -fsS -H "Authorization: Bearer $(gcloud auth print-identity-token)" "$URL/health"
curl -sS -i --max-time 65 -H "Authorization: Bearer $(gcloud auth print-identity-token)" -H 'Content-Type: application/json' -d '{"question":"How soon must a grievance be acknowledged?","user":{"id":"ST-003","role":"claims_executive"}}' "$URL/ask"
```

Look for `X-Answer-Origin: llm`, answer `2 working days`, and source `14_Grievance_Redressal_Policy.pdf, clause R2, page 1`. Repeat the independent checks, then the official scorer with the private fixture before directing public traffic to this configuration. No public production authentication is implied by the original synthetic demo role selector.

To see the new dark UI without making the canary public, run the authenticated proxy in Cloud Shell and choose Web Preview on port 8080 (leave the proxy running):

```bash
gcloud run services proxy lanesure-selfhosted-canary --project project-33e6c298-4c8c-4874-b7b --region asia-south1 --port 8080
```

Select Claims Executive, enter ST-003 and try the grievance sample. Check the LLM-generated badge, deciding clause and read-aloud control; verify microphone/audio manually in a supported browser. The local UI JavaScript check used simulated DOM and stub speech (real Qwen backend); it is not a visual browser or D9 test.

If validation fails, the original Cloud Run service is unaffected. Remove the trial service with:

```bash
gcloud run services delete lanesure-selfhosted-canary --region asia-south1 --project project-33e6c298-4c8c-4874-b7b
```

Delete the trial service after validation or the demo window; the existing reminder only covers the original service. Artifact Registry may retain built images and logs; clean them separately after confirming they are not referenced by another deployment.
