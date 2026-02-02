#!/usr/bin/env bash
# Install deps (if needed) and run demo. Requires network.
# Usage: ./scripts/run_demo.sh
#        ./scripts/run_demo.sh "Your task here"

set -e
cd "$(dirname "$0")/.."

echo "=============================================="
echo "AI SpringBoot Dev System - Demo"
echo "=============================================="

if [[ ! -d venv ]]; then
  echo "Creating venv..."
  python -m venv venv
fi
source venv/bin/activate

echo "Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "Running check_install..."
python scripts/check_install.py || true

TASK="${1:-Add GET /api/ping returning pong}"
echo ""
echo "Running demo: $TASK"
echo "----------------------------------------------"
python -m src.main --task "$TASK" --no-approval
