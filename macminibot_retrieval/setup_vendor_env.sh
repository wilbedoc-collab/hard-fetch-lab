#!/bin/zsh
set -euo pipefail

ROOT="/Users/ahnbot/.openclaw/workspace/macminibot_retrieval"
VENV="$ROOT/.venv-insane-search"
REQ="$ROOT/requirements-vendor.txt"

python3 -m venv "$VENV"
source "$VENV/bin/activate"
python -m pip install --upgrade pip
python -m pip install -r "$REQ"

echo "[ok] vendor venv ready: $VENV"
