# DocuMind
Question answering over markdown docs, with citations, that declines when evidence is weak.

## Run locally (Python 3.12)
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -e ".[dev]"
    uvicorn documind.api:app --reload                    # open http://localhost:8000
Or: `docker compose up --build`

Check it: `ruff check . && pytest -q && python evals/run.py`

Use your own docs: set `DOCS_DIR` to a folder of markdown files.
Use a model: set `LLM_URL` and `LLM_MODEL` as shell variables (`.env.example` lists them; the app does not load `.env` itself).

## Results
Smoke eval (`python evals/run.py`, 8 hand-written questions, tiny sample corpus):
recall@5 1.00, MRR 1.00, correct refusals 2/2, false refusals 1/6. This says little about real docs.

## Limitations
Keyword search only. No embeddings, reranker or Qdrant yet. Sample docs, not the real Kubernetes docs.
Without a model the answer is the top passage. The model path is untested. No demo GIF or deployment.
A citation shows the source used; it does not prove the model's claim is supported.
