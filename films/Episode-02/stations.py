"""Three different gantries on the longitudinal axis. Each colour identifies a design."""
from play import *
import relay
MOVES=(36.92,44.20,52.25,60.10)
TONES=((1.,.41,.078),(.079,.64,.97),(.08,1.,.61))

def b(s,m,pt,d,c,material=9,level=1.,group='bev'):
    s.add(group,m@T(*pt)@Scale(*d),material,c,level,extra=(.68,0,0,0),flags=0x200000)
def kiosk(s,z,k,t):
    col=TONES[k];steel=(.107,.187,.255);ink=(.009,.021,.039)
    for sign in [-1,1]:
        base=T(sign*3.82,0,z-2.42)
        b(s,base,(0.,2.92,0.),(.43,5.84,.39),ink)
        b(s,base,(sign*.033,2.77,.204),(.207,5.33,.094),steel)
        b(s,base,(-sign*.135,2.91,.23),(.040,5.33,.055),col,11,2.1)
        for i in range(3):
            b(s,base,(0.,.24+.787*i,.01),(.52,.19,.6),steel)
            b(s,base,(.0,.24+.787*i,.317),(.29,.057,.057),col,11,.68+.4*cos(t*3+i))
        for i in range(k+1):
            b(s,base,(0.,3.37+.132*i,.267),(.161,.037,.035),col,11,2.)
    m=T(0.,0,z-2.42)
    b(s,m,(0.,5.72,0.),(7.77,.42,.37),steel)
    b(s,m,(0,5.67,.22),(7.2,.094,.044),col,11,1.38)
    b(s,m,(0,.021,.08),(7.54,.042,.15),col,11,1.05)
    for i in [-1,1]:
        for j in range(8):
            b(s,m,(i*(1.26+.21*j),.019,.28),(.036,.037,.23),col,11,.52+.25*cos(t*4-j*.6))

def beamwipe(s,t,p,k,side=1):
    # Real metal service post crossing the optical axis, deep enough to hide the cut.
    d=t-p
    if abs(d)>.46:return
    r=side*d*6.19
    mt=np.linalg.inv(s.view)@T(r,.04,-1.14)@Rz(.058*side)@Ry(.045*side)
    base=(.009,.022,.051);col=TONES[k]
    b(s,mt,(0,0,0),(1.86,1.42,.15),base,9,1,'box')
    for i in (-1,1):
        b(s,mt,(i*.884,0,.094),(.06,1.46,.061),(.111,.186,.22))
        b(s,mt,(i*.771,0,.099),(.031,1.49,.046),col,11,.85)
        for j in range(6):
            b(s,mt,(i*.614,-.42+j*.15,.11),(.177,.064,.048),(.028,.062,.096))
            b(s,mt,(i*.602,-.42+j*.15,.14),(.11,.012,.009),col,11,.23+.21*sin(j*3.6))
    b(s,mt,(0,0,.091),(.91,1.28,.052),(.013,.028,.040),12,.9,'box')
    for i in range(k+1):
        b(s,mt,((i-.5*k)*.056,0,.133),(.02,.135,.013),col,11,1.)
