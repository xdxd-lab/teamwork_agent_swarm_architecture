# Two independent start points and one true dependency.
def fork(s,t,n,u,d,r):
 if n==6:
  z=-.87
  room(s,t,(3.92-3.19*r,2.64-.89*r,z+4.36+1.15*r),(-.27,2.05,z-.2),40.91,roll=.018*sin(r*2*pi),dof=1.29)
  a=e(u,2.99,3.75)
  acting(s,t,1,1.44,z,-.22,steps=(28.76,30.81,2.64),yaw=-.13-.28*a,pitch=.05+.1*sin(3*u),look=-.84,reach=-e(u,.37,1.47),halo=.48,mode=1 if u>4.4 else 0)
  source=plane(s,1,-1)
  def fx():
   with glass(560+36*r,446,921,624,t,B,pop(u,.06,d,.5),-.68,source,.79):
    top(921,'S7 開發預覽','DEV   /   320 px',B)
    txt('上一次的嘗試' if u<3.13 else '保留字級，允許換行',64,174,48,F)
    if u<3.15:picture(64,231,788,271,1)
    else:
     picture(64,231,788,271,2)
     if a<1:rc(124,385,202,112,4,'#F3FAFF',1-a)
     if u<3.82:scanner(65,350+a*152,787,C,1-a)
    if u<3.15:
     txt('縮字後太小，不採用',68,572,37,R)
     cross(811,553,19,R)
    else:
     txt('分成兩排',68,572,38,B)
     txt('7ac31de',845,573,36,F,'mb','right')
     ringpulse(215,447,A,(u-3.6)/.75,154)
   markrole(s,1,t,pop(u,.15,d,.45),True,843)
  return fx
 if n==7:
  z=1.59
  room(s,t,(-1.07+1.68*r,3.13-1.86*r,z+8.65-1.64*r),(0.,2.11,z-.38),41.72,dof=.43)
  acting(s,t,1,0,z-.78,reach=.79*(e(u,1.02,1.37)-e(u,1.9,2.38)-e(u,.09,.39)+e(u,.79,1.19)),yaw=-.48+.9*e(u,.74,1.6),look=-.85+1.6*e(u,.81,1.77),mode=1 if r>.56 else 0,halo=.48)
  packets=[]
  for k,sign in [(2,-1),(3,1)]:
   a=.31+.35*(k-2)
   # Start at a rack, enter with a pop and settle through knees, not through the floor.
   jump=e(u,a,a+.69)
   xx=sign*(2.51+1.46*(1-jump));zz=z-2.78*(1-jump)
   turn=-sign*(.54-.25*jump)
   acting(s,t,k,xx,zz,turn,.83,hopat=(CUTS[n]+a,CUTS[n]+a+.69,.56),reach=-sign*.72*jump,halo=.53+.36*sin(u*4.51)**2,haloR=1.14,mode=1 if u>a+.81 else 0,look=-sign*.82,spin=-sign*(1-jump)*1.09)
   packets.append(packet(s,s.anchors[1]['tip-' if k==2 else 'tip+'],s.anchors[k]['tip+' if k==2 else 'tip-'],u,.76+.47*(k-2),1.82+.52*(k-2),.57,.232,k))
  def fx():
   for k in [2,3]:
    a=.31+.35*(k-2)
    landing(*floorproj(s,k),COL[k],(u-a-.69)/.64,196)
   for f in packets:f()
   for k in [1,2,3]:markrole(s,k,t,pop(u,.21*(k-1),d,.55),k>1,854)
   stamp(964,121,'Fork   /   同一版，兩項任務',B,t,pop(u,.07,d,.52),38)
  return fx
 if n==8:
  z=5.31
  room(s,t,(-3.06+2.39*r,1.13+1.28*r,z+4.07),(-.37,1.83,z-.63),44.97,roll=-.029*(1-r),dof=.92)
  acting(s,t,2,-1.93,z,.35,.83,steps=(37.28,40.63,3.69,.168),reach=e(u,1.25,2.36),yaw=.28,pitch=.071*cos(t*3.2),look=.65,halo=.53)
  def fx():
   g=pop(u,.04,d,.49)
   with glass(1300,431,904,569,t,Y,g,.83,plane(s,2),.79):
    top(904,'執行','QA3-A   /   7ac31de',Y)
    txt('回歸測試',64,172,60,F)
    txt('舊功能是否仍正常？',63,236,42,G)
    co=e(u,.31,2.93)
    for i in range(16):
     x=65+i*48
     rc(x,279,39,69,4,Y,.13+e(co,i/16,(i+1)/16)*.84)
    txt('接著存下模擬截圖',63,441,40,Y)
    txt('320.png',65,508,35,F,'mb')
    if u>1.03:
     bx,by=764,458
     rc(bx-50,by-45,106,88,12,C,.55,3)
     disk(bx+5,by-5,28,C,.95,3)
     disk(bx+5,by-5,15,C,.5)
     line(bx-19,by-52,bx+13,by-52,C,5)
   markrole(s,2,t,g,True,848)
  return fx
 if n==9:
  z=5.47
  room(s,t,(2.69-3.11*r,1.7+.54*sin(pi*r),z+3.84+.85*r),(.08,1.8,z-.46),42.6,dof=1.1)
  b=e(t,43.41,44.01)
  acting(s,t,3,1.83,z,-.41,.84,steps=(40.19,43.3,3.3,-.136),yaw=-.32+b*.18,pitch=-.14+.28*b,look=-.71,halo=.48,reach=-e(u,.32,1.65))
  def fx():
   g=pop(u,.03,d,.41)
   with glass(599,444,929,605,t,PINK,g,-.89,plane(s,3,-1),.84):
    top(929,'分析','QA4-B   /   7ac31de',PINK)
    txt('檢查換行設定',62,172,56,F)
    rc(62,212,798,139,14,K,.65)
    txt('-  white-space: nowrap',95,267,39,R,'mb')
    txt('+  white-space: normal',95,326,39,A,'mb',a=e(u,.74,1.06))
    if u>1.5:check(800,313,27)
    if b>.01:
     for i in range(2):
      x=65+429*i
      rc(x,399,336,119,12,PINK,.15*b)
      rc(x,399,336,119,12,PINK,b*.67,2)
      mid(['等截圖','判讀畫面' ][i],x+168,474,48,F if not i else G,a=b)
     wire2((408,456),(480,456),PINK,3,b)
     path([(464,443),(480,456),(464,469)],PINK,3,b)
     arc(225,456,80,t*113,42,PINK,3,b*.66)
     mid('資料依賴',459,570,33,PINK,a=b)
   markrole(s,3,t,g,True,844)
  return fx
 if n==10:
  z=7.46
  room(s,t,(2.54-3.36*r,3.35-1.42*r,z+6.9+.71*r),(0.,2.16,z-.28),42.1,dof=.57)
  acting(s,t,1,0,z,.06,steps=(46.21,49.31,3.81),yaw=-.45+.93*e(u,2.05,3.26),pitch=.13*sin(3.8*u),reach=.69*e(u,2.72,3.32),look=sin(u*2.6),halo=.39)
  pack=[]
  for k,sign in [(2,-1),(3,1)]:
   x=sign*2.75
   acting(s,t,k,x,z-.46,turn=-sign*.39,size=.8,yaw=-sign*.24,reach=-sign*.83,look=-sign*.8,halo=.41)
   a=1.24+(k-2)*1.28
   pack.append(packet(s,s.anchors[k]['tip+' if sign<0 else 'tip-'],s.anchors[1]['chest']+arr([sign*.47,.35,.63]),u,a,a+1.11,.49,.23,k))
  def fx():
   for f in pack:f()
   g=pop(u,.04,d,.42)
   for k in [1,2,3]:markrole(s,k,t,g,False,836)
   with glass(975,170,876,227,t,C,g,.06,None,.84):
    top(876,'等齊必要回報','JOIN',C)
    count=(u>=2.35)+(u>=3.63)
    txt(['先處理其他工作','測試已回，還缺判圖','回報到齊，開始核對'][count],56,178,45,F)
    txt(str(count)+' / 2',820,178,55,[G,Y,C][count],'mb','right')
  return fx
 if n==11:
  z=8.83
  room(s,t,(1.22-2.21*r,1.71+.23*r,z+6.6),(0.,1.8,z),41.8,dof=.94)
  for k,sign in [(2,-1),(3,1)]:
   q=e(t,52.69,53.12)
   acting(s,t,k,3.01*sign,z-.32,-sign*.5,.79,reach=-sign*.69,yaw=-sign*.12,look=-sign,mode=(1 if k==2 and t<52.8 else 3 if k==3 and q>.3 else 0),halo=.34,hopat=(51.37,51.94,.362) if k==2 else None)
  def fx():
   g=pop(u,.05,d,.56)
   v=e(t,52.66,53.14)
   with glass(964,456,861,578,t,Y if v<.51 else R,g,.19,plane(s,2 if v<.51 else 3,1 if v<.51 else -1),.87):
    top(861,'目標版本','7ac31de',C)
    txt('回歸測試',58,182,43,Y)
    txt('7ac31de',369,182,50,F,'mb')
    if u>.55:check(749,163,32)
    line(62,244,796,244,G,2,.36)
    if v<.05:mid('核對截圖來源',428,404,46,G)
    if v>0:
     txt('模擬截圖',58,345,43,PINK,a=v)
     txt('4fa09bc',369,345,50,R,'mb',a=v)
     cross(746,329,20,R)
     rc(342,273,273,105,19,R,v,3)
     tab('讀到上次的 320.png',425,470,R,42,'b',v)
   markrole(s,2,t,g,False,822);markrole(s,3,t,g,False,822)
  return fx
 if n==12:
  z=7.46
  room(s,t,(1.21-1.52*r,2.61-.99*r,z+5.67+.33*r),(-.09,1.96,z),39.9,roll=.013*sin(pi*r),dof=1.22)
  v=e(t,59.12,60.18)
  acting(s,t,1,1.779,z,-.33,reach=-.87*e(u,.05,1.22),yaw=-.27+.18*v,look=-.74,mode=3 if t<58.04 else 0,pitch=.116*sin(2.8*t),halo=.58)
  def fx():
   g=pop(u,.02,d,.49)
   with glass(584,448,930,626,t,B,g,-.95,plane(s,1,-1),.83):
    top(930,'等齊後，再逐項驗收','JOIN',B)
    for i,x in enumerate([236,688]):
     mid(['回覆到齊','驗收通過'][i],x,193,50,[C,Y][i])
     mid(['2/2','1/2'][i],x,335,118,F,'mb')
    for y in [246,283]:line(425,y,500,y,R,7)
    line(443,307,486,219,R,7)
    line(51,389,872,389,B,1.8,.51)
    if t<59.34:
     mid('舊版截圖無法證明新版正確',464,493,51,R)
    else:
     q=e(t,59.36,60.)
     check(96,452,28,A)
     txt('同版測試結果保留',153,469,40,A,a=q)
     txt('確認前次寫入已結束，只補圖',152,552,40,F,a=e(t,60.19,60.63))
     arc(96,536,25,57,259,Y,4)
   markrole(s,1,t,g,True,845)
  return fx
