import json
import sys
from pathlib import Path

from documind.core import Index, ask, ingest

index = Index(ingest())
rows = json.loads(Path("evals/questions.json").read_text())
yes = [(q, s) for q, s in rows if s]
no = [q for q, s in rows if not s]
ranks = []
for q, s in yes:
    found = [c.section for c in index.search(q, 5)]
    ranks.append(found.index(s) + 1 if s in found else 0)
recall = sum(r > 0 for r in ranks) / len(ranks)
mrr = sum(1 / r for r in ranks if r) / len(ranks)
good = sum(ask(index, q)["declined"] for q in no)
bad = sum(ask(index, q)["declined"] for q, _ in yes)
print(f"recall@5={recall:.2f} mrr={mrr:.2f} correct_refusals={good}/{len(no)} false_refusals={bad}/{len(yes)}")
sys.exit(recall < 0.8)
