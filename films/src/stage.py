"""World, cameras, character transforms, and physical data-centre scenery.
The camera is Y-up. The floor is Y=0. The booth at the far end is at z=-26."""
from pathlib import Path
import math, struct, json, ctypes, sys, time, os
import numpy as np
from math import pi, sin, cos
from ctypes import CDLL,c_int,c_void_p
def arr(x):return np.array(x,dtype=float)
def unit(x):return x/max(1.e-8,np.linalg.norm(x))
def T(x=0,y=0,z=0):
 m=np.eye(4);m[:3,3]=[x,y,z];return m
def S(x,y=None,z=None):
 return np.diag([x,y if y!=None else x,z if z!=None else x,1.])
def R(a,v):
 m=np.eye(4);i=(a+1)%3;j=(i+1)%3;m[i,i]=m[j,j]=cos(v);m[i,j]=-sin(v);m[j,i]=sin(v);return m
def Rx(x):return R(0,x)
def Ry(x):return R(1,x)
def Rz(x):return R(2,x)
def apply(m,p):return m[:3,:3]@arr(p)+m[:3,3]
def clamp(x):return max(0.,min(x,1.))
def ease(x):x=clamp(x);return x*x*(3-2*x)
def e(t,a,b):return ease((t-a)/(b-a))
def camera(eye,tar,roll=0):
 z=unit(eye-tar);x=unit(np.cross([0.,1.,0.],z));y=np.cross(z,x)
 v=np.eye(4);v[:3,:3]=np.stack([x,y,z])
 return Rz(roll)@v@T(*(-eye))
def proj(fov,aspect):
 r=math.tan(fov*pi/360);far=160;near=.08
 return arr([[1/(r*aspect),0,0,0],[0,1/r,0,0],[0,0,far/(near-far),far*near/(near-far)],[0,0,-1,0]])
def ortho(width):
 return arr([[2/width,0,0,0],[0,2/width,0,0],[0,0,-1/70,0],[0,0,0,1]])
def box(rounding=0.):
 # Six folded UV domains, with normals extended around a small bevel.
 l=[];ns=[];idx=[]
 for a in [2,0,1]:
  for sign in (1,-1):
   u=(a+1)%3;v=(a+2)%3
   r=rounding
   s=[-.5,.5] if not r else [-.5,-.5+r*.29,-.5+r,.5-r,.5-.29*r,.5]
   b=len(l);N=len(s)
   for i,x in enumerate(s):
    for j,y in enumerate(s):
     p=np.zeros(3);p[a]=.5*sign;p[u]=x;p[v]=y
     n=np.zeros(3);n[a]=sign
     if r:
      q=np.clip(p,-.5+r,.5-r);n=unit(p-q);p=q+r*n
     l.append(p);ns.append(n)
     if i+1<N and j+1<N:
      d=b+i*N+j
      idx.extend([d,d+N,d+1,d+1,d+N,d+N+1])
 return [(0,'box',-1,arr(l),arr(ns),np.array(idx))]
def cable(points,r,n=12):
 p=arr(points);v=[];nn=[];f=[]
 across=arr([.0,1.,0])
 for j,b in enumerate(p):
  tang=unit(p[min(j+1,len(p)-1)]-p[max(0,j-1)])
  if abs(np.dot(tang,across))>.98:across=arr([1,0,0])
  left=unit(np.cross(tang,across));across=np.cross(left,tang)
  for i in range(n):
   u=i/n*2*pi
   normal=across*cos(u)+left*sin(u)
   v.append(b+r*normal);nn.append(normal)
   if j>0:
    x=j*n+i;y=j*n+(i+1)%n
    f.extend([x,y,x-n,y,y-n,x-n])
 return [(0,'wire',-1,arr(v),arr(nn),np.array(f))]
