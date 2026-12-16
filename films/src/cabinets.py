"""Cabinet fittings. Meshes are local to the rack and shared across all bays."""
import numpy as np
from math import sin,cos,pi
from stage import T,S,Rz,Ry,Rx,cable,box,arr

def rotor(n,m):
 # A warped blade on both sides of a rounded leading edge, seven copies.
 V=[];N=[];I=[]
 for blade in range(7):
  a=2*pi*blade/7
  u=np.linspace(0.,1.,n+1)[:,None]
  w=np.arange(m)[None,:]*2*pi/m
  rad=.064+.242*u
  chord=.043+.084*u-.035*u**5
  phi=a+.56*u**1.4+chord*np.cos(w)*.55/rad
  height=(.020+.019*u)*np.cos(w)+(.008+.003*u)*np.sin(w)+.019*u*u
  pts=np.stack([rad*np.cos(phi),rad*np.sin(phi),height],axis=2)
  normals=np.cross(np.gradient(pts,axis=0),np.roll(pts,-1,axis=1)-np.roll(pts,1,axis=1))
  normals/=np.maximum(np.linalg.norm(normals,axis=-1,keepdims=True),1.e-10)
  start=len(V);V.extend(pts.reshape(-1,3));N.extend(normals.reshape(-1,3))
  for j in range(n):
   for l in range(m):
    x=start+j*m+l;y=start+j*m+(l+1)%m
    I.extend([x,y,x+m,x+m,y,y+m])
  for z in [start,start+n*m]:
   for l in range(1,m-1):I.extend([z,z+l,z+l+1])
 return [(0,'impeller',-1,arr(V),arr(N),np.array(I))]

def pieces(scene):
 scene.mesh('impeller',rotor(14,10))
 scene.mesh('impeller-mid',rotor(5,6))
 for r,w,n,key in [(.347,.021,64,'case'),(.305,.009,56,'guard'),(.191,.006,44,'mesh'),(.093,.009,40,'hub')]:
  scene.mesh(key,cable([(r*cos(a),r*sin(a),0) for a in np.linspace(0,2*pi,n+1)],w,8))
 for i in range(4):
  # The RJ45 boot exits orthogonally. Slack and bend radius vary with cable length.
  def pt(u):
   s=sin(pi*u)
   return (-.7245+.207*i+.207*(.5-.5*cos(pi*u))+.095*s*s,
           -.61*cos(pi*u)-(.11+.011*i)*s*s,
           .133+(.263-.036*i)*s+.032*sin(2*pi*u))
  for level,count,rad in [('near',32,10),('mid',12,6)]:
   scene.mesh(('patch',level,i),cable([pt(u) for u in np.linspace(0,1,count+1)],.024,rad))
 scene.mesh('brace',cable([(.087,0,0),(.244,.045,.012),(.35,0,0)],.009,7))

