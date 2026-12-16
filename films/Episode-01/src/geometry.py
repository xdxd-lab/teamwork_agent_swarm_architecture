"""Parametric shapes and indexed triangle meshes for the four modular heads and the event carrier.
Base tessellation (1,1); film tessellation around profile x4, along profile x2."""
from pathlib import Path
import numpy as np, math,struct,json,itertools
pi=np.pi
def sc(u,k):return np.sign(u)*np.abs(u)**k
def rot(axis,ang):
 m=np.eye(3)
 a=(axis+1)%3;b=(axis+2)%3
 v=ang*pi/180;sn=np.sin(v);cs=np.cos(v)
 m[a,a]=m[b,b]=cs;m[b,a]=sn;m[a,b]=-sn
 return m
def node(name,mat,p,n,pos,turns=(),closed=False):
 # Each parametric segment either joins its two poles, or loops on both axes.
 m,d,_=p.shape
 if n is None:
  su=np.roll(p,-1,1)-np.roll(p,1,1)
  sv=np.roll(p,-1,0)-np.roll(p,1,0) if closed else np.gradient(p,axis=0)
  n=np.cross(su,sv)
 if not closed:
  n[0]=[0,0,-1];n[-1]=[0,0,1]
 n/=np.maximum(1.e-20,np.linalg.norm(n,axis=2,keepdims=True))
 for ax,v in turns:
  r=rot(ax,v).T;p=p@r;n=n@r
 p+=np.array(pos)
 gr=np.arange(m*d).reshape(m,d)
 if not closed:
  gr[0,:]=0;gr[-1,:]=(m-1)*d
 a=gr if closed else gr[:-1]; b=np.roll(a,-1,1); c=np.roll(gr,-1,0) if closed else gr[1:];g=np.roll(c,-1,1)
 f=np.stack((a,b,g,a,g,c),axis=2).reshape(-1,3)
 f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])]
 used,rev=np.unique(f.reshape(-1),return_inverse=True)
 f=rev.reshape(-1,3);p=p.reshape(-1,3)[used];n=n.reshape(-1,3)[used]
 assert np.isfinite(n).all() and np.isfinite(p).all()
 nodes.append((name,mat,np.array(p,'<f4'),np.array(n,'<f4'),np.array(f,'<u4')))
def orb(name,mat,pos,size,exp=.6,e2=None,turns=(),seg=24,v=14):
 if e2 is None:e2=exp
 u=(np.arange(seg*U)+.0)[None,:]*2*pi/(seg*U)
 w=np.linspace(-pi/2,pi/2,v*V+2)[:,None]
 ux=np.cos(u);uy=np.sin(u);vw=np.cos(w);vz=np.sin(w)
 def gen(k,l):
  return np.stack(np.broadcast_arrays(sc(ux,k)*sc(vw,l),sc(uy,k)*sc(vw,l),sc(vz,l)),axis=-1)
 p=gen(exp,e2)*size;n=gen(2-exp,2-e2)/size
 node(name,mat,p,n,pos,turns)
def ring(name,mat,pos,sx,sy,r,exp=1,turns=(),seg=28,v=8):
 u=np.arange(seg*U)[None,:]*2*pi/(seg*U);w=np.arange(v*V)[:,None]*2*pi/(v*V)
 dx,dy=np.cos(u),np.sin(u);xx=sc(dx,2-exp)/sx;yy=sc(dy,2-exp)/sy;ll=np.hypot(xx,yy)
 n=np.stack(np.broadcast_arrays(xx/ll*np.cos(w),yy/ll*np.cos(w),np.sin(w)),axis=-1)
 p=n*r;p[:,:,0]+=sc(dx,exp)*sx;p[:,:,1]+=sc(dy,exp)*sy
 node(name,mat,p,n,pos,turns,True)
def ear(name,mat,pos,size,sign,rad=.25):
 pp=np.array([[-.6,-.52],[.60,-.52],[.45,.7]],float)
 if sign<0:pp[:,0]*=-1;pp=pp[::-1]
 samples=[]
 for i,b in enumerate(pp):
  a=pp[i-1];c=pp[(i+1)%3];l=b*(1-rad)+a*rad;rr=b*(1-rad)+c*rad
  for f in np.arange(6*U)/(6*U):samples.append(l*(1-f)**2+2*b*f*(1-f)+rr*f*f)
  rr2=c*(1-rad)+b*rad
  for f in np.arange(4*U)/(4*U):samples.append(rr*(1-f)+rr2*f)
 w=np.linspace(-pi/2,pi/2,12*V+2)[:,None]
 p=np.zeros((len(w),len(samples),3))
 p[:,:,:2]=np.array(samples)[None,:,:]*sc(np.cos(w),.40)[:,:,None]
 p[:,:,2]=sc(np.sin(w),.40)
 node(name,mat,p*size,None,pos)
