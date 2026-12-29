import re
import zlib

from fastapi.testclient import TestClient
from langchain_core.embeddings import Embeddings
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda
from qdrant_client import QdrantClient

from documind.api import create_app
from documind.config import Settings
from documind.rag import build_graph, index


class WordHash(Embeddings):
    def embed_query(self, text):
        v = [0.0] * 512
        for w in re.findall(r"[a-z]+", text.lower()):
            v[zlib.crc32(w.encode()) % 512] += 1
        return v

    def embed_documents(self, texts):
        return [self.embed_query(t) for t in texts]

def client(reply="Use kubectl scale [1]", **kw):
    s = Settings(_env_file=None, min_score=0.2, **kw)
    db = QdrantClient(":memory:")
    store = index(s, db, WordHash())
    index(s, db, WordHash())  # re-run must not duplicate
    assert db.count(s.collection).count == 7
    llm = RunnableLambda(lambda _: AIMessage(content=reply))
    return TestClient(create_app(s, build_graph(s, store, llm)))

def ask(c, q="How do I scale a Deployment?", **kw):
    return c.post("/ask", json={"question": q}, **kw)

def test_cited_answer():
    with client() as c:
        assert ask(c).json()["citations"][0]["url"].endswith(".md")

def test_low_score_and_uncited_answers_decline():
    with client() as c:
        assert ask(c, "zebra quantum sourdough").json()["declined"]
    with client("no citation") as c:
        assert ask(c).json()["declined"]

def test_api_key():
    with client(api_key="k") as c:
        assert ask(c).status_code == 401
        assert ask(c, headers={"x-api-key": "k"}).status_code == 200

def test_rate_limit():
    with client(rate_limit=1) as c:
        assert [ask(c).status_code, ask(c).status_code] == [200, 429]