def fittings(sc,s,j,z):
 navy=(.034,.062,.105);trim=(.103,.19,.28);black=(.004,.012,.021);steel=(.23,.39,.52)
 copper=(.97,.418,.045);mint=(.104,.847,.595);blue=(.041,.326,.98);ice=(.611,.793,.867)
 face=T(4.636*s,0,z)@Ry(-s*pi/2)
 def put(key,x,y,d,col,how='both',mat=9,scale=(1,1,1),spin=0,seed=0,gloss=.71,rot=None):
  tr=face@T(x,y,d)
  if spin:tr=tr@Rz(spin)
  if rot is not None:tr=tr@rot
  if scale!=(1,1,1):tr=tr@S(*scale)
  sc.instances=sc.bay[how]
  sc.add(key,tr,mat,col,seed=seed,flags=0x200000,extra=(gloss,0,0,0))
 if (j+s)%3==1:
  for x in [-.453,.453]:
   for y in [1.02,1.88]:
    rseed=j*.66+y+x
    put('box',x,y,-.046,black,scale=(.774,.777,.054))
    put('impeller',x,y,.054,(.083,.22,.332),'near',19,seed=rseed)
    put('impeller-mid',x,y,.054,(.083,.22,.332),'mid',19,seed=rseed)
    put('case',x,y,.075,steel)
    put('guard',x,y,.109,(.036,.457,.605),'near',11)
    put('mesh',x,y,.133,trim,'near')
    put('hub',x,y,.139,(.108,.72,.873),'near',11)
    put('bev',x,y,.076,trim,scale=(.163,.163,.133),spin=pi/4)
    put('box',x,y,.145,copper,'near',scale=(.052,.052,.011),spin=pi/4)
    for i in range(4):
     a=i*pi/2+.7854
     put('brace',x,y,.127,steel,'near',spin=a)
     put('bev',x+.344*cos(a)*1.39,y+.344*sin(a)*1.39,.016,steel,'near',scale=(.045,.045,.082),spin=pi/4)
 # Four staggered leads with two-piece plugs and strain relief.
 if (j-s)%3!=0:
  for i,col in enumerate([blue,mint,trim,copper]):
   for lod in ['near','mid']:
    put(('patch',lod,i),0,3.26,0,col,lod,gloss=.36)
   for v in [0,1]:
    x=-.7245+.207*(i+v);y=2.65+v*1.22
    put('box',x,y,.107,steel,scale=(.123,.104,.089))
    put('bev',x,y,.147,col,'near',scale=(.095,.087,.069))
    put('box',x,y+.059,.132,ice,'near',scale=(.046,.02,.075))
    for a in range(3):
     put('box',x,y,.175+.019*a,navy,'near',scale=(.064,.061,.008))
  for g in [0,1]:
   put('box',-.313,3.19+g*.11,.19,steel,'near',scale=(.876,.023,.029))
 # A small, enamel-framed erasable label with a magnetic cat and check marks.
 if j%2==0:
  face=face@T(.061,0,0)
  y=3.285
  put('bev',.582,y,.073,trim,scale=(.913,.641,.079),spin=.048)
  put('box',.582,y,.12,ice,mat=20,scale=(.842,.573,.034),spin=.048,seed=j+11)
  put('box',.582,y-.303,.15,navy,scale=(.87,.048,.14),spin=.048)
  put('bev',.676,y-.247,.194,mint,'near',scale=(.344,.055,.064),spin=.048)
  put('box',.836,y-.241,.197,navy,'near',scale=(.069,.059,.066),spin=.048)
  for x in (.248,.909):
   put('bev',x,y+.222,.16,copper if x<.5 else blue,'near',scale=(.072,.072,.046),spin=pi/4)
 sc.instances=sc.env

def prepare(sc):
 pieces(sc)
 sc.cabinets=[]
 # Preserve the original aisle at all distances; simplify distant chamfers,
 # ports and row hardware. Doors, floors and ceiling spans don't change tiers.
 groups={}
 for (key,flags),rows in sc.env.items():
  for row in rows:
   x,y,z=row[12:15];j=round(z/2.52)
   if key in ['bev','box'] and 4.39<=abs(x)<6.1 and abs(j)<=11 and y<6.32:
    group=groups.setdefault((1 if x>0 else -1,j),{})
   else:group=groups.setdefault(None,{})
   group.setdefault((key,flags),[]).append(row)
 sc.env=groups.pop(None);sc.instances=sc.env
 for (s,j),group in groups.items():
  sc.bay={k:{} for k in ['near','mid','both','far']}
  for (key,flags),rows in group.items():
   for row in rows:
    x,y,z=row[12:15]
    size=np.linalg.norm(np.reshape(row[:16],(4,4))[:3,:3],axis=1)
    for tier in ('near','mid','far'):
     if tier=='far' and max(size)<.72:continue
     geom='box' if tier=='far' or (tier=='mid' and max(size)<2.1) else key
     sc.bay[tier].setdefault((geom,flags),[]).append(row)
  if -10<=j<=10:fittings(sc,s,j,j*2.52)
  for tier in ['near','mid']:
   for key,rows in sc.bay['both'].items():sc.bay[tier].setdefault(key,[]).extend(rows)
  sc.cabinets.append((s*4.78,2.52*j,sc.bay))
 sc.instances=sc.env

def select(sc):
 eyes=getattr(sc,"lod_path",(sc.eye,))
 inst={k:list(v) for k,v in sc.env.items()}
 counts=[0,0,0];tri=[0,0,0]
 for a,b,levels in sc.cabinets:
  # In the film all tracking shots look down the aisle toward negative Z.
  # A generous margin keeps side walls for the widest oblique view.
  if hasattr(sc,'lod_path') and b>max(z for x,_,z in eyes)+3.2:continue
  d2=min((a-x)**2+(b-z)**2 for x,_,z in eyes)
  i=0 if d2<10.6**2 else 1 if d2<17.5**2 else 2
  counts[i]+=1
  for key,items in levels[('near','mid','far')[i]].items():
   inst.setdefault(key,[]).extend(items)
   tri[i]+=len(items)*sc.idx[key[0]][1]//3
 sc.lod_count=counts;sc.lod_tri=tri
 return inst
