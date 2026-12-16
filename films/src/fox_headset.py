"""Episode 02 costume. The PM's headset is rigidly attached to the head bone."""
from pathlib import Path
import math, struct, json
import numpy as np
import rig

ROLE = 0
ROOT = Path('Episode-02')
FINISHES = {30: ('snow porcelain', (1.,.964,.933)),
            31: ('blush lining', (1.,.355,.405)),
            32: ('berry piping', (.56,.081,.142))}
RETIRED = {'ear','ear led','ear liner','ear inset','ear contacts'}

def cache():
    return ROOT/'work'/'lighting'/'0.ao'

def _curve(knots, steps):
    out=[]
    t = np.arange(steps)[:,None]/steps
    for j in range(0,len(knots)-1,3):
        a,b,c,d=np.asarray(knots[j:j+4])
        out.append((1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d)
    return np.vstack(out)

def accessory(U=4,V=2):
    g=rig._library('geometry')
    g.U,g.V,g.nodes=U,V,[]
    def orb(label,mat,p,r,a=.86,b=.8,rot=(),seg=15,v=8):
        g.orb(label,mat,p,r,a,b,turns=rot,seg=seg,v=v)
    def loop(label,mat,p,rad,h,rot=(),seg=26):
        g.ring(label,mat,p,rad,rad,h,1,turns=rot,seg=seg,v=6)
    def sweep(name,mat,knots,r,aspect=1.,width=9):
        spine = np.vstack([_curve(knots,8*V),knots[-1]])
        # Keep a constant U x V budget, including the two end caps.
        u=np.linspace(0.,len(spine)-1,len(spine)-1)
        spine=np.column_stack([np.interp(u,np.arange(len(spine)),a) for a in spine.T])
        # Parallel-transport a cross section along the headband or mic arm.
        tang=np.gradient(spine,axis=0)
        tang/=np.linalg.norm(tang,axis=-1,keepdims=True)
        up=np.array([0.,0.,1.]) if abs(tang[0,2])<.85 else np.array([1.,0.,0.])
        theta=np.arange(width*U)[:,None]*(2*math.pi/(width*U))
        rows=[]; normals=[]
        for p,f in zip(spine,tang):
            up=up-f*np.dot(f,up)
            up/=np.linalg.norm(up)
            side=np.cross(f,up)
            dis=np.cos(theta)*up
            dis2=np.sin(theta)*side
            rows.append(p+r*(aspect*dis+dis2))
            normals.append(dis/aspect+dis2)
        g.node(name,mat,np.array([spine[0]+0*rows[0],*rows,spine[-1]+0*rows[-1]]),
               np.array([normals[0],*normals,normals[-1]]),(0,0,0))
    # A swept, convex outer edge, a rounded tip and an inset curved inner edge.
    outline=_curve([(.262,.594),(.38,.489),(.776,.487),(.846,.636),
                    (.932,.818),(.900,1.107),(.858,1.248),
                    (.845,1.291),(.811,1.294),(.774,1.278),
                    (.595,1.203),(.346,.972),(.236,.734),
                    (.213,.683),(.220,.635),(.262,.594)],8*U)
    def insert(name,mat,s,scale,z,depth,n):
        xy=(outline-(.614,.827))*scale+(.614,.827)
        if s<0: xy=xy[::-1]
        u=np.linspace(-np.pi/2,np.pi/2,n*V+2)[:,None]
        rim=np.maximum(np.cos(u),0)**.53
        x=.614+rim*(xy[None,:,0]-.614)
        y=.827+rim*(xy[None,:,1]-.827)
        # The tips turn gently backwards. The rim rolls into the ear bowl.
        zz=z+depth*g.sc(np.sin(u),.63)-.245*(y-.827)**2-.082*(x-.614)
        p=np.stack([s*x,y,zz],axis=2)
        g.node(name,mat,p,None,(0.,0.,0.))
    sweep('padded crown',2,[(-.972,.172,-.027),(-.920,.718,-.02),(-.633,.766,-.02),(0,.766,-.02),
                      (.633,.766,-.02),(.920,.718,-.02),(.972,.172,-.027)],.082,1.45,16)
    sweep('snow arch',30,[(-.996,.184,.05),(-.946,.752,.05),(-.512,.818,.05),(0,.818,.05),
                      (.512,.818,.05),(.946,.752,.05),(.996,.184,.05)],.048,1.46,16)
    sweep('crown fillet',8,[(-.95,.19,.116),(-.92,.7,.119),(-.5,.787,.119),(0,.787,.119),
                      (.5,.787,.119),(.92,.7,.119),(.95,.19,.116)],.012)
    for s in [-1,1]:
        insert('fox ear shell',30,s,1.,.019,.244,18)
        insert('gold well',8,s,.778,.225,.052,9)
        insert('inner piping',32,s,.740,.249,.044,9)
        insert('blush ear bowl',31,s,.673,.270,.039,13)
        # Three sculpted tufts nest in the lower edge of the lined cup.
        for j,(x,y,a,h,w) in enumerate([(.480,.696,30,.116,.055),
                    (.586,.735,-13,.145,.067),(.689,.735,-44,.120,.055)]):
            orb('white ear tuft',30,(s*x,y,.321), (w,h,.045),.97,.83,[(2,s*a)],18,10)
        for x,y,d in [(.704,.986,.024),(.754,1.04,.011)]:
            orb('ear glint',30,(s*x,y,.290), (d,d*1.45,.010),1.,1.,[(2,-s*24)],12,6)
        spin=[(1,90*s)]
        def cup(label,mat,x,r,h,roundness=.54):
            orb(label,mat,(s*x,.01,.004),(r,r,h),1.,roundness,spin,28,12)
        cup('ear cushion',2,.892,.336,.132)
        cup('foam piping',4,.951,.329,.075)
        cup('ceramic ear cup',30,1.019,.321,.128)
        cup('inset pearlescent disc',0,1.137,.234,.026)
        cup('badge backing',30,1.16,.178,.019)
        for x,rad,thick,mat in [(.968,.329,.014,8),(1.048,.32,.010,1),
                                  (1.141,.245,.015,8),(1.163,.186,.009,1)]:
            loop('ear cup trim',mat,(s*x,.01,.004),rad,thick,spin)
        # Raised paw insignia readable in profile, with a warm gold rim.
        for yy,zz,a,rad in [(-.042,0.,0,.072),(.026,-.099,-32,.029),
                              (.090,-.042,-15,.032),(.090,.042,15,.032),(.026,.099,32,.029)]:
            for m,offset,sz in [(8,1.181,1.1),(31,1.189,.94)]:
                orb('paw print',m,(s*offset,.01+yy,.004+zz),
                    (.012,rad*(1.23 if a else .79)*sz,rad*(1 if a else 1.18)*sz),.89,.95,[(0,a)],11,6)
        for j in range(3):
            orb('headset tally',1 if j==1 else 8,(s*1.017,.046*j,.326),
                (.03,.009,.008),.55,.6,[(0,-7*j)],10,4)
        orb('headband socket',30,(s*.937,.318,.004),(.082,.133,.130),.54,.65,[(2,-s*12)])
        orb('hinge',8,(s*.957,.349,.133),(.043,.045,.020),1.,.57)
    # Right earpiece sweeps forward and then inward to the cheek.
    orb('mic pivot',2,(1.014,-.133,.301),(.096,.096,.058),1.,.58,seg=22)
    loop('pivot collar',8,(1.014,-.133,.35),.064,.011)
    orb('pivot jewel',1,(1.014,-.133,.356),(.037,.037,.019),1.)
    path=[(1.007,-.151,.326),(.993,-.307,.506),(.861,-.401,.687),(.704,-.39,.747),
          (.630,-.389,.774),(.57,-.357,.797),(.469,-.35,.794)]
    sweep('gooseneck',2,path,.033,1.,14)
    sweep('gold inlay',8,[(x,y+.006,z+.027) for x,y,z in path],.011,1.,10)
    orb('capsule',30,(.483,-.351,.798),(.128,.071,.074),.71,.7,[(2,-8)],23,12)
    orb('mic grille',2,(.463,-.347,.866),(.078,.044,.014),.68,.58,[(2,-8)],19,9)
    for j in range(-2,3):
        orb('grille rib',8,(.464+j*.022,-.347-j*.003,.88),(.005,.026-.003*abs(j),.005),.69,.7,[(2,-8)],8,5)
    orb('talk light',1,(.565,-.363,.854),(.014,.014,.011),1.,1.)
    return [('head',*row) for row in g.nodes]

def build(U=4,V=2):
    return [p for p in rig.build(0,U,V) if p[1] not in RETIRED]+accessory(U,V)

def export():
    from lighting import shape
    parts=build()
    dst=ROOT/'Models'
    dst.mkdir(exist_ok=True)
    def count(rows):return sum(len(f) for *_,f in rows)
    stats=dict(original=count(rig.build(0)),headset=count(accessory()),
               production=count(parts),baseline=count(build(1,1)))
    stats['net_added']=stats['production']-stats['original']
    print(stats,flush=True)
    (dst/'PM-Fox.json').write_text(json.dumps(stats,indent=2)+'\n')
    rig._write_glb(0,parts,dst/'PM-Fox.glb',FINISHES)
    cache().parent.mkdir(parents=True,exist_ok=True)
    p,no,f=shape(0,parts)
    cache().with_suffix('.mesh').write_bytes(struct.pack('<II',len(p),len(f))+p.tobytes()+no.tobytes()+f.tobytes())

if __name__=='__main__':
    export()
