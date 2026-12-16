#!/bin/bash
# This episode gets its own face modes, shader and renderer cache.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p Episode-02/work/{renderer,encoded,review,frames}
dir=Episode-02/work/renderer
sed 's|work/Aisle.dylib|Episode-02/work/renderer/Aisle.dylib|g' src/stage.py > "$dir/stage.py"
sed 's|src/Aisle.metal|Episode-02/work/renderer/Aisle.metal|g' src/Aisle.mm > "$dir/Aisle.mm"
.venv/bin/python -B - <<'PY'
from pathlib import Path
shader=Path('src/Aisle.metal').read_text()
old="bool sweet=role==0&&(mode==5||mode==6);\n   if(sweet)mode-=5;"
assert old in shader
shader=shader.replace(old,"""bool sweet=role==0&&(mode==5||mode==6||mode==7);
   if(sweet)mode=mode==7?(q.x>0?1:0):mode-5;
   if(role==1 && mode==8){
    // An inquisitive raised brow, visible on the screen and in floor reflections.
    float2 brow=float2(d.x,d.y-(q.x<0?.245:.194)-(q.x<0?.25:-.19)*d.x);
    inside=max(inside, .71*mark(brow,float2(.074,.008),.01));
    mode=0;
   }""")
Path('Episode-02/work/renderer/Aisle.metal').write_text(shader)
PY
clang++ -std=c++17 -O3 -fobjc-arc -dynamiclib -ffast-math Episode-02/exposure.cpp -framework Foundation -framework Metal -framework MetalPerformanceShaders "$dir/Aisle.mm" -o "$dir/Aisle.dylib"
