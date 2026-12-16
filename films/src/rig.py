"""Teamwork's articulated actors. Right-handed, Y up, face forwards along +Z.

build() yields mesh parts in bone-local space. pose() returns absolute bone
transforms in the character's frame, operating on column vectors. The caller
controls travel and altitude. Signs on bone names refer to the X axis.
"""
import ast
from pathlib import Path
from types import ModuleType
from math import pi, sin, cos, sqrt
import struct
import json
import numpy as np

HERE = Path(__file__).resolve().parent
ROLES = ('PM', 'DEV', 'Executor', 'Analyst')
BREATH = (2.42,2.23,2.69,2.12)
STRIDE = 1.60
HEAD_Y = 2.39
THIGH, SHIN = .381, .381
ARM, FORE = .403, .402
TIP = .205
SIDES = ((-1, '-'), (1, '+'))
PARENTS = {'hips': None, 'chest': 'hips', 'head': 'chest'}
for _, suffix in SIDES:
    for chain in (('hips','thigh','shin','foot'), ('chest','arm','fore','palm')):
        for parent, child in zip(chain, chain[1:]):
            PARENTS[child+suffix] = parent if parent in ('hips','chest') else parent+suffix
    for digit in ('thumb','digits','index'):
        PARENTS[digit+suffix] = 'palm'+suffix

def _library(name):
    # Keep a private copy of the parametric builder per rig so the global
    # tessellation and mesh lists are independent of the event carrier.
    path = HERE / (name + '.py')
    tree = ast.parse(path.read_text(), str(path))
    tree.body = [n for n in tree.body if isinstance(n,(ast.FunctionDef, ast.Import, ast.ImportFrom))
                 and not (isinstance(n,ast.Import) and n.names[0].name == 'geometry')]
    lib = ModuleType(name)
    lib.pi = pi
    exec(compile(tree, str(path), 'exec'), vars(lib))
    return lib

def _unit(x):
    return x / sqrt(float(x @ x))

def _rx(a):
    c,s = cos(a),sin(a)
    return np.array(((1.,0.,0.),(0.,c,-s),(0.,s,c)))

def _ry(a):
    c,s = cos(a),sin(a)
    return np.array(((c,0.,s),(0.,1.,0.),(-s,0.,c)))

def _rz(a):
    c,s = cos(a),sin(a)
    return np.array(((c,-s,0.),(s,c,0.),(0.,0.,1.)))

def _xf(p, rot):
    m = np.eye(4)
    m[:3,:3], m[:3,3] = rot, p
    return m

def _sub(m,p):
    return m[:3,:3] @ p + m[:3,3]

def _smooth(f):
    f = max(0.,min(1.,f))
    return f*f*(3.-2.*f)

def _ik(start, end, pole, l1, l2, back=False):
    # Exact two-sphere solution. Keeping the hinge axis shared between
    # segments preserves all the machined rotary sockets as the chain folds.
    d = end - start
    length = sqrt(float(d@d))
    axis = d / length
    length = min(l1+l2-.0001, max(abs(l1-l2)+.0001, length))
    end = start + axis*length
    mid = (length*length + l1*l1 - l2*l2)/(2.*length)
    bend = _unit(pole - axis*(axis@pole))
    knee = start + mid*axis + sqrt(max(0., l1*l1-mid*mid))*bend
    x = _unit(np.cross(-axis, -bend if back else bend))
    def link(a,b):
        y = _unit(a-b)
        return _xf(a, np.column_stack((x,y,np.cross(x,y))))
    return link(start,knee), link(knee,end), end

def _step(u, walk, lift, side):
    # A short period of double support. While planted, the foot moves back
    # linearly in local +Z, exactly cancelling the root's forward travel.
    plant = .54
    f = max(0., (u-plant)/(1.-plant))
    h = sin(pi*f)**2
    z = STRIDE*(plant*.5-u+_smooth(f))
    rock = -.148*(1.-_smooth(u/.11)) + .225*_smooth((u-.433)/.107)
    if u >= plant:
        rock = .225 - .373*_smooth(f) + .176*sin(2*pi*f)*sin(pi*f)
    strength = walk*(1.-lift)
    a = rock*strength + (.38-.19*side)*lift
    toe = side*(.067 + .072*lift)
    # Support function of the rounded-rectangle outsole at ankle angle a.
    # The heel and toe rock on the floor instead of clipping through it.
    c,s = cos(a),sin(a)
    q = 2./(2.-.52)
    radius = ((.043*abs(c))**q+(.315*abs(s))**q)**(1./q)
    y = .147*c + .059*s + radius
    y += h*(.154+.023*cos(pi*f))*strength + (.150+.061*side)*lift
    z = z*strength + .182*s*strength + lift*(-.188+.238*side)
    x = side*(.258 + .027*h*strength + .074*lift)
    return np.array((x,y,z)), _ry(toe) @ _rx(a)

