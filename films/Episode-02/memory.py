"""Cold open, home aisle and two workspaces. Today's test uses yesterday's S7 ticket."""
from play import *
from skia import Image as SkImage,Rect,SamplingOptions,FilterMode

def group(s,t,mem=False):
    z=-14.5 if mem else 10.2
    q=0 if mem else e(t,127.25,130.93)
    s.start(t,(.12-.48*q,1.38+.74*q,z+(6.83 if mem else 7.01-.13*q)),(0,1.72+.15*q,z-.13),39.3 if mem else 41.7,dof=.65)
    for k,x in [(0,-1.14),(1,1.14),(2,-3.01),(3,3.01)]:
        i=-1 if x<0 else 1
        if k<2:
            turn=-i*(.12 if mem else .18-.56*step(t,127.23,130.37,.84))
            player(s,k,x,z,turn,.864,yaw=.07*i if mem else i*.27*(1-q),pitch=-.02,
                  bank=i*.039+.04*sin(t*3.62+k),smile=mem or t<129.63,
                  look=-.44*i if mem else .72*i*(1-q),
                  gesture=('wave',1. if mem else step(t,127.46+.24*k,130.33+.19*k,.48),i),
                  ears=(.04,-.16),halo=.45)
        else:
            a=128.88+.53*(k-2)
            life=1. if mem else 1-e(t,a+.12,a+.72)
            if life<.003:continue
            jump=None if mem else (a-.14,a+.77,.62)
            dx=.16*(1-life)
            player(s,k,x+i*dx,z+.34-1.14*(1-life),-i*.31,.724*life,yaw=.045*i,pitch=.035,
                    look=-i*.42,bank=i*.105,gesture=(('thumb' if k==2 and (mem or t<128.19) else 'wave'),
                    1 if mem or k==3 else .18+.82*e(abs(t-128.19),0,.26),-i),
                    jump=jump,spin=0 if mem else -i*1.9*(1-life),smile=True,halo=.66*life)
    return z
def photo(s):
    if s.photo is None:
        t=s.shot_time;s.shot_time=1.333
        group(s,1.333,True)
        s.photo=SkImage.fromarray(s.shoot().copy(),colorType=S.ColorType.kRGBA_8888_ColorType)
        s.shot_time=t
    return s.photo
def instant(im,x,y,f,ang):
    with local(x,y,f,ang):
        rc(-849,-474,1698,1045,30,DARK,.35)
        rc(-856,-487,1712,1037,24,'#FCF6E4')
        lens.c.drawImageRect(im,Rect.MakeXYWH(-830,-462,1660,934),SamplingOptions(FilterMode.kLinear))
        rc(-830,-462,1660,934,0,'#FFC78A',.085)
        mid('昨天一起驗收的四人組',0,531,48,DARK)
        txt('S7',-810,530,48,'#235478','mb')
        for i in range(4):disk(663+43*i,514,13,COL[i])
def double(s,t,z,late=False):
    q=e(t,131.1,135.3) if late else e(t,1.44,6.22)
    s.start(t,(-.61+.922*q,1.58+.30*q,z+6.86-.83*q),(.045,1.855,z),39.2,dof=.77)
    for k,i in enumerate((-1,1)):
        head=step(t,2.9,6.55,.59) if not late else e(t,131.4,132.65)
        player(s,k,i*2.042,z+.16*k,-i*.22,.94,yaw=-i*(.12+.36*head),pitch=.066*sin(3.*t+k)-.046,
               look=-i*(.38+.53*head),smile=k==0 and (t<2.7 or t>133.94),
               bank=-i*(.012+.064*head)+.026*sin(3.71*t+k),
               gesture=('think' if k else 'offer',head if k else .8*head,-i),
               ears=(.27*head,-.11*head),halo=.42)
