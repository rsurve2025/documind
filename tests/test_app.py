from fastapi.testclient import TestClient

from documind.api import app
from documind.core import ingest

client = TestClient(app)

def post(q: str):
    return client.post("/ask", json={"question": q})

def test_answer_is_cited():
    assert post("How do I scale a Deployment?").json()["citations"][0]["section"] == "Scaling a Deployment"

def test_declines_off_topic():
    assert post("How do I bake sourdough bread?").json()["declined"]

def test_reingest_is_stable():
    assert [c.id for c in ingest()] == [c.id for c in ingest()]

def test_page_and_validation():
    assert client.get("/").status_code == 200
    assert post("").status_code == 422
