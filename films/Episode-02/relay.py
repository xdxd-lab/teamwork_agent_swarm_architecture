"""Narrative beats layered over the three original holo-board design sketches."""
from boards import *
from play import bell,step
def board(s,t,i,u):
 h=tints[i]
 x=960;w=1210;ht=865;y=496
 level=min(po(u,-.16,.63),1-e(u,4.64,5.03),1.)
 phase=max(.001,level)
 base=(960,986)
 # Light returned to the polished floor.
 portal(*base,1.12*phase,h,t,.132)
 for j in range(3):oval(960,997,236+j*66,14+j*6,h,.24-j*.065,2)
 with local(960,997):
  lens.c.scale(1,.1);glow(0,0,818,h,.42)
 with glass(x,y,w,ht,t,h,phase,.10,base,.785,1,2.77):
  # Navigation rail
  txt('0'+str(i+1),60,84,55,h,'h')
  line(145,43,145,87,h,2,.65)
  txt(['早期設計','改良設計','現行設計'][i],171,78,37,h)
  txt(['Shared Workers','Fixed Workers','Agent Swarm'][i],w-62,76,36,ice,'h','right',.97)
  for k in range(3):
   xx=w-240+60*k
   line(xx,99,xx+43,99,h,4,1 if k==i else .24)
  mid(['兩位助手，該向誰回報？','四個固定角色，各自回報','保留分工，按需要增減人手'][i],605,182,57,F)
  line(53,218,w-53,218,h,1.6,.43)
  for k,xx in enumerate([316,894]):host(xx,301,k)
  v=e(u,.12,.74)
  if i==0:
   for j,xx in enumerate([414,796]):
    for k,target in enumerate([316,894]):
     route((xx+(-1 if k==0 else 1)*35,504),(target+(j-.5)*78,352),[Y,PINK][j],.58*t+.33*j+.12*k,True)
   beat=bell(t,40.26,.29)+bell(t,42.30,.26)
   for start in (40.1,42.14):ringpulse(605,421,h,(t-start)/.63,109)
   with local(605,421,1.04+.21*beat+.036*sin(5*u)):
    glow(0,0,87,h,.47);disk(0,0,44,ink);disk(0,0,43,h,.12)
    disk(0,0,43,h,.98,3)
    mid('?',0,19,57,h,'h')
   for k,xx in enumerate([414,796]):worker(xx,568,k,t,'QA'+str(k+1),['執行','分析'][k],1,v)
  elif i==1:
   divider(605,369,361)
   idle=step(t,48.36,51.99,.37)
   wait=step(t,47.80,51.99,.45)
   for j in range(4):
    k=j//2;xx=[185,447,763,1025][j];center=[316,894][k]
    with fade(1-(.87*idle if j==1 else .37*wait if j!=2 else 0)):
     route((xx,500),(center+(j%2-.5)*125,352),[A,B][k],t*.61+.24*j)
    with fade(1-(.56*idle if j==1 else .20*wait if j!=2 else 0)):
     worker(xx,569,j%2,t+j*.5,'QA'+str(j+1),['執行','分析'][j%2],.97,v)
   if idle>.01:
    tab('閒置',444,427,ice,35,'b',idle)
   if wait>.01:
    with fade(wait):
     tab('排隊',742,427,Y,35,'b')
     for j in range(3):
      f=po(t,47.89+j*.31,.32)
      if f>.01:
       with local(825+41*j,428-16*(1-f),f):
        rc(-17,-21,34,40,5,ink)
        rc(-17,-21,34,40,5,Y,.96,2.6)
        for y0 in [-8,0,8]:line(-9,y0,9,y0,Y,2,.87)
     glow(757,557,171,Y,.16*wait)
  else:
   divider(586,362,368)
   for j in range(2):
    xx=186+j*239
    with fade(.34):
     head(xx,549,j,t,.84)
    mid(['QA1n','QA2n'][j],xx,669,35,ice,'mb',.82)
   mid('這次不用助手',307,719,31,ice)
   tab('n = 0',308,427,ice,32,'mb',e(u,.43,.8))
   for j in range(3):
    xx=[708,888,1070][j];kind=int(j==2)
    p=po(u,.43+j*.38,.59)*(1-e(u,4.34+j*.1,4.75+j*.1))
    if p>0:
     route((xx,517),(894+(j-1)*79,352),[Y,PINK][kind],t*.6+.18*j)
     worker(xx,575,kind,t+.42*j,['QA3-A','QA3-B','QA4-A'][j],['390 px','430 px','判讀'][j],.815,p)
   for j,(sx,cap,cl) in enumerate([(801,'QA3n  ×2',Y),(1068,'QA4n  ×1',PINK)]):
    tab(cap,sx,427,cl,31,'mb',e(u,.86+j*.41,1.16+j*.41)*(1-e(u,4.35,4.65)))
  line(54,769,1154,769,h,1.6,.56)
  mid(['共用助手，結果該回哪個窗格？','誰派工，誰收結果。有人閒著，有人忙不完','n 是這次派出的數量，可以是 0、1 或多個'][i],605,826,36,h)
