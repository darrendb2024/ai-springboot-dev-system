#!/usr/bin/env bash
# Install CrewAI + AutoGen and run check.
# Run from project root: ./scripts/install_and_check.sh
# Requires network.

set -e
cd "$(dirname "$0")/.."

echo "============================================================"
echo "Install CrewAI & AutoGen"
echo "============================================================"

if [[ ! -d venv ]]; then
  echo "Creating venv..."
  python -m venv venv
fi

source venv/bin/activate
echo "Using: $(which python) ($(python --version))"

echo ""
echo "Installing packages..."
pip install --upgrade pip
pip install "crewai>=0.28.0" "crewai-tools>=0.4.0" "pyautogen>=0.2.0"

echo ""
python scripts/check_install.py

echo ""
echo "Done. Activate venv: source venv/bin/activate"
