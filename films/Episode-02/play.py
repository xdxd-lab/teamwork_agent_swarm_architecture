"""Shot helpers for Episode 02. Stage units are metres, Y up, +Z faces camera."""
from cinema import (gait,hop,plane,at,floorproj,packet,pop)
from lens import *
from stage import T,S as Scale,Rx,Ry,Rz,unit
import rig,fox_headset,lens,stage,math
from pathlib import Path
import json,soundfile as sf
import numpy as np
from math import exp,ceil,sqrt
try:
    from gestures import apply_gesture
except ImportError:
    def apply_gesture(m,k,kind,w,t,side=1):return m

ROOT=Path('Episode-02')
WORK=ROOT/'work'
DURATION=146.
LINES=json.loads((ROOT/'lines.json').read_text())
CAP=[]
LIPS={}
BEATS={'look':8.53,'yes':136.08}
SHARP='#FFE29A'
MELLOW='#FFC970'
DARK='#031024'
ICE='#CAE7F9'
SOFT='#A3C3DF'
PURPLE='#BDAAFF'
def bell(t,a,w=.27):
    return exp(-((t-a)/w)**2)
def step(t,a,b,d=.27):
    return e(t,a,a+d)*(1-e(t,b-d,b))
def along(a,b,f):return np.array(a)+(np.array(b)-np.array(a))*f
def spring(t,rate=15,friction=5):
    return 0 if t<0 else sin(rate*t)*exp(-t*friction)
def srt(t):
    s,ms=divmod(round(1000*t),1000);return f'00:{s//60:02}:{s%60:02},{ms:03}'
