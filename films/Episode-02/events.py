"""Context, polling, completion signals and the dependent analysis task."""
from play import *
import stations

def focus(s,t):
    z=5.10
    if t<87.02:
        q=e(t,82.4,87.02)
        s.start(t,(-.84+1.45*q,1.71+.74*q,z+5.83-.32*q),(.035,2.027,z),39.39,dof=1.12)
        player(s,0,-1.765,z,.29,.876,yaw=.28-.135*q,pitch=-.03+.11*bell(t,84.75),
               look=.71-.38*q,gesture=('offer',step(t,82.1,87.32,.44),1),bank=-.071+.11*q,
               smile=82.68<t<83.44,ears=(-.094,.05))
        buf=draw(s)
        f=pop(t,82.25,87.16,.53)
        with glass(1340,469,951,628,t,A,f,.65,plane(s,0),.85):
            top(951,'這一輪模型可參考的資訊','CODEX CLI',A)
            txt('Context',55,180,59,F,'h')
            txt('上下文',320,179,43,A)
            line(59,218,887,218,A,2,.37)
            q=e(t,83.64,85.37)
            for j in range(10):
                x0=79+j*80
                h=[Y,C,B,PINK][j%4]
                g=1-q if j>1 else 1.
                if j>1 and g<.01:continue
                with local(x0+q*277*(j>1),325+q*(j%2-.44)*480*(j>1),g,-7+j*1.45):
                    chip(-36,-71,114,145,h,DARK,9)
                    for i in range(4):rc(-16,-34+i*19,59+10*sin(j+i),6,2,h,.81)
            with fade(1-e(t,84.14,84.61)):
                mid('貼回整份紀錄，對話越積越長',475,509,44,Y)
            with fade(e(t,84.67,85.12)):
                tagcard(486,317,t,1,.83,-4)
                mid('進度、例外、證據位置',475,490,47,F)
                mid('交給 PM',475,563,37,A)
        return buf
    q=e(t,87.02,92.)
    s.start(t,(1.02-1.74*q,2.21-.57*q,z+6.15-.28*q),(.04,1.915,z),41.0,dof=.87)
    player(s,1,2.054,z,-.41,.94,yaw=-.24+.17*q,look=-.68,pitch=.05+.117*bell(t,88.96),
           gesture=('fold',step(t,86.69,92.16,.6),1),smile=t>90.80,bank=.024)
    buf=draw(s)
    with glass(588,462,955,652,t,B,pop(t,86.90,92.11,.46),-.57,plane(s,1,-1),.81):
        top(955,'原始資料留在工作端','Context Isolation',B)
        txt('需要時，還能查到原始紀錄',54,177,48,F)
        for j,(title,note,accent) in enumerate([('DEV','縮字太小，改用換行',B),('QA3-A','390 px   ·   測試紀錄',Y),('QA3-B','430 px   ·   測試紀錄',Y)]):
            v=e(t,87.19+.36*j,87.75+.36*j)
            with local(0,26*(1-v)):
                with fade(v):
                    y=259+104*j
                    chip(54,y-38,843,82,accent,DARK,12)
                    txt(title,86,y+14,37,accent,'mb')
                    txt(note,299,y+14,38,F)
                    path([(816,y+12),(841,y-13),(841,y+5),(841,y-13),(822,y-13)],accent,4)
        with fade(e(t,89.53,90.04)):
            txt('S7   /   同版本・本機模擬',64,597,35,A)
            cursor(836+116*(1-e(t,89.34,90.69)),468-.42*112*(1-e(t,89.43,90.57)),1.)
            ringpulse(836,468,A,(t-90.75)/.61,97)
    return buf

RINGS=(94.55,97.6,100.5,103.2)
def clock_icon(x,y,r,t,tint,progress=1):
    with local(x,y):
        disk(0,0,r,tint,.09)
        disk(0,0,r,tint,.78,3)
        for j in range(12):
            a=j*pi/6;line((r-14)*cos(a),(r-14)*sin(a),(r-6)*cos(a),(r-6)*sin(a),tint,3,.73)
        a=t*2*pi/2.9
        line(0,0,.70*r*sin(a),-.70*r*cos(a),F,6)
        line(0,0,-r*.34,-r*.23,tint,7)
        disk(0,0,7,F)
        arc(0,0,r+12,-90,277*progress,tint,4)
