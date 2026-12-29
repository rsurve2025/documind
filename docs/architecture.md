# Architecture
```mermaid
flowchart LR
  D[Markdown docs] --> I[Split at headings] --> X[BM25 index in memory]
  Q[POST /ask] --> X --> G{Confidence >= 0.5?}
  G -- no --> R[Decline]
  G -- yes --> M[Model, or top passage] --> A[Answer and citations]
```
- `core.py`: ingestion, search, refusal, generation. `api.py`: HTTP and web page.
- The index is rebuilt at startup, which is fine for small corpora only.
- Retrieved text is marked as data in the prompt. This lowers, but does not remove, prompt injection risk.
