import time
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from .core import Index, ask, ingest

app = FastAPI(title="DocuMind")
index = Index(ingest())

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)

@app.post("/ask")
def post_ask(q: Question) -> dict:
    start = time.perf_counter()
    result = ask(index, q.question)
    result["latency_ms"] = {"total": round((time.perf_counter() - start) * 1000, 2)}
    return result

@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return (Path(__file__).parent / "index.html").read_text()
