"""Check timing, signal integrity and the consistency of the final take map."""
from phrases import *
import numpy as np,soundfile as sf
from scipy import signal
from measure import pitch
from pathlib import Path
import hashlib,sys
def main(folder):
    formatted={}
    results=[]
    f0dict={'DEV':[],'PM':[]}
    timing=json.loads((folder/'timing.json').read_text())
    for row in ROWS:
        key=row['id'];voice=row['role']
        path=folder/(key+'.wav')
        data,sr=sf.read(path)
        n=len(data)
        if data.ndim!=1 or sr!=48000 or not np.isfinite(data).all() or n>round(sr*(row['end']-row['start'])):raise ValueError(path)
        audible=np.flatnonzero(abs(data)>.0015)
        lead=audible[0]/sr
        tail=(n-audible[-1])/sr
        if lead>.04 or not .018<=tail<=.16:
            print(key, 'Review input/output handles',lead,tail)
        if np.max(abs(data))>.95:raise ValueError('Peak too high '+key)
        if ''.join(t for a,b,t in timing[key])!=row['text']:raise ValueError('Caption text mismatch '+key)
        if not all(0<=a<b<=n/sr+.001 for a,b,_ in timing[key]):raise ValueError('Cue out of range '+key)
        if not all(u[1]<=v[0] for u,v in zip(timing[key],timing[key][1:])):raise ValueError('Overlapping captions '+key)
        hz=pitch(data,sr)
        f0dict[voice].extend(hz)
        results.append(dict(id=key,role=voice,duration=round(n/sr,4),lead_ms=round(1000*lead,2),tail_ms=round(1000*tail,2),
           peak_dbfs=round(20*np.log10(abs(data).max()),2),rms_dbfs=round(10*np.log10(np.mean(data**2)),2),
           sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    total=dict(num_lines=len(ROWS),speech_seconds=round(sum(r['duration'] for r in results),3),
       max_lead_ms=max(r['lead_ms'] for r in results),
       min_tail_ms=min(r['tail_ms'] for r in results),max_tail_ms=max(r['tail_ms'] for r in results),
       peak_dbfs=max(r['peak_dbfs'] for r in results),
       voiced_F0_percentiles_Hz={k:np.round(np.quantile(x,[.1,.5,.9]),1).tolist() for k,x in f0dict.items()})
    print(total)
    (folder/'audit.json').write_text(json.dumps(dict(summary=total,lines=results),ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main(ROOT if len(sys.argv)==1 else Path(sys.argv[1]))