def pose(k, phase=0., walk=0., yaw=0., pitch=0., reach=0., lift=0.,
         clock=0., crouch=0., wave=0.):
    """Angles in radians, clock in seconds. reach selects a side by its sign."""
    g = walk*(1.-lift)
    breath = sin(BREATH[k]*clock + k*1.71)
    idle = (1.-g)*(.011*breath)
    transfer = sin(phase-.11)
    down = cos(2.*phase-.22)
    pelvis = np.array((.052*transfer*g + idle*.62 + reach*.036,
                       .86 + idle*.42 - .044*g*down - .291*crouch,
                       -.030 - .105*crouch))
    hip_r = _ry(-.102*cos(phase)*g) @ _rz(.037*g*transfer)
    tilt = .074*g + .218*crouch - .071*lift + .018*abs(reach)
    sway = -.042*g*transfer + .036*reach - .008*breath
    body_r = _ry(.119*cos(phase-.09)*g - .096*reach + .134*yaw) @ _rz(sway) @ _rx(tilt)
    chest = pelvis + body_r @ (0.,.398+idle*.36,.024)
    neck = chest + body_r @ (0.,.383,.006)
    nod = pitch - .103*lift + .029*g*sin(2.*phase-.34) + idle*.94
    glance = yaw + .026*g*cos(phase-.28)
    head_r = _ry(glance) @ _rx(nod) @ _rz(sway*.54 + .023*lift + .018*wave*sin(8*clock))
    center = neck + body_r @ (0.,.50+idle*.22,0.) + head_r @ (0.,.249,0.)
    center[1] += .011*g*cos(2.*phase-.55) + .05*(1.-cos(nod))
    mats = {'hips':_xf(pelvis,hip_r), 'chest':_xf(chest,body_r), 'head':_xf(center,head_r)}
    for side, suf in SIDES:
        u = (phase/(2*pi) + (.5 if side<0 else 0.))%1.
        leg_base = pelvis + hip_r @ (side*.211,0.,0.)
        ankle, foot_r = _step(u, walk, lift, side)
        leg, shin, ankle = _ik(leg_base,ankle,np.array((side*.134,0.,1.)),THIGH,SHIN)
        mats['thigh'+suf], mats['shin'+suf], mats['foot'+suf] = leg,shin,_xf(ankle,foot_r)

        point = max(0.,side*reach)
        greet = wave*(1.-point)
        swing = -side*cos(phase-.17)*g
        shoulder = chest + body_r @ (.474*side,.123,0.)
        # Wrist travels outward around the body, then settles on the target.
        # Swing is opposite the moving leg, with a small forearm follow-through.
        z = .112+.378*swing+.026*breath-.31*crouch
        wrist = np.array((side*(.194 + .061*abs(swing)+.092*crouch),
                          -.679+.099*swing*swing+.065*max(0.,swing)+.116*crouch, z))
        wrist = wrist*(1.-lift) + lift*np.array((side*.684,.123+side*.101,.238))
        beat = clock*9.65 + .31*k + .37*side
        salut = np.array((side*(.683+.028*cos(beat)), .238+.046*sin(beat), .189+.043*side))
        wrist = wrist*(1.-greet) + greet*salut
        wrist = wrist*(1.-point) + point*np.array((side*.526,.213,.518))
        wrist[0] += side*(.09*sin(pi*point)+.061*sin(pi*greet))
        pole = np.array((side*.58, -.68-.58*point, -1.+.62*point))
        arm, fore, hand = _ik(shoulder, shoulder+wrist, pole, ARM, FORE, True)
        mats['arm'+suf], mats['fore'+suf] = arm, fore
        angle = .059 + .13*crouch + lift*1.79
        angle += (2.88+.35*sin(beat-.62)-angle)*greet
        angle += (1.959-angle)*point
        yaw_hand = .091 + .137*lift + .657*point + .081*greet
        pitch_hand = (-.219-.43*swing+.154*crouch)*(1.-greet)*(1.-point)*(1.-lift)
        palm = _ry(-side*yaw_hand) @ _rz(side*angle) @ _rx(pitch_hand)
        hand_m = mats['palm'+suf] = _xf(hand,palm)
        spread = min(1.,greet+lift*.88)*(1.-point)
        for name, anchor, curl, fan in (
            ('index', (.078*side,-.146,.011), .49*(1.-point)-.40*spread, .105*spread),
            ('digits',(-.038*side,-.143,.006), .55-2.03*point-.42*spread,-.092*spread),
            ('thumb', (-.114*side,-.068,.024),-.46+.20*point, -.59+.61*point-.36*spread)):
            mats[name+suf] = _xf(_sub(hand_m,anchor),palm @ _rz(side*fan) @ _rx(curl))
    return mats

def tip(k, side=1, **kw):
    return _sub(pose(k,**kw)['index'+('+' if side>0 else '-')], (0.,-TIP,0.))

