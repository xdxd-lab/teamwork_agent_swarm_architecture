#!/bin/bash
# Run inside the source bundle, on a Mac with Metal, Command Line Tools, uv and FFmpeg.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  ""|--proof) ;;
  *) echo 'Usage: bash Episode-02/rebuild.sh [--proof]' >&2; exit 2 ;;
esac
if [ ! -x .venv/bin/python ]; then
  uv venv --python 3.12 .venv
fi
uv pip install --python .venv/bin/python -r requirements.txt
py=.venv/bin/python
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=src:Episode-02
bash Episode-02/engine.sh
if [ "${1:-}" = "--proof" ]; then
  "$py" -BP Episode-02/direct.py --name check --proof 0.6 4 8.5 13 17 21 31 40 49.5 56 63.5 65.6 76.74 81.6 85.5 90 101.1 110.6 113.9 118.55 120 126.2 128.4 134.3 136.1 139.3 143.7
  exit 0
fi
"$py" -BP Episode-02/cover.py
"$py" -BP Episode-02/direct.py --width 2560 --samples 4 --fps 30 --temporal 3 --name master --crf 16 --publish
"$py" -B Episode-02/Sound/mix.py --aac
"$py" -B Episode-02/Sound/verify.py
bash Episode-02/publish.sh
