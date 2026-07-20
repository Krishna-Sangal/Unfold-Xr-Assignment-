#!/usr/bin/env bash
# start.sh — One-command launcher (macOS / Linux)
# Usage: bash start.sh

set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"

echo ""
echo "===== UnfoldXR Field-Service Assistant ====="

# .env check
if [ ! -f "$ROOT/backend/.env" ]; then
    echo "ERROR: backend/.env not found."
    echo "  Run: cp backend/.env.example backend/.env"
    echo "  Then add your GROQ_API_KEY to the file."
    exit 1
fi
if grep -q "your_groq_api_key_here" "$ROOT/backend/.env"; then
    echo "ERROR: Replace 'your_groq_api_key_here' in backend/.env with your actual key."
    exit 1
fi

VENV="$ROOT/backend/.venv"

# Python venv
echo "[1/4] Setting up Python virtual environment..."
[ ! -d "$VENV" ] && python3 -m venv "$VENV"

echo "[2/4] Installing Python dependencies..."
"$VENV/bin/pip" install -r "$ROOT/backend/requirements.txt" -q

echo "[3/4] Starting FastAPI backend on http://localhost:8000..."
cd "$ROOT/backend"
"$VENV/bin/uvicorn" main:app --reload --port 8000 &
BACKEND_PID=$!

echo "[4/4] Installing frontend deps & starting Vite on http://localhost:5173..."
cd "$ROOT/frontend"
npm install --silent
npm run dev &
FRONTEND_PID=$!

echo ""
echo "Open http://localhost:5173 in your browser."
echo "Press Ctrl+C to stop both servers."
echo ""

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; exit 0" INT TERM
wait $BACKEND_PID $FRONTEND_PID
