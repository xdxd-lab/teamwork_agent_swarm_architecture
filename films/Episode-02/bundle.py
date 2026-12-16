"""Build the offline scene bundle. No previous renders, voice models or audition cache."""
import hashlib,zipfile
from pathlib import Path
import os
folder=Path(__file__).resolve().parent
R=folder.parent
os.chdir(R)
keep=set()
def files(b,pats):
    for pat in pats.split():
        found=list(Path(b).glob(pat))
        if not found:raise FileNotFoundError(str(Path(b)/pat))
        keep.update(p for p in found if p.is_file())
files('.', 'requirements.txt work/lighting/[1234].ao work/meshes/4.bin')
files('src','Aisle.metal Aisle.mm stage.py geometry.py rig.py cabinets.py lens.py fox_headset.py export_models.py lighting.py cinema.py speech.json cues.json')
E='Episode-02'
files(E,'''Script-v1.0.zh-TW.md Teamwork-02.zh-TW.srt Cover-small.jpg lines.json chapters.ffmeta
engine.sh preview.sh publish.sh rebuild.sh release_check.py exposure.cpp direct.py cover.py play.py memory.py gestures.py
relay.py boards.py stations.py burden.py weight.py events.py finish.py work/lighting/0.ao work/steps.json
Models/PM-Fox.json Models/PM-Fox.glb''')
files(E+'/Sound','*.py contacts.json README.md')
for i in range(1, 22):
    for name in (f'{i:02d}.wav', f'Originals/{i:02d}.wav'):
        if not (folder / 'Cast' / name).is_file():
            raise FileNotFoundError(f"Missing Cast/{name}. Restore the original takes before creating the private archive.")
files(E+'/Cast','Candidates.tsv [0-9][0-9].wav *.json *.py README.md requirements-neural.txt Originals/*.wav Originals/*.json')
# The project contains additional scratch-only scripts for casting tests.
keep={p for p in keep if p.name not in {'try02.py','try20.py','pickup.py','av_voice.py','fallback_takes.py','index_takes.py'}}
intro="""# Teamwork × Agent Swarm 第二集專案

[成片分鏡與逐句對白](Episode-02/Script-v1.0.zh-TW.md)　｜　[配音](Episode-02/Cast/README.md)　｜　[混音](Episode-02/Sound/README.md)

在 Mac 上解壓縮後，請在這份 README 所在的目錄執行。需要 Apple Silicon、Metal、Xcode Command Line Tools、uv、FFmpeg 與系統字體 PingFang TC、Menlo、Avenir Next。首次建立 Python 3.12 環境時需要取得 requirements.txt 所列套件。

```sh
bash Episode-02/rebuild.sh --proof
bash Episode-02/rebuild.sh
.venv/bin/python -B Episode-02/release_check.py
```

第一行輸出 Episode-02/work/frames/check.jpg 分鏡檢查圖。第二行重建 2K、1080p、字幕、封面、配樂、音效和 PM 片段。第三行檢查成片並在 Episode-02/work/review 下產生 QC.json。影片與母帶會產生在 Episode-02 及 Episode-02/Sound 下。全片約 146 秒，MP4 含繁體中文字幕與十段章節。製作時使用 Apple M4 Max，其他硬體與軟體版本未測試。

封包內含已選定的 21 句錄音、原始入選片段以及聲音參數。重建正片無須重新生成聲音，也不需要安裝 TTS 模型。Cast 資料夾的獨立工具可供另行配音或辨識，需額外環境。全片由場景、骨架和材質程式直接渲染。src 下兩個原有時間資料檔供共用動畫函式初始化，第二集實際對白和節奏以 Episode-02/lines.json、Cast/timing.json 和 direct.py 為準。預先計算的頂點環境遮蔽位於 work/lighting。

保留完稿的來源檔及重建所需資產。成片、音樂分軌、試音快取及大型模型不在此壓縮檔內。SHA256SUMS 是來源檔案清單。
"""
dest=folder/'Teamwork-02-Source.zip'
with zipfile.ZipFile(dest.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    root='Teamwork-02-Source/'
    z.writestr(root+'README.md',intro)
    rec=[]
    for path in sorted(keep):
        assert '__pycache__' not in path.parts and 'work/neural' not in str(path)
        z.write(path,root+str(path))
        rec.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+str(path))
    z.writestr(root+'SHA256SUMS','\n'.join(rec)+'\n')
dest.with_suffix('.tmp').replace(dest)
print(dest,len(keep),dest.stat().st_size)
