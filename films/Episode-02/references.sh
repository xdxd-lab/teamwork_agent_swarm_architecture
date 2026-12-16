#!/bin/bash
# Regenerate proof stills in films/work, leaving the published references untouched.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ ! -x .venv/bin/python ]; then
  echo 'Run bash films/Episode-02/rebuild.sh --proof from the repository root first.' >&2
  exit 1
fi
bash Episode-02/engine.sh
export PYTHONPATH=Episode-02/work/renderer:src:Episode-02
for script in boards burden portrait; do
  .venv/bin/python -BP "Episode-02/$script.py" --proof
done
