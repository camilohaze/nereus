
#!/usr/bin/env bash
set -e
echo "[1/4] Swagger:"
curl -sS http://127.0.0.1:8000/docs >/dev/null && echo "OK"
echo "[2/4] Planner:"
curl -sS -X POST http://127.0.0.1:8000/mission/plan -H 'Content-Type: application/json' -d '{"coords":[[0,0],[0.2,0.1]]}' | jq .ok
echo "[3/4] Metrics:"
curl -sS http://127.0.0.1:8000/metrics | head -n 3
echo "[4/4] OIDC verify (HS256):"
python - <<'PY'
import time, jwt, requests
tok=jwt.encode({'sub':'tester','role':'operator','aud':'nereus-api','exp':int(time.time())+3600}, 'devsecret', algorithm='HS256')
print(requests.post('http://127.0.0.1:8000/auth/oidc/verify', json={'token':tok}).json())
PY
