"""The imagined cost of the raw data. Derived from the approved PM-Context board."""
from play import *
from burden import beat
class Carry:
 def __init__(self,t,busy,load):
  self.t=t;self.busy=busy;self.load=load
 def pose(self,k,**args):
  m=rig.pose(k,**args)
  for side,tag in rig.SIDES:
   shoulder=m['arm'+tag][:3,3]
   reach=self.busy[0 if side<0 else 1]
   hold=np.array([side*.65,self.base+.004,.677])
   point=np.array([side*1.156,1.43+(.084 if side>0 else -.06),.34])
   hand=hold+(point-hold)*reach
   if side>0:
    # Drop the right arm below the falling tag, then catch the returning card.
    hand=along(hand,(1.084,.839,.773),self.strain)
    hand=along(hand,(.884,1.30,.622),self.receive)
   elbow=np.array([side*.64,-.83,-.27])
   arm,fore,wrist=rig._ik(shoulder,hand,elbow,rig.ARM,rig.FORE,True)
   m['arm'+tag],m['fore'+tag]=arm,fore
   palm=rig._ry(side*(1.49+1.65*reach))@rig._rz(-side*(1.61+.28*reach))@rig._rx(-.14)
   if side>0:
    from scipy.spatial.transform import Rotation
    target=rig._ry(-2.58)@rig._rx(math.pi/2+.048)
    rot=Rotation.from_matrix(palm.T@target).as_rotvec()
    palm=palm@Rotation.from_rotvec(rot*max(self.strain,self.receive)).as_matrix()
   before=m['palm'+tag]
   delta=rig._xf(wrist,palm)@np.linalg.inv(before)
   for ix in ['palm','digits','index','thumb']:
    m[ix+tag]=delta@m[ix+tag]
  return m
def widgets(s,t,k,pt,focus,wi,hi):
 a,b,co=pt
 h=[C,A,Y][k]
 g=min(1,po(t,[.35,2.33,4.38][k],.62))
 if g<.02:return
 if focus>.04:
  xy=plane(s,0,1 if k==1 else -1)
  targ=(a-wi*.45 if k==1 else a+wi*.45,b)
  beam(xy,(targ[0],b-54),(targ[0],b+54),h,t,focus)
  flow(xy,targ,(t*1.42)%1,h,40,.86*focus,.16)
 with glass(a,b,wi,hi,t,h,g,co,None,.81,1,k):
  title=['派工','使用者訊息','安排時程'][k]
  top(wi,title,'',h)
  if k==0:
   txt('請 DEV 補驗兩個尺寸',39,151,37,F)
   for j in range(2):
    tab(['390 px','430 px'][j],121+191*j,217,h,31)
   if t>1.61:check(wi-54,217,22,A)
  if k==1:
   txt('今天能驗完嗎？',38,164,46,F)
   if t<8.85:
    txt('正在回覆',40,236,32,G)
    for j in range(3):
     disk(201+27*j,224+6*sin(8*t-j),6,A)
   else:txt('等兩項結果到齊再確認',40,234,33,A)
  if k==2:
   for j,(cap,p,r) in enumerate([('測試',.01,.53),('判讀',.55,.44)]):
    y=137+66*j
    txt(cap,37,y+13,32,ice)
    rc(141,y-14,298,28,8,h,.12)
    rc(141+p*298,y-14,r*298,28,8,h,.74 if j==0 else .46)
   x=148+(.3+.24*sin(t*2))*273
   line(x,105,x,236,F,2.1,.92);spark(x,106,11,h)