def opener(s,t):
    if t<1.333:
        group(s,t,True)
        buf=draw(s)
        with fade(1-e(t,1.21,1.43)):
            for x,di in [(64,1),(1856,-1)]:
                for y,dj in [(63,1),(1017,-1)]:
                    path([(x+di*85,y),(x,y),(x,y+dj*55)],F,4,.86)
            rc(106,83,259,66,14,DARK,.87)
            disk(135,116,11,R)
            txt('S7    /    昨天',164,128,34,F)
            term(1482,115,'EP. 02    TEAMWORK × AGENT SWARM',A,t,.99,28)
            rc(651,907,618,87,26,DARK,.83)
            mid('昨天一起驗收的四人組',960,967,48,F)
            rc(0,0,1920,1080,0,F,.74*bell(t,1.333,.077))
        return buf
    im=photo(s)
    z=-14.5
    if t<6.28:
        double(s,t,z)
        buf=draw(s)
        q=e(t,1.39,2.30)
        x=957+9*sin(1.9*t)
        instant(im,x,lerp(501,360,q)-10*sin(1.6*t),lerp(.905,.275,q),-2.4+sin(1.97*t)*1.3)
        if t<1.65:
            a=bell(t,1.333,.078)
            rc(0,0,1920,1080,0,F,.73*a)
            with fade(1-e(t,1.21,1.43)):
                for x,i in [(75,1),(1845,-1)]:
                    for y,j in [(65,1),(1015,-1)]:
                        path([(x+i*81,y),(x,y),(x,y+j*61)],F,4,.8)
                rc(227,104,277,66,15,DARK,.86)
                disk(252,135,10,R)
                txt('S7    /    昨天',278,147,35,F)
        if t>1.58:
            with fade(e(t,1.58,2.21)):
                for j,cl in enumerate([A,B,Y,PINK]):
                    x=743+144*j
                    g=1-e(t,2.32+.33*(j-2),2.88+.33*(j-2)) if j>1 else 1
                    rc(x-56,604,112,72,12,K,.79);rc(x-56,604,112,72,12,cl,.35+.6*g,2)
                    glow(x,643,76,cl,.30*g)
                    mid(['PM','DEV','執行','分析'][j],x,652,34,cl if j<2 else F,a=.31+.68*g)
                    if j>=2:line(x-42,671,x+42,608,G,2.5,.74*(1-g))
                mid('今天',960,779,37,C)
        return buf
    if t<9.12:
        q=e(t,6.28,9.12)
        s.start(t,(-1.00-.87*q,2.71-.58*q,z+4.85+.77*q),(-1.54,2.25,z),39.4,focus=4.38,dof=1.27)
        player(s,0,-1.56,z,.19,.97,yaw=.22-.36*q,pitch=-.078+.086*sin(4*t),
               bank=-.072+.115*q,gesture=('offer',step(t,7.33,9.48,.59),1),smile=t<7.69,
               look=.5-.45*q,ears=(-.18*bell(t,8.35),.12*sin(t*3.8)))
        buf=draw(s)
        label(381,774,'PM   專案經理',A,t,step(t,6.31,8.76))
        return buf
    q=e(t,9.12,14.35)
    s.start(t,(.09+.67*q,1.78+.3*q,z+6.35-.58*q),(.01,1.83,z),39.9,dof=.82)
    player(s,0,-1.982,z,.28,.886,yaw=.28+.061*cos(3*t),smile=t>12.12,look=.88,
           pitch=.064*sin(3.5*t),bank=-.024,gesture=('point',step(t,8.64,13.55,.58),1))
    buf=draw(s)
    xy=plane(s,0)
    v=pop(t,9.08,14.40,.64,.27)
    with glass(1324,458,941,606,t,A,v,.69,xy,.85):
        top(941,'昨天的驗收卡','S7',A)
        txt('畫面寬度（px）',776,61,32,ICE,'b','right')
        txt('手機標題要完整顯示',56,173,54,F)
        tagcard(717,252,t,e(t,9.61,10.04),.98,-3)
        txt('昨天',61,281,38,G)
        tab('320 px',323,267,A,40,'mb')
        if t>9.91:check(459,266,21,A)
        line(54,331,884,331,C,2,.37)
        txt('今天',61,419,38,G)
        for j in range(2):
            x=318+323*j
            with fade(e(t,10.57+.38*j,11.24+.38*j)):
                tab(['390 px','430 px'][j],x,406,C,39,'mb')
                rc(x+109,385,39,39,6,C,.9,3)
        with fade(e(t,11.24,11.8)):
            mid('同一版本，再驗兩種畫面寬度',470,538,41,A)
    ringpulse(*xy,A,(t-9.13)/.72,110)
    return buf

def walk(s,t,second=False):
    a,b,z=(32.64,36.92,-5.53) if second else (14.35,18.77,-10.03)
    d=4.5
    h=e(t,a,b)
    left=(t-a)/(b-a)
    zeta=z-(1-left)*d
    ox=(-3.85+3.42*h) if not second else 3.93-2.93*h
    oz=(5.47+1.36*h) if not second else 4.98+1.61*h
    s.start(t,(ox,1.01+1.13*h,zeta+oz),(0,1.92,zeta-.18),40.1,roll=.016*sin(left*pi),dof=.8)
    for k,i in enumerate((-1,1)):
        turn=-.34*i
        z1=z+(.43 if second else -.26)*i
        p=step(t,a+.38+.15*k,b+.33,.81)
        player(s,k,i*1.57,z1,turn,.917,yaw=-i*p*(.44+.08*cos(t*3.3)),pitch=-.06+.062*sin(2.92*t+k),
               bank=.045*i*p,travel=(a-.12+.094*k,b-.06+.10*k,d,0.),look=-i*.94*p,
               ears=(-.21,.20) if not second else (.245,-.12),halo=.35,
               gesture=('think',.88*e(t,b-1.08,b-.23),-1) if k==1 else None)
    if second:
        import stations
        stations.beamwipe(s,t,36.92,0)
    buf=draw(s)
    if not second:
        with fade(step(t,14.39,18.62,.4)):
            term(957,102,'Teamwork',A,t,1.,36)
            tagcard(244,109,t,1,.82,-3)
    else:
        for k,c in enumerate([Y,PINK]):
            g=step(t,33.16+.28*k,36.57,.38);x=808+318*k
            with local(x,136,g*.65):
                import boards
                boards.head(0,0,k,t)
    return buf