def station(s,t,i):
    a,h=MOVES[i:i+2];u=t-a;d=h-a
    z=(-2.15,1.93,6.02)[i]
    v=step(t,a+.22,h-.12,.59)
    offsets=[(-.13,.035,.19),(.12,-.005,-.13),(.015,.06,.09)][i]
    q=e(t,a,h);scale=.596
    q0=e(t,a-.15,a+.85);q1=e(t,h-1.0,h+.12)
    follow=-.79*(1-q0)+.74*q1
    eye=(offsets[0]+.12*sin(t*.74),1.78+offsets[2]*cos(t*1.12)+.11*sin(t*1.3),z+6.63+follow+.07*cos(t*.86))
    s.start(t,eye,(offsets[1],1.64,z+follow),39.8,roll=.009*cos(t*.87)*v,dof=.7,
            alert=((*[(1.46,.76,.46),(.51,1.08,1.31),(.44,1.34,.99)][i],.79)))
    kiosk(s,z,i,t)
    for k,sign in enumerate((-1,1)):
        time=t+.06*sign
        leave=t>h-1.2
        if not leave:travel=(a-.48+.033*k,a+.99+.033*k,1.36,0.)
        else:travel=(h-1.04-.044*k,h+.43-.044*k,1.36,0.)
        g=step(t,a+.71+.13*k,h-.68,.64)
        pose0=['offer','point','offer'][i] if not k else ['think','fold','point'][i]
        w=g*(.958+.04*cos(3.6*time))
        x=3.246*sign
        player(s,k,x,z+(1.36 if leave else 0),-sign*.37,scale,yaw=-sign*(.166+.146*cos(1.65*t+k)),
               pitch=-.148+.097*sin(2*t+k),bank=(.028+.013*sin(t*3))*sign,look=-.83*sign,
               gesture=(pose0,w,-sign),travel=travel,smile=not k and i==2 and 54<t<55.4,
               ears=[(.30,-.13),(-.07,.08),(-.18,-.12)][i],halo=.73)
    beamwipe(s,t,a,i)
    if i<2:beamwipe(s,t,h,i+1)
    buf=draw(s)
    if a+.22<t<h-.19:
        localtime=cut((u-.312)/(d-.62))*5.
        with local(960,464,.925):
            with local(-960,-496):
                # Use the approved three animated boards in chronological order.
                relay.board(s,t,i,localtime)
        if v>.25:
            for j,x in enumerate((205,1716)):
                label(x,334,('PM','DEV')[j],COL[j],t,step(t,a+.84,h-.61,.34))
    return buf
def forkshot(s,t):
    z=7.46
    q=e(t,60.1,64.11)
    s.start(t,(1.02-1.89*q,1.55+1.1*q,z+7.56-.61*q),(0,1.90,z-.09),41.5,roll=.015*sin(q*pi),dof=.78)
    player(s,1,1.65,z,-.48,.817,yaw=-.15-.12*q,pitch=.028-.084*sin(q*pi),look=-.82,
           gesture=('offer',step(t,60.21,64.47,.54),-1),halo=.51)
    appear=e(t,60.13,60.65)
    if appear>.025:
        player(s,2,-1.76-1.17*(1-appear),z-.22-1.53*(1-appear),.41,.79*appear,
               pitch=-.118+.142*q,yaw=.13,look=.73,smile=60.91<t<61.86,
               jump=(60.15,60.97,.88),spin=1.17*(1-appear),halo=.81,gesture=('wave' if t<62.08 else 'point',
               step(t,60.91,62.08,.32) if t<62.08 else e(t,62.10,62.51)*(.82+.18*bell(t,63.12,.17)),1))
    project=[]
    if t>61.54:
        for j in range(2):
            project.append(packet(s,s.anchors[1]['tip-'],s.anchors[2]['tip+']+arr([0,.32*j,.0]),t,
                                  61.56+.57*j,62.50+.62*j,.8+.22*j,.201,2))
    buf=draw(s)
    for fn in project:fn()
    p=s.project((-1.76,0,z-.22))
    portal(*p,1.16*(1-e(t,60.87,61.67)),Y,t)
    landing(*p,Y,(t-60.97)/.75,198)
    term(963,104,'Agent Swarm    /    Fork',Y,t,step(t,60.14,64.1),35)
    # The test button is projected from the wrist, then sends two separate rays.
    push=bell(t,62.5,.13)+bell(t,63.12,.14)
    button=pop(t,62.09,64.06,.33,.30)
    if button>.01:
        x,y=plane(s,2,1)
        x+=55-21*push
        h=Y if t<63.12 else A
        with local(x,y,button*(1-.18*push)):
            glow(0,0,128,h,.53)
            disk(0,0,51,DARK,.94)
            disk(0,0,47,h,.34+.38*push)
            disk(0,0,49,h,.94,3)
            arc(0,0,57,350*t,165,h,4,.85)
            path([(-12,-21),(23,0),(-12,21)],F,0,1,True)
        for j in range(2):
            d=t-62.5-.62*j
            ringpulse(x,y,h,d/.45,109)
            flow((x+21,y-26),(975,303+j*133),d/.39,Y,-21,.74,.35)
    for j in range(2):
        f=pop(t,62.26+.62*j,64.17,.35)
        if f>.01:
            with local(964,244+133*j,f):
                chip(-191,-53,382,106,Y)
                mid(['QA3-A   390 px','QA3-B   430 px'][j],0,12,34,F,'mb')
                load=e(t,62.57+.62*j,63.06+.62*j)
                rc(-165,32,330*load,5,2,A,.96)
    label(402,775,'測試助手',Y,t,step(t,60.78,64.15,.39))
    return buf

