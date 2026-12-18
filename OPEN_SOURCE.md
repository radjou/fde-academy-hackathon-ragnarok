# Open-source reuse and attribution

We retain the official RAGnarök starter and scorer unchanged where appropriate. The LaneSure business logic, access guards, data joins and policy application are our own. Do not copy another hackathon participant's submission. This file records implementation dependencies and references.

| Project | Repository | Integration |
|---|---|---|
| Faster Whisper | https://github.com/SYSTRAN/faster-whisper | Optional CPU INT8 local ASR via library API; source hash verified and stored outside public retrieval. Models must be downloaded/prepared separately. |
| Sentence Transformers | https://github.com/huggingface/sentence-transformers | Optional local dense retrieval via library API; normalize embeddings and fuse rank lists. Apache-2.0 library; validate selected model's terms separately. |
| scikit-learn | https://github.com/scikit-learn/scikit-learn | Existing character TF-IDF retrieval. |
| PyMuPDF | https://github.com/pymupdf/PyMuPDF | Existing PDF extraction, render scanned pages; published licensing terms apply. |
| Tesseract | https://github.com/tesseract-ocr/tesseract | Existing offline OCR. |
| FastAPI | https://github.com/fastapi/fastapi | Official starter API contract. |
| python-docx / openpyxl | https://github.com/python-openxml/python-docx / https://openpyxl.readthedocs.io/ | Existing Word/Excel extraction. |
| Qwen3.8 27B | https://openrouter.ai/qwen/qwen3.8-27b:free | Configured as the primary hosted, free, open-weight answer model through OpenRouter's OpenAI-compatible API. The model is optional, can be rate-limited/unavailable, and has not yet been validated against this project's independent answer-quality checks. Confirm the model's license and terms before redistribution or self-hosting. |

Considered but not adopted wholesale: RAGFlow, Docling, Haystack, insurance claims RAG prototypes, Guardrails AI/Presidio. These have overlapping capabilities but a migration would risk our tested baseline and undermine exact claim-specific guards. No code copied from those application repositories. No claim of optional model benchmark until the required model/dependencies are available and measured.

Browser Web Speech API supplies an optional voice interface, not an offline ASR guarantee. Browser vendor processing may occur and microphone consent is requested by the browser. Use only synthetic demo information.

Local runs verified: [Systran Faster Whisper base.en](https://huggingface.co/Systran/faster-whisper-base.en) (CPU INT8), [BAAI BGE-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5) via [ONNX Runtime](https://github.com/microsoft/onnxruntime), and [Qwen2.5 0.5B Instruct CT2 INT8 conversion](https://huggingface.co/jncraton/Qwen2.5-0.5B-Instruct-ct2-int8) via [CTranslate2](https://github.com/OpenNMT/CTranslate2). The Qwen test revealed wrong evidence selection and is not enabled by default. Models are not included in public Git.