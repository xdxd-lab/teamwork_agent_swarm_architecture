"""Inspect PM's 'la' near the first clause ending. This does not edit the script."""
from takes import *
import parselmouth as pm
from second import para
def la_detail(m,m2,p,rec):
    x,sr=sf.read(p)
    y=clip(x,sr)
    i0=rec['starts'][7]
    i1=rec['starts'][8]
    env=rms(y,.012*sr)
    amp=np.quantile(env,.95)
    sl=np.where(env[round((i0-.02)*sr):round((i1-.24)*sr)]>amp*.09)[0]
    if not len(sl):return
    iend=(i0-.02)+sl[-1]/sr
    seg=y[round((i0-.04)*sr):round((iend+.06)*sr)]
    z=np.pad(seg,(int(.11*sr),int(.21*sr)))
    F=pm.Sound(y,sr).to_formant_burg(maximum_formant=6000.)
    t=np.linspace(i0+.02,iend-.025,15)
    f=[round(np.nanmedian([F.get_value_at_time(k,q) for q in t])) for k in [1,2,3]]
    result=[decode(model,z,sr)['text'] for model in [m,m2]]
    return dict(utterance=p.parent.name,start=i0,end=round(iend,3),dur=round(iend-i0,3),window_F123_Hz=f,isolated_recognitions=result)
if __name__=='__main__':
    m=asr();m2=para()
    import sys
    for label in sys.argv[1:]:
        path=WORK/'readings'/label/'02.wav'
        rec=json.loads(path.with_suffix('.asr.json').read_text())
        print(la_detail(m,m2,path,rec))
    path=WORK/'chosen/02.wav'
    rec=json.loads((WORK/'chosen/asr.json').read_text())['02']
    print(la_detail(m,m2,path,rec))