def readchip(k):
 b=Path(f'work/meshes/{k}.bin').read_bytes()
 nv,nf=struct.unpack_from('<II',b)
 p=np.frombuffer(b,dtype='<f4',offset=8,count=nv*3).reshape(-1,3)
 n=np.frombuffer(b,dtype='<f4',offset=8+nv*12,count=nv*3).reshape(-1,3)
 f=np.frombuffer(b,dtype='<u4',offset=8+nv*24,count=nf*3).reshape(-1,3)
 ma=np.frombuffer(b,dtype='<u4',offset=8+nv*24+nf*12,count=nf)
 mats=np.zeros(nv);mats[f.ravel()]=np.repeat(ma,3)
 return [('head','display',mats,p,n,f)]
colors=[(.094,.83,.58),(.276,.35,.995),(1.,.483,.042),(.94,.29,.75),(.1,.75,.94)]
class Scene:
 def __init__(self,w,h,samples=2,withrig=True,costume=None):
  self.width=w;self.height=h
  self.lib=CDLL('work/Aisle.dylib')
  self.lib.prepare.argtypes=[c_int,c_int,c_int,c_void_p,c_int,c_void_p,c_int]
  self.lib.frame.argtypes=[c_void_p,c_int,c_void_p,c_int,c_void_p,c_int,c_void_p]
  self.verts=[];self.faces=[];self.idx={};self.no=0;self.fo=0
  self.mesh('box',box());self.mesh('bev',box(.075))
  self.rig=None
  if withrig and Path('src/rig.py').exists():
   import rig
   self.rig=rig
  self.bones=[]
  for k in range(5):
   dressed=costume is not None and self.rig and k==costume.ROLE
   v=costume.build() if dressed else (readchip(k) if not self.rig or k==4 else self.rig.build(k))
   names=list(dict.fromkeys(a[0] for a in v));self.bones.append(names)
   cache=costume.cache() if dressed else Path(f'work/lighting/{k}.ao')
   amb=np.fromfile(cache,dtype='<f4') if cache.is_file() else None
   al={}
   if amb is not None:
    start=0
    for group in v:
     enough=len(group[3]);al[id(group[3])]=amb[start:start+enough];start+=enough
    assert start==len(amb)
   for bone in names:self.mesh((k,bone),[a for a in v if a[0]==bone],al)
  self.env={}
  self.instances=self.env
  self.room()
  import cabinets
  self.fittings=cabinets
  cabinets.prepare(self)
  vertices=np.ascontiguousarray(np.vstack(self.verts),dtype='f4')
  faces=np.ascontiguousarray(np.concatenate(self.faces),dtype='u4')
  print('Unique model + set mesh',len(faces)//3,'triangles,',len(vertices),'vertices',len(self.idx),'groups',flush=True)
  if self.lib.prepare(w,h,samples,vertices.ctypes.data,vertices.nbytes,faces.ctypes.data,faces.nbytes):raise RuntimeError('Metal initialization')
  del self.verts,self.faces
  self.canvas=np.empty((h,w,4),np.uint8)
 def mesh(self,key,group,al=None):
  start=self.fo
  for bone,nm,mat,xyz,ns,f in group:
   f=np.asarray(f).ravel()
   self.verts.append(np.column_stack([xyz,ns,np.broadcast_to(mat,(len(xyz),)),al[id(xyz)] if al else np.ones(len(xyz))]).astype('f4'))
   self.faces.append(np.uint32(f+self.no))
   self.fo+=len(f);self.no+=len(xyz)
  self.idx[key]=(start,self.fo-start)
 def add(self,key,m,mat,col,level=1.,role=0,mode=0,seed=0.,extra=(1,1,0,0),flags=0):
  self.instances.setdefault((key,flags),[]).append((*m.T.flatten(),mat,role,mode,seed,*col,level,*extra))
 def room(self):
  dark=(.013,.024,.044);navy=(.037,.071,.121);trim=(.11,.177,.25)
  black=(.004,.011,.024);steel=(.237,.31,.38);cyan=(.05,.68,.95);blue=(.079,.32,.76);amber=(1.,.47,.13)
  def b(x,y,z,l,h,d,col=navy,mat=9,level=1.,ry=0,soft=False,seed=0.,gloss=.52,flags=0):
   self.add('bev' if soft else 'box',T(x,y,z)@Ry(ry)@S(l,h,d),mat,col,level,seed=seed,extra=(gloss,0,0,0),flags=flags or (0x200000 if mat>=9 else 0))
  def wire(name,pts,r,col,mat=9,l=1.):
   self.mesh(name,cable(pts,r));self.add(name,np.eye(4),mat,col,l,flags=0x200000)
  # A polished raised aisle in a tall, contiguous room.
  b(0,-.064,0,25,.128,76,navy,10,flags=0x100000)
  b(0,7.83,0,19,.36,73,dark)
  for sign in [-1,1]:
   for x,h,r,col in [(1.97,7.14,.06,steel),(2.75,7.34,.095,navy),(3.63,6.96,.079,steel),(4.16,7.12,.045,cyan),(4.27,7.14,.067,trim),(4.52,7.18,.045,blue)]:
    wire(f'pipe{sign}x{x}',[(x*sign,h,-31),(x*sign,h,31)],r,col,11 if col==cyan else 9,.86)
   b(sign*6.8,3.8,0,.12,7.9,68,black)
   for j in range(-11,12):
    z=j*2.52; x=sign*5.87
    b(x,3.14,z,1.75,6.28,2.447,dark,soft=True,gloss=.8)
    b(sign*4.976,3.29,z,.132,5.73,2.275,black,soft=True)
    # Transform the local XY texture domain to face the aisle.
    b(sign*4.9,3.22,z,1.999,5.24,.045,(.028,.056,.088),12,1,-sign*pi/2,seed=j*1.078+9*sign,gloss=.36)
    for s in (-1,1):
     b(sign*4.841,3.25,z+s*1.102,.127,5.79,.123,trim,soft=True,gloss=.74)
     b(sign*4.758,3.83,z+s*1.08,.027,3.82,.027,blue,13,1,seed=j+s)
     b(sign*4.75,5.827,z+s*1.08,.024,.179,.024,cyan,11,1.9)
    for i in range(18):
     y=.6+i*.30824
     b(sign*4.841,y,z,.078,.025,2.05,navy,gloss=.42)
     if i<17:
      b(sign*4.774,y+.133,z-sign*.773,.084,.156,.092,steel if i%4==0 else trim,gloss=.61)
      b(sign*4.792,y+.125,z+sign*.924,.04,.115,.047,cyan if i%6 else amber,11,.18+(i*3+j*7)%9*.108)
    b(sign*4.83,.364,z,.17,.325,2.21,trim)
    b(sign*4.73,.43,z,.065,.043,1.76,cyan,11,1.56)
    b(sign*4.82,6.079,z,.162,.32,2.24,trim)
    b(sign*4.706,6.092,z,.033,.072,1.55,cyan if j%3 else amber,11,.85)
    b(sign*4.645,.118,z,.42,.226,2.43,dark)
    b(sign*4.427,.163,z,.062,.052,2.264,blue,13,seed=j)
   # bundled overhead optical leads draped with different slack
   for j in range(-5,6):
    z0=5.04*j
    for g in range(4):
     pts=[(sign*(3.15+g*.14+.095*sin(s*pi)),7.24-(.36+.126*g)*sin(pi*s),z0-2.52+5.04*s) for s in np.linspace(0,1,25)]
     wire(f'bundle{sign}n{j}_{g}',pts,.048,[trim,black,blue,navy][g])
  for j in range(-6,7):
   z=5.04*j+2.52
   b(0,7.426,z,12,.42,.28,trim)
   for s in (-1,1):
    b(s*4.67,3.32,z,.405,6.63,.26,navy,soft=True)
    b(s*4.45,3.65,z,.09,4.81,.101,steel)
    b(s*4.37,4.54,z,.055,2.14,.089,cyan,11,1.1)
    b(s*1.334,7.065,z,1.077,.27,4.93,trim,soft=True)
    b(s*1.334,6.922,z,.84,.039,4.51,(.47,.83,1.),11,2.44)
    b(s*2.342,7.113,z,.119,.14,4.844,blue,11,.77)
    b(s*3.95,6.48,z,.28,.26,.37,steel)
    for side in (-1,1):
     b(s*3.167,.006,z+side*.16,.316,.008,.044,(.31,.49,.54))
    # suspended structural corners
    self.add('bev',T(s*4.049,6.48,z)@Rz(-s*.72)@S(.29,1.91,.44),9,trim,flags=0x200000)
   b(0,7.308,z,1.34,.215,4.93,black)
   for h in range(9):b(0,7.18,z-2.1+h*.53,1.26,.105,.084,navy)
   b(0,7.09,z,1.21,.141,.27,cyan,11,1.45)
  # Rack-mounted telemetry nodes, rotary coolers, short optical bridges.
  for s in (-1,1):
   for j in range(-10,11):
    z=j*2.52
    col=[(.035,.73,.83),(.46,.63,1.),(.08,.78,.48),(.98,.41,.108)][(j//3+7)%4]
    if (j+s)%3==1:
     for off in (-.453,.453):
      for y in (1.02,1.88):
       b(s*4.725,y,z+off,.8,.81,.055,dark,16,.69,-s*pi/2,soft=True,seed=j*.66+y+off)
     y=4.94
     b(s*4.693,y,z,1.76,.78,.062,(.077,.12,.2),9,1,-s*pi/2,soft=True)
     b(s*4.62,y,z,1.58,.63,.044,col,17,1,-s*pi/2,seed=j+14)
    # Data port, with a recessed light slot and an asymmetric latch.
    for y in (2.65,3.87):
     b(s*4.74,y,z,.16,.303,1.76,black,soft=True)
     for slot in range(8):
      pos=z+(.207*slot-.727)
      b(s*4.617,y,pos,.098,.156,.149,trim,soft=True)
      b(s*4.554,y,pos,.045,.066,.087,col,11,(slot*1.71+j)%1.13)
    if j%2==1:
     b(s*4.551,5.52,z,1.74,.294,.169,navy,9,1,-s*pi/2,soft=True)
     b(s*4.442,5.52,z,1.56,.235,.038,col,18,1,-s*pi/2,seed=15+j)
  # End doors and the transfer gate
  for s in [-1,1]:
   z=27.68*s
   b(0,3.88,z,15,8.1,1.2,navy)
   for j in range(3):
    b(0,3.07,z-s*(.52+j*.24),6.3-j*.65,6.11-j*.45,.29,[trim,dark,navy][j],soft=True)
   b(0,2.7,z-s*1.21,.046,5.0,.063,cyan,11,1)
   for k in (-1,1):
    b(k*2.6,3.04,z-s*1.16,.079,5.18,.142,cyan,11,2.3)
    b(k*1.76,2.85,z-s*1.32,.251,3.31,.114,dark)
   b(0,5.55,z-s*1.21,5.21,.099,.141,cyan,11,2.4)
 def start(self,t,eye,look,fov=41.,roll=0.,focus=None,dof=.96,alert=(1.,1.,1.,0.)):
  self.clock=t;self.eye=arr(eye);self.tar=arr(look);self.focus=np.linalg.norm(self.eye-self.tar) if focus==None else focus
  self.dof=dof;self.alert=alert
  self.view=camera(self.eye,self.tar,roll)
  self.proj=proj(fov,self.width/self.height)
  self.vp=self.proj@self.view
  c=self.tar.copy();c[1]=1.64
  self.light=ortho(15)@camera(c+unit(arr([-.56,1,.48]))*19,c)
  self.feet=[[0,0,1,0]]*8;self.halo=[[0,0,1,0]]*4;self.instances=self.fittings.select(self);self.anchors={}
 def project(self,p):
  q=self.vp@np.array([*p,1]);u=q[3];q=q/max(.0001,u)
  return np.array([(q[0]+1)*960,(1-q[1])*540])
 def actor(self,k,x,y,z,turn=0.,scale=1.,phase=0.,walk=0.,yaw=0.,pitch=0.,reach=0.,lift=0.,crouch=0.,wave=0.,mode=0,look=0.,lip=0.,blink=None,halo=0.,haloR=1.04,tilt=0.):
  t=self.clock
  if self.rig:
   pose=self.rig.pose(k,phase=phase,walk=walk,yaw=yaw,pitch=pitch,reach=reach,lift=lift,clock=t,crouch=crouch,wave=wave)
  else:pose={'head':T(0,2.39,0)@Ry(yaw)@Rx(pitch)}
  base=T(x,y,z)@Ry(turn)@Rz(tilt)@S(scale)
  world={bone:base@transform for bone,transform in pose.items()}
  if blink==None:blink=ease(abs(((t+k*1.61+.07)%3.64)-1.31)/.113)
  for name in self.bones[k]:
   self.add((k,name),world[name],0,colors[k],role=k,mode=mode,seed=reach,extra=(look,blink,lip,0))
  for j,side in enumerate(['+','-']):
   f=world.get('foot'+side,base);p=apply(f,(0.,0.,.0))
   self.feet[k*2+j]=[p[0],p[2],scale*scale,1.-.91*e(p[1]/scale,.27,1.27)]
  self.halo[k]=[x,z,haloR*scale,halo]
  self.anchors[k]={name:apply(m,[0,0,0]) for name,m in world.items()}
  self.anchors[k]['root']=arr([x,y,z])
  for side in ['+','-']:self.anchors[k]['tip'+side]=apply(world.get('index'+side,base),[0,-.205,0])
  return self.anchors[k]
 def chip(self,p,size,yaw=0.,pitch=.2,roll=0.,role=4):
  if size<.002:return
  self.add((4,'head'),T(*p)@Ry(yaw)@Rx(pitch)@Rz(roll)@S(size),0,colors[role],role=4)
 def shoot(self):
  buf=np.array([*self.vp.T.flatten(),*self.light.T.flatten(),*self.eye,self.clock,self.width,self.height,self.focus,self.dof,*self.alert,*np.array(self.feet).ravel(),*np.array(self.halo).ravel()],dtype='f4')
  batches=[];raw=[]
  for (key,flags),items in self.instances.items():
   batches.append([*self.idx[key],len(raw),len(items)+flags])
   raw.extend(items)
  batch=np.array(batches,dtype='u4');poses=np.array(raw,dtype='f4')
  if self.lib.frame(buf.ctypes.data,buf.nbytes,poses.ctypes.data,poses.nbytes,batch.ctypes.data,len(batches),self.canvas.ctypes.data):raise RuntimeError('failed drawing frame')
  return self.canvas
if __name__=='__main__':
 from PIL import Image
 use='--head' not in sys.argv
 scene=Scene(1600,900,2,use)
 for j,(eye,tar) in enumerate([((.2,2.1,6.6),(0,1.87,0)),((-3.74,1.28,4.09),(-.1,1.91,-.49)),((1.19,4.26,5.14),(-1.1,1.73,-1.5)),((0.,.56,5.7),(0,2.11,-1.4))]):
  scene.start(j*.46,eye,tar)
  for k,x in enumerate([-1.51,1.49,-2.51,2.72]):scene.actor(k,x,0,0 if k<2 else -3.9,turn=.35 if k%2==0 else -.35,phase=1.23*j+k,walk=.76,reach=(1 if k==0 else 0),halo=.56)
  scene.chip([0.,1.67,.23],.34,.71,.13,-.34)
  Image.fromarray(scene.shoot()).convert('RGB').save(f'work/sketch{j}.jpg',quality=96)
 print('preview shot')