def prepare_voice(require=False):
    from scipy.ndimage import gaussian_filter1d
    src=ROOT/'Cast'
    tm=json.loads((src/'timing.json').read_text()) if (src/'timing.json').exists() else {}
    CAP.clear()
    for row in LINES:
        key=row['id'];k=int(row['role']=='DEV')
        a=row['start'];b=row['end'];p=src/(key+'.wav')
        if p.exists():
            y,r=sf.read(p)
            if y.ndim==2:y=y.mean(axis=1)
            h=round(r/100)
            env=np.sqrt(np.mean(np.square(y[:len(y)//h*h].reshape(-1,h)),axis=1))
            env=gaussian_filter1d(env,1.39)
            peak=max(np.percentile(env,89),.001)
            LIPS[key]=np.clip((env/peak)**.77-.065,0,1)
            length=min(b-a,len(y)/r)
        else:
            if require:raise FileNotFoundError(p)
            length=b-a
        raw=tm.get(key,[[0,length,row['text']]])
        # Trigger the wink just ahead of 你看 and the nod within 嗯.
        if key=='02' and len(raw)>1:BEATS['look']=min(8.84,max(8.19,a+raw[1][0]-.10))
        if key=='21' and len(raw)>1:BEATS['yes']=a+min(.51,max(.23,raw[0][1]*.55))
        # Maintain complete phrases on screen. A short interjection belongs with its sentence.
        units=[]
        break_at={'02':1,'08':1,'15':1,'20':1}.get(key)
        for pos,(begin,end,words) in enumerate(raw):
            if pos!=break_at and units and (len(units[-1][2])+len(words)<=16 or len(words)<4 or (len(units[-1][2])<4 and len(words)<=16)):
                units[-1][1]=end;units[-1][2]+=words
            else: units.append([begin,end,words])
        for i,(begin,end,words) in enumerate(units):
            left=a+begin-.065
            right=min(b+.09,a+end+.246) if i==len(units)-1 else a+units[i+1][0]-.065
            CAP.append([left,right,k,words])
    for line,nxt in zip(CAP,CAP[1:]):line[1]=min(line[1],nxt[0])
    if require:
        (ROOT/'Teamwork-02.zh-TW.srt').write_text('\n'.join(
          f"{i}\n{srt(a)} --> {srt(b)}\n{['PM','DEV'][k]}　{txt}\n" for i,(a,b,k,txt) in enumerate(CAP,1)))
        (WORK/'captions.json').write_text(json.dumps(CAP,ensure_ascii=False,indent=1))
def mouth(t,k):
    if k>1:return 0.
    for line0 in LINES:
        if line0['start']-.02<=t<line0['end'] and k==int(line0['role']=='DEV'):
            wave=LIPS.get(line0['id'])
            if wave is None:return .44+.32*cos(23*t)
            j=round(100*(t-line0['start']+.016))
            return float(wave[j]) if 0<=j<len(wave) else 0.
    return 0.
def subtitle(t):
    for i,(a,b,k,words) in enumerate(CAP):
        if not a<=t<b:continue
        same_in=i and CAP[i-1][2]==k and abs(a-CAP[i-1][1])<.055
        same_out=i+1<len(CAP) and CAP[i+1][2]==k and abs(CAP[i+1][0]-b)<.055
        p=min(1 if same_in else e(t,a,a+.066),1 if same_out else 1-e(t,b-.066,b))
        name=['PM','DEV'][k];col=[A,B][k]
        sz=49 if len(words)<=21 else 47
        w=tw(words,sz)+tw(name,32,'mb')+52
        x=960-w/2
        y=1005+5*(1-p)
        with fade(p):
            satin(0,876,1920,204,[(K,0),('#010714',.63)])
            rc(x-35,y-63,w+70,89,26,'#010B1B',.865)
            line(x+tw(name,32,'mb')+24,y-39,x+tw(name,32,'mb')+24,y+1,col,2,.57)
            txt(name,x,y-6,32,col,'mb')
            txt(words,x+tw(name,32,'mb')+52,y,sz,F)
        return

class Fox:
    """Keep the lighting cache in the original vertex order. Split the headset by pivot."""
    ROLE=0
    cache=staticmethod(fox_headset.cache)
    @staticmethod
    def build():
        parts=[]
        for b,name,m,p,n,f in fox_headset.build():
            if name in {'fox ear shell','gold well','inner piping','blush ear bowl','white ear tuft','ear glint'}:
                b='fox+' if p[:,0].mean()>0 else 'fox-'
            if name in {'ear charm','water drop'}:b='pendant'
            parts.append((b,name,m,p,n,f))
        return parts

def pivot(x,y,z,rotation):
    return T(x,y,z)@rotation@T(-x,-y,-z)

class Floor(stage.Scene):
    def __init__(self,w,samples):
        super().__init__(w,w*9//16,samples,costume=Fox)
        self.photo=None
        self.acting=None
        self.ears=(0.,0.)
        self.shot_time=0
        self.headbank=0.
        self.samples=samples
    def start(self,*a,**kw):
        self.rig=rig
        self.acting=None
        self.ears=(0.,0.);self.headbank=0.
        self.walks={}
        super().start(*a,**kw)
    def actor(self,k,*a,**kw):
        self.original=self.rig
        self.rig=self
        try:return super().actor(k,*a,**kw)
        finally:
            self.rig=self.original
            self.acting=None
            self.ears=(0.,0.);self.headbank=0.
    def pose(self,k,**kw):
        t=self.shot_time
        m=self.original.pose(k,**kw)
        if self.headbank:
            m['head']=m['head']@pivot(0,-.47,0,Rz(self.headbank))
        if self.acting:
            name,w,side=self.acting
            if w>.001:m=apply_gesture(m,k,name,w,t,side=side)
        if k==0:
            # Ear response includes short inertial overshoot and delayed contralateral motion.
            fatigue=0
            if 70.4<=t<82.4:
                fatigue=.17*step(t,71.7,80.67,.57)+.823*step(t,75.48,80.49,.53)
                fatigue-=.47*spring(t-80.35,15,4.6)
            for sign,tag in rig.SIDES:
                lag=t-sign*.037
                f=self.ears[int(sign==1)]+fatigue
                f+=.023*sin(3.24*t+sign)+.027*kw['walk']*sin(kw['phase']*2-.43)
                for mark in (6.45,8.47,14.6,27.88,34.46,43.91,54.38,61.,68.92,71.,71.8,72.72,73.85,74.82,75.6,76.22,81.25,94.55,97.6,100.50,103.20,105.65,112.25,114.80,122.69,130.51,135.82,138.5):
                    if mark<=lag<=mark+1.04:
                        f+=.166*spring(lag-mark,17,5.3)
                m['fox'+tag]=m['head']@pivot(.572*sign,.602,.018,Rz(-sign*f)@Rx(-.103*f+.032*sin(t*3.8+sign)))
            swing=.088*sin(5.*t)+.3*kw['walk']*cos(kw['phase']+.36)-.57*self.headbank
            m['pendant']=m['head']@pivot(-.81,.373,.42,Rz(swing)@Rx(.053*cos(4.7*t)))
        return m

def player(s,k,x,z,turn=0,size=1.,yaw=0,pitch=0,bank=0,reach=0,look=0,smile=False,
           gesture=None,ears=(0.,0.),travel=None,jump=None,mode=None,halo=.36,crouch=0.,spin=0.,blink=None):
    t=s.shot_time
    h,lift,phase,walk=0.,0.,0.,0.
    if jump is not None:
        h,lift,squat=hop(t,*jump)
        crouch+=squat
    if travel is not None:
        a,b,dist,theta=travel
        q,walk,phase=gait(t,a,b,dist,size,.164)
        x-=sin(theta)*dist*(1-q);z-=cos(theta)*dist*(1-q)
        turn=lerp(turn,theta,e(walk,.12,.84))
        s.walks[k]=(phase,walk,h)
    lip=mouth(t,k)
    if mode is None:mode=(5 if k==0 else 0)+int(bool(smile))
    if k==0 and (abs(t-BEATS["look"])<.187 or abs(t-BEATS["yes"])<.18):mode=7;blink=1.
    if k==1 and (3.22<t<5.46 or 34.26<t<36.46 or 67.61<t<69.54 or 93.65<t<95.24 or 132.38<t<134.71):mode=8
    s.acting=gesture;s.ears=ears;s.headbank=bank
    pitch+=.023*sin(t*2.7+k)+.024*lip+.015*sin(8*t+2*k)*lip
    return s.actor(k,x,h,z,turn+spin,size,phase=phase,walk=walk,yaw=yaw,pitch=pitch,
          reach=reach,lift=lift,crouch=crouch,look=look,mode=mode,blink=blink,lip=lip,halo=halo,haloR=1.01*size)
def draw(s):
    buf=s.shoot()
    layer(buf);dust(s,s.shot_time)
    return buf
def lock(s,t):
    s.shot_time=t
def label(x,y,name,col,t,v=1):stamp(x,y,name,col,t,v,32)
def ray(s,k,sign,t,target,g=1):
    if g<.02:return
    start=plane(s,k,sign)
    with fade(g):
        flow(start,target,(t*1.25)%1,COL[k],60,.97,.25)
        spark(*start,16,COL[k])
def chip(x,y,w,h,colour,lensdark=DARK,rounding=20):
    rc(x,y,w,h,rounding,lensdark,.72)
    rc(x,y,w,h,rounding,colour,.09)
    rc(x,y,w,h,rounding,colour,.47,2)
def tagcard(x,y,t,g=1,scale=1.,angle=0.):
    if g<=0:return
    with local(x,y,scale*min(g*1.14,1),angle):
        with fade(g):
            pts=[(-165,-38),(133,-38),(166,-5),(166,38),(-165,38)]
            path([(u+5,v+6) for u,v in pts],DARK,0,.52,True)
            path(pts,Y,0,1,True)
            line(-79,-29,-79,29,K,2,.55)
            mid('S7',-123,13,39,K,'mb')
            mid('只限本機',33,13,36,K)
            disk(137,-9,6,K,.84)
def term(x,y,name,col,t,g=1,sz=28):
    if g<.02:return
    with local(x,y+13*(1-g)):
        with fade(g):
            w=tw(name,sz,'mb')+60
            rc(-w/2,-24,w,51,12,DARK,.89)
            line(-w/2+2,-15,-w/2+2,18,col,4)
            mid(name,4,10,sz,col,'mb')
            spark(-w/2+8,27,11,col,.72)
def reticle(x,y,h,t,r):
    for j in range(4):
        arc(x,y,r,t*54+j*90,59,h,3,.48)
    disk(x,y,r-4,h,.087)
def eyelight(x,y,t,g,col):
    with fade(g):
        for i in range(2):
            p=(t*.89+.5*i)%1
            disk(x,y,34+61*p,col,.77*(1-p),3)
        spark(x,y,20,col,.85)
def foldout(x,y,t,g):
    if g<=0:return
    for j in range(34):
        v=cut(g*1.5-.5*((j*41)%31)/31)
        if .001<v<1:
            theta=j*2.4+.76*t
            c=[A,C,Y,PINK][j%4]
            ax=x+cos(theta)*(.27+.73*v)*(61+6.7*j)
            ay=y-v*(163+33*(j%7))+sin(theta)*43
            rc(ax,ay,3+j%8,3+j%8,1.5,c,sin(v*pi)*.86)
