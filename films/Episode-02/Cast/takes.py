"""Evaluate every locally recorded alternative and fit selected takes to the shot list."""
from phrases import *
from asr_check import asr,decode,compare,phonetics,basic
from dry import write,tempo,normalize,publish
from measure import stats
from scipy import signal,ndimage
from difflib import SequenceMatcher
from pathlib import Path
import numpy as np, soundfile as sf
import argparse,math
from collections import defaultdict
SR=48000
def rms(x,w):
    return np.sqrt(np.maximum(0,ndimage.uniform_filter1d(np.asarray(x,float)**2,int(w))))
def clip(y,sr):
    env=rms(y,.004*sr)
    base=np.quantile(env,.98)
    # Residual codec noise before the first syllable should not open the trim gate.
    i,j=np.flatnonzero(env>max(base*.009,1.e-5))[[0,-1]]
    a=max(0,i-round(.016*sr))
    b=min(len(y),j+round(.048*sr))
    y=np.array(y[a:b])
    if i-a < .012*sr:y=np.pad(y,(round(.015*sr)-(i-a),0))
    if b-j < .045*sr:y=np.pad(y,(0,round(.048*sr)-(b-j)))
    return y
def audit(model,path,row):
    key=path.stem
    x,sr=sf.read(path)
    y=clip(x,sr)
    d=len(y)/sr
    f0=stats(y,sr)
    recognized=decode(model,y,sr)
    label,score=compare(row['text'],recognized['text'])
    env=rms(y,sr*.020)
    floor=np.quantile(env,.95)*.06
    pause=(env[::round(.005*sr)]<floor)
    bounds=np.flatnonzero(np.diff(np.r_[0,pause,0])).reshape(-1,2)
    pauses=[round((b-a)*.005,2) for a,b in bounds if b-a>25]
    ratio=d/(row['end']-row['start'])
    hz=f0[1]; spread=f0[2]-f0[0]
    ideal=256 if row['role']=='PM' else 131
    # Ranking is only a review aid. The final take map is chosen by the editor.
    q=100*score+2*(label=='EXACT')-max(0,abs(ratio-.875)-.085)*28-max(0,abs(hz-ideal)/ideal-.085)*15-5*max(0,.36-spread/max(1,hz))-15*max(0,max(pauses or [0])-.55)
    return dict(label=path.parent.name,id=key,expected=row['text'],duration=round(d,3),ratio=round(ratio,3),
                f0=f0,pauses=pauses,score=round(q,2),match=label,phone=score,**recognized)
def review(model,dirs):
    opts=defaultdict(list)
    for folder in dirs:
        for row in ROWS:
            key=row['id']
            path=folder/(key+'.wav')
            if not path.exists():continue
            cache=path.with_suffix('.asr.json')
            if cache.exists() and cache.stat().st_mtime>path.stat().st_mtime:
                k=json.loads(cache.read_text())
            else:
                k=audit(model,path,row)
                cache.write_text(json.dumps(k,ensure_ascii=False,indent=2)+'\n')
            opts[key].append(k)
    for key,R in sorted(opts.items()):
        for k in sorted(R,key=lambda k:-k['score']):
            print(f"{key} {k['label']:<3} {k['score']:5.1f} {k['match']:<5} {k['duration']:4.2f}/{k['ratio']:.2f}x {k['f0']} {k['pauses']} {k.get('emotion','')} {k['text']}",flush=True)
    return opts
def choose_splits(wav,key,rec):
    # Use ASR character times as anchors and seek a low-energy trough between phrases.
    pieces=[x[0] for x in SCORE[key]]
    starts=rec['starts']
    n=len(wav)
    d=n/SR
    expected=''.join(pieces)
    exphones=phonetics(expected)
    got=phonetics(rec['text'])
    m=SequenceMatcher(a=exphones,b=got,autojunk=False)
    anchors=[]
    for tag,a,b,c,e in m.get_opcodes():
        if tag=='equal':
            anchors.extend((i,i-a+c) for i in range(a,b))
    targets=[0.]
    envelope=rms(wav,SR*.028)
    for j in range(1,len(pieces)):
        boundary=len(phonetics(''.join(pieces[:j])))
        guess=d*boundary/len(exphones)
        if anchors and starts:
            col=int(round(np.interp(boundary,*zip(*anchors))))
            col=min(col,len(starts)-1)
            if col>0:
                # CTC emissions correspond approximately to the start of the next syllable.
                next_char=starts[col]; prev_char=starts[col-1]
                guess=(prev_char+next_char)*.5+.065
        a=max(targets[-1]+.125,guess-.155)
        b=min(d-.12,guess+.162)
        if b>a:
            cand=np.arange(round(a*SR),round(b*SR),96)
            cost=envelope[cand]/.09+.088*((cand/SR-guess)/.124)**2
            cut=cand[np.argmin(cost)]/SR
        else:cut=min(d-.08,max(targets[-1]+.07,guess))
        targets.append(float(cut))
    targets.append(d-.025)
    spans=[]
    for a,b,t in zip(targets,targets[1:],pieces):
        low,hi=round(a*SR),round(b*SR)
        v=np.flatnonzero(envelope[low:hi]>.005)
        if len(v):
            a=max(a,(low+v[0])/SR-.026)
            b=min(b,(low+v[-1])/SR+.026)
        spans.append([round(a,4),round(b,4),t])
    return spans
