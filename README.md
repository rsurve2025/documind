# DocuMind
Cited question answering over markdown docs (LangChain, LangGraph, Qdrant, FastAPI). Declines on weak evidence.

## Run with Docker
    docker compose up -d qdrant ollama
    docker compose exec ollama ollama pull qwen3-embedding:0.6b
    docker compose exec ollama ollama pull gemma4:12b
    docker compose up --build          # http://localhost:8000
Check each model's card for license and memory needs first. `gemma4:12b` is a configurable default I have not verified.

## Run without containers for the app
Needs Python 3.12, Qdrant on :6333 and Ollama on :11434.

    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.lock && pip install --no-deps -e .
    python -m documind.ingest
    uvicorn documind.api:create_app --factory

Tests (no network, fake models): `ruff check . && pytest -q`. Live eval: `python evals/run.py`.

Own docs: set `DOCS_DIR`, re-run ingest, restart. In Docker, rebuild or mount the folder.
Auth: set `API_KEY`; clients send `X-API-Key`. In the web page run `localStorage.apiKey='...'` in the console.

## Status
Unit tests pass with in-memory Qdrant and fake models. `bash scripts/e2e.sh` passed against a real Qdrant with stub models (needs `docker run -p 127.0.0.1:6333:6333 qdrant/qdrant:v1.15.1`). Not yet run: Docker Compose, real models, live eval.

## Before production
TLS, shared rate limiting, real user auth, calibrated threshold, reviewed eval set on the real corpus, metrics and alerts, backups, load test.

## Real Kubernetes docs
`bash fetch_docs.sh`, then set `DOCS_DIR=data/k8s`, ingest and restart (app run without containers). The eval questions still target the sample docs.

Rate limit: `RATE_LIMIT` requests per minute, per process.

## Monitoring and docs
`/metrics` is scraped by Prometheus (`docker compose up`, port 9090). Grafana, tracing and alert delivery are not set up.
Spike: `bash fetch_docs.sh && python spikes/chunking.py`.
See `docs/decisions.md` and `docs/spikes.md`.
