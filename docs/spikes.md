# Spikes (open questions to test before building more)
| Question | How to test | Done when |
|---|---|---|
| Do embeddings beat BM25? | 50 reviewed questions on a pinned Kubernetes docs version | recall@5 and MRR table |
| Does a reranker pay for its delay? | Same set, measure p95 latency | Keep or drop, with numbers |
| Is 0.5 the right refusal threshold? | Add 15 unanswerable questions, sweep values | Correct vs false refusal table |
| Which models fit the hardware? | Check model cards for ID, license, memory | Choice recorded here |

Finding so far: word matching caused 1 false refusal in 6 answerable smoke questions.
