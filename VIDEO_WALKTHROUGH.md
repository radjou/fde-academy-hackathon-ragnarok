# LaneSure — recording walkthrough

The official walkthrough is 8–10 minutes in English. Keep the URL and citations readable; do not show secrets, private participant records or the answer key.

## Architecture (show this diagram)

```mermaid
flowchart TD
    A["Private data room: PDFs, scans, images, DOCX, XLSX, WAV"] --> B["Ingestion and reviewed evidence / hash-verified ASR"]
    B --> C["Chunks + metadata: file, locator, scope, dates"]
    C --> D["Hybrid lexical retrieval and ranking"]
    U["Browser: text or push-to-talk"] --> E["POST /ask: validation, role, identity and safety"]
    E --> F{"Authorized intent and route"}
    F -->|Decline| G["Safe refusal"]
    F -->|Claim or calculation| H["Read-only data lookup and deterministic policy rules"]
    F -->|Document question| D
    D --> I["Evidence selection + local Qwen3-4B / llama.cpp"]
    H --> J["Answer, value, sources, refused"]
    I --> J
    G --> J
    J --> K["Contained chat: citations, origin badge, read aloud"]
```

The language model is private loopback and not responsible for unrestricted SQL or approvals. Reviewed scan evidence is hash-bound; unreadable evidence fails closed. Optional dense retrieval was measured locally, not enabled by default in the cloud.

## Recording order

| Time | Show |
|---|---|
| 0:00–1:55 | Original requirements, first-hour plan, commit history, AI tooling and failure/fix; baseline 78 → 106 → 110 |
| 1:55–3:25 | Repository, ingestion/retrieval/domain/service/model/audio modules, README, private-data boundaries, eval and scorecard |
| 3:25–7:35 | This diagram; live URL; scenario from each level, read-only payout, multimodal evidence, refusal, source locators, actual voice in/out (D9), genuine LLM-origin badge; retrieval benchmark |
| 7:35–9:10 | Trade-offs, limitations, next-week plan, real-insurer controls and lessons |

Use the private recording guide for the exact synthetic demo prompts. Voice is judged from the recording, not the automated scorer. The prior public revision scored 110/110, and the new UI patch passed 110/110 locally. Verify the latest deployed revision before recording. Video link, actual D9 demonstration and final submission remain pending.

## Submission

Upload an unlisted video or use an anyone-with-link viewable recording link. Check in an incognito window, then update the README submission table and commit. Do not claim hidden-test accuracy or production authentication.
