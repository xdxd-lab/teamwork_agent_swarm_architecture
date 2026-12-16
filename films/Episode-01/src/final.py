# Close the original request. No resuming the simulated cancellation branch.
def final(s,t,n,u,d,r):
 if n==17:
  z=13.35
  room(s,t,(1.75-2.85*r,1.66+.66*r,z+6.85),(0.,1.94,z),39.24,dof=.75)
  for k,sign in [(2,-1),(3,1)]:
   acting(s,t,k,sign*2.17,z,-sign*.46,.82,steps=(86.35+.21*(k-2),88.24,1.72,-sign*.44),reach=-sign*e(u,.88,1.63),yaw=-sign*.24,look=-sign,halo=.63,mode=1 if u>3.24 else 0)
  packetFX=packet(s,s.anchors[2]['tip+'],s.anchors[3]['tip-'],t,88.51,90.17,.76,.34,4)
  def fx():
   packetFX()
   g=pop(u,.09,d,.57)
   with glass(949,166,826,227,t,A,g,.11,None,.79):
    top(826,'回到主線','S7',A)
    mid('任務未撤回' if u<1.71 else '新版截圖已存好',410,177,50,F)
   if u>1.25:stamp(950,720,'7ac31de  /  320.png',A,t,pop(u,1.25,d,.48),33)
   for k in (2,3):markrole(s,k,t,g,False,840)
  return fx
 if n==18:
  z=13.35
  room(s,t,(1.02-1.27*r,1.21+.85*r,z+4.68-.56*r),(.04,1.72,z),46.88,dof=.92)
  acting(s,t,3,1.64,z,-.27,.82,reach=-.92,yaw=-.27+.21*r,pitch=.08+.12*sin(5.32*t),mode=1 if u>2.44 else 0,look=-.73,halo=.61,hopat=(93.19,93.84,.38))
  def fx():
   g=pop(u,.02,d,.43)
   with glass(577,446,944,623,t,A,g,-.76,plane(s,3,-1),.84):
    top(944,'核對同一版本','320 px',A)
    txt('測試',55,171,35,G)
    txt('7ac31de',162,173,41,F,'mb')
    txt('截圖',510,171,35,G)
    txt('7ac31de',611,173,41,F,'mb')
    if u>.92:check(454,155,26)
    picture(66,220,807,285,2,u>2.57)
    if u>1.76:
     rc(126,382,210,85,10,'#167C77',.91*e(u,1.76,2.06),4)
     ringpulse(234,411,C,(u-2.23)/.76,144)
    mid('畫面判讀' if u<2.55 else '完整顯示「紀錄」',470,581,42,F if u<2.55 else A)
   markrole(s,3,t,g,True,858)
  return fx
 if n==19:
  z=16.84
  room(s,t,(-.89+1.91*r,1.42+.49*r,z+5.95+.18*r),(.0,1.97,z-.49),40.71,dof=.89)
  acting(s,t,1,-1.86,z,.22,steps=(94.54,97.26,3.08),yaw=.24-.34*r,look=.71-r,pitch=sin(5*t)*.096,reach=.92*e(u,.5,1.57),mode=1 if 1.61<u<3.47 else 0,halo=.62)
  p=s.anchors[1]['tip+']
  speak=packet(s,p,[2.12,2.78,z+4.92],u,4.43,5.55,.55,.35,1)
  def fx():
   v=pop(u,.02,4.86,.51,.48)
   if v>0:
    with glass(1332,456,912,605,t,B,v,.82,plane(s,1),.85):
     top(912,'同版驗收  2/2','S7   /   7ac31de',B)
     for j,(label,who) in enumerate([('回歸測試通過','QA3-A'),('模擬畫面通過','QA4-B')]):
      y=183+j*124
      txt(who,74,y,37,COL[2+j],'mb')
      txt(label,313,y,43,F)
      if u>.24+j*.46:check(805,y-14,33,A)
     line(67,370,843,370,B,1.5,.59)
     txt('只在模擬器驗證',69,458,53,F)
     tab('未測實機',708,440,Y,41,'b')
     txt('S7/7ac31de/320.png',67,553,38,G,'mb')
   speak();markrole(s,1,t,pop(u,.16,d,.63),True,849)
  return fx
 if n==20:
  z=18.71
  room(s,t,(.19+1.54*r,2.06-.55*r,z+5.96-.43*r),(-.06,1.88,z-.11),41.4,dof=.87)
  press=e(u,1.84,2.76)
  acting(s,t,0,1.89,z,-.28,steps=(100.39,102.62,2.14),reach=-.57*e(u,.1,.85)-.43*press,yaw=-.36+.28*e(u,3.27,4.48),look=-.94+.87*r,pitch=.11*sin(4.1*t),mode=1 if u>3.27 else 0,halo=.61)
  source=s.anchors[0]['tip-']
  catch=packet(s,[-2.17,1.03,z+3.11],source,u,-.04,.82,.78,.37,1)
  def fx():
   catch()
   g=pop(u,.58,d,.47,.26)
   if g<=0:return
   x,y=plane(s,0,-1);p=e(u,2.51,2.97)
   with glass(581,448,936,347+262*p,t,A,g,-.83,(x,y),.84):
    top(936,'原始紀錄留在工作端','S7   /   7ac31de',A)
    txt('測試與模擬畫面通過',62,177,46,F)
    tab('未測實機',749,159,Y,39,'b')
    if u<2.76:
     rc(59,225,809,83,13,A,.15)
     txt('開啟驗收證據',99,279,39,A)
     path([(788,250),(808,267),(788,284)],A,4)
     ringpulse(798,267,A,(u-2.19)/.54)
    elif u>2.76:
     with local(68,216,p):
      picture(0,0,791,274,2,True)
      txt('S7/7ac31de/320.png',1,341,37,A,'mb')
   ringpulse(x,y,A,(u-2.38)/.56)
   markrole(s,0,t,g,True,847)
  return fx
 if n==21:
  z=16.1
  room(s,t,(-.72+.87*r,1.81-.66*r,z+7.81+1.54*r),(0,2.42,z),39.9,dof=.66)
  for j,k in enumerate([2,0,1,3]):
   xx=(j-1.5)*2.399;zz=z-(.61 if j in (0,3) else .38 if j==1 else 0.)
   lead=j*.149
   acting(s,t,k,xx,zz,-xx*.061,.82 if k>=2 else .9,steps=(104.82,106.29,1.48),hopat=(106.13+lead,106.72+lead,.37 if k<2 else .52),wave=e(u,.67,1.34),pitch=-.081,look=-xx*.12,mode=1 if u>.35 else 0,halo=.58)
  def fx():
   v=out(u,.11,.6)
   for i,k in enumerate([2,0,1,3]):landing(*floorproj(s,k),COL[k],(u-1.41-.149*i)/.52,146)
   with local(960,159,v):
    rc(-537,-99,1074,205,17,K,.76)
    line(-535,-100,536,-100,A,3,.96)
    mid('消失的「紀錄」',0,4,86,F)
    mid('TEAMWORK   ×   AGENT SWARM',0,74,37,A,'h')
    spark(-536+1072*e(u,.06,1.65),-99,24,A)
   stamp(961,960,'團隊分工與通訊約定    /    v8',C,t,v,32)
  return fx
