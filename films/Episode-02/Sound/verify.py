"""Verify the published stereo master against the scene, take list and stems."""
import hashlib, json, subprocess
import numpy as np
import soundfile as sf
from mix import HERE, EP, QUIET, R, N, TARGET, integrated, fingerprint
from instruments import rms, db

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def measure(path):
    cmd=['ffmpeg','-nostdin','-hide_banner','-i',path,'-map','0:a:0',
         '-af','loudnorm=I=-11:TP=-1.8:LRA=7:print_format=json','-f','null','-']
    s=subprocess.run(cmd,check=True,text=True,capture_output=True).stderr
    q=json.loads(s[s.rindex('{'):s.rindex('}')+1])
    info=subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_name,channels,sample_rate,duration',
                         '-of','json',path],check=True,capture_output=True,text=True).stdout
    stream=json.loads(info)['streams'][0]
    assert stream['channels']==2 and int(stream['sample_rate'])==R
    assert abs(float(stream['duration'])-N/R)<.025
    assert abs(float(q['input_i'])-TARGET)<.30
    assert float(q['input_tp'])<-.75
    return dict(codec=stream['codec_name'],duration=float(stream['duration']),
                lufs=float(q['input_i']),peak_dbtp=float(q['input_tp']),range_lu=float(q['input_lra']),
                sha256=digest(path))

def read(name):
    path=HERE/(name+'.wav')
    info=sf.info(path)
    assert info.samplerate==R and info.channels==2 and info.frames==N and info.subtype=='PCM_24',str(info)
    x=sf.read(path,dtype='float32')[0]
    assert np.isfinite(x).all() and np.max(abs(x))<1 and np.max(abs(x[-1]))<.0003
    return x

if __name__=='__main__':
    facts=json.loads((HERE/'mix.json').read_text())
    assert facts['beds']==fingerprint(),'Foot positions or sound code changed since mix'
    rows=json.loads((EP/'lines.json').read_text())
    assert len(rows)==len(facts['takes'])==21
    master=read('Master')
    vocals=read('Voices')
    music=read('Score')
    fx=read('Effects')
    results={}
    a,b=round(R*QUIET[0]),round(R*QUIET[1])
    assert np.max(abs(vocals[a:b]))<1e-6 and np.max(abs(music[a:b]))<1e-6
    room=integrated(master[a:b])
    assert -50<room<-33,room
    results['ambience_only_lufs']=round(float(room),2)
    groups={'PM':[], 'DEV':[]}
    contrast=[]
    details=[]
    for line,rec in zip(rows,facts['takes']):
        key=rec['id']; fname=EP/'Cast'/(key+'.wav')
        assert key==line['id'] and line['role']==rec['role'] and line['start']==rec['start']
        assert digest(fname)==rec['sha256'],key+' changed since mixing'
        i=round(R*rec['start']);j=i+sf.info(fname).frames
        assert j<=R*line['end']+.002*R
        # Reconstruct the linked limiter envelope from valid samples, avoiding
        # division at zero crossings. All source stems are pre-master.
        combined=vocals[i:j]+music[i:j]+fx[i:j]
        # Use the larger of the two channels, then interpolate through nulls.
        # The limiter is stereo-linked, so never mute a cancelling component.
        idx=np.arange(j-i)
        ch=np.argmax(np.abs(combined),axis=1)
        valid=np.abs(combined[idx,ch])>1.e-4
        t,c=idx[valid],ch[valid]
        ratio=np.interp(idx,t,master[i+t,c]/combined[t,c])
        y=vocals[i:j]*ratio[:,None]
        bed=master[i:j]-y
        v=integrated(y);bkg=integrated(bed)
        mono=integrated(y.mean(axis=1))-integrated(bed.mean(axis=1))
        details.append(dict(id=key,role=rec['role'],length_samples=int(j-i),
                            voice_lufs=round(float(v),2),
                            margin_lu=round(float(v-bkg),2),mono_margin_lu=round(float(mono),2)))
        assert mono>8.,(key,mono)
        assert -15.<v<-6.,(key,v)
        assert v-bkg>8.,(key,v,bkg)
        groups[rec['role']].append(v)
        contrast.append(v-bkg)
    results['speech_by_role']={name:dict(lines=len(v),mean_lufs=round(float(np.mean(v)),2))
                              for name,v in groups.items()}
    for role,values in groups.items():
        results['speech_by_role'][role].update(
             min_lufs=round(float(min(values)),2),max_lufs=round(float(max(values)),2),
             min_margin_lu=min(q['margin_lu'] for q in details if q['role']==role),
             min_mono_margin_lu=min(q['mono_margin_lu'] for q in details if q['role']==role))
    results['lowest_speech_margin_lu']=round(float(min(contrast)),2)
    results['rate_hz']=R
    results['samples_per_channel']=N
    results['dialogue']=details
    results['foot_contacts']=facts['beds']['foot_contacts']
    events=[]
    for at in (1.333,60.97,71.,71.8,72.72,73.85,74.82,75.6,76.22,
               81.21,94.55,97.6,100.50,103.20,105.58,112.25,114.8,115.35,116.26,117.7,119.14,120.33):
        excerpt=fx[round((at-.025)*R):round((at+.13)*R)]
        peak=db(np.max(abs(excerpt)))
        assert peak>-32.,(at,peak)
        events.append(dict(time=at,fx_peak_dbfs=round(peak,2)))
    results['events']=events
    # Preserve the one right-to-left summary flight at the full cut length.
    flight=[]
    for a,b in [(119.20,119.47),(119.56,119.91),(120.,120.27)]:
        piece=fx[round(a*R):round(b*R)]
        lr=db(rms(piece[:,1]))-db(rms(piece[:,0]))
        assert db(rms(piece))>-46.,(a,b,'chip flight dropped out')
        flight.append(round(lr,2))
    assert flight[0]>1. and abs(flight[1])<.85 and flight[2]<-1.,flight
    results['chip_right_minus_left_db']=flight
    for filename in ['Master.wav','Master.m4a']:
        path=HERE/filename
        if path.exists():results[filename]=measure(path)
    if 'Master.m4a' in results:
        assert (HERE/'Master.m4a').stat().st_mtime>=(HERE/'Master.wav').stat().st_mtime,'Refresh AAC with mix.py --aac'
    (HERE/'checks.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print({k:v for k,v in results.items() if k not in ('events','dialogue')})
