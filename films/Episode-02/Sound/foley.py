"""Spatial effects for the walk through S7. Time stamps match the shooting script.
Each packet has a trajectory, the stacks have increasing mass, and the polling
cue is intentionally identical on every pass. No external sound recordings.
"""
from instruments import Bus, ts, edges, band, airborne, sine, smooth, freq, hz, rms, db, C, R
from score import DURATION
import numpy as np
from pathlib import Path
import json

def foot_contacts():
    here=Path(__file__).resolve().parent
    for file in (here.parent/'work'/'steps.json',here/'contacts.json'):
        if file.is_file():
            rows=json.loads(file.read_text())
            if rows:return rows
    raise FileNotFoundError('Render the picture or run contacts.py to trace footfalls')

class Aisle(Bus):
    def air(self,t,a=250,b=2700):
        return airborne(self.rng,t,a,b)
    def note(self,at,n,pan,level=1.,dur=.64,flavour=.5):
        t=ts(dur)
        p=hz(n)*t+.051*(1.-np.exp(-118*t))
        y=sine(p)+.30*sine(p*.5)*np.exp(-3*t)+.12*sine(1.992*p)*np.exp(-13.5*t)
        y+=flavour*(.28*sine(2.193*p)+.12*sine(3.287*p))*np.exp(-24.2*t)
        y+=.013*self.air(t,2200,6800)*np.exp(-80*t)
        self.put(at,.050*y*edges(t,.002,.059)*np.exp(-4.65*t/dur)*level,pan)
    def click(self,at,pan,level=1.,f=965):
        t=ts(.083)
        y=.023*sine(f*t+.32*(1.-np.exp(-99*t)))+.0125*self.air(t,1840,6100)
        self.put(at,y*np.exp(-87*t)*edges(t,.00068,.017)*level,pan)
    def bump(self,at,pan,level=1.,f=107):
        t=ts(.32)
        y=.042*sine(f*t+.84*(1.-np.exp(-65*t)))+.015*sine(2.47*f*t)*np.exp(-15*t)
        y+=.007*self.air(t,260,1560)*np.exp(-52*t)
        self.put(at,y*edges(t,.0031,.08)*np.exp(-22*t)*level,pan)
    def gliss(self,at,dur,f0,f1,pan,gain,fall=True):
        t=ts(dur)
        a=t/dur
        p=sweep_phase(f0,f1,a,fall)
        y=sine(p)+.268*sine(2.008*p)+.093*sine(2.997*p)
        self.put(at,y*gain*edges(t,min(.016,.12*dur),min(.062,.41*dur))*np.exp(-2.61*a),pan)
    def swish(self,center,dur,pan0,pan1,level=1.,hollow=False):
        t=ts(dur);u=t/dur
        y=self.air(t,178,990)*.0107+self.air(t,1390,5380)*.006*u
        y+=.0082*sine(freq(89+128*u+74*np.sin(np.pi*u)))
        if hollow:y+=.004*self.air(t,57,185)
        self.put(center-.5*dur,y*(np.sin(np.pi*u)**3.24)*level,pan0+(pan1-pan0)*smooth(u))
    def memory(self,at):
        # The iris blades settle after the two mechanical curtains close.
        for dt,h,weight in [(.0,270,.79),(.011,855,.82),(.048,486,.67),(.124,234,.97),(.153,910,.50)]:
            self.click(at+dt,-.09+dt,weight*1.42,h)
            self.bump(at+dt,-.13+dt,.50*weight,h*.54)
        t=ts(.20)
        mech=self.air(t,450,4750)*.016*self.rng.uniform(.87,1.08)
        self.put(at,mech*edges(t,.004,.023)*(.26+.74*sine(37*t)**4),-.07)
        self.note(at+.152,81,.21,.44,.91)
        self.swish(at+.558,1.14,.58,-.70,.79,True)
    def hinge(self,at,power=1.,direction=1,low=128):
        self.swish(at,.65,-.84*direction,.87*direction,power,True)
        t=ts(.54);u=t/.54
        motor=freq(low+86*np.sin(np.pi*u))
        wave=.01*sine(motor)+.003*sine(2.99*motor)+.007*self.air(t,105,780)
        self.put(at-.25,wave*np.sin(np.pi*u)**1.82*power,(-.62+1.24*u)*direction)
        self.bump(at+.062,.35*direction,.65*power,75)
    def panel(self,at,pan,note,gain=1.,count=3):
        # The pane rises in depth, then locks with two soft registration clicks.
        self.swish(at+.112,.45,pan*.68,pan,gain*.64)
        t=ts(.47)
        y=.010*sine(freq(134+112*smooth(t/.39)))+.0045*self.air(t,450,2300)
        self.put(at,y*edges(t,.04,.21)*gain,pan)
        self.click(at+.18,pan,gain*.87)
        for j in range(count):
            self.note(at+.241+j*.065,note+[0,7,12,16,19][j],pan+.15*(j/(max(1,count-1))-.5),
                      gain*.59*.69**j,.49,.23)
    def packet(self,start,stop,left,right,note,gain=1.,feedback=True):
        t=ts(stop-start);u=t/(stop-start)
        self.click(start,left,.73*gain)
        p=freq((.48+.28*np.sin(np.pi*u)+.40*u)*hz(note-5))
        y=.012*sine(p)+.0037*sine(p*2.02)+.0043*self.air(t,750,3150)
        self.put(start,y*np.sin(np.pi*u)**2*gain,left+(right-left)*smooth(u))
        if feedback:
            self.note(stop,note,right,.90*gain,.79,.65)
            self.click(stop+.069,right,.56*gain)
    def ribbon(self,at,dur,left,right,level=1.,count=11):
        for i in range(count):
            v=i/(count-1)
            self.click(at+dur*(v**.76),left+(right-left)*v,
                       level*(.39+.28*np.cos(v*np.pi)**2),self.rng.uniform(550,1340))
    def ear(self,at,pan,n=0,gain=1.):
        # Fox ear closes against its stop. Two dissimilar spring tensions.
        for j in range(2):
            a=at+j*.061; side=pan+.075*(2*j-1)
            self.gliss(a,.108,569+n+j*116,837+n+j*142,side,gain*.011)
            self.click(a+.048,side,gain*.34,620)
    def camera(self,at,pan,gain=1.):
        self.gliss(at,.134,436,280,pan,.014*gain)
        self.gliss(at+.116,.111,236,397,pan,.009*gain)
        for j,z in enumerate([0.,.079,.213]):
            self.click(at+z,pan,gain*(1 if j!=1 else .42),669+j*135)
        self.note(at+.261,78,pan,.45*gain,.35)
    def leap(self,up,down,pan,loudness=1.):
        self.bump(up-.036,pan,.72*loudness,155)
        t=ts(down-up);u=t/(down-up)
        p=freq(166+211*np.sin(np.pi*u)**.8)
        w=.0093*sine(p)+.002*sine(2.04*p)+.008*self.air(t,430,2500)
        self.put(up,w*loudness*np.sin(np.pi*u)**1.61,pan+.14*np.sin(np.pi*u))
        for delay,f,weight in [(0.,134,1.),(.051,167,.63),(.138,184,.32)]:
            self.bump(down+delay,pan,weight*loudness,f)
        self.click(down+.06,pan,.76*loudness,782)
    def station(self,at,k):
        # Each station shares a startup sound and a different return routing.
        self.hinge(at,1.10 if k==0 else .97,1,117+13*k)
        self.panel(at+.045,0.,[59,62,66][k],.94,2+k)
        if k==0:
            self.packet(at+.62,at+1.48,-.32,.34,66,.68,False)
            self.packet(at+.89,at+1.75,.33,-.31,62,.65,False)
            self.gliss(at+1.73,.32,514,368,0.,.016)
            self.click(at+2.07,.0,.64)
            self.gliss(at+5.25,.30,549,405,-.06,.013)
            self.gliss(at+5.51,.26,419,544,.05,.013)
        if k==1:
            for j in range(4):
                self.click(at+.64+j*.176,(j-1.5)*.21,.85,610+58*j)
            for j in range(2):
                self.packet(at+1.71+j*.43,at+2.30+j*.43,(j-.5)*.78,(j-.5)*.38,67+j*4,.70)
            for j in range(3):
                self.click(at+3.98+.31*j,.091+.028*j,.70,634)
        if k==2:
            for j in range(3):
                side=.072+.177*j
                self.gliss(at+.67+j*.248,.19,236+35*j,522+82*j,side,.011,False)
                self.note(at+.82+j*.248,66+[0,3,7][j],side,.58,.53,.46)
            for j in range(3):
                self.ribbon(at+2.62+j*.34,.43,.11+j*.08,.42,.53,6)
    def shoe(self,at,role,pan,strength):
        f0=(184,139,215,205)[role]*self.rng.uniform(.94,1.06)
        weight=strength*self.rng.uniform(.84,1.06)
        t=ts(.142)
        servo=.004*(sine(f0*2.46*t+1171*t*t)+.76*self.air(t,615,1900))
        self.put(at-.093,weight*servo*edges(t,.045,.074),pan)
        y=.020*sine(f0*t+.25*(1.-np.exp(-126*t)))+.008*self.air(t,320,1600)
        self.put(at,y*edges(t,.0018,.024)*np.exp(-31*t)*weight,pan)
        self.click(at+.027,pan,weight*.48,f0*4.51)
    def pages(self,at,pan,weight,count=6):
        # Correlated high-pass fabric and the much shorter page clicks.
        for j in range(count):
            offset=j*self.rng.uniform(.009,.014)
            t=ts(.091)
            body=.004*self.air(t,425,1910)+.0024*self.air(t,1830,6380)
            self.put(at+offset,weight*body*edges(t,.003,.039)*np.exp(-21*t),pan+.012*j)
    def folder(self,at,index):
        side=(-1 if index%2 else 1)
        power=.79+index*.073
        self.swish(at-.191,.47,.77*side,.041*side,power*.83)
        self.pages(at-.102,.053*side,power,6+index//2)
        self.bump(at,.043*side,.97*power,151-11.3*index)
        self.click(at+.021,.086*side,power*.79,424-17*index)
        self.bump(at+.065,-.1*side,.58*power,194-9*index)
        self.gliss(at+.01,.20,392-19*index,224-11*index,.08*side,.0131*power)
    def fumble(self):
        # Each binder lands on its corresponding impact frame.
        for j,at in enumerate((71.,71.8,72.72,73.85,74.82,75.60,76.22)):
            self.folder(at,j)
        self.panel(71.3,-.53,66,.62,1)
        self.click(71.96,-.45,.74)
        self.panel(72.8,.51,71,.78,2)
        for j in range(3):
            self.note(73.48+.098*j,74,.42+.053*j,.45,.153,.11)
        self.click(74.8,-.47,.66,937)
        for j in range(4):
            self.click(75.01+.182*j,-.59+.066*j,.46,754)
        self.gliss(75.49,.26,521,191,-.11,.024)
        self.gliss(75.60,.25,733,266,.11,.014)
        # One lost tab. The sound loses pitch and crosses towards the floor.
        self.pages(76.385,.29,.88,8)
        t=ts(.85);u=t/.85
        p=freq(351+382*(1-u)**.72+15*sine(6*t))
        y=.010*sine(p)+.005*self.air(t,850,4400)*(.2+.8*sine(5.1*t)**2)
        self.put(76.385,y*edges(t,.063,.25),.23+.37*smooth(u))
        for a,pan,f0 in [(78.04,.38,331),(79.15,.41,308)]:
            self.swish(a+.067,.32,.14,pan,.51)
            self.gliss(a,.226,f0,f0*1.82,pan,.008)
            self.pages(a+.091,pan,.56,4)
        self.click(79.67,.45,.51,745)
        for j in range(6):
            self.swish(80.35+.046*j,.377,.0,.79*(-1 if j%2 else 1),.45)
        self.packet(80.115,81.19,.50,.30,74,.78,False)
        self.click(81.196,.30,1.16,799)
        self.note(81.21,74,.30,1.20,1.25,.87)
    def ratchet(self):
        # One exact template repeats. The software work is the same every time.
        # The old text sweeps backwards, then locks onto the same small click.
        template=Aisle(1.77,9135)
        template.click(0.,.057,.86,816)
        template.note(.009,71,.057,.99,.408,.63)
        template.note(.118,71,.057,.62,.297,.39)
        template.swish(.55,.681,.51,-.47,.60)
        template.ribbon(.204,.679,.51,-.47,.80,12)
        template.gliss(.22,.491,344,201,-.14,.009)
        template.click(1.029,-.38,.86,693)
        template.note(1.063,66,-.38,.43,.36,.17)
        for at in (94.55,97.6,100.5,103.2):
            i=round(at*R)
            self.out[i:i+len(template.out)]+=template.out
        self.click(105.58,-.27,1.09,544)
        self.bump(105.60,-.27,.51,139)
        self.gliss(105.587,.103,394,184,-.26,.016)
    def summary_chip(self,start=119.14,stop=120.33):
        # One pass from DEV's right hand to the PM on screen left. The vertical
        # displacement, approach to camera and angular phase match packet().
        t=ts(stop-start)
        u=t/(stop-start)
        rise=4*u*(1-u)
        approach=np.sin(np.pi*u)
        rotation=.8*np.cos(np.pi*u)+2*np.pi*smooth((u-.02)/.79)
        # Roll the air and an upper partial with the rotating facets; preserve
        # one continuous, rounded fundamental underneath the bright reflections.
        sweep=freq(hz(59)*(1+.224*rise+.044*approach-.037*u))
        body=.0080*sine(sweep)+.0026*sine(2.001*sweep)
        sidebands=.0028*sine(3.005*sweep+.043*sine(4.7*t))*(.76+.24*np.cos(2*rotation))
        air=.0049*self.air(t,335,1460)+.0022*self.air(t,1960,6100)*(.84+.16*np.sin(4*rotation))
        tail=edges(t,.029,.042)*(.58+.48*approach**1.5)
        pan=.48-.96*u
        self.click(start,.48,.85,740)
        self.put(start,tail*(body+sidebands+air),pan)
        self.note(stop,74,-.48,.96,.85,.55)
        self.click(stop+.045,-.44,.52,1032)

    def event(self):
        # A and E are first heard independently and resolve into D at the join.
        self.ear(108.37,-.34,-60,.60)
        self.click(110.65,.32,.41,643)
        self.packet(111.78,112.25,-.58,.26,69,.52,False)
        self.packet(114.22,114.80,-.58,.26,76,.52,False)
        self.note(112.25,69,.06,1.31,1.13,.67)
        self.click(112.292,.22,.70,898)
        self.note(114.80,76,.40,1.17,1.08,.66)
        self.click(114.842,.40,.67,1027)
        for j in range(2):
            self.packet(114.98,115.35,(-.44,.44)[j],.01,64,.59,False)
        self.click(115.35,0.,.98,523)
        self.note(115.362,74,0.,1.06,1.37,.29)
        self.note(115.450,78,.13,.42,1.13,.19)
        self.camera(116.26,.37,.82)
        self.swish(117.59,.44,.52,.02,.64)
        self.swish(117.59,.44,-.46,.00,.72)
        self.bump(117.70,.0,.53,163)
        self.click(117.718,.03,.94,1021)
        self.note(117.778,71,.03,.70,.68,.24)
        self.summary_chip()
        for j in range(2):
            a=122.10+.60*j
            self.click(a,-.13+j*.24,.94,653)
            self.note(a+.038,69+5*j,-.13+j*.24,.79,.68,.65)
        self.note(125.40,74,-.34,.69,.71,.31)
        self.click(125.434,-.34,.75,792)
    def dissolve(self,at,pan,n,power=1.):
        self.swish(at+.31,.71,pan,pan*.45,.65*power)
        for j in range(6):
            note=n+[0,7,12,16,19,24][j]
            self.note(at+.087*j+.021*j*j,note,pan*(1-.08*j),power*.74*.82**j,.67,.32)
    def outro(self):
        self.dissolve(128.86,-.53,62,.89)
        self.dissolve(129.39,.53,67,.83)
        self.hinge(131.11,.51,-1)
        self.ear(135.78,-.29,63,.80)
        self.panel(138.38,-.08,62,.72,2)
        self.note(138.65,74,-.14,.58,.97,.14)
        self.swish(141.25,.69,.65,-.64,.88)
        self.note(141.28,69,-.19,.77,1.12,.25)
        self.note(142.14,76,.19,.72,1.10,.29)
        self.click(143.36,.0,.58,604)
        self.note(143.396,74,0.,.67,1.38,.25)
    def steps(self):
        for at,k,pan,level in foot_contacts():
            self.shoe(at,k,pan,level)

def sweep_phase(f0,f1,u,fall):
    shape=(1.-(1.-u)**1.85) if fall else smooth(u)
    return freq(f0+(f1-f0)*shape)

def paint():
    b=Aisle(DURATION,193874)
    b.camera(.106,-.12,.59)
    b.memory(1.315)
    b.note(1.60,66,-.43,.81,.59)
    b.note(1.76,69,.43,.72,.61)
    b.gliss(2.48,.171,659,425,.17,.008)
    b.gliss(2.81,.171,550,385,.31,.007)
    b.ear(6.395,-.3,0,.81)
    b.ear(8.45,-.28,90,.48)
    b.click(9.1,-.371,.95)
    b.panel(9.12,.29,62,.82,2)
    b.note(9.91,74,.267,.63,.59,.46)
    b.click(10.79,.16,.68,771)
    b.click(11.17,.43,.65,892)
    b.hinge(14.30,.77)
    b.steps()
    b.ear(15.42,-.30,140,.51)
    b.gliss(19.33,.926,536,278,-.31,.014)
    b.click(20.63,-.15,.80,633)
    b.click(22.79,.34,.77,769)
    b.gliss(22.812,.27,327,498,.34,.011,False)
    b.note(23.04,69,.26,.73,.52)
    for pos in [-.42,.42]:
        b.panel(24.58+.21*(pos+.42),pos,66 if pos<0 else 69,.70,2)
    b.ribbon(29.31,.548,.32,.17,.80,9)
    b.click(29.88,.18,.88,740)
    b.hinge(32.65,.84,-1)
    for k,t in enumerate([36.90,44.20,52.25]): b.station(t,k)
    b.leap(60.10,60.97,-.42,1.05)
    b.note(60.987,74,-.42,.81,.69,.44)
    b.ear(61.21,-.32,110,.59)
    b.packet(61.56,62.50,.34,-.38,66,.83)
    b.packet(62.13,63.12,.34,-.34,71,.85)
    b.camera(64.70,.42,.94)
    b.ribbon(66.55,1.23,-.44,.11,.81,19)
    b.ribbon(68.52,1.34,.11,-.43,.99,21)
    b.swish(69.98,.89,.78,-.61,1.04,True)
    b.swish(70.290,.57,-.78,.21,.79)
    b.fumble()
    b.hinge(82.46,.60,-1)
    b.panel(83.05,.01,64,.56,2)
    b.swish(84.46,.924,.09,.56,.49)
    b.click(85.30,.37,.64,876)
    for j in range(3):b.click(87.47+.36*j,-.29,.58,750+99*j)
    b.click(90.75,-.09,.84,730)
    b.ear(91.28,-.32,-74,.45)
    b.hinge(92.01,.57)
    b.ratchet()
    b.event()
    b.outro()
    b.diffuse(.74,.019,6.8,[(.033,.089),(.059,.068),(.097,.051),(.164,.037)],5100,.127)
    b.cut_low(41)
    b.clip(105.79,107.989,.090,.18)
    b.ramp(145.02,DURATION,1.,0.)
    return b.out

def plant():
    """Ventilation lane printed separately so the two-second pause stays intact."""
    out=Bus(DURATION,9972)
    for ch,base in enumerate([28.1,27.24]):
        u=np.arange(out.n,dtype=float)/R
        phase=base*u+.045*sine(.314*u+.12*ch)
        body=airborne(out.rng,u,104,733)*.00136+airborne(out.rng,u,708,3280)*.00053
        body*=.94+.16*sine(.117*u+.44*ch)+.063*sine(.319*u+.03*ch)
        body+=.00082*sine(4*phase)+.00041*sine(7*phase)+.00042*sine(60*u)
        out.out[:,ch]=body
    out.ramp(0,.83,0.,1.)
    out.ramp(145.26,DURATION,1.,0.)
    return out.out
