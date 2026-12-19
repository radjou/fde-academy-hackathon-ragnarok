# Deploy the private build to Cloud Run

The public GitHub repository is source-only. The synthetic participant data, reviewed evidence annotations, and prepared audio transcript must stay in a private deployment archive and private Cloud project. Never add them to GitHub. The archive contains synthetic contest records only; the request's `user.id` and `user.role` simulate authentication and are not production authentication.

## Before deploying

1. Create or select a Google Cloud project, enable billing, and open Cloud Shell for that project.
2. Upload the latest private deployment archive to Cloud Shell. Keep the archive and build artifacts private.
3. Unpack it and confirm the active project:

```bash
unzip LaneSure_private_deploy_latest.zip -d lanesure-deploy
cd lanesure-deploy
gcloud config get-value project
```

The build uses the included Dockerfile. Cloud Run source deployment uses that Dockerfile when present. Required APIs can be enabled in Cloud Shell with:

```bash
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
```

## Store the OpenRouter key as a secret

Do not paste the key into a command, source file, chat, GitHub, or deployment log. Enter it at the silent prompt below. Create the secret once; for later rotations, skip the create command and add a new secret version.

```bash
gcloud iam service-accounts create lanesure-run --display-name="LaneSure Cloud Run service"
gcloud secrets create openrouter-api-key --replication-policy=automatic
read -rsp "OpenRouter API key: " OPENROUTER_KEY
printf '\n'
printf '%s' "$OPENROUTER_KEY" | gcloud secrets versions add openrouter-api-key --data-file=-
unset OPENROUTER_KEY
RUN_SA="$(gcloud iam service-accounts describe lanesure-run --format='value(email)')"
gcloud secrets add-iam-policy-binding openrouter-api-key \
  --member="serviceAccount:$RUN_SA" \
  --role="roles/secretmanager.secretAccessor"
```

If the `lanesure-run` service account already exists, skip its create command. Cloud Run's service identity must have Secret Manager Secret Accessor permission for the referenced secret.

## Deploy

The configured LLM is NVIDIA Nemotron 3 Ultra through OpenRouter. Its chain string is configuration, not a key. The API key itself is injected from Secret Manager.

```bash
LLM_CHAIN='https://openrouter.ai/api/v1|nvidia/nemotron-3-ultra-550b-a55b:free|OPENROUTER_API_KEY'

gcloud run deploy fde-academy-hackathon-ragnarok \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --service-account="$RUN_SA" \
  --min 0 --max 1 --memory 2Gi --cpu 1 --timeout 60s \
  --set-env-vars="AUDIO_CACHE=/srv/runtime/audio,LLM_CHAIN=$LLM_CHAIN" \
  --set-secrets="OPENROUTER_API_KEY=openrouter-api-key:latest"
```

The public endpoint is intended only for this synthetic hackathon demo. The one-model free endpoint can be rate limited; claim access and payout paths remain deterministic, while an unavailable model may lead to a safe `not_found` response for generic document questions. No additional provider is configured.

Cloud Run, Cloud Build, Artifact Registry and Secret Manager usage may consume free credits or incur charges depending on account eligibility and usage. Review the selected project and billing page. The service is configured with zero minimum and one maximum instance.

## Verify the live service

Copy the service URL printed by deployment. Check:

```bash
curl -fsS "https://YOUR-SERVICE/health"
```

Then open `https://YOUR-SERVICE/docs` and `https://YOUR-SERVICE/`. From the private full participant project, run the unchanged official runner against the live URL and score those answers locally:

```bash
python tools/runner.py --url https://YOUR-SERVICE/ask --questions scenarios/questions.jsonl --out answers.jsonl
python tools/score.py --answers answers.jsonl --scorecard SCORECARD.md
```

Keep the participant answer key off the service and out of its container. Record live scores separately from the local 110/110 result. Test a status, a payable amount, a refusal, and a document-citation question. Test the browser voice interaction over HTTPS before claiming D9; the current interface depends on supported browser speech APIs.

The live URL and live scorecard are still pending. Do not mark them complete until verified.

## Optional self-hosted alternative

See [SELF_HOSTED.md](SELF_HOSTED.md) for the isolated private canary with Qwen3-4B GGUF / llama.cpp. It requires no OpenRouter key, uses an 8-vCPU/8-GiB single-instance CPU configuration, and must pass cloud validation before replacing the existing deployment. The primary deployment instructions above remain valid for the original endpoint.


## Optional HITL feedback memory

The feedback feature is off unless FEEDBACK_DB_PATH is configured. For a local, disposable demo, point it to a writable SQLite file outside Git, and provide FEEDBACK_REVIEW_TOKEN from a secret manager. The human reviewer uses GET /review/pending and POST /review/{answer_id}; the UI helpful / needs-review controls only submit feedback and cannot approve.

Cloud Run's container filesystem and /tmp are ephemeral. Do not use those paths for durable learning: approved answers may be lost when an instance is replaced or scaled to zero. Do not place SQLite on a shared Cloud Storage FUSE mount. Use a supported durable single-writer storage design or move this isolated store to Cloud SQL before relying on cross-revision persistence. This feature branch does not change the deployed service or its secrets. Full details are in HITL_FEEDBACK.md.
