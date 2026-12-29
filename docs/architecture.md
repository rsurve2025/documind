# Architecture
## Components
```mermaid
flowchart LR
  U[Browser or client] -->|POST /ask| A[FastAPI]
  A --> R[retrieve]
  R --> Q[(Qdrant: dense)]
  R --> B[BM25 in memory]
  R --> G{dense score >= MIN_SCORE}
  G -->|yes| L[generate: chat model]
  G -->|no| D[decline]
  L -->|no valid citation| D
  M[Markdown] --> I[ingest job] --> E[embedding model] --> Q
  M --> B
```
`retrieve`, `generate` and `decline` are LangGraph nodes. Models sit behind an OpenAI-compatible API.

## Data
Chunks split at headings, then at 1500 characters with 150 overlap. Metadata: file path and heading path.
The id is a UUID of path, section and text, so ingest upserts and removes stale points.

## Decisions
| Decision | Why | Cost |
|---|---|---|
| LangGraph | Refusal path is explicit and testable | Extra dependency |
| Hybrid with rank fusion | Keywords catch exact names, vectors catch rewording | BM25 is per process and loaded at start |
| Gate on dense score | Cheap, skips the model on weak evidence | Depends on the embedding model; exact-term matches can be refused |
| Require citations | Blocks uncited answers | Does not prove the claim is supported |

## Failures
Model or database errors at request time return 503 and are logged. Startup fails if the collection is missing.
`/healthz` shows only that the process is alive.

## Security
Optional shared API key, question length limit, port bound to localhost in Compose, non-root app.
Prompt injection is reduced by instructions, not prevented. Question text is not logged by the app's own log line.

## Scaling limits
BM25 memory grows with the corpus. Restart after ingest so both indexes match. Ingest is not zero-downtime.
