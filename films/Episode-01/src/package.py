"""Package the production inputs. Do not include GPU caches or review cuts."""
from pathlib import Path
import zipfile,hashlib
files=['README.md','Storyboard.md','Cover.jpg','Teamwork.zh-TW.srt','rebuild.sh','requirements.txt']
source='''Aisle.metal Aisle.mm chapters.ffmeta chapters.sh cabinets.py cinema.py cover.py cues.json demo.py dialogue.txt
export_models.py final.py first.py fork.py geometry.py lens.py lighting.py mix_dc.py occlusion.metal
occlusion.mm package.py rig.py speech.json stage.py steps.json timeout.py voices.swift'''.split()
models=['models/'+n for n in 'Analyst.glb DEV.glb Event.glb Executor.glb PM.glb Preview.jpg Details.jpg Rig.json Tessellation.json'.split()]
audio=['audio/%02d.caf'%i for i in range(1,29)]
movie=['Teamwork.mp4','Teamwork-2K.mp4']
stems=['audio/'+n+'.wav' for n in ['Effects','Master','Narration','Score','RoleDemo']]
def digest(path):
 with open(path,'rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()
def package():
 work=Path('work/Teamwork-Source.zip')
 with zipfile.ZipFile(work,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for name in files+['src/'+n for n in source]+models+audio:z.write(name)
 work.replace('Teamwork-Source.zip')
 manifest=movie+['Teamwork-Source.zip']+files+models+stems
 Path('SHA256SUMS').write_text(''.join(f'{digest(p)}  {p}\n' for p in manifest))
if __name__=='__main__':package()
