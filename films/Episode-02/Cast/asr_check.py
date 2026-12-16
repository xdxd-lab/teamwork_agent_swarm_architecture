"""Local Mandarin recognition for take selection and rendered-track review.
Usage (run in Cast)
 work/neural/bin/python -B asr_check.py
 work/neural/bin/python -B asr_check.py --track ../movie.mp4
 work/neural/bin/python -B asr_check.py 02.wav 03.wav
"""
import argparse,subprocess
from phrases import *
import numpy as np
import soundfile as sf
import sherpa_onnx
from scipy.signal import resample_poly
import opencc
from pypinyin import lazy_pinyin
from difflib import SequenceMatcher
import re

CC=opencc.OpenCC('t2s')
def asr():
    model=WORK/'asr'
    return sherpa_onnx.OfflineRecognizer.from_sense_voice(model=str(model/'model.int8.onnx'),
        tokens=str(model/'tokens.txt'),num_threads=2,use_itn=False,language='zh',provider='cpu')
def decode(m,y,sr):
    if y.ndim==2:y=y.mean(axis=1)
    if sr!=16000:y=resample_poly(y,16000,sr)
    stream=m.create_stream()
    stream.accept_waveform(16000,y.astype(np.float32))
    m.decode_stream(stream)
    r=stream.result
    return dict(text=r.text, emotion=r.emotion.strip('<|>'), event=r.event.strip('<|>'), chars=list(r.tokens), starts=[round(float(x),3) for x in r.timestamps])
def basic(s):
    s=re.sub(r'<\|[^>]*\|>','',s)
    return re.sub('[^一-鿿a-zA-Z0-9]','',CC.convert(s)).lower().replace('留著','留着').replace('接著','接着')
def phonetics(s):
    return lazy_pinyin(basic(s))
def compare(expected,actual):
    if basic(expected)==basic(actual):return 'EXACT',1.
    if phonetics(expected)==phonetics(actual):return 'PHONE',1.
    return 'CHECK',round(SequenceMatcher(a=phonetics(expected),b=phonetics(actual)).ratio(),3)
def load(file):
    try:return sf.read(file)
    except RuntimeError:
        audio=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(file),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','pipe:1'])
        return np.frombuffer(audio,dtype='<f4'),16000
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--track',type=Path)
    p.add_argument('--lines',type=Path,default=ROOT.parent/'lines.json')
    p.add_argument('--takes',type=Path,default=ROOT)
    p.add_argument('--save',type=Path)
    p.add_argument('files',nargs='*',type=Path)
    args=p.parse_args()
    m=asr()
    rows=json.loads(args.lines.read_text())
    if args.track:track,sr=load(args.track)
    if args.files:
        def guess(file):
            key=file.stem.split('-')[0]
            expected=next((r['text'] for r in rows if r['id']==key),'')
            return dict(id=file.name,path=file,text=expected)
        rows=list(map(guess,args.files))
    results={}
    for row in rows:
        key=row['id']
        if args.track:
            x,fs=track[max(0,round((row['start']-.08)*sr)):round((row['end']+.08)*sr)],sr
        else:
            x,fs=load(row.get('path',args.takes/(key+'.wav')))
        result=decode(m,x,fs)
        label,score=compare(row['text'],result['text'])
        print(f"{key} {label:5s} {score:5.3f}  {result['text']}"+(f"  |  {row['text']}" if label!='EXACT' else ''),flush=True)
        results[key]=dict(expected=row['text'],match=label,similarity=score,**result)
    if args.save:args.save.write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