def workspaces(s,t):
    if t<18.77:return walk(s,t)
    z=-10.03
    if t<22.79:
        q=e(t,18.77,22.79)
        s.start(t,(1.44-1.58*q,1.64+.50*q,z+5.68+.22*q),(.11,1.96,z),39.7,dof=.91)
        player(s,1,1.79,z,-.41,.91,yaw=-.16+.091*sin(3.*t),pitch=.031+.125*bell(t,20.63),
               look=-.865,bank=.055*sin(3.1*t),gesture=('think',1-e(t,21.41,22.63),-1))
        buf=draw(s)
        with glass(559,456,900,603,t,B,pop(t,18.67,22.89,.47),-.63,plane(s,1,-1),.79):
            top(900,'昨天的嘗試','DEV   /   320 px',B)
            txt('標題擠不下，縮字呢？',59,166,52,F)
            q=e(t,19.33,20.40)
            rc(58,214,782,182,25,'#F0F8FF')
            rc(83,246,10,113,3,'#2992D3')
            with local():
                clip(110,221,693,162)
                txt('開發團隊的驗收紀錄',124,330,round(93-46*q),DARK)
            if q<.92:satin(731,220,103,170,[('#F0F8FF',0),('#F0F8FF',1)],horiz=True)
            h=e(t,20.53,20.96)
            txt('放得下，卻看不清',63,517,46,R,a=h)
            if h>.1:cross(789,499,22*h,R)
        label(1476,823,'DEV   開發者',B,t,step(t,18.84,22.64,.32))
        return buf
    q=e(t,22.79,32.64)
    s.start(t,(.32-.69*q,1.47+.81*q,z+7.58-.39*q),(0,1.87,z),40.0,dof=.76)
    for k,i in enumerate((-1,1)):
        g=step(t,22.9+k*2.1,31.6,.7)
        player(s,k,i*3.50,z-.07,-i*.32,.68,yaw=-i*(.25+.112*sin(2.6*t+k)),pitch=.057*sin(3.2*t),
               look=-.89*i,bank=.036*i,gesture=('offer' if not k else 'point',g,-i),
               ears=(.033,-.14),smile=k==0 and t>30.68)
    buf=draw(s)
    with fade(step(t,22.91,32.57,.45)):
        term(963,102,'Teamwork    /    Codex CLI',A,t,1,35)
        rc(662,145,596,78,20,DARK,.85)
        mid('兩扇窗，記住不同的事',960,201,51,F)
    with local(960,463,.83):
     with local(-960,-463):
      for k,c in enumerate((A,B)):
        x=650+624*k
        g=pop(t,22.86+1.63*k,32.65,.60,.41)
        xy=(plane(s,k,-1 if k else 1)-arr([960,463]))/.83+arr([960,463])
        with glass(x,474,573,422,t,c,g,.46 if not k else -.46,xy,.89):
            top(573,['PM   目標與進度','DEV   解題過程'][k],'',c)
            if not k:
                tagcard(281,165,t,1.,1.03,-3)
                mid('還差兩項',284,284,50,F)
                mid('390 px   /   430 px',284,356,35,A,'mb')
            else:
                mid('縮字太小',286,166,42,R)
                with local(286,155):
                    arc(0,0,116,192,358*e(t,29.29,29.88),Y,3.5,.0)
                    if t>29.29:
                        pts=[(141*cos(j*.04+3.2),48*sin(j*.04+3.2)+6*cos(j*.04+1.)) for j in range(1+int(157*e(t,29.27,29.9)))]
                        if len(pts)>2:path(pts,Y,4,.84)
                        if t<31:cursor(*pts[-1],1.04)
                mid('保留字級，改用換行',286,258,40,F)
                rc(105,294,362,94,12,'#E6F5FA')
                txt('開發團隊的驗收',133,335,34,DARK)
                txt('紀錄',133,373,34,'#145E9D')
    with fade(step(t,27.34,32.57,.45)):
        stamp(960,813,'使用者能查看、詢問，也能直接介入',A,t,1,40)
    return buf
