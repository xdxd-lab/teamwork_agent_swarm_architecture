"""Assemble time-fitted 48 kHz 24-bit mono takes for the film editor."""
from phrases import *
from measure import stats,pitch
import sys,subprocess,os,re,shutil
from scipy import signal,ndimage
import soundfile as sf
import numpy as np
RATE=48000
def piece(path):
    y,s=sf.read(path)
    if y.ndim>1:y=y.mean(axis=1)
    start,end=np.flatnonzero(abs(y)>.0015)[[0,-1]]
    sig=y[max(0,start-round(.013*s)):end+round(.031*s)]
    return signal.resample_poly(sig,RATE,s)
def tempo(wave,factor):
    if abs(factor-1.)<.004:return wave
    pad=round(.075*RATE)
    raw=np.pad(wave,(pad,pad)).astype('<f4').tobytes()
    fmt=['-ar','48000','-ac','1','-f','f32le']
    cmd=['ffmpeg','-v','error','-nostdin',*fmt,'-i','pipe:0','-af',f'atempo={factor}',*fmt,'pipe:1']
    y=np.frombuffer(subprocess.check_output(cmd,input=raw),dtype='<f4')
    start,end=np.flatnonzero(abs(y)>.0013)[[0,-1]]
    return y[max(0,start-round(.013*RATE)):end+round(.035*RATE)].astype(float)
def filter_audio(y,hz,b='highpass'):
    return signal.sosfilt(signal.butter(2,hz,b,fs=RATE,output='sos'),y)
def normalize(x,role):
    x=filter_audio(x,84 if role=='PM' else 67)
    # Gently warm the lower mids and de-ess as needed. Leave room for spatial mixing.
    if role=='PM':x+=.115*filter_audio(x,(320,720),'bandpass')
    hiss=filter_audio(x,4900)
    env=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(hiss*hiss,480)))
    x-=hiss*np.clip((env-.021)/.08,0,1)*.24
    x*=.103/np.sqrt(np.mean(x**2))
    envelope=ndimage.maximum_filter1d(abs(x),1601)
    x*=ndimage.uniform_filter1d(np.minimum(1.,.79/np.maximum(1e-9,envelope)),707)
    x[:120]*=np.linspace(0.,1.,120)
    x[-900:]*=np.linspace(1.,0.,900)
    return x
def write(y,where):
    sf.write(where,np.asarray(y),RATE,subtype='PCM_24')
def make_av():
    dest=WORK/'backup'
    dest.mkdir(exist_ok=True)
    timing={}; measures={}
    for row in ROWS:
        key=row['id'];role=row['role']
        phrases=SCORE[key]
        target=row['end']-row['start']
        y=[]; offsets=[]
        count=len(re.findall('[一-鿿]',row['text']))
        delta=1.022 if role=='PM' else 1.042
        for j,(txt,pause,_,_) in enumerate(phrases):
            x=piece(WORK/'tw'/f'{key}-{j}.caf')
            # Shorter vocal tract for a youthful, clear tone, separately fit timing.
            x=signal.resample_poly(x,1000,round(1000*delta))
            y.append(x)
        rests=sum(p[1] for p in phrases)/1000
        net=sum(map(len,y))/RATE
        desired=min(target-.13,max((count/4.26)+rests*.6,target*.856))
        factor=np.clip(net/(desired-rests),.85,1.095)
        onset=.005
        seq=[np.zeros(round(onset*RATE))]
        for (txt,pause,_,_),x in zip(phrases,y):
            x=normalize(tempo(x,factor),role)
            off=sum(map(len,seq))/RATE
            offsets.append([round(off,4),round(off+len(x)/RATE-.025,4),txt])
            seq.append(x)
            if pause:seq.append(np.zeros(round(max(0,pause-38)*RATE/1000)))
        seq.append(np.zeros(round(.024*RATE)))
        wav=np.concatenate(seq)
        if len(wav)>target*RATE:
            raise ValueError([key,len(wav)/RATE,target])
        write(wav,dest/(key+'.wav'))
        timing[key]=offsets
        measures[key]=dict(role=role,duration=round(len(wav)/RATE,4),budget=round(target,4),f0=stats(wav,RATE))
        print(key,role,measures[key],round(factor,3))
    for k,value in [('timing',timing),('measure',measures)]:
        (dest/(k+'.json')).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n')
    return dest
def publish(dest):
    for name in [r['id']+'.wav' for r in ROWS]+['measure.json','timing.json']:
        tmp=ROOT/(name+'.next')
        shutil.copyfile(dest/name,tmp)
        tmp.replace(ROOT/name)
if __name__=='__main__':
    dest=make_av()
    if '--publish' in sys.argv:publish(dest)