def make(k):
 global nodes
 nodes=[]
 if k==4:
  # Three laminate layers, a recessed optical package and 32 folded contacts.
  for z,m,w,d in [(-.18,2,.85,.102),(-.055,3,.865,.052),(.022,4,.87,.053),(.10,0,.83,.065),(.155,2,.695,.086),(.222,4,.604,.07)]:
   orb('ceramic layer',m,(0,0,z),(w,w,d),.26,.48,seg=40,v=15)
  for z,m,w,r in [(.177,3,.74,.018),(.235,1,.634,.019),(.279,3,.548,.013),(-.252,3,.654,.024)]:
   ring('laser seal',m,(0,0,z),w,w,r,.28,seg=44,v=8)
  for j in range(4):
   for l in range(8):
    a=(l-3.5)*.171
    for z,w,h in [(-.11,.93,.142),(.02,.89,.08)]:
     xy=rot(2,j*90)@np.array([a,w,z])
     orb('plated contact',3,tuple(xy),(.05,h,.048),.35,.44,turns=[(2,90*j)],seg=12,v=6)
    xy=rot(2,j*90)@np.array([a,.963,-.04])
    orb('pin shoulder',3,tuple(xy),(.05,.044,.094),.39,.42,turns=[(2,90*j)],seg=12,v=6)
   xy=rot(2,j*90)@np.array([.651,.651,.148])
   orb('beacon',6,tuple(xy),(.039,.039,.02),1,seg=16,v=8)
  for side in [-1,1]:
   for i,h in enumerate([.082,.195,.337,.14,.087]):
    orb('waveform',6,((i-2)*.159,0,side*.295),(.041,h,.035),.63,.68,seg=18,v=12)
  return
 # shell, pressure seam, bayonet ring, optical laminations
 ex=.55 if k in (0,3) else .40
 orb('shell',0,(0,0,-.09),(.875,.705,.69),ex,.66,seg=40,v=24)
 ring('joint',4,(0,0,-.12),.875,.705,.014,ex,seg=44)
 ring('rear chrome',3,(0,0,-.16),.873,.703,.013,ex,seg=44)
 orb('back',2,(0,0,-.57),(.735,.56,.28),ex,.55,seg=28,v=16)
 ring('gasket',4,(0,0,.385),.767,.591,.024,ex,seg=36)
 orb('recess',4,(0,0,.412),(.807,.606,.2),ex,.64,seg=36,v=20)
 ring('titanium bezel',3,(0,0,.516),.764,.568,.029,ex,seg=40)
 ring('crystal rim',1,(0,0,.539),.731,.537,.012,ex,seg=40)
 orb('arc glass',5,(0,0,.478),(.746,.546,.214),ex,.65,seg=48,v=24)
 for s in (-1,1):
  orb('fastener',3,(s*.573,-.542,.47),(.032,.032,.021),.86,seg=12,v=6)
  orb('slot',4,(s*.573,-.542,.489),(.021,.005,.004),.53,turns=[(2,s*45)],seg=10,v=4)
  for y in [-.23,0,.23]:
   # Small recessed rivets on the temple rail.
   xx=.877-.021*(abs(y)/.23)**3 if ex>.5 else .873
   ring('service collar',3,(s*xx,y,-.043),.033,.033,.009,turns=[(1,90*s)],seg=18,v=8)
   orb('service bolt',4,(s*(xx+.003),y,-.043),(.025,.025,.012),.9,turns=[(1,90*s)],seg=12,v=7)
  if k==0:
   ear('ear',0,(s*.50,.74,-.023),(.61,.68,.23),s,.19)
   ear('ear liner',4,(s*.514,.745,.174),(.443,.504,.092),s,.25)
   ear('ear inset',2,(s*.53,.756,.25),(.36,.386,.047),s,.29)
   ear('ear led',1,(s*.555,.784,.287),(.16,.199,.016),s,.26)
   for j in range(3):
    orb('cooling',4,(s*.864,(j-1)*.102,-.245),(.011,.022,.081),.63,seg=10,v=5)
  if k==1:
   # layered earpieces
   for name,mat,off,r,thick in [('pad',4,.84,.378,.14),('axis',3,.949,.317,.104),('headset',0,1.006,.309,.093),('cap',2,1.093,.249,.025),('disc',4,1.122,.147,.014)]:
    orb(name,mat,(s*off,.005,.002),(r,r,thick),1,.43,turns=[(1,90*s)],seg=24,v=10)
   for b in range(16):
    ang=pi*b/8
    orb('encoder tick',3 if b%4 else 1,(s*1.116,.005+.193*np.cos(ang),.002+.193*np.sin(ang)),(.007,.022,.008),.55,turns=[(0,ang*180/pi)],seg=12,v=6)
   ring('headset light',1,(s*1.137,.005,.002),.12,.12,.015,turns=[(1,90*s)],seg=20)
   for j in range(5):
    a=(j-2)*.21
    orb('vents',4,(s*.997,.334*np.sin(a),.306*np.cos(a)),(.046,.011,.009),.7,turns=[(0,-a*180/pi)],seg=10,v=5)
   orb('yoke',3,(s*.861,.39,-.01),(.074,.074,.285),1,.43,turns=[(0,90),(2,19*s)],seg=14,v=8)
  if k==2:
   orb('engine',2,(s*.84,.00,-.06),(.176,.31,.235),.38,.46,turns=[(0,-19)],seg=20,v=12)
   for b in range(7):
    orb('power bar',1 if b<4 else 4,(s*.92,.295,-.146+b*.032),(.045,.01,.009),.77,turns=[(0,-19)],seg=12,v=6)
   for j in range(3):
    y=.2-j*.156
    orb('fin',0,(s*.926,y,-.08),(.164,.059,.375),.38,.66,turns=[(0,17),(1,-s*11)],seg=16,v=8)
    orb('fin tip',1,(s*.929,y-.094,.279),(.089,.015,.018),.7,seg=10,v=5)
  if k==3:
   for b in range(9):
    phi=(b-4)*.153
    orb('focus mark',3 if b%4 else 1,(s*(.295+.256*np.cos(phi)),.048+.256*np.sin(phi),.675),(.017,.006,.012),.72,turns=[(2,s*phi*180/pi)],seg=12,v=6)
   ring('optic',3,(s*.295,.048,.692),.259,.249,.026,1,[(1,s*9)],seg=28)
   ring('optic light',1,(s*.295,.048,.696),.23,.222,.007,1,[(1,s*9)],seg=22)
   orb('antenna',3,(s*.43,.748,-.077),(.033,.033,.227),1,.45,turns=[(0,90),(2,-20*s)],seg=14,v=8)
   orb('receiver',0,(s*.502,.956,-.082),(.104,.104,.104),1,seg=18,v=10)
   ring('receiver seam',1,(s*.502,.956,-.082),.102,.102,.008,turns=[(0,90)],seg=14)
 if k==1:
  ring('headband',2,(0,.052,-.056),.898,.734,.062,.73,seg=36)
  orb('aerial',3,(0,.85,-.036),(.03,.03,.159),1,.42,turns=[(0,90)],seg=15,v=7)
  orb('transmitter',6,(0,1.03,-.036),(.108,.108,.108),1,seg=18,v=10)
 if k==2:
  orb('crest',2,(0,.70,-.014),(.272,.052,.202),.44,seg=18,v=10)
  for j in range(3):
   orb('plume',0,((j-1)*.157,.784+(.05 if j==1 else 0),-.056),(.052,.133,.175),.47,turns=[(0,-23)],seg=16,v=8)
 if k==3:
  orb('bridge',3,(0,.052,.724),(.056,.026,.026),.7,seg=14,v=7)
  orb('optic stem',3,(.548,-.223,.66),(.027,.027,.128),1,.47,turns=[(0,90),(2,43)],seg=14,v=8)
 for i in range(3):
  orb('indicator',[3,1,3][i],((i-1)*.088,-.64,.396),(.025,.013,.016),.9,seg=12,v=6)
def save(k):
 f=[];pos=[];nor=[];mo=[];l=0
 for nm,ma,p,n,idx in nodes:
  pos.append(p);nor.append(n);f.append(idx+l);mo.extend([ma]*len(idx));l+=len(p)
 p=np.vstack(pos).astype('<f4');n=np.vstack(nor).astype('<f4');idx=np.vstack(f).astype('<u4')
 dst=Path(f'work/meshes/{k}.bin');dst.write_bytes(struct.pack('<II',len(p),len(idx))+p.tobytes()+n.tobytes()+idx.tobytes()+np.array(mo,'<u4').tobytes())
def metrics(k):
 count=sum(len(f) for _,_,p,n,f in nodes)
 return count
def build_event():
 global U,V
 U,V=1,1;make(4);base=metrics(4)
 U,V=4,2;make(4);production=metrics(4);save(4)
 assert production==8*base
 return dict(model="Event",parts=len(nodes),baseline=base,production=production,ratio=production/base)
