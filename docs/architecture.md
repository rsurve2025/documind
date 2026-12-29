# DocuMind architecture

## 1. Problem and boundaries
Answer questions from a controlled set of markdown docs, show the source, decline when evidence is weak.
Out of scope: chat memory, per-user document permissions, non-markdown sources, live doc syncing.

## 2. Components
```mermaid
flowchart TB
  subgraph Offline
    M[Markdown folder] --> C[Chunker] --> EM[Embedding model] --> Q[(Qdrant)]
  end
  subgraph Online
    U[Client] --> API[FastAPI] --> R[retrieve]
    R --> Q
    R --> K[BM25 in memory]
    R -->|score ok| G[generate] --> LLM[Chat model]
    R -->|score low| D[decline]
    G -->|no valid citation| D
  end
  P[Prometheus] --> API
  M --> K
```
| Module | Responsibility |
|---|---|
| `config.py` | Settings from environment or `.env` |
| `rag.py` | Chunking, indexing, LangGraph flow, prompt |
| `ingest.py` | One-shot indexing job |
| `api.py` | HTTP, API key, rate limit, errors |
| `monitoring.py` | Request count and latency |

## 3. Request sequence
```mermaid
sequenceDiagram
  Client->>API: POST /ask
  API->>API: validate, check key and rate limit
  API->>Qdrant: embed question, top 5
  API->>BM25: top 5
  API->>API: rank fusion, keep 4, check dense score
  API->>Model: docs and question (only if score passes)
  API->>API: keep citations that exist
  API-->>Client: answer, citations, confidence, latency
```

## 4. Contracts
Request: `{"question": "3 to 500 characters"}`, header `X-API-Key` when configured.
Response: `answer`, `citations[{n,url,section,passage}]`, `declined`, `confidence` (top dense cosine score,
not a probability), `latency_ms.total`. Errors: 401 key, 422 input, 429 rate, 503 model or database.

## 5. Data model and ingestion
One Qdrant point per chunk: vector, text, `url` (file path), `section` (heading path). The id is a UUID of
path, section and text. Unchanged chunks keep their id, changed ones get a new id, stale ids are deleted.
Every run re-embeds everything. Changing the embedding model needs a new `COLLECTION`.

## 6. Failure modes
| Failure | Behavior | Gap |
|---|---|---|
| Model or Qdrant down during a request | 503, logged | no circuit breaker |
| Collection missing at startup | process exits, Compose restarts it | no readiness endpoint |
| Ingest fails midway | old points remain, mix possible | no atomic alias swap |
| Docs change without restart | BM25 and Qdrant differ | restart after ingest |
| Slow model | 120 s timeout, 2 retries | a request can take minutes |

## 7. Security
Threats: injected text in docs, key guessing, request floods, leaking questions.
Controls: prompt marks docs as data, constant-time key check, length and rate limits, non-root container,
localhost port. Not covered: TLS, per-user keys, content filtering. Rejected requests still reach no model,
but failed key attempts are not rate limited.

## 8. Operations and scaling
Alerts: 5xx ratio above 5% and app down. No alert delivery, tracing, token or quality metrics.
More replicas would each hold BM25 and their own rate counter. Fix with Qdrant sparse vectors and a gateway limit.

## 9. What has been verified
Unit tests (fake models). `scripts/e2e.sh` passed locally with a real Qdrant 1.15.1 and stub models.
Not verified: real models, answer quality, Docker Compose, Prometheus, load.
