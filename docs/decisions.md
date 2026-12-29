# Design decisions: documind

## 1. Orchestration
- Chosen: LangGraph
- Rejected: plain chain: refusal path harder to test; agent loop: not needed for one retrieval
- Cost: more dependencies
- Revisit when: flow stays a single branch for long

## 2. Retrieval
- Chosen: dense + BM25, rank fusion
- Rejected: dense only: misses exact resource names; BM25 only: misses rewording (not yet measured here)
- Cost: two indexes to keep in step
- Revisit when: spike 2 shows no gain

## 3. Store
- Chosen: Qdrant
- Rejected: pgvector: fine if Postgres already exists; FAISS: no server-side updates
- Cost: one more service
- Revisit when: the team standardizes on Postgres

## 4. Chunking
- Chosen: headings, then 1500 characters
- Rejected: fixed size only: loses section names used in citations
- Cost: uneven chunk sizes
- Revisit when: spike 2 on embeddings favors another size

## 5. Refusal
- Chosen: dense score gate plus required citation
- Rejected: model self-judgment only: costs a call and is hard to tune
- Cost: threshold depends on the embedding model
- Revisit when: spike 3 is run

## 6. Monitoring
- Chosen: Prometheus metrics and two alerts
- Rejected: logs only: no latency history
- Cost: no tracing or quality monitoring, alerts are not routed
- Revisit when: there are real users
