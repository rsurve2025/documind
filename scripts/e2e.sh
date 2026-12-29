#!/usr/bin/env bash
# Needs a Qdrant server on QDRANT_URL (docker compose up -d qdrant, after publishing port 6333).
set -euo pipefail
export QDRANT_URL=${QDRANT_URL:-http://localhost:6333} MODEL_URL=http://localhost:11500/v1
export COLLECTION=e2e MIN_SCORE=0.2 API_KEY=e2e
python scripts/stub_model.py & stub=$!
uvpid=""
trap 'kill $stub $uvpid 2>/dev/null || true' EXIT
sleep 2
python -m documind.ingest
python -m documind.ingest   # second run must not duplicate
uvicorn documind.api:create_app --factory --port 8055 --log-level warning & uvpid=$!
sleep 3
ask() { curl -fsS localhost:8055/ask -H 'x-api-key: e2e' -H 'content-type: application/json' -d "{\"question\":\"$1\"}"; }
ask "How do I scale a Deployment?" | grep -q '"declined":false'
ask "zebra quantum sourdough" | grep -q '"declined":true'
test "$(curl -s -o /dev/null -w '%{http_code}' localhost:8055/ask -H 'content-type: application/json' -d '{"question":"hello"}')" = 401
curl -fsS localhost:8055/metrics | grep -q http_requests_total
count=$(curl -fsS "$QDRANT_URL/collections/e2e" | python -c 'import sys,json;print(json.load(sys.stdin)["result"]["points_count"])')
test "$count" = 7
echo "E2E PASSED (stub models, real Qdrant)"
