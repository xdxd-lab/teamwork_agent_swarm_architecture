# Timeout: the waiting scope can end before the physical writer does.
def timeout(s,t,n,u,d,r):
 z=11.45
 if n==13:
  a=e(t,63.91,64.23)
  room(s,t,(-3.7+2.12*r,3.1-.94*r,z+4.7+.64*r),(.14,1.85,z-.09),45.11,roll=.024*(1-r),dof=1.38,alert=(1.27,.78,.65,a*.52))
  acting(s,t,1,-1.61,z,.37,steps=(62.2,66.48,4.45,.078),yaw=.37-.26*r,look=.91,pitch=-.19+.32*e(t,65.66,67.36),reach=.87*e(t,65.5,66.42),halo=.24+.28*a,mode=3 if t>65.29 else 0)
  def fx():
   g=pop(u,.08,d,.48,.22)
   with glass(1340-53*r,442,985,633,t,Y if a>.46 else C,g,.82,plane(s,1),.83):
    top(985,'補驗截圖','TIMEOUT',Y if a>.46 else C)
    x=201;y=309
    disk(x,y,121,C,.18,2)
    for j in range(36):
     b=j*pi/18
     line(x+123*cos(b),y+123*sin(b),x+135*cos(b),y+135*sin(b),Y if a>.6 else C,2.3,.78)
    ratio=.7+.3*e(u,.15,1.2)
    arc(x,y,111,-90,360*ratio,Y if a>.42 else C,10)
    b=2*pi*ratio-pi*.5
    line(x,y,x+84*cos(b),y+84*sin(b),F,5)
    disk(x,y,9,Y)
    ringpulse(x,y,Y,(u-1.2)/.96,176)
    txt('等待中' if a<.48 else '等候逾時',410,220,63,Y if a>.48 else C)
    txt('320.png',412,322,51,F,'mb')
    txt('寫檔中' if a<.48 else '程序仍在寫檔',412,404,42,C)
    progress(79,491,824,.19+.5*r,C,22)
    mid('等候期限' if a<.48 else '停止等待，寫入仍在繼續',490,583,35,Y if a>.48 else G)
   markrole(s,1,t,g,True,851)
  return fx
 if n==14:
  # Close-up at the rack. A hypothetical second writer is turned away.
  room(s,t,(.99-.72*r,2.68-.81*r,z+4.36),(.18,2.09,z-.14),48.53,roll=-.035*sin(pi*r),dof=1.27,alert=(1.66,.79,.49,.56))
  acting(s,t,1,1.83,z,-.32,yaw=-.07,reach=-.97*e(u,.17,.68),pitch=.14*sin(t*3.86),look=-.77,mode=3)
  def fx():
   g=pop(u,0,d,.43,.27)
   with glass(562,443,965,617,t,R,g,-.82,plane(s,1,-1),.88):
    top(965,'重跑的風險','S7   /   7ac31de',R)
    text=txt
    for i,cl in enumerate([C,R]):
     x=289;y=201+195*i
     if i and u<.81:continue
     tab('原程序' if not i else '假如重跑',156,y,cl,40,'b')
     if not i:
      wire2((286,y),(622,y),C,4,.64)
      flow((286,y),(622,y),u*.84%1,C,0,.74)
     else:
      v=e(u,.87,1.96)
      for k in range(13):
       if k/13<v:
        line(286+26*k,y,302+26*k,y,cl,4,.8)
      flow((286,y),(622,y),v,R,0,.85)
      if u>2.19:
       disk(448,y,48,K);disk(448,y,42,R,1,6)
       line(418,y-30,478,y+30,R,7)
    rc(627,141,269,322,16,C,.12);rc(627,141,269,322,16,C,.59,2)
    path([(708,195),(782,195),(815,228),(815,322),(708,322),(708,195)],C,3)
    path([(782,195),(782,228),(815,228)],C,3)
    for j in range(3):line(725,255+j*19,794,255+j*19,C,3)
    mid('320.png',759,405,42,F,'mb')
    if u>1.88:ringpulse(618,390,R,(u-1.93)/.77,127)
    mid('共用同一個檔案' if u<2.23 else '避免互相覆寫，先不重派',483,559,44,R)
   markrole(s,1,t,g,False,869)
  return fx
 if n==15:
  # Crossing the line into a holographic rehearsal, not a resume after cancellation.
  room(s,t,(1.92-3.45*r,3.03-1.71*r,z+5.13+1.79*r),(-.28,1.99,z),44.1,roll=-.05*sin(r*pi),alert=(2.5,.66,.32,e(u,.15,2.71)))
  acting(s,t,1,1.68,z,-.32,yaw=-.25,reach=-e(u,.21,.78),wave=.31,look=-.78,mode=3,halo=.56)
  def fx():
   p0=plane(s,1,-1)
   g=pop(u,.19,d,.51)
   portal(584,835,e(u,.47,1.3)*2.22,Y,t,.139)
   with glass(578,423,831,510,t,Y,g,-1,p0,.8):
    top(831,'情境模擬','SANDBOX',Y)
    mid('如果使用者撤回？',415,226,65,F)
    mid('演練如何停止工作',414,333,44,Y)
    mid('S7 主線持續寫檔',417,437,35,G)
   if u>2.84:
    for j in range(3):
     k=cut((u-2.84-j*.12)/.75)
     oval(574,843,97+1362*k,31+792*k,Y,(1-k)*.67,6)
  return fx
 if n==16:
  # Physical miniature with a transparent amber holodeck grid.
  z=13.56
  room(s,t,(-.86+1.59*r,3.22+.32*cos(r*4.1),z+7.61),(.04,1.77,z),44.65,dof=.31,alert=(2.41,.53,.19,.92))
  for k,(x,z0,sign,size) in enumerate([(-3.42,.95,1,.7),(-.757,.748,1,.684),(2.05,-1.32,-1,.615),(3.13,1.28,-1,.564)]):
   tm=[.22,1.02,1.89,2.26][k];stop=[8.55,8.09,7.38,4.02][k]
   g=e(u,tm,tm+.45)*(1-e(u,stop-.32,stop))
   acting(s,t,k,x,z+z0,sign*(.42+.13*sin(2*u+k)),size,yaw=sign*.17,look=sign*.71,reach=sign*g,mode=3 if u>=stop else 0,halo=.55+.37*g)
  def fx():
   active=pop(u,.01,d,.44,.29)
   for j in range(107):
    line(0,10*j+5,1920,10*j+5,Y,1.2,.07*active)
   for i in range(2):line(40,49+848*i,1880,49+848*i,Y,2,.53*active)
   tab('撤回演練',247,112,Y,39,'b',active)
   txt('S7   /   SIMULATION',1816,120,29,Y,'mb','right',active)
   pos=[at(s,k,'head') for k in range(4)]
   for k in range(4):
    x,y=pos[k];on=u>=[8.55,8.1,7.37,4.02][k]
    tab(codes[k] if not on or k<2 else ('判圖已停' if k==3 else '寫檔已停'),x,y-170+(44 if k==2 else 0),COL[k] if not on else A,30,'mb' if not on or k<2 else 'b',active)
   def link(f,g,start,end,col,arch,sgn=1,low=False):
    if u<start:return
    a=pos[f].copy();b=pos[g].copy();aa=1 if a[0]<b[0] else -1
    a[0]+=aa*[144,147,105,132][f];b[0]-=aa*[144,147,105,132][g]
    if low:a[1]+=106;b[1]+=116
    else:a[1]+=49;b[1]+=66
    flow(a,b,(u-start)/(end-start),col,arch,1.11,.31)
    ringpulse(*b,col,(u-end)/.49,83)
   link(0,1,.16,.93,Y,67)
   link(1,0,.95,1.65,C,37,low=True)
   link(1,2,.95,1.85,Y,64)
   link(1,3,1.02,2.14,Y,-121,low=True)
   link(3,1,4.02,4.67,A,-123,low=True)
   link(2,1,7.35,8.12,A,-55,low=True)
   link(1,0,8.17,8.79,A,-47,low=True)
   with glass(960,241,1460,130,t,Y,active,.01,None,.89,0):
    if u<1.66:
     mid('PM 轉達撤回，DEV 立即確認收件',730,81,44,Y)
    else:
     txt('ACK  已收件',80,83,44,C)
     line(466,34,466,101,Y,2,.54)
     if u<7.36:
      arc(558,64,26,t*220,238,Y,5)
      txt('子任務停止中' if u<4.02 else '判圖已停，寫檔尚待確認',649,81,45,Y)
     elif u<8.79:
      disk(556,61,28,A,.19);rc(542,47,28,28,4,A)
      txt('確認背景已停，向上補報',647,81,44,A)
     else:
      disk(556,61,28,A,.19);rc(542,47,28,28,4,A)
      txt('模擬任務已取消',647,81,44,F)
  return fx
