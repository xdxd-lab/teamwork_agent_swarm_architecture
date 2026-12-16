"""Private instrument library for S7, episode 2. Times are seconds, pitches MIDI.
All sounds originate in the oscillators, filters and noise generators below.
"""
from __future__ import annotations
import numpy as np
from scipy import signal, ndimage
from math import pi

R = 48000
TAU = 2*pi
C = np.float32

def ts(seconds):
    return np.arange(round(R*seconds), dtype=np.float64)/R

def hz(note): return 440.0 * 2**((note-69.)/12)
def sine(cycles): return np.sin(TAU * cycles)
def freq(f): return np.cumsum(f)/R
def smooth(t):
    z=np.clip(t,0,1)
    return z*z*(3-2*z)
def edges(t, a, b):
    return smooth(t/a)*smooth((t[-1]-t)/b)
def rms(x): return float(np.sqrt(np.mean(np.square(x),dtype=np.float64)+1.e-20))
def db(x): return float(20*np.log10(max(1.e-10,x)))
def amp(d): return 10.**(d/20)
def band(x, fc, name='bandpass', n=2):
    return signal.sosfilt(signal.butter(n,fc,btype=name,fs=R,output='sos'),x,axis=0)
def dim(x):
    return x/max(1.e-12,rms(x))
def airborne(rng,t,lo,hi): return dim(band(rng.standard_normal(len(t)),(lo,hi)))

def space(stereo, rng, length, pre, decay, early, bright, late):
    """Decorrelated upper-mid room. Late tails feed from dry channels only."""
    taps=ts(length)
    for side in (0,1):
        ir=airborne(rng,taps,190,bright)
        ir*=edges(taps,.023,.10) * np.exp(-decay*taps)
        ir*=late/np.sqrt((ir*ir).sum())
        src=.73*stereo[:,side]+.27*stereo[:,1-side]
        wet=signal.oaconvolve(src,ir.astype(C))
        for pos,wet_level in early:
            start=round((pos+.0034*side)*R)
            stereo[start:,side]+=wet_level*src[:-start]
        a=round((pre+side*.004)*R)
        stereo[a:,side]+=wet[:len(stereo)-a]

class Bus:
    def __init__(self,seconds,seed):
        self.n=round(seconds*R)
        self.seconds=seconds
        self.out=np.zeros((self.n,2),C)
        self.rng=np.random.default_rng(seed)
    def put(self,at,y,pan=0.):
        start=round(at*R)
        cut=max(0,-start)
        span=min(len(y),self.n-start)
        if span<=cut:return
        w=y[cut:span]
        p=pan[cut:span] if np.ndim(pan) else pan
        a=self.out[start+cut:start+span]
        a[:,0]+=w*np.sqrt(1-p)
        a[:,1]+=w*np.sqrt(1+p)
    def diffuse(self,run,delay,decay,taps,bright,late):
        space(self.out,self.rng,run,delay,decay,taps,bright,late)
    def ramp(self,a,b,ga,gb):
        i,j=round(a*R),min(self.n, round(b*R))
        if i>=j:return
        self.out[i:j]*=(ga+(gb-ga)*smooth(np.linspace(0.,1.,j-i,dtype=C)))[:,None]
    def clip(self,a,b,fall=.015,rise=.035,level=0.):
        self.ramp(a-fall,a,1.,level)
        self.ramp(a,b,level,level)
        self.ramp(b,b+rise,level,1.)
    def cut_low(self,f):
        self.out=band(self.out,f,'highpass').astype(C)