def asking(s,t):
    z=5.76
    q=e(t,92.,97.45)
    s.start(t,(1.32-2.17*q,1.63+.37*q,z+6.04-.63*q),(-.08,2.04,z),40.3,dof=.99)
    player(s,1,1.61,z,-.31,.90,yaw=-.17-.077*q,pitch=.087*cos(3.91*t),
        bank=.078*sin(2.4*t),look=-.81,gesture=('think' if t<94.48 else 'point',
             1-e(t,94.03,94.48) if t<94.48 else step(t,94.48,97.46,.41),-1))
    buf=draw(s)
    with glass(559,440,851,594,t,Y,pop(t,91.99,97.59,.60),-.58,plane(s,1,-1),.851):
        top(851,'定時追問','Polling',Y)
        clock_icon(184,282,108,t,Y)
        txt('每隔一分鐘',368,263,50,ICE)
        with local(539,361,po(t,94.30,.45)):
            chip(-187,-57,374,113,Y)
            mid('好了嗎？',0,21,58,Y)
        g=e(t,95.39,95.71)
        mid('還在跑……',423,517,43,F,a=g)
        ringpulse(543,359,Y,(t-94.55)/.47,159)
    return buf

def poll(s,t):
    z=6.31
    h=e(t,97.45,105.70)
    kick=sum(bell(t,i+.26,.28) for i in RINGS)
    stop=e(t,103.85,105.58)
    s.start(t,(-.32+.22*h+.088*kick,1.93+.12*cos(h*pi),z+6.04-.14*h-.078*kick),
            (0,1.92,z),40.61,dof=.95,alert=(1.64,.82,.31,.38+.42*kick))
    player(s,0,-1.893,z,.22,.906,yaw=.10+.342*kick+.09*stop,pitch=.01+.164*kick-.082*stop,
           look=.1+.89*kick+.35*stop,ears=(.26*kick,-.105+.20*kick),
           gesture=('point',e(t,103.91,105.49),1),bank=-.088*kick+.038*stop,smile=t>105.10)
    buf=draw(s)
    origin=plane(s,0)
    g=pop(t,97.34,105.79,.38,.30)
    with glass(1333,460,1008,699,t,Y,g,.41,None,.86):
        top(1008,'又要讀一次嗎？','Polling',Y)
        for j,mark in enumerate(RINGS):
            bright=e(t,mark,mark+.23)
            rc(587+54*j,39,42,16,5,Y,.17+.82*bright)
        for j,(lab,caption) in enumerate([('S7','手機標題要完整顯示'),('PM','只限本機'),('DEV','保留字級，改用換行'),('QA','兩個尺寸正在測試')]):
            y=163+j*90
            bri=sum(bell(t,i+.26+.138*j,.208) for i in RINGS)
            rc(57,y-39,891,76,13,Y,.05+.37*bri)
            rc(57,y-39,891,76,13,Y,.23+.71*bri,1.7)
            txt(lab,97,y+13,33,Y,'mb',a=.68+.32*bri)
            txt(caption,259,y+13,39,F,a=.72+.28*bri)
            if bri>.02:spark(906,y,29,Y,bri)
        for i in RINGS:
            a=(t-i)/1.14
            if 0<a<1:
                scanner(57,116+357*a,890,Y,.95*sin(pi*a))
        h=1-e(t,105.14,105.63)
        with fade(h):
            clock_icon(125,541,41,t,Y)
            txt('好了嗎？',225,558,49,Y)
            txt('還在跑',887,558,45,F,'b','right')
            flow((494,538),(713,538),((t-97.5)*.74)%1,Y,24,.68,.32)
        txt('可能重讀上下文，用量受快取影響',64,649,32,ICE)
    for i in RINGS:
        flow((1030,655),origin,(t-i)/.51,Y,91,.77)
        ringpulse(*origin,Y,(t-i-.50)/.49,137)
    if t>104.12:
        flow(origin,(953,653),e(t,104.58,105.54),A,11,.81)
        ringpulse(953,653,A,(t-105.48)/.38)
    return buf