def analyst(s,t,later):
    start,end=(116.15,119.0) if later else (64.11,66.55)
    q=e(t,start,end)
    z=7.4
    s.start(t,(.91-1.54*q,2.54-.67*q,z+5.41-.35*q),(0,1.87,z-.16),40.65,dof=1.11)
    player(s,3,1.67,z,-.337,.854,yaw=-.070+.13*q,pitch=.027,look=-.74,halo=.47,
           gesture=('adjust',step(t,start+.04,end-.07,.54),1),smile=later and t>118.30)
    buf=draw(s)
    with glass(592,449,917,577,t,PINK,pop(t,start-.08,end+.07,.40),-.44,plane(s,3,-1),.86):
        top(917,'等兩張截圖' if not later else '同一版本，對照截圖','QA4-A',PINK)
        if not later:
            for j in range(2):
                with local(248+416*j,278):
                    chip(-180,-111,360,219,PINK)
                    mid(['390 px','430 px'][j],0,-26,38,F,'mb')
                    for h in range(3):
                        disk((h-1)*35,44+9*sin(t*6+h),7,PINK)
            mid('兩張都到，才開始判讀',458,493,46,F)
        else:
            u=e(t,116.83,117.68)*(1-e(t,117.77,118.31))
            for j in range(2):
                with local(243+427*j+u*(.5-j)*360,275+(j-.5)*80*u,1,(-3+6*j)*u):
                    rc(-185,-134,370,270,19,DARK,.96)
                    chip(-185,-134,370,270,[Y,PINK][j])
                    mid(['390 px','430 px'][j],0,-71,38,[Y,PINK][j],'mb')
                    picture(-156,-39,312,126,2,t>=117.70)
                    if t>=117.70:
                        line(-118,64,7,64,A,4,.93)
            if u>0:
                scanner(113,119+331*u,687,PINK,1-e(t,117.79,118.48))
            if t>=117.70:
                check(146,489,22,A)
                mid('標題完整，字級相同',475,505,43,A)
                ringpulse(146,489,A,(t-117.70)/.65,87)
            else:mid('核對尺寸與換行',460,507,41,F)
    if later and 118.45<t<119.:
        with fade(step(t,118.45,119.0,.16)):
            flow((790,689),(122,625),(t-118.45)/.55,A,133,1.14,.29)
    label(1460,138,'分析助手',PINK,t,step(t,start+.09,end-.08,.29))
    return buf
def handoff(s,t):
    z=7.65;q=e(t,66.55,70.4)
    s.start(t,(-.61+1.41*q,1.43+.79*q,z+6.86-1.03*q),(0.,1.91,z),40.01,dof=.95)
    player(s,0,-1.96,z,.42,.839,yaw=.23,pitch=.071*sin(4*t),look=.82,
           bank=.049*e(t,67.4,69.11),ears=(.385*q,-.13),gesture=('listen',step(t,67.48,70.51,.5),-1))
    player(s,1,1.97,z,-.39,.85,yaw=-.23,pitch=.091*sin(3*t),look=-.82,
           gesture=('offer',e(t,66.52,67.39),-1))
    buf=draw(s)
    xy=plane(s,1,-1)
    for j in range(7):
        f=pop(t,66.59+.297*j,70.67,.5)
        if f<.01:continue
        n=e(t,69.76+j*.029,70.47)
        x=953+27*sin(j*5+t*1.5)-326*n
        y=611-j*50+11*cos(t*2+j)
        with local(x,y,f*(.87+n*1.13),-5+1.34*j-8*n):
            chip(-237,-97,474,194,Y,DARK)
            txt('S7   /   TEST %02d'%(j+1),-200,-33,33,Y,'mb')
            for k in range(3):rc(-201,1+24*k,319+71*cos(k+j*.75),9,4,C,.66)
        flow(xy,(x+182,y),cut((t-66.59-.297*j)/.49),Y,66,.7)
    return buf
def make(s,t):
    if t<60.1:return station(s,t,int(t>=44.2)+int(t>=52.25))
    if t<64.11:return forkshot(s,t)
    if t<66.55:return analyst(s,t,False)
    return handoff(s,t)
