# GenAI basics, using this project
**LLM**: a model that predicts text. It can sound sure and be wrong.
**Token**: the chunk of text a model reads; cost and speed scale with tokens.
**Prompt**: the instructions and data you send.
**RAG** (retrieval-augmented generation): find relevant passages first, then have the model answer from them.
**Chunking**: cutting documents into passages. Here, one per heading.
**BM25**: ranks passages by shared words, favoring rare ones. "Encrypted" and "encryption" do not match.
**Embeddings** (not built yet): numbers representing meaning, so different wording can still match.
**Reranker** (not built yet): a slower model that reorders the best results.
**Grounding and citations**: tie each answer to a source you can open and check.
**Refusal**: saying "I don't know" when evidence is weak.
**Hallucination**: a confident claim with no support.
**Prompt injection**: text in a document that tries to give the model orders.
**Evals**: fixed questions with expected results, rerun after every change.
- recall@5: how often the right passage is in the top 5.
- MRR: how near the top it ranks (1.0 means always first).

## Try it
1. Ask "How do I scale a Deployment?" and open the citation.
2. Ask about sourdough and watch it decline.
3. Ask "Are Secret values encrypted?" and see where word matching struggles.
4. Set `MIN_CONFIDENCE=0.2`, rerun the eval, and compare.
