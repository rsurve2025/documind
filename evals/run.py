"""Live eval: needs Qdrant, the models and an ingested collection."""
import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

from documind.api import create_app
from documind.config import Settings

s = Settings()
rows = json.loads(Path("evals/questions.json").read_text())
hit = refused = wrong = 0
with TestClient(create_app(s)) as c:
    for q, section in rows:
        r = c.post("/ask", json={"question": q}, headers={"x-api-key": s.api_key})
        r.raise_for_status()
        d = r.json()
        if section:
            hit += any(x["section"].endswith(section) for x in d["citations"])
            wrong += d["declined"]
        else:
            refused += d["declined"]
yes = sum(bool(sec) for _, sec in rows)
print(f"cited_expected={hit}/{yes} correct_refusals={refused}/{len(rows) - yes} false_refusals={wrong}/{yes}")
sys.exit(hit / yes < 0.8 or refused < len(rows) - yes)