ice='#C1E2F7'
def make(s,clock):
 u=clock-70.4
 # Give the indecision two more seconds. No held frames, even during the slow beat.
 t=u if u<6.84 else (6.84+(u-6.84)*.25 if u<9.506667 else u-2.)
 strain=step(u,6.49,9.68,.48)
 receive=e(u,9.75,10.75)
 effort=.54*bell(u,7.64,.29)+.73*bell(u,8.75,.26)

 z=5.10
 n=9
 pull=e(t,7.56,8.17)
 dry=1-pull
 # One wedge of reports lands on top of the last, loading both arms.
 times=[-.85,-.42,.09,.88,1.81,2.94,3.91,4.66,5.31]
 arriving=sum(e(t,a,a+.51) for a in times)
 impact=sum(e(t,a+.38,a+.51)*(1-e(t,a+.51,a+.81)) for a in times)
 load=arriving/n*dry
 grasp=beat(t,.78,2.16)+beat(t,4.38,5.52)*.68
 right=beat(t,2.64,3.91)+beat(t,6.22,7.23)*.72
 tasks=[grasp,right]
 a=.16*sin(t*3.27)*load
 wobble=(.061*strain*sin(u*5.53)+.035*grasp-.055*right+.021*sin(t*5.1)+.072*sin(t*3.6)*e(t,4.83,5.46))*dry
 base=1.136-.29*load-.082*impact+.022*sin(u*3.7)-.142*effort
 s.start(clock,(-.35+.59*e(t,0,7),1.72+.218*e(t,0,6),z+5.41-.32*e(t,0,6.43)),(0,1.797,z+.02),45.8,roll=.010*sin(t*3.5)*load,dof=.88,alert=(1.53,.75,.42,e(t,4,6.2)*dry*.63))
 s.rig=Carry(t,tasks,load);s.rig.base=base;s.rig.strain=strain;s.rig.receive=receive
 look=-.72*grasp+.78*right+.84*beat(t,5.51,6.14)+.30*strain+.49*receive
 s.actor(0,0,0,z,turn=0,scale=1.,yaw=.35*look+.09*sin(3.6*t)*load,pitch=.06+.1*load+.21*e(t,5.93,6.9)*dry,crouch=.55*load+.24*impact+.31*effort,look=look,halo=.62,mode=4 if 5.08<t<7.72 else (3 if 1.48<t<7.96 else 6),tilt=wobble*.53-.061*strain+.033*receive)
 loc=[]
 stacks=[(.045,.6,.831),(.089,.27,.69),(.062,.707,.58),(.93,.446,.074),(.477,.222,.768)]
 for j,when in enumerate(times):
  q=e(t,when,when+.47)
  if q<=0 or (pull>=1 and j>0):continue
  fly=(1-q)
  drift=(1 if j%2 else -1)
  leave=pull if j else 0
  x=.038*sin(5.62*j)-.076*strain+drift*(fly*3.12+leave*(3.35+.24*j))
  zz=z+.778+.025*cos(j*3)+fly*.8+leave*.21*j
  y=base+.053+j*.119+.49*fly+1.51*sin(pi*fly)+leave*(1.63+j*.13)
  m=T(x,y,zz)@Rz(wobble*(1+j*.086)+fly*drift*.51+leave*drift*.93)@Ry(.116*sin(1.37*j)+a*j*.062)@Rx(.036+.025*fly)
  cl=stacks[j%5]
  def item(x,y,d,w,h,length,color,material=9,bevel=False):
   s.add('bev' if bevel else 'box',m@T(x,.83*y,d)@Scale(w,.83*h,length),material,color,.91,extra=(.72,0,0,0))
  item(0,0,0,1.207,.109,.624,(.596,.794,.839),9,True)
  for b in [-1,1]:
   item(0,b*.057,0,1.255,.019,.674,cl,9,True)
  for k in [-1,0,1]:item(0,k*.027,.313,1.16,.003,.006,(.13,.223,.29))
  item(-.512,0,.017,.213,.132,.651,cl,9,True)
  item(-.513,0,.345,.104,.029,.008,(.159,.832,.887),11)
  item(.248,0,.335,.537,.116,.029,cl,9,True)
  item(.482,0,.351,.027,.075,.006,(.57,.95,1.),11)
  for k in range(3):item(.053+.041*k,0,.355,.019,.048,.007,(.021,.12,.23))
  loc.append((j,s.project(apply(m,(-.01,.0,.39)))))
 buf=s.shoot();layer(buf);dust(s,t)
 g=1.-pull
 # A different treatment distinguishes the imagined workload from the live aisle.
 with local(333,107,.88):
  rc(-287,-37,574,79,19,K,.87);rc(-287,-37,574,79,19,Y if g>.35 else A,.82,2)
  mid('PM 的想像  /  全部交給我？' if g>.35 else '回到現場  /  只收必要資訊',0,15,38,Y if g>.35 else A)
 for j,(x,y) in loc:
  if j>0 and g<.98:continue
  if j in (1,4,7) and t>times[j]+.49:
   with local(x-31,y,gate(t,times[j]+.49,7.61,.21),-wobble*(1+j*.086)*57.3):
    rc(-108,-20,216,40,4,'#021124',.91)
    mid({1:'測試紀錄',4:'截圖比對',7:'執行明細'}[j],0,10,29,F)
  v=gate(t,times[j]+.05,times[j]+.96,.2)
  if v>0:
   flow((x+(-1 if j%2 else 1)*317,y-139),(x,y),cut((t-times[j])/.55),C,16,.79*v,.07)
   ringpulse(x,y,C,(t-times[j]-.44)/.44,124)
 for i,(pt,f) in enumerate([((333,340,-.69),grasp),((1608,351,.65),right),((328,752,-.43),beat(t,4.4,5.66))]):
  widgets(s,t,i,pt,f,496,274)
 if u>1.3:
  slip=e(u,5.91,6.87)
  sag=e(u,6.87,7.87)
  x=1180+241*slip+35*sag
  y=705+133*slip+95*sag+8*sin(u*3)
  if u>9.5:
   # The projection of the returning ticket locks to the upturned hand.
   point=at(s,0,'palm+',(.06,.22,.10))
   q=e(u,9.59,10.81)
   x=lerp(x,point[0],q)+87*sin(q*pi)
   y=lerp(y,point[1],q)-153*sin(q*pi)
   ringpulse(*point,A,(u-10.78)/.59,117)
  angle=-7+17*slip+12*sag-25*receive
  tagcard(x,y,clock,e(u,1.3,1.64),.89,angle)
  if slip>.67 and u<9.7:err(x+163,y-42,po(u,6.66,.47)*(1-e(u,9.19,9.70)))
  if u>7.02 and u<9.50:
   for j in range(3):
    sx,sy=1135+28*j,257-14*sin(j*pi/2)
    strength=min(1.,bell(u,7.65,.28)+bell(u,8.75,.32))
    line(sx,sy,sx+6*(j+1)*strength,sy-42*strength,Y,5,.94*strength)
 if u>9.56:
  q=e(u,9.64,10.40)
  with glass(877,760,547,166,clock,A,q,.03,None,.91):
   mid('S7   /   摘要',274,67,38,A)
   mid('進度、例外、證據位置',274,129,36,F)
 return buf