def build(k, U=4, V=2):
    """Return (bone, part, material, positions, normals, triangles) records."""
    if k not in range(4):
        raise ValueError('Only the four actors have moving skeletons')
    geo = _library('geometry')
    geo.U, geo.V = U,V
    geo.make(k)
    result = [('head',*row) for row in geo.nodes]
    geo.nodes = []
    def flush(bone):
        result.extend((bone,*row) for row in geo.nodes)
        geo.nodes = []
    def o(name,m,p,r,a=.56,b=None,t=(),n=10,v=6):
        geo.orb(name,m,p,r,a,b,turns=t,seg=n,v=v)
    def r(name,m,p,x,y,w,a=1.,t=(),n=14,v=4):
        geo.ring(name,m,p,x,y,w,a,turns=t,seg=n,v=v)
    def ball(name,m,p,d,n=12):
        o(name,m,p,(d,d,d),1.,n=n,v=7)
    def drum(name,m,y,rad,h,x=0.,z=0.,n=14):
        o(name,m,(x,y,z),(rad,rad,h),1.,.39,[(0,-90)],n=n,v=6)
    def trim(name,m,y,rad,thick,x=0.,z=0.):
        r(name,m,(x,y,z),rad,rad,thick,t=[(0,-90)])
    def spindle(name,m,side,x,y,z,rad,depth):
        o(name,m,(x*side,y,z),(rad,rad,depth),1.,.48,[(1,90*side)],n=12,v=5)

    # Two accent materials are deliberately separate from the emissive parts.
    # They catch the same aisle highlights as the existing metal and shell.
    def bead(name,m,x,y,z,radius):
        o(name,m,(x,y,z),(radius,radius,.60*radius),1.,.84,n=12,v=6)
    def flower(x,y,z,a):
        for j in range(5):
            u=j*pi*.4
            o('peach enamel petal',7,(x+a*.54*sin(u),y+a*.54*cos(u),z),
              (a*.364,a*.57,a*.218),.85,.84,t=[(2,-72*j)],n=14,v=8)
            o('porcelain petal inset',8,(x+a*.55*sin(u),y+a*.55*cos(u),z+.19*a),
              (a*.088,a*.22,a*.048),.94,t=[(2,-72*j)])
        bead('gilt blossom core',8,x,y,z+a*.23,a*.31)
        bead('status pearl',1,x,y,z+a*.395,a*.144)
    if k==0:
        # A five-petal pin locks onto the nearer ear, with a leaf pair and charm.
        for j in (-1,1):
            o('enamel leaf',0,(-.637+.157*j,.558+.073*j,.44),(.075,.153,.041),.91,t=[(2,-j*48)],n=17,v=8)
        flower(-.649,.577,.513,.198)
        r('charm loop',8,(-.797,.399,.42),.055,.069,.015,n=19,v=6)
        for a in range(3):
            bead('ear charm',8,-.829,.324-.045*a,.418,.023)
        o('water drop',7,(-.83,.168,.417),(.052,.085,.049),.94,n=16,v=10)
        for s,_ in SIDES:
            for j in range(3):
                o('whisker stripe',8,(s*(.783+.016*j),-.236+j*.077,.473),(.083,.012,.016),.74,t=[(2,s*(16-j*13))])
        for i in range(5):
            o('ear contacts',8,(.432+i*.055,.594+i*.032,.345),(.020,.027,.023),.58)
    elif k==1:
        # Field headset with articulated boom, capsule, grille and a split crown.
        for s,_ in SIDES:
            for j in range(4):
                a=.17+j*.173
                o('headphone pad',7 if j==1 else 4,(s*.928*sin(a),.054+.77*cos(a),-.052),
                  (.074,.048,.105),.48,t=[(2,-s*a*180/pi)],n=16,v=8)
            r('copper ear surround',7,(1.121*s,.009,0),.269,.269,.018,t=[(1,90*s)],n=26,v=6)
            for j in range(3):
                o('intercom equalizer',8,(1.144*s,.006,(j-1)*.043),(.011,.035+.046*(j==1),.012),.65)
        for y in (.93,1.016,1.10):
            r('beacon antenna hoop',7,(0,y,-.036),.144-abs(y-1.016)*.63,.144-abs(y-1.016)*.63,.012,t=[(0,90)],n=22)
        for i,(x,y,z) in enumerate([(.999,-.156,.23),(.903,-.371,.55),(.544,-.393,.756)]):
            ball('boom joint',4,(x,y,z),.067)
            bead('copper pivot',7,x,y,z+.057,.038)
        def boom(a,b,rad,mat):
            d=np.array(b)-np.array(a)
            rot=[(0,-math.degrees(math.asin(d[1]/np.linalg.norm(d)))),(1,math.degrees(math.atan2(d[0],d[2])))]
            o('microphone arm',mat,tuple((np.array(a)+b)*.5),(rad,rad,np.linalg.norm(d)*.53),1.,.42,t=rot,n=16,v=8)
        import math
        boom((.999,-.156,.23),(.903,-.371,.55),.036,7)
        boom((.903,-.371,.55),(.544,-.393,.756),.028,3)
        o('voice capsule',4,(.409,-.394,.753),(.173,.074,.077),.7,n=20,v=10)
        for j in range(6):
            o('microphone grille',7 if j==5 else 3,(.327+j*.034,-.394,.827),(.007,.041,.008),.54,t=[(2,-9)])
        bead('on air',6,.28,-.394,.813,.017)
    elif k==2:
        # A racing visor with leading lip, checkerboard flag and winged ear intakes.
        o('visor underside',2,(0,.592,.48),(.796,.064,.338),.54,.73,t=[(0,4)],n=32,v=13)
        o('racing visor',0,(0,.624,.48),(.798,.058,.341),.56,.73,t=[(0,4)],n=32,v=12)
        for i in range(-4,5):
            for j in (0,1):
                o('checkered flag',8 if (i+j)%2 else 4,(i*.071,.594+.052*j,.819-.016*j),
                  (.035,.026,.008),.26,n=9,v=5)
        for s,_ in SIDES:
            for j in range(3):
                o('flight stripe',8,(s*.986,.136-j*.153,.181),(.119,.018,.124),.55,t=[(0,17),(1,-s*11)],n=14,v=6)
            for j in range(2):
                for dy in (-1,1):
                    o('speed arrow',7,(s*(.747+.075*j),-.301+.044*dy,.449-.075*j),
                      (.019,.064,.018),.58,t=[(2,dy*s*43)],n=13)
    else:
        # Independent miniature focus barrel with knurled brass rim and a shutter lever.
        for j in range(3):
            r('focus barrel',7 if j!=1 else 4,(.295,.048,.731+j*.031),.267,.254,.018,t=[(1,9)],n=32,v=6)
        for j in range(28):
            a=j*pi/14
            o('lens knurl',8 if j%7==0 else 3,(.295+.269*cos(a),.048+.263*sin(a),.772-.041*cos(a)),
              (.021 if j%7==0 else .013,.008,.033),.63,t=[(2,j*180/14)],n=9,v=4)
        for s,_ in SIDES:
            o('ribbon fold',7,(-.516+.118*s,.621+.027*s,.487),(.125,.111,.066),.62,t=[(2,16+20*s)],n=18,v=10)
            o('ribbon highlight',8,(-.516+.139*s,.622+.026*s,.549),(.047,.012,.008),.66,t=[(2,14+13*s)])
        bead('ribbon jewel',8,-.516,.621,.562,.079)
        bead('ribbon jewel inset',1,-.516,.621,.608,.042)
        for i in range(3):
            bead('focus lever',7,.558+.045*i,.216+.044*i,.696,.035)
        r('focus wheel',8,(.696,.347,.696),.082,.082,.021,n=22)
        bead('focus eye',4,.696,.347,.696,.063)
        bead('focus eye lamp',1,.696,.347,.747,.029)
    flush('head')

    # Floating sternum fairing with a continuous recessed seam, nested
    # vertebrae at the neck, and a different enamel role badge per actor.
    width = (.428,.441,.46,.43)[k]
    o('inner frame',4,(0.,-.004,-.030),(width+.004,.319,.297),.57,.73,n=26,v=14)
    o('jacket rear',2,(0.,.027,-.099),(width+.004,.303,.258),.60,.71,n=22,v=11)
    r('jacket bead',3,(0.,.020,-.038),width+.003,.310,.012,.59,n=25)
    o('breastplate',0,(0.,.029,.058),(width+.002,.313,.279),.64,.71,n=28,v=14)
    r('front pressure seam',2,(0.,.031,.092),width,.308,.010,.64,n=24)
    o('bib',2,(0.,.015,.293),(.263,.211,.065),.68,.66,n=20,v=10)
    r('badge retainer',3,(0.,.021,.35),.149,.149,.015,n=23)
    o('badge enamel',4,(0.,.021,.350),(.152,.152,.025),1.,.52,n=20,v=9)
    r('badge light',1,(0.,.021,.375),.123,.123,.006,n=22)
    if k==0:
        # Embedded three-node routing symbol
        for dx,dy in ((-.065,.037),(.065,.037),(0.,-.066)):
            o('route node',6,(dx,.021+dy,.382),(.026,.026,.009),1.,.6)
            o('route line',1,(dx*.50,.021+dy*.5,.38),(.012,.044,.007),.56,
              t=[(2,(60 if dx<0 else -60) if dx else 0)])
    elif k==1:
        for s,_ in SIDES:
            for a in (-1,1):
                o('code chevron',1,(s*.055,.021+a*.028,.381),(.014,.044,.009),.49,t=[(2,s*a*39)])
        o('slash',3,(0.,.021,.382),(.008,.063,.007),.52,t=[(2,-13)])
    elif k==2:
        for x in (-.042,.022):
            for a in (-1,1):
                o('advance arrows',1,(x,.021+a*.032,.382),(.017,.048,.009),.50,t=[(2,a*42)])
    else:
        r('lens',1,(-.020,.040,.383),.05,.05,.013)
        o('handle',6,(.04,-.015,.382),(.014,.043,.010),.5,t=[(2,45)])
        ball('focus',3,(-.020,.04,.38),.016)
    for s,_ in SIDES:
        for j in range(3):
            o('underarm channel',4,(s*(.313-.011*j),.117-.065*j,.300+.004*j),
              (.031,.010,.013),.68,t=[(2,s*12)],n=8,v=4)
        o('collar wing',2,(s*.252,.241,.216),(.095,.037,.046),.49,t=[(2,-s*20)])
        o('running light',1,(s*.252,.245,.256),(.061,.009,.009),.62,t=[(2,-s*20)],n=9,v=4)
        spindle('deltoid socket',4,s,.418,.123,0.,.159,.077)
        spindle('shoulder race',3,s,.464,.123,0.,.143,.044)
    drum('neck socket',4,.329,.252,.057)
    trim('collar trim',3,.356,.225,.024)
    drum('neck stem',3,.398,.171,.118)
    for j in range(3):
        trim('neck bellow',4 if j!=1 else 1,.376+.041*j,.174,.018 if j!=1 else .011)
    drum('skull socket',2,.48,.215,.042)
    # Rear-mounted power packs can be seen in following and over-shoulder shots.
    o('pack gasket',4,(0.,.028,-.313),(.322,.267,.075),.42,.62,n=17,v=9)
    o('battery cover',2,(0.,.031,-.381),(.299,.248,.098),.45,.58,n=20,v=10)
    r('pack rail',3,(0.,.031,-.450),.271,.222,.013,.43,n=18)
    o('heat sink',4,(0.,.064,-.465),(.177,.151,.028),.48,.52,n=13)
    for j in range(5):
        o('radiator blade',3,(0.,-.031+j*.047,-.495),(.146,.010,.012),.59,t=[(0,21)],n=8,v=4)
    for j in range(4):
        o('charge level',1 if j<=k else 4,((j-1.5)*.055,-.135,-.477),(.019,.015,.011),.52,n=8,v=4)
    for s,_ in SIDES:
        drum('capacitor',0,.036,.073,.219,s*.235,-.444)
        for h in (-.117,.191):
            trim('cell band',3,h,.073,.011,s*.235,-.444)
        o('cell status',1,(s*.235,.047,-.516),(.015,.091,.009),.63)
    if k==0:
        trim('silk collar',7,.315,.283,.044)
        r('bell bail',8,(0,.294,.338),.048,.066,.013)
        bead('brass bell',8,0,.234,.363,.074)
        o('bell groove',4,(0,.219,.407),(.051,.005,.007),.62)
    if k==1:
        for j in range(3):
            x=-.354+.046*j
            o('driver shank',3,(x,.109,.321),(.012,.091,.013),.68)
            o('driver grip',7 if j==0 else 8,(x,.166,.321),(.022,.053,.025),.52)
        o('tool clip',2,(-.31,.042,.329),(.093,.047,.031),.38)
        o('clip lip',7,(-.31,.081,.35),(.094,.008,.021),.46)
    if k==2:
        for s,_ in SIDES:
            for j in range(4):
                o('race harness',8 if j==2 else 7,(s*(.248+.019*j),-.113+.078*j,.336-.015*j),(.042,.044,.015),.48,t=[(2,-13*s)])
    if k==3:
        for j in range(13):
            x=(j-6)*.054
            bead('pearl necklace',8,x,.228+.56*x*x,.31-abs(x)*.147,.024)
        o('diamond pendant',7,(0,.206,.353),(.041,.041,.017),.36,t=[(2,45)])
    flush('chest')

    o('pelvis',2,(0.,.004,0.),(.358,.159,.235),.55,.74,n=20,v=9)
    o('belt',4,(0.,.086,0.),(.376,.081,.247),.48,.66,n=18,v=9)
    o('belt lock',3,(0.,.082,.245),(.105,.055,.023),.39)
    o('belt insert',4,(0.,.083,.264),(.079,.034,.012),.48)
    for j in range(3):
        o('status',1 if j<2 else 3,((j-1)*.041,.083,.277),(.012,.015,.005),.62,n=8,v=4)
    drum('waist post',3,.140,.229,.107)
    for j in range(3):
        trim('waist seal',4,.143+j*.035,.240,.014)
    for s,_ in SIDES:
        spindle('hip port',4,s,.325,.003,0.,.106,.049)
        spindle('hip cover',0,s,.365,.003,0.,.082,.026)
    flush('hips')

    for s,tag in SIDES:
        ball('hip',4,(0.,0.,0.),.121)
        drum('femur',3,-.185,.096,.161)
        drum('thigh shell',2,-.171,.132,.104)
        trim('coupler',3,-.247,.121,.014)
        trim('thigh seam',1,-.118,.128,.009)
        o('thigh plate',0,(0.,-.178,.091),(.105,.087,.057),.58,.67)
        flush('thigh'+tag)

        ball('knee',4,(0.,0.,0.),.129)
        spindle('knee shaft',3,s,.000,0.,0.,.084,.149)
        spindle('knee cap',2,s,.137,0.,0.,.068,.022)
        spindle('knee bolt',3,s,.155,0.,0.,.035,.012)
        o('patella',2,(0.,-.008,.090),(.116,.093,.066),.57,.66)
        o('knee marker',1,(0.,-.008,.154),(.052,.011,.009),.64,n=9,v=4)
        drum('tibia',3,-.208,.101,.151)
        drum('shin guard',0,-.209,.145,.114,n=16)
        trim('shin rim',2,-.126,.139,.013)
        trim('ankle boot',4,-.303,.131,.021)
        o('front shin insert',2,(0.,-.213,.139),(.051,.069,.016),.6)
        o('shin light',1,(0.,-.213,.154),(.012,.042,.008),.63,n=8,v=4)
        flush('shin'+tag)

        # The sole's local +Z is turned upright. Its lowest surface sits
        # exactly .19 below the axle, as used by _step().
        ball('ankle',4,(0.,0.,0.),.119)
        o('sole',4,(0.,-.147,.059),(.208,.315,.043),.43,.52,[(0,-90)],n=20,v=10)
        o('midsole',3,(0.,-.111,.059),(.209,.314,.023),.43,.57,[(0,-90)],n=20,v=8)
        o('shoe',2,(0.,-.054,.045),(.202,.293,.102),.48,.64,[(0,-90)],n=20,v=10)
        o('toe shell',0,(0.,-.038,.160),(.199,.202,.104),.50,.71,[(0,-90)],n=20,v=9)
        r('light piping',1,(0.,-.089,.059),.199,.301,.009,.46,[(0,-90)],n=21)
        o('heel brace',0,(0.,-.026,-.162),(.172,.095,.093),.50,.66,n=13)
        spindle('ankle rotor',3,s,.183,-.005,-.049,.071,.028)
        spindle('ankle core',4,s,.206,-.005,-.049,.048,.012)
        spindle('ankle pin',1,s,.217,-.005,-.049,.022,.007)
        for j in range(2):
            o('instep strap',2,(0.,.058-.006*j,.136+.061*j),(.112,.012,.016),.6,t=[(0,6)])
        for i in range(3):
            if k==2:
                o('wing shoe',8 if i==1 else 7,(s*.207,.029+i*.03,-.119-i*.04),(.019,.021,.132),.58,t=[(0,18)])
            elif k==0:
                bead('toe pads',7,(i-1)*.049,.003+.012*(i==1),.352,.019)
            elif k==1:
                o('traction cleat',7,(s*.202,-.073,-.018+i*.071),(.016,.029,.019),.46,t=[(0,-20)])
            else:
                bead('heel pearl',8,s*.21,-.023,.074+i*.041,.021)
        flush('foot'+tag)

        ball('gimbal',4,(0.,0.,0.),.139)
        drum('upper arm',3,-.205,.087,.174)
        drum('shoulder cup',0,-.087,.159,.111,n=15)
        trim('shoulder band',2,-.159,.153,.012)
        trim('shoulder LED',1,-.149,.157,.008)
        spindle('rotary axle',2,s,.141,-.075,0.,.095,.028)
        spindle('rotary bearing',3,s,.167,-.075,0.,.071,.021)
        spindle('rotary centre',4,s,.187,-.075,0.,.043,.010)
        drum('actuator',2,-.255,.108,.069)
        trim('bicep seal',3,-.299,.104,.011)
        flush('arm'+tag)

        ball('elbow',4,(0.,0.,0.),.113)
        spindle('elbow hinge',3,s,0.,0.,0.,.069,.130)
        spindle('elbow screw',2,s,.127,0.,0.,.049,.012)
        drum('radius',3,-.21,.088,.165)
        drum('gauntlet',0,-.210,.140,.128,n=16)
        trim('elbow seal',2,-.126,.138,.013)
        trim('cuff metal',3,-.308,.132,.015)
        drum('cuff',2,-.342,.119,.04)
        trim('cuff LED',1,-.345,.120,.010)
        o('service recess',2,(0.,-.218,.134),(.054,.061,.012),.54)
        for j in range(2):
            o('readout',1 if j==0 else 3,(0.,-.194-.043*j,.146),(.034,.008,.006),.61,n=8,v=4)
        trim('cuff accent',7,-.276,.142,.014)
        if k==0 and s<0:
            flower(-.096,-.184,.132,.066)
        if k==1:
            for i in range(5):
                spindle('wrist terminal',7 if i==0 else 8,s,.129,-.143-.031*i,.045,.014,.017)
        if k==2 or k==3:
            for j in range(7):
                a=j*.39
                bead('wrist studs',8 if j%2 else 7,s*.14*sin(a),-.148,.14*cos(a),.019)
        flush('fore'+tag)

        ball('wrist',4,(0.,0.,0.),.090)
        o('palm',4,(0.,-.097,0.),(.137,.094,.084),.58,.67,n=13)
        o('hand guard',0,(0.,-.089,.042),(.134,.086,.055),.53,.67,n=13)
        o('knuckle bar',2,(0.,-.116,.093),(.085,.016,.009),.56,n=9,v=4)
        for j in (-1,0,1):
            o('knuckle stud',3,(j*.056,-.115,.101),(.010,.009,.006),.67,n=8,v=4)
        flush('palm'+tag)

        for group in ('index','digits','thumb'):
            multi = group=='digits'
            thumb = group=='thumb'
            for j in range(2 if multi else 1):
                x = (j-.5)*s*.081 if multi else 0.
                w = .049 if thumb else .039
                length = .146 if thumb else (.153+.018*j if multi else TIP)
                ball('digit pivot',4,(x,0.,0.),w+.006,n=8)
                o('finger base',3,(x,-length*.32,0.),(w,length*.28,w),.71,n=9,v=5)
                ball('flex joint',4,(x,-length*.601,0.),w*.88,n=8)
                o('finger cap',0 if not thumb else 2,(x,-length*.805,-.004),
                  (w,length*.195,w*1.04),.69,n=9,v=5)
                if group=='index':
                    o('pointer light',6,(x,-length*.89,.029),(.018,.017,.009),.84,n=8,v=4)
            flush(group+tag)
    return result

