# Human review and feedback memory

This is an optional add-on around the existing /ask path. It does not change the official four-field JSON response (answer, value, sources, refused), the read-only claims database, deterministic claim calculations, role checks, or model configuration.

## Behavior

1. A generic document question follows the existing evidence retrieval and model path.
2. If FEEDBACK_DB_PATH is configured, a safe, cited model answer is stored as pending along with the exact question, requesting synthetic user and conversation ID, role, retrieved evidence excerpts/citations, and a SHA-256 context fingerprint.
3. The UI lets the requester mark the answer helpful or flag it for review. Requester feedback never approves an answer.
4. An authorized human reviewer reads pending items and chooses approve or reject using the protected review API.
5. Only an approved entry with the same normalized question, same role, and exact same retrieved evidence fingerprint can be reused. A changed source/evidence, question, or role goes through the existing model path again.
6. A needs-review flag moves an approved entry back to pending. Rejected, refused, uncited, not-found, claim-ID, and detected PII-bearing questions are not reused.

The store is a separate SQLite database. Feedback read/write failures are fail-open: /ask continues through its existing retrieval/model path. The feature is disabled unless FEEDBACK_DB_PATH is set.

## Configuration

For a local demo, set FEEDBACK_DB_PATH to a writable location outside source control, for example ./runtime/feedback.sqlite3. Keep the directory out of Git. Set FEEDBACK_REVIEW_TOKEN through a secret manager or a local environment variable; never put it in source, .env.example, logs, or a command that records shell history.

Reviewer endpoints:

- GET /review/pending with header X-Feedback-Review-Token: <secret> lists pending answer, question, role, evidence context, and requester feedback.
- POST /review/{answer_id} with the same header and JSON {"decision":"approve","reviewer_id":"reviewer-1","note":"Verified against cited clause"} approves. Use "reject" to reject.
- POST /feedback records answer_id, boolean helpful, and the verified demo user. This endpoint cannot approve.

The review token is a shared-secret demo gate. For production, replace it with authenticated reviewer identity, authorization, audit retention, and rate limiting.

## Cloud Run persistence

The SQLite database must live on durable storage to survive instance replacement and scale-to-zero. A path in /tmp or the container filesystem is ephemeral and is suitable only for a disposable single-instance demonstration; approved answers can disappear after a restart. Do not mount a shared Cloud Storage FUSE bucket as SQLite storage. Before using this feature for durable Cloud Run learning, attach a supported durable single-writer storage layer or migrate the small feedback store to Cloud SQL. No Cloud Run deployment/configuration was changed by this feature branch.
