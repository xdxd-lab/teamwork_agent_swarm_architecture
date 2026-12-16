"""In-camera staging for 'The Missing Record'.  All blocking units are world-space."""
from lens import *
from stage import unit
import lens
import bisect
from PIL import Image
from functools import partial
LINES=json.loads(Path('src/speech.json').read_text())
CAP=json.loads(Path('src/cues.json').read_text())
CUTS=[0,4.40,10.21,16.035,20.89,25.04,29.51,35.13,37.69,40.94,46.46,51.04,55.66,62.88,69.31,73.28,76.94,86.72,90.7,95.14,100.68,105.31,108]
MARKS=[0,10.21,20.89,29.51,35.13,46.46,55.66,62.88,73.28,86.72,100.68,108]
labels=['專案經理','開發者','測試助手','分析助手']
codes=['PM','DEV','QA3-A','QA4-B']
cliplen=108
def mix(a,b,v):return arr(a)*(1-v)+arr(b)*v
"""Drop-in locomotion for cinema.acting(), coordinates match rig._step()."""
from math import ceil, pi, sqrt

def gait(t,a,b,d,size,mar):
    """Path fraction, step amplitude and unwrapped gait angle in radians.

    Match the original trapezoidal speed profile. Choose the nearest whole
    number of half-strides that stays within the rig's maximum stride.
    Begin and finish with a support foot centred under the body (phase .27).
    During the first and last single-support intervals, reduce step amplitude
    and increase phase such that walk * (phase_cycles - support_centre) is
    the precise distance covered, in units of one full stride.
    """
    v = max(0., min(1., (t-a)/(b-a)))
    edge = min(v,1.-v)
    dist = (edge*edge/(2.*mar) if edge<mar else edge-.5*mar) / (1.-mar)
    u = dist if v<.5 else 1.-dist
    n = max(1, ceil(abs(d)/(.8*size)-1.e-9))
    amplitude = abs(d)/(.8*size*n)
    cycles = .5*n
    # At .23 cycles from each end the other foot also touches down.
    r = min(1., dist*cycles/.23)
    ramp = sqrt(r*(2.-r))
    q = dist*cycles/ramp if ramp else 0.
    phase = 2.*pi*(.27+(q if v<.5 else cycles-q))
    return u, amplitude*ramp, phase

def hop(t,a,b,high):
 u=cut((t-a)/(b-a))
 before=e(t,a-.22,a-.04)*(1-e(t,a-.04,a+.092))
 after=e(t,b-.05,b+.072)*(1-e(t,b+.072,b+.29))
 return high*4*u*(1-u),sin(pi*u)**.74,.72*before+.71*after
def pop(t,a,b,show=.38,hide=.28):
 return min(1.,po(t,a,show))*e(b-t,.01,hide)
def plane(s,k,sign=1):
 return s.project(s.anchors[k]['tip+' if sign>0 else 'tip-'])
def at(s,k,bone='head',offs=(0,0,0)):return s.project(s.anchors[k][bone]+arr(offs))
def room(s,t,eye,target,fov=39,roll=0.,**kw):
 s.start(t,eye,target,fov,roll,**kw)
def floorproj(s,k,y=.025):return at(s,k,'root',(0,y,.32))
def markrole(s,k,t,g=1,full=False,y=0,side=0):
 pt=at(s,k,'root')
 x=min(1689,max(216,pt[0]))+side
 y=y or min(876,pt[1]+36)
 if g>.03:stamp(x,y,codes[k]+('  '+labels[k] if full else ''),COL[k],t,g,31 if full else 32)