def _clips(k):
    """Sample local performance clips. Walk is in place for use on any path."""
    def demo(t):
        return _smooth(min(t/.25,(1.-t)/.29))
    def jump(t):
        u = max(0.,min(1.,(t-.25)/.51))
        # Compression, push-off, ballistic flight, landing and recovery.
        crouch = .91*sin(pi*t/.25)**2 if t<.25 else .72*sin(pi*(t-.76)/.24)**2 if t>.76 else 0.
        pose_air = sin(pi*u)
        return .80*4*u*(1.-u), dict(lift=pose_air,crouch=crouch,pitch=.093*crouch)
    yield 'Walk',1.,lambda t: (0.,dict(phase=t*2*pi,walk=1.))
    yield 'Point',2.5,lambda t: (0.,dict(reach=demo(t),yaw=.48*_smooth(min(t/.205,(1.-t)/.34)),
                                           pitch=.145*demo(t)))
    yield 'Jump',1.2,jump
    yield 'Wave',2.5,lambda t: (0.,dict(wave=demo(t),clock=t*2*pi/BREATH[k],
                                        yaw=.11*demo(t)*sin(2*pi*t)))

def _localized(poses):
    # Invert rigid transforms analytically. This produces a conventional
    # hierarchy of pivoted rigid meshes, portable without custom skin weights.
    rel = {}
    for bone,parent in PARENTS.items():
        m = poses[bone]
        if parent is None:
            rel[bone] = m
        else:
            p = poses[parent]
            rel[bone] = _xf(p[:3,:3].T @ (m[:3,3]-p[:3,3]),p[:3,:3].T @ m[:3,:3])
    return rel

