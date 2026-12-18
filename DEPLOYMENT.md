# Private build context and live demo

The public GitHub repository is source-only. The official synthetic participant inputs, verified source annotations and local ASR cache belong in a private build context. Do not commit these to GitHub. Do not use real customer data with the hackathon authentication contract.

## Prerequisites

- Google Cloud account/project with billing enabled and free credits or an existing container hosting account. Review quotas and costs; zero cost cannot be guaranteed.
- Download the private deployment ZIP from your own saved files. Keep it in a private directory or a private project. The archive contains the participant data and transcript cache. Do not send it to a public bucket or public image registry.
- The deployment ZIP includes server source and private data, not model weights or grader keys. Local Qwen/BGE models are optional and not enabled by default. The 110/110 baseline uses offline prepared evidence, not live model calls.

## Cloud Shell (user's own project)

Upload the ZIP to Cloud Shell using its Upload file action. In Cloud Shell:

```bash
unzip LaneSure_private_deploy.zip -d lanesure-deploy
cd lanesure-deploy
gcloud config get-value project
# Review your selected project, billing and IAM before deploying.
gcloud run deploy fde-academy-hackathon-ragnarok \
  --source . --region asia-south1 --allow-unauthenticated \
  --min-instances 0 --max-instances 1 --memory 2Gi --cpu 1 --timeout 60s \
  --set-env-vars AUDIO_CACHE=/srv/runtime/audio,LLM_CHAIN=
```

Cloud Build and the resulting container image must be private to your account/project. The public HTTP demo is permitted only for the fictional contest dataset; the request role/id contract simulates sign-in and is not production authentication. No endpoints expose raw documents or database files. Do not expose keys or real data. If deploy is blocked on IAM/billing, resolve in Cloud Console; do not create publicly readable storage.

The API URL printed by Cloud Run is the required endpoint. Open /health, /docs and /, then run the official runner from your private full project and record actual live metrics:

```bash
python tools/runner.py --url https://YOUR-SERVICE/ask --questions scenarios/questions.jsonl --out answers.jsonl
python tools/score.py --scorecard SCORECARD.md
```

Do not label local scores as live. Add live URL, video URL and verified live scorecard to the public repo after testing. Record the voice demonstration in Chrome/Edge on HTTPS (microphone detection, speak the response, show clause citation). Keep the service available until the contest's 11 AM deadline, then remove it if no longer needed.