def acting(s,t,k,x,z,turn=0.,size=1.,steps=None,reach=0.,hopat=None,**kw):
 y=0;lift=0;squat=0
 if hopat:y,lift,squat=hop(t,*hopat)
 spin=kw.pop('spin',0.)
 phase=0.;walk=0.
 if steps:
  # x,z denote final foot position. Orient on the actual trajectory.
  a,b,d,*params=steps
  theta=params[0] if params else 0.
  mar=params[1] if len(params)>1 else .17
  u,walk,phase=gait(t,a,b,d,size,mar)
  z-=cos(theta)*d*(1-u);x-=sin(theta)*d*(1-u)
  turn=lerp(turn,theta,e(walk,.09,.75))
  s.paths[k]=(phase,walk,y)
 lip=0.
 for a,b,r,_ in LINES:
  if k==r and a<t<b:lip=.25+.61*abs(sin(t*15.4)+.23*sin(t*33.9))
 if ampenv is not None and lip:
  lip=lip*float(ampenv[min(len(ampenv)-1,int(t*100))])
 s.actor(k,x,y,z,turn=turn+spin,scale=size,walk=walk,phase=phase,lift=lift,crouch=squat,lip=lip,reach=reach,**kw)
ampenv=None
def loadmouth():
 global ampenv
 import soundfile as sf
 if Path('audio/Narration.wav').exists():
  a,r=sf.read('audio/Narration.wav')
  if a.ndim==2:a=a.mean(axis=1)
  ampenv=np.clip(np.sqrt((a[:len(a)//480*480].reshape(-1,480)**2).mean(axis=1))*11.,0.,1.)
def packet(s,p1,p2,t,a,b,high=1.,size=.34,who=4):
 # The semiconductor travels through the same scene as the actors, including reflections.
 u=cut((t-a)/(b-a))
 def pos(q):return mix(p1,p2,q)+arr([0.,high*4*q*(1-q),.42*sin(pi*q)])
 x=pos(u)
 if a<=t<=b:
  z=sin(pi*u)**.44
  s.chip(x,size*z,.8*cos(pi*u)+pi*2*e(u,.02,.81),.3,-.09-.27*cos(pi*u),who)
 def tail():
  if a-.08<t<b+.41:
   cl=(COL+[C])[who]
   pts=[s.project(pos(j/21)) for j in range(22)]
   path(pts,cl,1.85,.44*(1-e(t,b,b+.4)))
   for j in range(23):
    z=(t-a)/(b-a)-j*.018
    if z<0 or z>1:continue
    xx,yy=s.project(pos(z));p=1-j/23
    disk(xx,yy,7*p,cl,p)
    disk(xx+19*sin(j*12.),yy+13*cos(j*2),3*p,F,p)
   spark(*s.project(x),36,cl,.72)
   ringpulse(*s.project(p2),cl,(t-b)/.46,139)
 return tail
def shot(s,t):
 n=bisect.bisect_right(CUTS,t)-1
 start,end=CUTS[n],CUTS[n+1];u=t-start;d=end-start;r=u/d;s.paths={}
 if n<6:return first(s,t,n,u,d,r)
 if n<13:return fork(s,t,n,u,d,r)
 if n<17:return timeout(s,t,n,u,d,r)
 return final(s,t,n,u,d,r)
def transit(t):
 for i,x in enumerate(CUTS[1:-1],1):
  delta=t-x
  if abs(delta)>.27:continue
  if i in (2,6,7,10,13,15,17,19,21):
   a=e(delta,-.25,.25)
   col=Y if i==15 else A if i in (2,17,21) else C
   with local(960,540,1,-12):
    pos=lerp(-1830,1830,a)
    for off,w,alpha in [(0,380,.12),(76,96,.34),(130,12,.91),(-179,13,.66),(-259,6,.72)]:
     path([(pos+off-w*.5,-830),(pos+off+w*.5,-830),(pos+off+w*.5,830),(pos+off-w*.5,830)],col,0,alpha,True)
    spark(pos,0,189,col,.6)
    for j in range(18):
     xx=pos-170-((j*827.2)%625);yy=-740+((j*113.)%1448)
     line(xx,yy,xx+152,yy,F,2,.49)
   rc(0,0,1920,1080,0,col,.16*(1-sm(abs(delta)/.19)))
  elif i in (4,9,11,14,16,18):
   rc(0,0,1920,1080,0,'#062437',.32*(1-sm(abs(delta)/.105)))
class _CameraFound(Exception):pass
@lru_cache(None)
def lod_path(index):
 # Sample actual camera positions without rendering. Hold the finest required
 # tier for the whole shot, even when an individual bay crosses a threshold.
 class Eyes:
  def start(self,t,eye,*args,**kw):
   points.append(eye)
   raise _CameraFound
 points=[]
 for t in np.linspace(CUTS[index],CUTS[index+1]-.0001,11):
  try:shot(Eyes(),float(t))
  except _CameraFound:pass
 return tuple(points)
def shotimage(s,t):
 s.lod_path=lod_path(bisect.bisect_right(CUTS,t)-1)
 drawlayer=shot(s,t)
 buf=s.shoot();layer(buf);dust(s,t)
 if drawlayer:drawlayer()
 transit(t);subtitles(t,CAP,LINES)
 if t>107.58:rc(0,0,1920,1080,0,'#040917',e(t,107.58,108))
 lens.surface.flushAndSubmit()
 return buf
def render():
 import argparse
 p=argparse.ArgumentParser()
 p.add_argument('--width',type=int,default=1280)
 p.add_argument('--samples',type=int,default=2)
 p.add_argument('--fps',type=int,default=30)
 p.add_argument('--proof',nargs='*',type=float)
 p.add_argument('--name',default='dc')
 p.add_argument('--movie')
 p.add_argument('--start',type=float,default=0.)
 p.add_argument('--end',type=float,default=108.)
 p.add_argument('--mute',action='store_true')
 p.add_argument('--crf',type=int,default=16)
 a=p.parse_args()
 loadmouth()
 w=a.width;h=w*9//16
 s=Scene(w,h,a.samples)
 if a.proof is not None:
  ts=a.proof or [2.74,6.6,9.24,13.,18.8,23.75,28.,32.34,34.5,36.86,39.4,43.,45.8,49.81,53.94,57.6,61.,67.68,71.9,75.36,82.,85.98,88.5,94.,99.39,104.,106.88]
  sheet=Image.new('RGB',(3*560,315*((len(ts)+2)//3)))
  for i,t in enumerate(ts):
   buf=shotimage(s,t)
   pic=Image.fromarray(buf,'RGBA').convert('RGB')
   pic.save('work/%s_%05d.jpg'%(a.name,round(t*100)),quality=96,subsampling=0)
   if w>=3800:pic.save('work/%s_%05d.png'%(a.name,round(t*100)))
   sheet.paste(pic.resize((560,315),Image.Resampling.LANCZOS),((i%3)*560,(i//3)*315))
  sheet.save('work/'+a.name+'.jpg',quality=95,subsampling=0)
  return
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{w}x{h}','-r',str(a.fps),'-i','-']
 if not a.mute:cmd+=['-ss',str(a.start),'-t',str(a.end-a.start),'-i','audio/Master.wav']
 cmd+=['-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','9','-preset','fast','-crf',str(a.crf),'-maxrate','23M','-bufsize','38M','-profile:v','high','-level:v','5.0','-tag:v','avc1','-g','60','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=消失的「紀錄」｜Teamwork × Agent Swarm',a.movie]
 handle=subprocess.Popen(cmd,stdin=subprocess.PIPE);t0=time.monotonic()
 last={};steps=[]
 try:
  for i in range(round(a.fps*a.start),round(a.fps*a.end)):
   t=i/a.fps;buf=shotimage(s,t)
   for k,(phase,amp,height) in s.paths.items():
    if k in last and int(phase/pi)>int(last[k]/pi) and amp>.28 and height<.035:
     x=at(s,k,'root')[0];steps.append([round(t,4),k,round(cut(x/1920)*1.5-.75,3),round(amp,3)])
   last={k:v[0] for k,v in s.paths.items()}
   handle.stdin.write(memoryview(buf))
   if i%(a.fps*6)==0:print('t=%.1f, %.1fs elapsed'%(t,time.monotonic()-t0),flush=True)
 finally:handle.stdin.close()
 if handle.wait():raise RuntimeError('FFmpeg failed')
 if a.start==0 and a.end==108:Path('work/steps.json').write_text(json.dumps(steps))
 print('complete',a.movie,round(time.monotonic()-t0,3))
# Stage directions share this module's drawing vocabulary.
for script in ['first','fork','timeout','final']:
 f=Path('src/'+script+'.py')
 if f.exists():exec(compile(f.read_text(),str(f),'exec'))
if __name__=='__main__':render()
