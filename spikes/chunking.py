# ruff: noqa: E501
"""BM25-only chunk size comparison. Run fetch_docs.sh first."""
from pathlib import Path

from langchain_community.retrievers import BM25Retriever
from langchain_text_splitters import RecursiveCharacterTextSplitter

from documind.rag import words

QUESTIONS = {
    "What is a Pod?": "workloads/pods/_index", "How does a Deployment roll out updates?": "controllers/deployment",
    "When should I use a StatefulSet?": "controllers/statefulset", "What runs a copy of a Pod on every node?": "controllers/daemonset",
    "How do I run a task on a schedule?": "controllers/cron-jobs", "How do I expose Pods under one network name?": "services-networking/service",
    "How do I restrict traffic between Pods?": "services-networking/network-policies", "How do I route external HTTP traffic?": "services-networking/ingress",
    "Where do I keep non-confidential settings?": "configuration/configmap", "How are passwords and tokens stored?": "configuration/secret",
    "How do I request storage for a Pod?": "storage/persistent-volumes", "How are Pods assigned to nodes?": "scheduling-eviction/",
}
root = Path("data/k8s")
files = {f.relative_to(root).as_posix(): f.read_text() for f in root.rglob("*.md")}
assert all(any(v in k for k in files) for v in QUESTIONS.values()), "expected page missing"
for size in (800, 1500, 2500):
    split = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=size // 10)
    docs = split.create_documents(list(files.values()), [{"url": u} for u in files])
    r = BM25Retriever.from_documents(docs, preprocess_func=words, k=5)
    ranks = []
    for q, want in QUESTIONS.items():
        got = [want in d.metadata["url"] for d in r.invoke(q)]
        ranks.append(got.index(True) + 1 if any(got) else 0)
    print(size, len(docs), f"recall@5={sum(map(bool, ranks)) / 12:.2f} mrr={sum(1 / x for x in ranks if x) / 12:.2f}")
