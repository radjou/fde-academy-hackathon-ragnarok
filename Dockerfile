# Packs the assistant and synthetic LaneSure data into a container for Cloud Run.
FROM python:3.12-slim
# Tesseract reads scanned pages. Remove it if using a vision model instead.
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr ffmpeg && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY app/requirements.txt app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt
COPY . .
# The API key is injected at runtime from Secret Manager, never baked into this image.
ENV LLM_CHAIN="https://openrouter.ai/api/v1|nvidia/nemotron-3-ultra-550b-a55b:free|OPENROUTER_API_KEY"
CMD ["python", "app/app.py"]