def _write_glb(k, parts, dst, finishes=None):
    from scipy.spatial.transform import Rotation
    label = ROLES[k]
    legacy = _library('export_models')
    data = bytearray()
    views,access,nodes,meshes,materials,animations = [],[],[],[],[],[]
    def add(buf,target=None):
        view = dict(buffer=0,byteOffset=len(data),byteLength=len(buf))
        if target:
            view['target'] = target
        views.append(view)
        data.extend(buf)
        data.extend(bytes(-len(data)%4))
        return len(views)-1
    def attr(a,kind,bounds=False,target=None):
        idx = target==34963
        # 16-bit indices where possible, especially for the small joint parts.
        small = idx and a.max()<65535
        a = np.asarray(a,'<u2' if small else '<u4' if idx else '<f4')
        acc = dict(bufferView=add(a.tobytes(),target),
                   componentType=5123 if small else 5125 if idx else 5126,count=len(a),type=kind)
        if bounds:
            acc.update(min=np.atleast_1d(a.min(axis=0)).tolist(),max=np.atleast_1d(a.max(axis=0)).tolist())
        access.append(acc)
        return len(access)-1

    accent = [[.123,.85,.58],[.305,.382,.966],[1.,.488,.048],[.94,.34,.781]][k]
    base = [[.05,.27,.235],[.073,.082,.216],[.485,.112,.008],[.285,.091,.34]][k]
    detail = [[1.,.197,.243],[.99,.388,.103],[.98,.102,.041],[.94,.184,.463]][k]
    edging = [[1.,.669,.163],[.877,.952,1.],[1.,.89,.66],[1.,.672,.225]][k]
    for i,(name,tint,met,rough) in enumerate([
        ('shell',accent,.115,.32),('rim LED',accent,.115,.32),('trim',base,.38,.32),
        ('metal',[.48,.63,.79],.85,.22),('rubber',[.022,.027,.048],.37,.42),
        ('display',[.006,.012,.029],.07,.26),('beacon',[.12,1.,.81],.115,.32),('enamel',detail,.20,.31),('edging',edging,.51,.24)]):
        m = dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=tint+[1.],
                 metallicFactor=met,roughnessFactor=rough))
        if i in (1,6):
            m['emissiveFactor'] = tint
        if i==5:
            m.update(emissiveFactor=[1.,1.,1.],emissiveTexture={'index':0})
        materials.append(m)
    slots = dict(enumerate(range(len(materials))))
    for code,(name,tint) in (finishes or {}).items():
        slots[code] = len(materials)
        materials.append(dict(name=name, pbrMetallicRoughness=dict(
            baseColorFactor=list(tint)+[1.],metallicFactor=.08,roughnessFactor=.32)))
    bind = _localized(pose(k))
    order = {bone:i for i,bone in enumerate(PARENTS)}
    for bone in PARENTS:
        # One mesh per moving node. Pack all parts sharing the same finish
        # into a single primitive while retaining the original triangle count.
        prims = []
        for mat, slot in slots.items():
            pos,nor,idx = [],[],[]
            start = 0
            for b,name,m,v,n,f in parts:
                if b==bone and m==mat:
                    pos.append(v)
                    nor.append(n)
                    idx.append(f+start)
                    start += len(v)
            if not pos:
                continue
            v = np.concatenate(pos)
            attrs = dict(POSITION=attr(v,'VEC3',True,34962),
                         NORMAL=attr(np.concatenate(nor),'VEC3',False,34962))
            if mat==5:
                attrs['TEXCOORD_0'] = attr(v[:,:2]/[1.5,-1.125]+.5,'VEC2',False,34962)
            prims.append(dict(attributes=attrs,indices=attr(np.concatenate(idx).ravel(),'SCALAR',
                                                          False,34963),material=slot))
        m = bind[bone]
        node = dict(name=bone,mesh=len(meshes),translation=m[:3,3].tolist(),
                    rotation=Rotation.from_matrix(m[:3,:3]).as_quat().tolist())
        children = [order[n] for n,parent in PARENTS.items() if parent==bone]
        if children:
            node['children'] = children
        meshes.append(dict(name=label+' '+bone,primitives=prims))
        nodes.append(node)
    face = add(legacy.display(k,accent))
    for name,duration,sample in _clips(k):
        samplers,channels,frames = [],[],[]
        times = np.linspace(0.,duration,round(30*duration)+1)
        timeline = attr(times,'SCALAR',True)
        for t in times:
            altitude,kw = sample(t/duration)
            frame = _localized(pose(k,**kw))
            frame['hips'][1,3] += altitude
            frames.append(frame)
        for bone,node_id in order.items():
            frames_b = np.stack([frame[bone] for frame in frames])
            quat = Rotation.from_matrix(frames_b[:,:3,:3]).as_quat()
            for i in range(1,len(quat)):
                if quat[i] @ quat[i-1] < 0.:
                    quat[i] *= -1
            for path,values,kind in (('translation',frames_b[:,:3,3],'VEC3'),('rotation',quat,'VEC4')):
                if np.max(np.abs(values - nodes[node_id][path])) < 1.e-7:
                    continue
                channels.append(dict(sampler=len(samplers),target=dict(node=node_id,path=path)))
                samplers.append(dict(input=timeline,output=attr(values,kind),interpolation='LINEAR'))
        animations.append(dict(name=name,channels=channels,samplers=samplers))
    obj = dict(asset={'version':'2.0','generator':'Teamwork Film | Rigid character rig'},
               scene=0,scenes=[dict(name=label,nodes=[order['hips']])],
               nodes=nodes,meshes=meshes,accessors=access,bufferViews=views,
               buffers=[{'byteLength':len(data)}],materials=materials,animations=animations,
               images=[dict(bufferView=face,mimeType='image/png')],textures=[dict(source=0)])
    desc = json.dumps(obj,separators=(',',':')).encode()
    desc += b' '*(-len(desc)%4)
    pack = legacy.pack_u32
    glb = b'glTF'+pack(2,28+len(desc)+len(data))+pack(len(desc))+b'JSON'+desc+pack(len(data))+b'BIN\0'+data
    dst.write_bytes(glb)

