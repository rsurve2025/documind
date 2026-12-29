# Spikes: documind

## 1. Does chunk size matter for keyword search?
- Status: Done
- Method: spikes/chunking.py, BM25 only, 12 questions, Kubernetes release-1.37 concepts, page-level match, no heading split
- Result: 800: recall@5 0.75, MRR 0.43 (3821 chunks). 1500: 0.67, 0.40 (1907). 2500: 0.75, 0.43 (1128).
- Decision: Inconclusive: the gap is one question. Keep 1500 until tested with embeddings and more questions.

## 2. Does hybrid beat BM25 or dense alone?
- Status: Blocked: needs embedding model
- Method: same questions expanded to 50, compare three retrievers
- Result: none
- Decision: Hybrid kept by judgment.

## 3. Which refusal threshold?
- Status: Blocked: needs embedding model
- Method: sweep MIN_SCORE 0.2 to 0.8 with 15 unanswerable questions
- Result: none
- Decision: 0.45 is a placeholder.

## 4. Is a reranker worth its delay?
- Status: Blocked: needs models
- Method: adopt if MRR rises 0.05 within the latency budget
- Result: none
- Decision: Not added.

## 5. Are cited claims supported?
- Status: Blocked: needs chat model
- Method: 20 manual checks plus a judge model
- Result: none
- Decision: Citations are not proof.
