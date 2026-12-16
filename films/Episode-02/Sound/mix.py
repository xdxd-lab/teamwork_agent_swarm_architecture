"""Rebuild the episode 2 soundtrack. Run from any directory with the production
Python interpreter, numpy, scipy and soundfile. Source render, mix and QC are
separable to allow a change of the voice takes without touching the score.
"""
from pathlib import Path
import hashlib, json, argparse, subprocess
import numpy as np
import soundfile as sf
from scipy import signal, ndimage
from instruments import R, Bus, C, band, smooth, amp, rms, db
import score, foley

HERE=Path(__file__).resolve().parent
CACHE=HERE/'cache'
EP=HERE.parent
N=round(score.DURATION*R)
TARGET=-10.40
TP=-1.83
QUIET=(105.8,107.98)
K48=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1.,-1.69065929318241,.73248077421585],
              [1.,-2.,1.,1.,-1.99004745483398,.99007225036621]],dtype=np.float64)

def integrated(y):
    """BS.1770 K filter at the render rate. 400 ms blocks with 75% overlap."""
    if y.ndim==1:y=y[:,None]
    y=signal.sosfilt(K48,y,axis=0)
    stride=R//10
    usable=(len(y)//stride)*stride
    bins=np.mean(np.sum(np.square(y[:usable]),axis=1).reshape(-1,stride),axis=1)
    if len(bins)<4:
        blocks=np.array([np.mean(bins)])
    else:
        blocks=.25*(bins[3:]+bins[2:-1]+bins[1:-2]+bins[:-3])
    blocks=blocks[blocks>10.**((-70.+.691)/10.)]
    if not len(blocks):return -100.
    blocks=blocks[blocks>np.mean(blocks)*.1]
    return -.691+10.*np.log10(np.mean(blocks))

def true_peaks(y):
    """One value for each stereo sample period. Pad adjoining FIR boundaries."""
    result=np.empty(len(y),dtype=C)
    for i in range(0,len(y),R*4):
        j=min(i+4*R,len(y))
        a=max(0,i-32)
        b=min(j+32,len(y))
        segment=signal.resample_poly(y[a:b],4,1,axis=0,window=('kaiser',8.0))
        frame=segment[4*(i-a):4*(j-a)].reshape(j-i,-1)
        result[i:j]=np.max(np.abs(frame),axis=1)
    return result

def tame(x,ceiling,look=5.,release=33.):
    """Linked control signal; cosine-like attack and longer decay, peaking at
    the transient. A unity floor avoids pumping between consecutive phonemes."""
    ratio=np.maximum(1,x/ceiling)
    # A triangular smoothing kernel fits entirely within the peak hold.
    ticks=round((look+release)*.001*R)
    ahead=round(look*.001*R)
    guard=ndimage.maximum_filter1d(ratio,ticks,origin=ticks//2-ahead)
    gain=ndimage.uniform_filter1d(1./guard,ahead-1)
    gain=ndimage.uniform_filter1d(gain,ahead-1)
    return gain

def fingerprint():
    contacts=foley.foot_contacts()
    sources={n:hashlib.sha256((HERE/n).read_bytes()).hexdigest()
             for n in ('instruments.py','score.py','foley.py')}
    digest=hashlib.sha256(json.dumps(contacts).encode('ascii')).hexdigest()
    return dict(foot_contacts=len(contacts),timing_sha256=digest,sources=sources)

def render_beds():
    CACHE.mkdir(exist_ok=True)
    for name,fn in [('Score',score.paint),('Effects',foley.paint),('Aisle',foley.plant)]:
        x=fn()
        assert x.shape==(N,2) and np.all(np.isfinite(x)) and np.max(abs(x))<.98
        sf.write(CACHE/f'{name}-Source.wav',x,R,subtype='FLOAT')
        print(name,round(integrated(x),2),'LUFS source',flush=True)
    (CACHE/'beds.json').write_text(json.dumps(fingerprint(),indent=2)+'\n')

def bed(name):
    x,sr=sf.read(CACHE/f'{name}-Source.wav',dtype='float32')
    assert sr==R and x.shape==(N,2)
    return x

def colour(x,pm):
    # Gentle, zero-phase correction. The dry takes already contain de-essing.
    def eq(w,h):
        return signal.sosfiltfilt(signal.butter(2,h,btype='bandpass',fs=R,output='sos'),w)
    if pm:
        # Preserve the breath and smile, round only the nasal upper mids.
        x=x+.043*eq(x,(261,637))-.047*eq(x,(1700,2760))+.036*eq(x,(3720,5890))
    else:
        x=x+.058*eq(x,(156,355))+.055*eq(x,(1460,3110))-.033*eq(x,(570,1020))
    sibilance=band(x,5730,'highpass')
    local=lambda w: np.sqrt(np.maximum(1.e-12,ndimage.uniform_filter1d(w*w,1043)))
    hf=local(sibilance)
    x=x-.194*sibilance*smooth((hf-.024)/.042)*smooth((hf/local(x)-.47)/.28)
    # Catch a few very short male plosives before the common master stage.
    x*=tame(abs(x),rms(x)*(4.25 if pm else 4.10),5.,18.)
    # Ride only the stronger syllables prior to the stereo look-ahead stage.
    # Two takes recorded to equal RMS have different crest factors. A lighter
    # compression curve preserves the naturally rounder high-register voice.
    level=rms(x)
    env=np.sqrt(np.maximum(1.e-5,ndimage.uniform_filter1d((x/level)**2,2083)))
    x*=(1.+(env/1.23)**3)**(-.142 if pm else -.195)
    x*=tame(abs(x),rms(x)*(3.03 if pm else 2.40),7.,23.)
    if not pm:
        x*=tame(abs(x),rms(x)*2.78,8.,36.)
    x[:120]*=np.linspace(0,1,120)
    x[-240:]*=np.linspace(1,0,240)
    return x

def voiceover(takes):
    stage=Bus(score.DURATION,220245)
    rows=json.loads((EP/'lines.json').read_text())
    duck=np.zeros(N,C)
    audit=[]
    end=0.
    for row in rows:
        key=row['id']
        at=float(row['start'])
        pm=row['role']=='PM'
        src=takes/f'{key}.wav'
        x,sr=sf.read(src)
        if sr!=R or x.ndim!=1 or not np.all(np.isfinite(x)) or rms(x)<.003:
            raise ValueError('Invalid voice file '+str(src))
        stop=at+len(x)/R
        if stop>row['end']+.002 or at<end:
            raise ValueError(f'Check phrase length {key}, {stop:.4f} s')
        end=stop
        x=colour(x,pm)
        # Keep the stage close to centre for the viewer watching on one speaker.
        pan=-.089 if pm else .089
        if key in ('02','03','13','17','18','21'):pan*=.43
        # Lower the final reply by only a fraction, retaining its pitch contour.
        dest=-17.28+{'01':.11,'02':.12,'07':.02,'10':.14,'12':-.20,
                     '13':-.14,'17':-.30,'18':-.18,'20':-.13,'21':-.09}.get(key,0.)
        dest+=-.17 if pm else .91
        x*=amp(dest-(integrated(x)+10.*np.log10(2.)))
        stage.put(at,x,pan)
        bounce=band(x,(313,4240))
        for j,(d,g) in enumerate([(.016,.041),(.027,.029),(.048,.019),(.076,.013)]):
            stage.put(at+d*(1 if pm else 1.14),bounce*g,((-1)**(j+1))*pan*4.4)
        fade_in=.182
        fade_out=.49
        i=max(0,round((at-fade_in)*R));j=min(N,round((stop+fade_out)*R))
        t=np.arange(i,j)/R
        env=smooth((t-at+fade_in)/(fade_in-.027))*smooth((stop+fade_out-t)/fade_out)
        np.maximum(duck[i:j],env,out=duck[i:j])
        audit.append(dict(id=key,role=row['role'],start=at,stop=round(stop,5),
                          sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
    # Do not let the tail of the timer or the previous reply conceal the pause.
    stage.clip(*QUIET,fall=.024,rise=.032)
    return stage.out,duck,audit

def meter(x):
    return dict(lufs=round(float(integrated(x)),2),rms_dbfs=round(db(rms(x)),2),
                sample_peak_dbfs=round(db(np.max(abs(x))),2))

def master(mix):
    before=integrated(mix)
    p=true_peaks(mix)
    step=TARGET-before
    for turn in range(7):
        g=amp(step)
        curve=tame(p*g,amp(TP),4.5,18.5)
        out=mix*(curve*g).astype(C)[:,None]
        loudness=integrated(out)
        diff=TARGET-loudness
        print(f'Master pass {turn+1}   {loudness:.2f} LUFS   trim {step:.2f} dB   '
              f'peak reduction {-db(curve.min()):.2f} dB',flush=True)
        if abs(diff)<.041:break
        step+=1.53*diff
    peak=db(np.max(true_peaks(out)))
    if abs(loudness-TARGET)>.14 or peak>-1.60:
        raise ValueError(f'Master limit {loudness:.2f} LUFS, TP {peak:.2f}')
    return out,dict(master_gain_db=round(float(step),4),true_peak_dbtp=round(peak,2),
                    active_limiter_percent=round(float(np.mean(curve<.999)*100),3),
                    limiter_p95_db=round(-db(float(np.quantile(curve,.05))),3))

def track(name,x,report):
    report[name]=meter(x)
    print(name,report[name],flush=True)
    if np.max(abs(x))>.995: raise ValueError(name+' clips')
    # Atomic publication means the editor sees either full mix, never a partial.
    stage=HERE/(name+'-writing.wav')
    sf.write(stage,x,R,subtype='PCM_24')
    stage.replace(HERE/(name+'.wav'))

def mix(takes):
    speech,duck,audit=voiceover(takes)
    t=np.arange(N,dtype=C)/R
    # Programme-level duck on each line rather than on each syllable.
    # The finale, the roll of papers and the two arrival chimes carry the story.
    score_db=11.0-8.71*duck
    score_db+=.20*smooth((t-140.89)/.57)
    score_db-=1.50*smooth((t-69.7)/.8)*smooth((77.12-t)/.9)
    score_db-=1.25*smooth((t-111.72)/.34)*smooth((115.60-t)/.39)
    fx_db=10.5-4.15*duck
    fx_db+=.45*smooth((t-94.28)/.21)*smooth((105.67-t)/.29)
    fx_db-=1.16*smooth((t-111.84)/.27)*smooth((115.76-t)/.27)
    music=bed('Score')*amp(score_db)[:,None]
    effects=bed('Effects')*amp(fx_db)[:,None]+bed('Aisle')*amp(4.6)
    mix=speech+music+effects
    report={'duration':score.DURATION,'rate':R,'channels':2,'takes':audit,
            'beds':json.loads((CACHE/'beds.json').read_text()) if (CACHE/'beds.json').is_file() else {}}
    for name,x in [('Voices',speech),('Score',music),('Effects',effects)]:
        track(name,x,report)
    report['Sum']=meter(mix)
    out,stats=master(mix)
    track('Master',out,report)
    report['Master'].update(stats)
    report['relative_speech_db']=[]
    for row in audit:
        i,j=round(row['start']*R),round(row['stop']*R)
        level=integrated(speech[i:j])-integrated(music[i:j]+effects[i:j])
        report['relative_speech_db'].append(round(float(level),2))
    report['pause']=meter(out[round(QUIET[0]*R):round(QUIET[1]*R)])
    report['correlation']=round(float(np.corrcoef(out.T)[0,1]),4)
    print('Master',report['Master'],'pause',report['pause'],flush=True)
    print('Speech above M&E',report['relative_speech_db'],flush=True)
    (HERE/'mix.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--beds',action='store_true',help='Recreate and cache music, effects and ventilation')
    cli.add_argument('--beds-only',action='store_true',help='Recreate the source beds, then stop')
    cli.add_argument('--aac',action='store_true',help='Encode a 320 kbit/s M4A listening copy')
    cli.add_argument('--cast',type=Path,default=EP/'Cast',help='Path containing 01.wav through 21.wav')
    a=cli.parse_args()
    saved=json.loads((CACHE/'beds.json').read_text()) if (CACHE/'beds.json').is_file() else None
    if a.beds or a.beds_only or saved!=fingerprint() or not all((CACHE/f'{s}-Source.wav').is_file() for s in ['Score','Effects','Aisle']):
        render_beds()
    if not a.beds_only:
        mix(a.cast)
        if a.aac:
            tmp=HERE/'Master-writing.m4a'
            subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',HERE/'Master.wav',
                            '-c:a','aac','-b:a','320k','-movflags','+faststart',
                            '-metadata','title=昨天四個人，今天怎麼只剩我們兩個？',tmp],check=True)
            tmp.replace(HERE/'Master.m4a')
