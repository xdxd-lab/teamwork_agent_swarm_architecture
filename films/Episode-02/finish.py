"""Return the only piece that needs to cross the aisle. Retain the reason and the evidence."""
from play import *
from memory import group,double

def summary(s,t):
    q=e(t,119,121.9)
    z=9.8
    s.start(t,(-.78+1.39*q,1.02+1.34*q,z+6.56-.43*q),(.05,1.81,z),40.68,roll=.021*sin(2*pi*q),dof=.81)
    player(s,0,-1.922,z,.25,.906,yaw=.34,pitch=-.064+.167*q,look=.92,smile=t>120.64,
           ears=(-.18,.042),gesture=('catch',e(t,119,119.67),1))
    player(s,1,2.02,z,-.29,.868,yaw=-.28,pitch=.112*sin(4.11*t),look=-.8,
           gesture=('offer',step(t,118.35,121.76,.48),-1))
    p1=s.anchors[1]['palm-']+arr([-.06,.22,.06])
    p2=s.anchors[0]['palm+']+arr([.02,.215,.05])
    trail=packet(s,p1,p2,t,119.14,120.33,.93,.31)
    if t>120.33:
        v=e(t,120.33,120.57)*(1-e(t,121.33,121.76))
        s.chip(p2,.198*v,.24+.45*q,.18,-.07,0)
    buf=draw(s);trail()
    with fade(step(t,119,121.83,.26)):
        term(960,118,'DEV   →   PM',A,t,1.,35)
        stamp(960,794,'一份摘要，附上證據位置',A,t,1.,38)
    return buf

def deliver(s,t):
    q=e(t,121.9,127.3)
    z=9.8
    s.start(t,(-.66+.98*q,1.46+.81*q,z+5.922-.31*q),(0,1.92,z),40.52,dof=.91)
    player(s,0,-1.847,z,.26,.886,yaw=.141-.32*q,pitch=.044+.127*bell(t,123.20)-.055*bell(t,126.12),
           bank=.044,smile=123.4<t<124.73 or t>126.14,look=.75-.74*q,ears=(-.194,.056*sin(t*4)),
           gesture=('listen',step(t,121.81,127.10,.58),-1))
    buf=draw(s)
    with glass(1331,465,978,699,t,A,pop(t,121.78,127.43,.42),.36,plane(s,0),.89):
        top(978,'本機模擬結果','',A)
        txt('S7   /   同一版本',915,61,32,ICE,'b','right')
        for j,key in enumerate(['320 px','390 px','430 px']):
            x=183+j*306
            g=1 if not j else e(t,121.93+.55*(j-1),122.28+.55*(j-1))
            col=G if not j else C
            chip(x-131,132,262,81,col)
            if j!=2:
                txt('昨天' if not j else '今天',x-109,118,28,col)
            txt(key,x-107,181,38,F,'mb')
            if g>0:check(x+82,166,20*g,A)
            if j:ringpulse(x+82,166,A,(t-(122.1+(j-1)*.60))/.54,99)
        with fade(e(t,122.29,122.78)):
            rc(52,242,875,218,22,'#ECF7FD')
            rc(80,264,9,172,3,'#187FC1')
            txt('開發團隊的驗收',132,333,58,DARK)
            txt('紀錄',132,407,58,'#106A9F')
            txt('查看證據',647,400,39,'#195578')
            path([(832,396),(864,364),(864,387),(864,364),(840,364)],'#195578',4)
        tagcard(245,562,t,e(t,123.07,123.54),1,-3)
        with fade(e(t,123.60,124.12)):
            txt('兩個新尺寸都通過',452,545,43,A)
        with fade(e(t,123.91,124.37)):
            hit=bell(t,125.43,.31)
            rc(440,564,404,87,17,Y,.08+.08*hit)
            rc(440,564,404,87,17,Y,.82,2)
            disk(484,608,21,Y)
            mid('!',484,621,39,DARK,'h')
            txt('尚未測試實機',523,625,49,Y)
            ringpulse(183,567,Y,(t-125.4)/.74,166)
    return buf

