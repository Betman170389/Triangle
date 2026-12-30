#!/usr/bin/env bash
# Unified Triangle startup script (Linux / macOS).
# Uses the project .venv and starts the single authoritative FastAPI server
# (agent/api_server.py) alongside the Vite frontend.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PY="$REPO_ROOT/.venv/bin/python"
API_HOST="${TRIANGLE_API_HOST:-127.0.0.1}"
API_PORT="${TRIANGLE_API_PORT:-8899}"
WEB_PORT="${TRIANGLE_WEB_PORT:-5173}"

if [[ ! -x "$VENV_PY" ]]; then
  echo "Creating virtual environment at $REPO_ROOT/.venv ..."
  python3 -m venv "$REPO_ROOT/.venv"
  "$VENV_PY" -m pip install --upgrade pip
  "$VENV_PY" -m pip install -r "$REPO_ROOT/agent/requirements.txt"
fi

# Verify port availability safely — never kill unrelated processes.
if ss -tlnp 2>/dev/null | grep -q ":${API_PORT} " || lsof -iTCP:"${API_PORT}" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "ERROR: Port ${API_PORT} is already in use. Stop the existing process or set TRIANGLE_API_PORT." >&2
  exit 1
fi

echo "Starting Triangle API server on http://${API_HOST}:${API_PORT} ..."
PYTHONPATH="$REPO_ROOT/agent" "$VENV_PY" -m uvicorn api_server:app --host "$API_HOST" --port "$API_PORT" &
API_PID=$!

cleanup() {
  echo "Stopping Triangle API server (PID ${API_PID}) ..."
  kill "$API_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting Triangle frontend on http://127.0.0.1:${WEB_PORT} ..."
cd "$REPO_ROOT/frontend"
npm run dev -- --host 127.0.0.1 --port "$WEB_PORT"
