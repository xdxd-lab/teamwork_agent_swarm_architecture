"""Offline deterministic renderer. All 3D renders and overlays originate in this project."""
import sys
from pathlib import Path
engine=Path(__file__).parent/'work/renderer'
if not (engine/'Aisle.dylib').is_file():
    raise RuntimeError('Run bash Episode-02/engine.sh before rendering.')
sys.path.insert(0,str(engine))
from play import *
import argparse,subprocess,bisect
from PIL import Image
import memory
from time import monotonic
CUTS=[0.,1.333,6.28,9.12,14.35,18.77,22.79,32.64,36.92,44.2,52.25,60.1,64.11,66.55,70.4,82.40,87.02,92.,97.45,105.75,108.03,111.95,116.15,119.0,121.9,127.3,131.12,135.34,141.16,146.]
def scene(s,t):
    if t<14.35:return memory.opener(s,t)
    if t<32.64:return memory.workspaces(s,t)
    if t<36.92:return memory.walk(s,t,True)
    if t<70.40:
        import stations
        return stations.make(s,t)
    if t<82.40:
        import weight
        return weight.make(s,t)
    if t<119.0:
        import events
        return events.make(s,t)
    import finish
    return finish.make(s,t)
class Stop(Exception):pass
@lru_cache(None)
def route(i):
    # Hold an unchanging geometric LOD for a camera move, including the dolly.
    class Sample:
        def start(self,t,eye,*a,**kw):locs.append(eye);raise Stop()
        photo=True
    locs=[]
    for t in np.linspace(CUTS[i]+.00001,CUTS[i+1]-.0001,7):
        dummy=Sample();lock(dummy,t)
        try:scene(dummy,t)
        except Stop:pass
    return tuple(locs)
def frame(s,t,captime=None):
    i=bisect.bisect_right(CUTS,t)-1
    s.lod_path=route(i)
    lock(s,t)
    buf=scene(s,t)
    # Short optical transition into the hypothetical sequence.
    for mark,col in [(70.4,Y),(82.4,A),(131.12,C),(141.16,A)]:
        if abs(t-mark)<.28:
            f=bell(t,mark,.097)
            rc(0,0,1920,1080,0,col,.23*f)
            if mark==70.4:
                glow(965,477,1390,Y,.72*f)
            elif mark==82.4:
                glow(940,577,1200,A,.34*f)
    subtitle(t if captime==None else captime)
    if t>145.25:rc(0,0,1920,1080,0,'#020716',e(t,145.25,145.96))
    lens.surface.flushAndSubmit()
    return buf
class Exposure:
    def __init__(self,s,fps,passes):
        from ctypes import c_void_p,c_size_t,c_int
        self.s=s
        self.fps=fps
        self.passes=passes
        self.buffer=np.empty_like(s.canvas,dtype='f4')
        self.commit=s.lib.expose
        self.commit.argtypes=[c_void_p,c_void_p,c_size_t,c_int,c_int]
        self.commit.restype=None
    def shoot(self,t):
        s=self.s
        if self.passes<=1:return frame(s,t)
        index=bisect.bisect_right(CUTS,t)-1
        # Trucking across a perforated rack has much higher screen-space velocity
        # than the dolly shots. Shorten exposure, then increase time samples.
        fast=min(abs(t-start) for start in (36.92,44.20,52.25))<.337
        rapid=1.4<t<2.31 or 60.13<t<61.18 or 69.82<t<70.4 or 77.93<t<78.65 or 79.89<t<80.65 or 128.88<t<130.44
        n=11 if fast else 5 if rapid else self.passes
        half=(.088 if fast else .216 if rapid else .189)/self.fps
        first=max(t-half,CUTS[index])
        last=min(t+half,CUTS[index+1]-.000001)
        half=min(t-first,last-t)
        if half<.00001:return frame(s,t)
        times=[t+j*half/(n//2) for j in range(-n//2+1,n//2+1) if j!=0]
        # Evaluate the nominal sample last for IK contacts and the footstep ledger.
        for i,x in enumerate(times+[t]):
            buf=frame(s,x,t)
            self.commit(self.buffer.ctypes.data,buf.ctypes.data,buf.size,i,n)
        return buf

def proofs(s,ts,folder):
    dest=WORK/'frames'/folder
    dest.mkdir(exist_ok=True,parents=True)
    ncol=3 if len(ts)>3 else len(ts)
    sheet=Image.new('RGB',(ncol*560,315*ceil(len(ts)/ncol)))
    for j,t in enumerate(ts):
        im=Image.fromarray(frame(s,t)).convert('RGB')
        im.save(dest/f'{round(100*t):05d}.jpg',quality=96,subsampling=0)
        sheet.paste(im.resize((560,315),Image.Resampling.LANCZOS),(560*(j%ncol),315*(j//ncol)))
    sheet.save(WORK/'frames'/(folder+'.jpg'),quality=95,subsampling=0)
def run():
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--temporal',type=int,choices=[1,3,5],default=1)
    p.add_argument('--samples',type=int,default=2)
    p.add_argument('--proof',nargs='+',type=float)
    p.add_argument('--name',default='draft')
    p.add_argument('--fps',type=int,default=30)
    p.add_argument('--start',type=float,default=0.)
    p.add_argument('--end',type=float,default=146.)
    p.add_argument('--crf',type=int,default=16)
    p.add_argument('--publish',action='store_true')
    a=p.parse_args()
    prepare_voice(a.publish)
    w=a.width;h=w*9//16
    s=Floor(w,a.samples)
    if a.proof:return proofs(s,a.proof,a.name)
    dest=WORK/'encoded'/(a.name+'.mp4')
    cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-s',f'{w}x{h}','-r',str(a.fps),'-i','-',
         '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-profile:v','high',
         '-crf',str(a.crf),'-preset','fast','-threads','9','-tag:v','avc1','-g',str(a.fps*2),
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
         '-maxrate','25M','-bufsize','40M','-movflags','+faststart',str(dest)]
    shutter=Exposure(s,a.fps,a.temporal)
    t0=monotonic();steps=[];last={}
    enc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for j in range(round(a.start*a.fps),round(a.end*a.fps)):
            t=j/a.fps
            buf=shutter.shoot(t)
            enc.stdin.write(memoryview(buf))
            for k,(phase,amp,height) in s.walks.items():
                if k in last and int(phase/pi)>int(last[k]/pi) and amp>.22 and height<.035:
                    x=at(s,k,'root')[0];steps.append([round(t,4),k,round(cut(x/1920)*1.5-.75,3),round(amp,3)])
            last={k:v[0] for k,v in s.walks.items()}
            if j%(5*a.fps)==0:print('shot',t,'elapsed',round(monotonic()-t0,1),flush=True)
    finally:
        enc.stdin.close()
        code=enc.wait()
    if code:raise RuntimeError('encoder exited with code '+str(code))
    if a.publish:(WORK/'steps.json').write_text(json.dumps(steps))
    print('wrote',dest,round(monotonic()-t0,2),flush=True)
if __name__=='__main__':run()
