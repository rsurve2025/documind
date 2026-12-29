import logging
import secrets
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse
from langchain_qdrant import QdrantVectorStore
from pydantic import BaseModel, Field
from qdrant_client import QdrantClient

from .config import Settings
from .monitoring import instrument
from .rag import DECLINE, build_graph, chat_model, embeddings

log = logging.getLogger("uvicorn.error")

class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)

def create_app(s: Settings | None = None, graph=None) -> FastAPI:
    s = s or Settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.graph = graph
        if graph is None:
            store = QdrantVectorStore(client=QdrantClient(url=s.qdrant_url), collection_name=s.collection,
                                      embedding=embeddings(s))
            app.state.graph = build_graph(s, store, chat_model(s))
        yield

    app = FastAPI(title="DocuMind", lifespan=lifespan)
    recent: list[float] = []
    instrument(app)

    @app.get("/healthz")
    def health() -> dict:
        return {"ok": True}

    @app.post("/ask")
    def ask(q: Question, request: Request, x_api_key: str = Header("")) -> dict:
        if s.api_key and not secrets.compare_digest(x_api_key.encode(), s.api_key.encode()):
            raise HTTPException(401, "invalid API key")
        now = time.monotonic()
        recent[:] = [t for t in recent if now - t < 60]
        if len(recent) >= s.rate_limit:
            raise HTTPException(429, "rate limit exceeded")
        recent.append(now)
        start = time.perf_counter()
        try:
            r = request.app.state.graph.invoke({"question": q.question})
        except Exception:
            log.exception("ask failed")
            raise HTTPException(503, "model or database unavailable") from None
        ms = round((time.perf_counter() - start) * 1000)
        log.info("ask score=%.2f ms=%d", r["score"], ms)
        return {"answer": r["answer"], "citations": r["citations"], "declined": r["answer"] == DECLINE,
                "confidence": round(r["score"], 2), "latency_ms": {"total": ms}}

    @app.get("/", response_class=HTMLResponse)
    def home() -> str:
        return (Path(__file__).parent / "index.html").read_text()

    return app
