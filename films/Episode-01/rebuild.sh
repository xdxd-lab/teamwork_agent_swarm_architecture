#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
  --voice|--proof) ;;
  "") for line in {01..28}; do
        if [ ! -s "audio/$line.caf" ]; then
          echo 'Episode 1 voice files are local only. See README.md or use --proof for image previews.' >&2
          exit 1
        fi
      done ;;
  *) echo 'Usage: bash rebuild.sh [--proof|--voice]' >&2; exit 2 ;;
esac
mkdir -p work/meshes work/lighting audio models
if [ ! -x .venv/bin/python ]; then uv venv --python 3.12 .venv; fi
uv pip install --python .venv/bin/python -r requirements.txt
py=.venv/bin/python
export PYTHONDONTWRITEBYTECODE=1
if [ "${1:-}" = "--voice" ]; then
  swiftc -module-cache-path work/mod src/voices.swift -o work/voices
  work/voices src/dialogue.txt
fi
"$py" src/export_models.py
"$py" src/lighting.py
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal src/occlusion.mm -o work/occlusion
work/occlusion
clang++ -std=c++17 -O3 -fobjc-arc -dynamiclib -framework Foundation -framework Metal -framework MetalPerformanceShaders src/Aisle.mm -o work/Aisle.dylib
if [ "${1:-}" = "--proof" ]; then
  "$py" src/cinema.py --width 1280 --samples 2 --name proof --proof 3 7.6 19.2 27 36.4 54 71 82.6 89 94 103.9 106.6
  exit 0
fi
cp src/steps.json work/steps.json
"$py" src/mix_dc.py
"$py" src/demo.py
ffmpeg -v error -y -i work/mix.wav -af 'loudnorm=I=-16:LRA=8:TP=-1.8' -ar 48000 -ac 2 -c:a pcm_s24le audio/Master.wav
"$py" src/cover.py
"$py" src/cinema.py --width 2560 --samples 4 --movie work/master.mp4 --crf 16
bash src/chapters.sh
"$py" src/package.py