class Orchestra(Bus):
    def tine(self,at,note,peak,pan,dur=1.6,timbre=.5):
        """Chorus electric piano. The hammer brightens the onset for louder notes."""
        t=ts(dur)
        p=hz(note)*t
        fade=np.exp(-13.1*t)
        phase=p+.020*np.sin(TAU*p*2.002)*np.exp(-2.58*t)
        y=sine(phase+.125*timbre*fade*sine(3.003*p))
        y+=.25*sine(p*1.0022)+.21*sine(2.0006*p)*np.exp(-3.5*t)
        y+=timbre*(.28*sine(3.017*p)+.19*sine(5.035*p))*fade
        y+=.020*airborne(self.rng,t,500,2400)*np.exp(-95*t)
        self.put(at,y*peak*edges(t,.004,.13)*np.exp(-3.34*t/dur),pan)
    def mallet(self,at,note,peak,pan,dur=1.1,glass=.3):
        """Pitched wood, switchable to suspended glass via the third partial."""
        t=ts(dur)
        p=hz(note)*(t+.00021*(1-np.exp(-110*t)))
        w=(sine(p)+.33*sine(2.019*p)*np.exp(-10*t)
           +(.14+.12*glass)*sine((4.001+glass*.226)*p)*np.exp(-26*t)
           +.16*glass*sine(3.026*p)*np.exp(-5*t)
           +.028*airborne(self.rng,t,890,5200)*np.exp(-90*t))
        self.put(at,w*peak*edges(t,.0019,.055)*np.exp(-5.4*t/dur),pan)
    def harp(self,at,note,peak,pan,dur=.88):
        """Plucked string. Slightly stretched partials and a moving pick position."""
        t=ts(dur)
        p=hz(note)*(t+.00020*(1.-np.exp(-73*t)))
        u=self.rng.uniform(.20,.32)
        y=np.zeros_like(t)
        for h in range(1,10):
            a=np.sin(pi*u*h)/(h**1.19)
            y+=a*sine((1+.000068*h*h)*h*p)*np.exp(-h*.87*t)
        y+=airborne(self.rng,t,720,2900)*.012*np.exp(-41*t)
        self.put(at,peak*y*edges(t,.003,.096)*np.exp(-3.7*t/dur),pan)
    def veil(self,at,note,peak,pan,dur):
        """Soft bowed pad. Short attack and slow bow pressure changes."""
        t=ts(dur)
        p=hz(note)*t
        base=self.rng.uniform(0,1)
        ph=p+.019*sine(3.06*t+base)+base
        left=sine(ph*.9985)+.19*sine(2.0004*ph)+.039*sine(3.001*ph)
        right=sine(ph*1.0018)+.145*sine(2.003*ph)
        env=peak*edges(t,.35,dur*.52)*(.83+.16*sine(.491*t+base))
        self.put(at,env*left,pan)
        self.put(at,env*right*.76,-pan*.68)
    def low(self,at,note,peak,dur=.88):
        t=ts(dur)
        p=hz(note)*t+.039*(1-np.exp(-34*t))
        y=sine(p)+.49*sine(p*2)*np.exp(-t*2.5)+.20*sine(3.001*p)*np.exp(-5*t)
        self.put(at,y*peak*edges(t,.009,min(.29,dur*.35))*np.exp(-1.58*t/dur))
    def kit(self,at,beat,weight,style):
        """Soft three-piece kit with a short, slightly behind-the-beat rim."""
        t=ts(.385)
        y=(sine(55*t+1.38*(1.-np.exp(-60*t)))+.23*sine(108*t))
        y+=.034*airborne(self.rng,t,430,1500)*np.exp(-120*t)
        env=weight*edges(t,.002,.09)*np.exp(-12*t)*y
        kicks=[(0,.044)]
        if style==0:kicks+=[(2.500,.027)]
        if style==1:kicks+=[(1.760,.015),(2.478,.037)]
        if style==2:kicks+=[(1.520,.019),(2.012,.034),(3.520,.012)]
        for j,level in kicks:self.put(at+j*beat,level*env)
        for j in (1,3):
            t=ts(.19)
            y=.016*sine((225+4*j)*t)*np.exp(-34*t)+.0045*airborne(self.rng,t,980,4800)*np.exp(-24*t)
            y+=.008*sine(415*t)*np.exp(-92*t)
            side=.26*(j-2)
            self.put(at+beat*(j+.019),y*edges(t,.0017,.035)*weight,side)
            if style in (1,2):
                self.put(at+beat*(j+.068),y*edges(t,.001,.035)*weight*.43,-side)
        for j in ([.528,1.755,3.502] if style==0 else [.53,1.53,2.53,3.53]):
            t=ts(.097)
            y=airborne(self.rng,t,5800,10300)*edges(t,.006,.028)*np.exp(-47*t)
            self.put(at+beat*j,y*.0038*weight,(.38 if j<2 else -.46))
    def answer(self,at,notes,gain=1.,side=-.27):
        """The call-and-answer melody. Each event has a manual length and accent."""
        for i,(offset,n,velocity,dur) in enumerate(notes):
            pan=side+.041*i*np.sign(-side)
            self.tine(at+offset,n,gain*velocity*.026,pan,dur,.48)
            self.mallet(at+offset+.006,n+12,gain*velocity*.0065,-pan,.64*dur,.7)
    def bar(self,at,beat,chord,weight,pulse,pattern,flare=0):
        """Bass degree, close inner voices, and two upper colours."""
        root,fifth,*inner=chord
        if weight<=0:return
        start=at
        self.low(start,root,weight*.042,beat*(3.1 if pulse==0 else 1.86))
        if pulse:
            self.low(start+beat*2.05,root if pattern%2 else fifth,weight*.030,beat*1.41)
            if pattern in (1,3):
                self.low(start+beat*3.55,root+12,weight*.020,beat*.437)
            self.kit(start,beat,pulse,pattern%3)
        for i,n in enumerate(inner):
            p=[-.54,.46,-.70,.69][i]
            self.veil(start+.021*i,n,.0088*weight,p,beat*5.29)
            self.tine(start+.020*i,n,.0116*weight,p,beat*3.26,.29)
        if flare:
            # Light through the racks. Not all cells are occupied.
            cells=[
                [(.535,1,0),(1.26,3,0),(2.035,2,0),(3.27,0,12)],
                [(.512,0,12),(.780,1,12),(1.52,3,0),(2.51,1,0),(3.24,2,0)],
                [(.244,2,0),(.53,1,0),(1.527,3,0),(2.78,2,0),(3.52,0,12)],
                [(0.,0,0),(.776,1,0),(1.29,2,0),(2.54,0,12),(3.523,2,12)]]
            for j,(pos,idx,octave) in enumerate(cells[pattern%4]):
                self.harp(at+beat*pos,inner[idx]+octave,(.018-.0011*j)*weight*flare,
                          .65 if j%2 else -.62,.91*beat/.5)
