# Opening, focus and callbacks.
def first(s,t,n,u,d,r):
 if n==0:
  # Dolly in to the ticket. The PM and camera travel at different speeds.
  z=-13.5
  slow=e(u,.08,2.48)
  room(s,t,(.91-1.36*slow,1.25+.72*slow,z+6.7-.58*slow-.29*r),(.12,1.88+.15*r,z-.18),39.5,roll=.049*(1-slow),dof=.85)
  acting(s,t,0,-1.827,z,turn=.28,steps=(-.8,2.12,3.82),yaw=.19+.21*e(u,.76,1.68),reach=e(u,.38,1.38),pitch=-.06+sin(t*2.4)*.09,look=.84,halo=.46*e(t,.4,1.83),mode=3 if t>2.63 else 0)
  source=plane(s,0)
  def fx():
   g=pop(t,.39,4.44,.72,.29)
   if g<=0:return
   with glass(1353-40*slow,444,940,590,t,A,g,1,source,.78):
    top(940,'收到問題','S7   /   320 px',A)
    txt('原稿',68,167,35,G)
    txt('開發團隊的驗收',208,170,49,F)
    txt('紀錄',556,170,49,Y)
    line(555,186,654,186,Y,4)
    picture(68,228,799,233,0)
    q=e(u,1.66,2.55)
    if q>0:
     with local(658+14*e(t,2.7,3.6),302):
      rc(72,0,121,101,14,R,.96*q,3)
      spark(154,77,26,R,q)
     txt('缺少「紀錄」',69,539,50,Y,a=q)
     pulse(796,350,t,2.44,Y,108)
   ringpulse(*source,A,(u-.47)/.72)
  return fx
 if n==1:
  z=-5.24
  room(s,t,(1.78-3.21*r,1.43+.49*cos(r*3.4),z+2.45+5.92*r),(.11,1.88,z-4.3+4.7*r),40.65,roll=-.016*sin(r*pi),dof=.71)
  g=e(t,6.4,7.1);h=e(t,9.56,10.25)
  for k,sign in enumerate([-1,1]):
   acting(s,t,k,sign*1.998,z+.34*k,-sign*.36,steps=(3.58,9.04,6.34-.41*k),yaw=-sign*(.08+.47*g-.36*h),reach=-sign*g*(1-h),pitch=.071*sin(4*t+k),look=-sign*.85,mode=1 if t>9.04 else 0,halo=.57*e(t,6.9,8.41))
  p1=s.anchors[0]['tip+'];p2=s.anchors[1]['tip-']
  trail=packet(s,p1,p2,t,7.06,8.72,.91,.36)
  def fx():
   trail()
   for k in range(2):
    markrole(s,k,t,pop(t,4.62+.58*k,10.19,.64),True,852)
   v=pop(t,4.54,7.45,.5,.4)
   if v>0:
    with glass(960,174,742,177,t,A,v,.1,None,.72):
     mid('PM 像主執行緒',371,71,41,A)
     mid('PM 記目標，DEV 記解題過程',371,132,34,F)
   if t>6.92:
    a0=pop(t,7.05,10.18,.45,.3)
    stamp(960,635,'S7   修正標題截斷',C,t,a0,36)
    if t>7.38:
     stamp(960,742,'限本機   /   測舊功能、看模擬畫面',Y,t,pop(t,7.38,10.18,.48),29)
  return fx
 if n==2:
  z=-5.24
  room(s,t,(-.66+1.02*r,2.38-.38*r,z+5.59-.83*r),(.12,2.17,z),38.9,dof=1.12)
  q=sin(u*4.27)
  acting(s,t,0,-1.51,z,.24,yaw=.27+.12*q,pitch=.088*sin(4.27*u+.9),reach=.79+.16*q,look=.89,mode=3 if 4.33<u else 0,halo=.37)
  p0=plane(s,0)
  def fx():
   k=pop(u,.05,d,.45,.27)
   with glass(1335,453,904,612,t,A,k,.75,p0,.82):
    top(904,'誰又被叫回來了？','POLLING',A)
    txt('經理每問一次',52,168,42,F);txt('模型可能重讀舊對話',839,166,35,G,'b','right')
    for j in range(3):
     a=.63+j*1.38
     y=234+107*j
     line(55,y,840,y,L,2,.62)
     if u<a:continue
     x=e(u,a,a+.51)
     flow((79,y),(811,y),x,Y,36,1,.37)
     tab('好了沒？',244,y-5,Y,32,'b',out(u,a))
     if u>a+.57:
      flow((812,y+28),(88,y+28),e(u,a+.57,a+1.25),A,-15,1,.3)
      tab('還在跑',687,y+21,A,32,'b',out(u,a+.57))
    if u>3.96:
     mid('實際用量會受快取影響',451,562,40,Y,a=e(u,3.96,4.42))
   for j in range(3):ringpulse(*p0,A,(u-1.77-j*1.38)/.59,115)
  return fx
 if n==3:
  z=-5.24
  room(s,t,(-1.37+.99*r,1.42+.88*r,z+6.46+.7*r),(.08,2.03,z),38.5,dof=1.04)
  acting(s,t,0,-1.887,z,.34,yaw=.42-.27*r,pitch=.15-.41*e(u,1,3.7),reach=.57-.25*r,wave=.62*e(u,1.34,2.02),mode=2 if u>2.49 else 0,look=1.,halo=.46)
  def fx():
   origin=plane(s,0)
   for j in range(6):
    q=(u*.63+j*.144)%1
    if j<3:flow((1893,246+j*222),origin,q,[A,B,Y][j],-51+90*j,1.12,.14)
    else:flow((14,201+j*67),(1142,648),q,[C,Y,B][j-3],173+j*37,.84,.07)
   k=pop(u,.04,d,.46,.38)
   if k>0:
    for j in [3,2,1]:
     with local(0,0):
      if u>.29*j:
       with glass(1269-42*j,473-19*j,873,583,t,C,k*e(u,.29*j,.29*j+.39),.79,None,.22,0,j):
        for i in range(7):line(46,80+i*65,744,80+i*65,C,2,.28)
    with glass(1290,469,970,645,t,A,k,.81,origin,.84):
     top(970,'上下文    /    模型這次能參考的資料','CONTEXT',A)
     with local():
      clip(36,112,890,359)
      y=151-415*e(u,.21,3.98)
      rc(60,y-40,815,62,14,A,.16);txt('S7    修正標題截斷',87,y+6,37,A)
      for i in range(16):
       yy=y+80+i*53
       if yy<79 or yy>523:continue
       txt('LOG  %02d'%(i+1),65,yy,28,G,'mb')
       for j in range(7):
        x0=253+j*84
        if j+i%3<8:rc(x0,yy-22,44+22*sin(i+j*1.713),18,3,[C,C,B,A,Y][(i+3*j)%5],.51)
     progress(64,494,836,.21+.79*e(u,.39,3.58),Y if u<2.57 else R,19)
     txt('S7 只需修好標題' if u<2.6 else '目標被紀錄淹沒',66,593,51,F)
     txt('測試輸出持續湧入' if u<2.6 else '對話過長',900,592,34,Y if u<2.6 else R,'b','right')
   for i in range(9):
    q=(u*.521+i*.128)%1
    if q>.94:continue
    x=2078-1164*q;y=765-62*i+31*sin(pi*q)
    if 0<=x<=2050 and not (789<x<1793 and (y<218 or y>655)):
     with local(x,y,.47+.15*sin(2.1*i+u),-5.8):
      v=gate(q,.02,.94,.21)*(1-e(y,599,655))
      rc(-166,-39,332,78,6,K,.81*v);rc(-166,-39,332,78,6,C,.72*v,2)
      mid(['TEST.LOG','BUILD  042','DIFF','TRACE','SEARCH'][i%5],0,13,34,C,'mb',v)
  return fx
 if n==4 or n==5:
  polling=n==4
  z=-4.46
  room(s,t,(.41-.7*(t-21)/9,1.51+.46*r,z+7.91-.52*r),(0,1.97,z-.63),40.74,dof=.93)
  acting(s,t,0,-2.56,z,.25,yaw=.32,reach=.41 if polling else e(u,1.46,2.97),pitch=.04+sin(3*t)*.06,look=.98,halo=.26)
  acting(s,t,1,2.56,z+.24,-.29,yaw=-.26,reach=-.61 if polling else -.88,pitch=.13*sin(3*t+.97),look=-.92,halo=.62,mode=1 if not polling and u>2.64 else 0)
  p0=s.anchors[0]['tip+'];p1=s.anchors[1]['tip-']
  if polling:s.chip([0.,1.81+.065*sin(5*t),z+.62],.43,u*2.5,.24,-.19)
  flight=packet(s,p1,p0,t,26.17,27.94,.52,.35,0) if not polling else None
  def fx():
   mid0=s.project([0.,1.82,z+.7]);o=plane(s,0);b=plane(s,1,-1)
   if flight:flight()
   g=pop(u,-.07,d,.41,.22)
   co=Y if polling else A
   with glass(955,170,844,264,t,co,g,.04,None,.83):
    top(844,'等待示意    /    監看程式' if polling else '等待示意    /    完成事件','POLLING' if polling else 'EVENT',co)
    mid('換人定時查，還是輪詢' if polling else '工作完成，主動回報',422,164,52,F)
    mid('能讀狀態，未必能改接通知' if polling else '工具支援時，優先用原生通知',422,229,33,co)
   if polling:
    for i in range(3):
     a=.42+1.11*i
     if a<u<a+1.07:
      flow(mid0,b,(u-a)/.51,Y,68,1.12,.36)
      flow(b,mid0,(u-a-.51)/.56,C,-61,1.1,.41)
    stamp(mid0[0],mid0[1]+132,'Watcher',C,t,g,31)
   else:
    stamp(957,714,'等待通知' if t<27.94 else 'PM 收到回報',A,t,g,36)
   markrole(s,0,t,g,False,818);markrole(s,1,t,g,False,818)
  return fx