def compress_pauses(x,sr,max_gap):
    if not max_gap:return x
    low=rms(x,.018*sr)
    split=low<np.quantile(low,.985)*.033
    bounds=np.flatnonzero(np.diff(np.r_[0,split,0])).reshape(-1,2)
    for a,b in reversed(bounds):
        if a<.1*sr or b>len(x)-.1*sr:continue
        excess=round(b-a-max_gap*sr)
        if excess<.04*sr:continue
        w=round(.015*sr); center=(a+b)//2
        i=center-excess//2-w//2; j=i+excess
        t=np.linspace(0.,1.,w)
        x=np.concatenate([x[:i],x[i:i+w]*(1.-t)+x[j:j+w]*t,x[j+w:]])
    return x
def fit(wav,sr,row,shift=1.,dur=None,max_gap=None):
    raw=compress_pauses(clip(wav,sr),sr,max_gap)
    # Resampling nudges the formants and fundamental together. Any timing correction
    # is performed independently, on the whole utterance to preserve the acting.
    from fractions import Fraction
    ratio=Fraction(SR/sr/shift).limit_denominator(1800)
    y=signal.resample_poly(raw,ratio.numerator,ratio.denominator)
    budget=row['end']-row['start']
    secs=len(y)/SR
    lower=min(.824*budget,len(basic(row['text']))/4.25+.11*len(SCORE[row['id']]))
    target=np.clip(secs,lower,.97*budget) if dur is None else min(dur,budget-.045)
    factor=max(.812,secs/target)
    y=tempo(y,factor)
    y=clip(y,SR)
    if len(y)/SR>budget-.012:
        y=clip(tempo(y,(len(y)/SR)/(budget-.085)),SR)
    if len(y)/SR>budget:raise ValueError((row['id'],len(y)/SR,budget))
    return normalize(y,row['role']),round(factor,4)
def finalize(model,chosen,dst):
    dst.mkdir(exist_ok=True,parents=True)
    spans={};meta={};reports={}
    for row in ROWS:
        key=row['id']; role=row['role']; spec=chosen[key]
        path=WORK/'readings'/spec['take']/(key+'.wav')
        if not path.exists():path=ROOT/'Originals'/(key+'.wav')
        x,sr=sf.read(path)
        wave,tempo_factor=fit(x,sr,row,spec.get('shift',1.),spec.get('duration'),spec.get('max_gap'))
        write(wave,dst/(key+'.wav'))
        rec=decode(model,wave,SR)
        status,score=compare(row['text'],rec['text'])
        reports[key]=dict(expected=row['text'],match=status,phone=score,**rec)
        spans[key]=choose_splits(wave,key,rec)
        budget=row['end']-row['start']
        meta[key]=dict(role=role,duration=round(len(wave)/SR,4),budget=round(budget,4),f0=stats(wave,SR),
                       speed=tempo_factor,source=spec)
        assert all(b>a>=0 and b<=len(wave)/SR for a,b,t in spans[key])
        print(key,role,status,round(len(wave)/SR,2),tempo_factor,meta[key]['f0'],rec['text'],flush=True)
    for name,data in [('timing',spans),('measure',meta),('asr',reports)]:
        (dst/(name+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--review',nargs='+')
    p.add_argument('--map',type=Path)
    p.add_argument('--publish',action='store_true')
    args=p.parse_args()
    model=asr()
    if args.review:review(model,[WORK/'readings'/k for k in args.review])
    if args.map:
        dest=WORK/'chosen'
        finalize(model,json.loads(args.map.read_text()),dest)
        if args.publish:publish(dest)
