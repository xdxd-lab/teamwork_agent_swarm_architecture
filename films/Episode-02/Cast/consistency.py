"""Compare timbre between synthetic takes for the same fictional character."""
from phrases import *
from asr_check import *
from scipy.signal import resample_poly
from collections import defaultdict
import parselmouth as pm
import hashlib
from functools import lru_cache
import numpy as np, soundfile as sf, sherpa_onnx as sh
@lru_cache()
def analyzer():
    f=WORK/'asr/timbre.onnx'
    if not f.exists():
        url='https://github.com/k2-fsa/sherpa-onnx/releases/download/speaker-recongition-models/3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx'
        subprocess.run(['curl','--max-time','90','-fsSL',url,'-o',f],check=True)
    if hashlib.sha256(f.read_bytes()).hexdigest()!='e6af4d4c444f3dab01d991bb9b7d5af98eb979e329f6c8880a19d5553561ed25':
        raise ValueError('timbre model hash failed')
    return sh.SpeakerEmbeddingExtractor(sh.SpeakerEmbeddingExtractorConfig(model=str(f),num_threads=2))
def unit(x):
    return x/np.linalg.norm(x)
def analysis(p):
    path=p.with_suffix('.compare.json')
    if path.exists() and path.stat().st_mtime>p.stat().st_mtime:
        d=json.loads(path.read_text())
        return np.array(d['e']),d['p']
    x,s=sf.read(p)
    m=analyzer()
    st=m.create_stream()
    st.accept_waveform(16000,resample_poly(x,16000,s).astype(np.float32))
    st.input_finished()
    if not m.is_ready(st):raise ValueError(p)
    emb=unit(np.asarray(m.compute(st)))
    f=pm.Sound(x,s).to_pitch(pitch_floor=75,pitch_ceiling=535)
    hz=f.selected_array['frequency']
    pitch=np.round(np.quantile(hz[hz>0],[.10,.5,.90])).astype(int).tolist()
    path.write_text(json.dumps(dict(e=emb.tolist(),p=pitch)))
    return emb,pitch
def summarize(labels):
    byvoice=defaultdict(list)
    info={}
    rows=defaultdict(list)
    for label in labels:
        folder=WORK/'readings'/label
        for row in ROWS:
            key=row['id']
            p=folder/(key+'.wav')
            if not p.exists():continue
            md=json.loads(p.with_suffix('.json').read_text())
            q=p.with_suffix('.asr.json')
            if not q.exists():continue
            rec=json.loads(q.read_text())
            emb,pitch=analysis(p)
            byvoice[md['preset']].append(emb)
            rows[key].append(dict(id=key,label=label,voice=md['preset'],e=emb,hz=pitch,asr=rec))
    anchors={v:unit(np.mean(ent,axis=0)) for v,ent in byvoice.items()}
    for k,items in rows.items():
        for i in items:
            e=i['e'];v=i['voice'];a=i['asr'];hz=i['hz']
            fit=float(e@anchors[v])
            other=max([float(e@b) for vv,b in anchors.items() if vv!=v] or [0])
            pause=','.join(f'{p:.2f}' for p in a['pauses'])
            print(f"{k} {i['label']} {v:<8} {fit:.2f}/{other:.2f} {a['match']:<5} {a['duration']:4.2f}/{a['ratio']:.2f}x  {hz[0]:3d} {hz[1]:3d} {hz[2]:3d}  {a['emotion']:<10s} {pause:<14} {a['text']}")
if __name__=='__main__':
    import sys
    summarize(sys.argv[1:])
