# DocuMind spikes and design decisions
Evidence: **measured** (a script here produced it), **reasoned** (judgment), **open** (needs a run).

## S1. How should the flow be orchestrated?
Context: two outcomes, answer or decline, and the decline must be testable.
Options: (a) plain functions, fewest dependencies, but branching is implicit; (b) LangChain chain, concise,
branches are awkward; (c) LangGraph, explicit nodes and edges; (d) agent loop, can re-search, but costs more
calls and is less predictable.
Decision: (c), and because you asked for frameworks. Evidence: reasoned. Trade-off: heavier than (a) for this size.
Reconsider if: multi-step retrieval is needed, or the graph never grows.

## S2. Dense, keyword or hybrid retrieval?
Context: docs questions mix exact names (`StatefulSet`) with paraphrases.
Options: dense handles rewording and can miss identifiers; BM25 the reverse; hybrid covers both but runs two indexes.
Fusion: rank-based (k=60), because BM25 and cosine scores are not comparable.
Evidence: open for the comparison. Only BM25 has been measured (S4).
Test: 50 reviewed questions, three retrievers, recall@5 and MRR. Keep hybrid only if it beats both by 0.03.

## S3. Which vector store?
Options: FAISS (fast library, you build persistence and updates); pgvector (good if Postgres exists);
Qdrant (server, filtering, sparse vector support for later).
Decision: Qdrant. Evidence: reasoned, plus a measured wiring check in `scripts/e2e.sh`.
Finding: server 1.21 with client 1.15 raised a compatibility warning, so the server is pinned to 1.15.1.

## S4. How big should chunks be?
Method: `spikes/chunking.py`, BM25 only, 12 questions, release-1.37 concept docs, page-level match,
character splitting without headings.
| Size | Chunks | recall@5 | MRR |
|---|---|---|---|
| 800 | 3821 | 0.75 | 0.43 |
| 1500 | 1907 | 0.67 | 0.40 |
| 2500 | 1128 | 0.75 | 0.43 |

Reading: one question separates the results, so no size wins. The app also splits by heading first, which
this did not test. Decision: keep 1500, evidence weak. Next: rerun with the app's own chunker and embeddings.

## S5. When should it decline?
Options: dense score threshold (cheap, model-specific); ask the model to judge (extra cost); reranker score
(better separation, another model).
Decision: threshold, then drop answers without a valid citation. Evidence: open. 0.45 is a placeholder.
Test: 50 answerable and 15 unanswerable, sweep 0.2 to 0.8, require 90% correct refusals, then minimize false ones.
Risk: a keyword-only match can be refused, since the gate ignores BM25.

## S6. How much can a citation be trusted?
The code checks that a cited number refers to a retrieved passage. It cannot check that the passage supports
the sentence, or catch one valid citation beside unsupported claims.
Options: prompt only; judge model; claim-by-claim entailment check.
Decision: prompt plus number check for now. Evidence: open. Test: 20 manual checks and a judge, report the error rate.

## S7. Where do the models run?
Options: hosted API (easy, data leaves, costs per token); Ollama (local, simple); vLLM (GPU throughput).
Decision: any OpenAI-compatible endpoint, Ollama by default. Evidence: reasoned. Real models are untested.
Test: check each model card, then record memory, p95 latency and quality.

## S8. Reranker?
Would add delay and memory. Not built. Adopt if MRR rises by 0.05 within a latency budget set beforehand. Open.