def export():
    out = HERE.parent/'models'
    out.mkdir(parents=True,exist_ok=True)
    stats = []
    for k,name in enumerate(ROLES):
        low = build(k,1,1)
        parts = build(k)
        base = sum(len(f) for *_,f in low)
        production = sum(len(f) for *_,f in parts)
        assert production == base*8
        assert set(PARENTS)=={row[0] for row in parts}
        assert all(np.isfinite(v).all() and np.isfinite(n).all() and f.max()<len(v)
                   for _,_,_,v,n,f in parts)
        stats.append(dict(model=name,parts=len(parts),baseline=base,production=production,ratio=production/base))
        _write_glb(k,parts,out/(name+'.glb'))
        print(stats[-1])
    meta = dict(axes='Right handed, +Y up, +Z forward, suffixes refer to X sides',
                stride=STRIDE,step=STRIDE/2,headY=HEAD_Y,eyeY=HEAD_Y+.062,
                indexTip=[0.,-TIP,0.],parents=PARENTS,
                animations=[dict(name=n,duration=d,fps=30) for n,d,f in _clips(0)],
                materials=['shell','rim LED','trim','metal','rubber','display','beacon','enamel','edging'],
                models=stats)
    (out/'Rig.json').write_text(json.dumps(meta,indent=2)+'\n')

if __name__=='__main__':
    export()
