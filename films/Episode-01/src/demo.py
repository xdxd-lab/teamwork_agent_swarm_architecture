"""Four dry excerpts in cast order. No extra lines, score or shared ambience."""
import json
import numpy as np
import soundfile as sf
from pathlib import Path
def demo():
 voice,rate=sf.read('audio/Narration.wav')
 lines=json.loads(Path('src/speech.json').read_text())
 sample=[]
 for k in [28,7,10,15]:
  a,b,who,t=lines[k-1]
  piece=voice[round((a-.062)*rate):round((b+.161)*rate)].copy()
  ramp=round(.018*rate)
  piece[:ramp]*=np.linspace(0,1,ramp)[:,None]
  piece[-ramp:]*=np.linspace(1,0,ramp)[:,None]
  sample.append(piece)
  sample.append(np.zeros((int(rate*.34),2)))
 sf.write('audio/RoleDemo.wav',np.concatenate(sample),rate,subtype='PCM_24')
if __name__=='__main__':demo()