def quiet(s,t):
    z=6.31;u=t-105.75
    q=e(t,105.75,109.59)
    # Pull back into the same aisle. Work continues for two seconds without prompts.
    s.start(t,(-.10+.54*q,1.81+.274*q,z+5.90+1.41*q),(0,1.92,z),40.61,dof=.92)
    wide=t>=108.03
    if wide:
        s.start(t,(.07+.24*q,1.41+.63*q,z+7.4-.24*q),(0,1.76,z),40.5,dof=.81)
    player(s,0,-3.215 if wide else -1.893,z,.29,.761 if wide else .906,yaw=.19+.18*q,pitch=-.053+.124*e(u,.15,1.74),
           bank=-.076*q,gesture=('point' if u<1.38 else 'offer',1-e(u,0,1.06) if u<1.38 else
           step(t,108.22,111.86,.52),1),smile=u<.63 or 109.60<t<110.51,look=.64,
           ears=(-.107+.096*sin(t*2),-.19))
    player(s,1,3.232 if wide else 2.421,z-.17,-.44,.764 if wide else .91,yaw=-.21,pitch=.24-.21*e(u,.81,2.37),
           look=-.77,gesture=('fold',step(t,105.,112.5,.76),-1),halo=.3)
    buf=draw(s)
    if not wide:
        g=step(t,105.84,108.03,.46)
        xy=at(s,1,'chest',(-.57,-.17,.52))
        with glass(*xy,441,209,t,B,g,-.63,None,.68):
            txt('DEV   開發筆記',29,58,32,B)
            line(32,85,407,85,B,2,.6)
            txt('縮字太小',31,133,32,F)
            txt('保留原字級',31,176,31,A)
        p=plane(s,0,1)
        tagcard(p[0]+90,p[1]-86,t,g,.72,2)
    if wide:
        g=pop(t,108.03,112.06,.47)
        with glass(958,432,818,545,t,A,g,.0,None,.90):
            top(824,'事件驅動','Event-driven Architecture',A)
            txt('完成或遇阻',43,177,49,F)
            txt('回報派工者',766,177,41,A,'b','right')
            path([(340,163),(443,163),(424,147),(443,163),(424,179)],A,4,.89)
            line(49,214,776,214,A,2,.48)
            txt('工具支援時，優先等事件',45,284,40,ICE)
            with fade(e(t,109.13,109.61)):
                tab('Timeout',161,377,Y,34,'mb')
                txt('到期仍沒消息',327,388,42,Y)
                mid('再查原因，先別重跑',417,483,40,F)
    return buf

def join(s,t):
    z=7.75;q=e(t,111.95,116.15)
    s.start(t,(-.83+1.41*q,2.01+.51*q,z+6.84-.51*q),(0.,1.874,z),40.46,dof=.86)
    player(s,1,2.12,z,-.41,.887,yaw=-.189,pitch=.152*(bell(t,112.43)+bell(t,114.91)),
           look=-.89,gesture=('catch',step(t,111.52,116.38,.39),-1),smile=t>115.1)
    trails=[]
    for j,a in enumerate([112.25,114.8]):
        trails.append(packet(s,(-3.59,1.22+j*.48,z-.18),s.anchors[1]['palm-']+arr([-.05,.21,0.]),t,a-.58,a,.6,.211,2))
    buf=draw(s)
    x,y=at(s,1,'palm-',(-.05,.21,.04))
    for fn in trails:fn()
    with glass(599,432,931,571,t,C,pop(t,111.86,116.30,.36),-.39,None,.89):
        top(931,'等齊兩份結果','Join',C)
        for j,a in enumerate([112.25,114.80]):
            y0=188+127*j
            h=A if t>=a else Y
            txt(['QA3-A','QA3-B'][j],52,y0+13,40,h,'mb')
            txt(['390 px','430 px'][j],273,y0+13,40,F,'mb')
            if t>=a:
                check(839,y0,23,A)
                txt('已抵達',590,y0+12,39,A)
                ringpulse(841,y0,A,(t-a)/.67,104)
            else:
                txt('等候中',590,y0+12,39,Y)
                arc(839,y0,24,t*155,242,Y,5)
        line(58,390,867,390,C,2,.51)
        if t>=114.8:
            for side,c in [(-1,Y),(1,PINK)]:
                start=(466+side*363,390)
                flow(start,(466,390),(t-114.94)/.41,c,58,1.,.32)
            f=e(t,115.25,115.42)
            ringpulse(466,390,A,(t-115.35)/.61,86)
            with fade(f):tab('2 / 2',466,390,A,30,'mb')
        else:
            with fade(e(t,112.22,112.45)):tab('1 / 2',466,390,Y,30,'mb')
        mid('還缺一張，先做別的事' if t<114.8 else '到齊，核對證據',466,492,51,F if t<114.8 else A)
    term(1505,143,'DEV',B,t,1.,33)
    return buf
def make(s,t):
    if t<92:return focus(s,t)
    if t<97.45:return asking(s,t)
    if t<105.75:return poll(s,t)
    if t<111.95:return quiet(s,t)
    if t<116.15:return join(s,t)
    return stations.analyst(s,t,True)
