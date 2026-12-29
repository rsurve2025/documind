"""Stand-in for an OpenAI-compatible model server. Tests wiring, not answer quality."""
import re
import time
import zlib

import uvicorn
from fastapi import FastAPI

app = FastAPI()

@app.post("/v1/embeddings")
def embeddings(body: dict) -> dict:
    texts = body["input"] if isinstance(body["input"], list) else [body["input"]]
    data = []
    for i, text in enumerate(texts):
        v = [0.0] * 256
        for w in re.findall(r"[a-z]+", text.lower()):
            v[zlib.crc32(w.encode()) % 256] += 1.0
        data.append({"object": "embedding", "index": i, "embedding": v})
    return {"object": "list", "data": data, "model": body["model"], "usage": {"prompt_tokens": 0, "total_tokens": 0}}

@app.post("/v1/chat/completions")
def chat(body: dict) -> dict:
    msg = {"role": "assistant", "content": "Stub answer from the first passage [1]"}
    return {"id": "stub", "object": "chat.completion", "created": int(time.time()), "model": body["model"],
            "choices": [{"index": 0, "message": msg, "finish_reason": "stop"}]}

if __name__ == "__main__":
    uvicorn.run(app, port=11500, log_level="warning")