def release(s,t):
    z=group(s,t,False)
    buf=draw(s)
    for j,sg in enumerate((-1,1)):
        col=[Y,PINK][j]
        a=128.88+j*.53
        x,y=s.project((sg*3.01,.036,z+.34))
        v=step(t,a-.43,a+1.66,.41)
        portal(x,y,.87*v,col,t)
        if a-.07<t<a+1.44:
            q=cut((t-a+.07)/1.51)
            f=s.project((sg*3.01,1.30,z-.75))
            foldout(*f,t,q)
            if q>.24:flow(f,(960,146),cut((q-.24)/.76),col,116,1.02,.18*(1-q))
    term(960,70,'Worker Lifecycle',A,t,step(t,127.32,131.1,.37),30)
    mid0=step(t,127.46,131.05,.31)
    with fade(mid0):
        stamp(960,142,'助手收工，驗收紀錄留下來',A,t,1,36)
    return buf

def tomorrow(s,t):
    z=10.2
    double(s,t,z,True)
    buf=draw(s)
    g=step(t,131.37,135.33,.30)
    with fade(g):
        for j,cl in enumerate([A,B]):
            x=830+260*j
            chip(x-114,271,228,142,cl)
            mid(['PM','DEV'][j],x,334,46,cl,'mb')
            mid(['委託卡','開發筆記'][j],x,386,32,F)
        badge('明天',960,500,A,False,40,'b',32)
        with fade(e(t,132.91,133.48)):
            for j,cl in enumerate([Y,PINK]):
                x=830+260*j
                for i in range(13):
                    arc(x,687,61,t*26+i*360/13,16,cl,2.5,.8)
                mid('?',x,709,65,cl,'h')
    return buf

def answer(s,t):
    q=e(t,135.34,141.16);u=t-135.34
    z=10.2
    show=e(t,137.04,138.69)
    s.start(t,(-.59-.223*q,2.61-.42*q,z+4.63+1.37*show),(-1.38+1.27*show,2.476-.49*show,z),
            39.3,dof=1.13)
    player(s,0,-1.615,z,.147,.924,yaw=.091+.22*show,pitch=-.03+.17*bell(t,BEATS['yes']-.09)-.063*bell(t,BEATS['yes']+.22)+.048*sin(4*t),
           bank=.078-.154*q,look=.19+.52*show,smile=u<1.18 or t>139.52,ears=(-.234+.17*q,-.134-.093*q),
           gesture=('offer',e(t,136.94,138.11),1))
    buf=draw(s)
    with glass(1386,454,852,554,t,A,pop(t,137.63,141.22,.82,.30),.54,plane(s,0),.843):
        top(852,'明天接著做','S7',A)
        tagcard(221,166,t,1.,.90,-2)
        txt('本機驗收',463,179,48,F)
        for i,n in enumerate([320,390,430]):
            x=160+i*265
            tab(str(n)+' px',x-14,278,C,33)
            check(x+89,275,17,A)
        line(61,347,792,347,A,1.6,.55)
        txt('昨天的決定',64,427,36,B)
        txt('保留字級、改用換行',320,428,41,F)
        txt('今天的結果',64,505,36,A)
        txt('同版截圖可以回查',320,505,41,F)
    return buf

def endcard(s,t):
    z=10.2
    q=e(t,141.16,146.)
    s.start(t,(.21-.46*q,1.69+.25*q,z+6.82+.51*q),(0,1.74,z),40.75,dof=.86)
    for k,i in enumerate([-1,1]):
        player(s,k,i*3.19,z-.14,-i*.22,.68,yaw=-i*(.27-.19*q),look=-i*.54,
               pitch=.112*bell(t,143.66+k*.21),smile=t>141.53+.31*k,bank=i*.046,
               gesture=('wave' if not k else 'thumb',step(t,141.13+.19*k,145.81,.69),i),
               ears=(-.18,.0),halo=.74)
    buf=draw(s)
    g=e(t,141.02,141.57)
    with glass(959,488,977,599,t,A,g,.016,(960,890),.842):
        with fade(e(t,141.16,141.73)):
            mid('Teamwork',489,125,70,A,'h')
            mid('讓工作接得下去',489,231,67,F)
        with fade(e(t,141.43,142.04)):
            line(115,300,903,300,C,2,.51)
            spark(510,300,19,C)
            mid('Agent Swarm',489,401,70,B,'h')
            mid('讓人手隨任務增減',489,514,67,F)
    return buf
def make(s,t):
    if t<121.90:return summary(s,t)
    if t<127.30:return deliver(s,t)
    if t<131.12:return release(s,t)
    if t<135.34:return tomorrow(s,t)
    if t<141.16:return answer(s,t)
    return endcard(s,t)
