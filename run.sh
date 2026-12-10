#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 1. Start Redis if available
if command -v brew >/dev/null 2>&1; then
  brew services start redis >/dev/null 2>&1 || true
elif command -v redis-server >/dev/null 2>&1; then
  redis-server --daemonize yes >/dev/null 2>&1 || true
fi

# 2. Setup Python virtual environment & install dependencies if missing
if [ ! -d "$ROOT_DIR/.venv" ]; then
  python3 -m venv "$ROOT_DIR/.venv"
fi
source "$ROOT_DIR/.venv/bin/activate"
pip install -q -r "$ROOT_DIR/backend/requirements.txt"

# 3. Install frontend dependencies if node_modules is missing
if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  (cd "$ROOT_DIR/frontend" && npm install)
fi

# 4. Run Flask, Celery Worker+Beat, and Vue Frontend together
trap 'kill 0' EXIT
(cd "$ROOT_DIR/backend" && python app.py) &
(cd backend && export PYTHONPATH="$(pwd)" && celery -A celery_app.celery worker -B --pool=solo --loglevel=info) &
(cd "$ROOT_DIR/frontend" && npm run dev) &

wait
