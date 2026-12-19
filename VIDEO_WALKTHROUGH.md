# LaneSure — recording walkthrough

The official walkthrough brief asks for an 8–10 minute English screen recording. The uploaded recording reviewed for this guide is **6:31.7**. The timecodes below match that recording; they are playback markers, not a suggestion to stretch it. If this is the final submission video, note that it is shorter than the requested duration.

Keep the live URL and citations readable. Do not show secrets, private participant records or the answer key.

## Architecture

![LaneSure Claims Intelligence architecture diagram](docs/lanesure-architecture.webp)

The diagram covers the `POST /ask` flow: typed or browser-microphone input; demo role and identity checks; safe intent routing; read-only database lookups and deterministic calculations; policy evidence ingestion and retrieval; self-hosted Qwen3-4B answer writing; and structured answers with values, citations and refusal state. The UI can optionally read answers aloud. Demo identities are synthetic, so this is not production authentication.

The language model does not run database queries, perform authorization or calculate payouts. The app supplies retrieved evidence and deterministic values to the answer writer. Offline transcription and browser speech input are distinct features.

## Actual recording timecodes

| Time | What is spoken or shown |
|---|---|
| 00:00–00:51 | Hackathon brief, LaneSure goal, data-room challenges and order of work. |
| 00:51–01:59 | GitHub repository tour: ingestion, evidence handling, audio transcription and project URL. |
| 01:59–03:32 | Architecture diagram and explanation of chunking, metadata, role checks, routing, the local Qwen model and response fields. |
| 03:32–04:05 | Switch to the live app and introduce the role/demo. The spoken policy question begins at about 04:05. |
| 04:05–04:30 | Voice question: “Under the current private car wording, how soon after a loss must an own-damage claim be intimated?” |
| 04:30–04:40 | Answer appears: 48 hours, with `15_Policy_Wording_Private_Car_v5.pdf, clause F1` visible as the citation. A Read aloud control is visible. |
| 04:40–05:00 | Return to the app’s empty conversation before the next prompt. |
| 05:00–05:25 | Enter the total-loss question for claim `CL-26-0002389`; the answer appears by about 05:20. |
| 05:25–05:30 | Show the assessed payable amount, ₹274,000, and its policy/database citations. |
| 05:30–06:31.7 | Closing summary, spoken 110/110 automated-score claim, future improvements and thank-you. |

The recording shows one policy question asked by voice and one total-loss calculation. The Read aloud control is visible on screen; verify in playback that an assistant-spoken answer is audible before describing voice output as demonstrated.

## Coverage to be aware of

The recording does not show a separate standard payout example, privacy refusal, grievance answer from the helpline audio, scanned-circular answer, LLM-origin badge, or retrieval measurements. The 110/110 result is stated in the closing narration, but the scorer report is not shown on screen. Avoid describing these as live demonstrations unless a clip or other submission evidence shows them.

The official brief asks for a scenario from each level, a refusal, one answer from a scan/image/recording, voice in and out for D9, retrieval measurements, repository walkthrough and personal trade-offs. The timestamp index above records what is actually in this clip; use a retake or supplemental recording if you need to demonstrate the missing items.

## Submission checks

- Keep the video publicly viewable by link and test it in a signed-out window.
- Keep credentials and private participant data off screen.
- Link the submitted video in the README.
- Do not claim production authentication or hidden-test accuracy without evidence.
