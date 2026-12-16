"""Episode 02 | motion-board study. Run in Teamwork-Film with PYTHONPATH=src."""
from cinema import *
import fox_headset
import lens
from pathlib import Path
import sys
DEST=Path('Episode-02/Boards')
ink='#031127';ice='#D1F1FD';warm='#FFBA63';violet='#C9B4FF'
tints=['#FFBC73','#73DDFF','#63FFD7']
def tile(x,y,w,h,color,g=1):
 rc(x-w/2,y-h/2,w,h,14,ink,.89*g)
 rc(x-w/2,y-h/2,w,h,14,color,.13*g)
 rc(x-w/2,y-h/2,w,h,14,color,.8*g,2.2)
 line(x-w/2+14,y-h/2,x-w/2+w*.29,y-h/2,color,4,.89*g)
def host(x,y,k):
 h=[A,B][k]
 tile(x,y,302,84,h)
 with local(x-109,y):
  if k:
   for d in [-1,1]:path([(d*12,-12),(d*23,0),(d*12,12)],h,4)
   line(5,-17,-5,17,h,3.5)
  else:
   for ax,ay in [(-16,-10),(16,-10),(0,17)]:
    line(0,0,ax,ay,h,3);disk(ax,ay,6,h)
   disk(0,0,5,F)
 txt(['PM','DEV'][k],x-69,y+14,42,F,'h')
 txt(['專案經理','開發者'][k],x+126,y+11,28,h,'b','right')
def head(x,y,kind,t,z=1,ghost=False):
 h=[Y,PINK][kind]
 dark=['#41281C','#401D48'][kind]
 with local(x,y,z):
  glow(0,20,128,h,.25)
  for j in range(2):
   oval(0,57,91-j*13,17-j*4,h,.54-j*.21,2.5)
  oval(0,56,75,13,h,.15)
  for j in range(16):
   a=t*1.13+j*pi/8
   disk(91*cos(a),57+17*sin(a),3 if j%4==0 else 1.5,h,.87)
  with local(0,sin(4*t+kind*2)*5):
   for side in [-1,1]:
    if kind:
     line(side*32,-31,side*46,-65,h,4)
     glow(side*46,-65,25,h,.64);disk(side*46,-65,8,h);disk(side*46-2,-67,3,F)
    else:
     for j in range(3):
      with local(side*61,-19+j*14,1,side*-14):
       rc(-19,-5,38,11,5,h,.94)
   rc(-65,-45,130,90,29,dark,.92)
   rc(-65,-45,130,90,29,h,.91,3)
   rc(-57,-36,114,73,23,ink,.96)
   rc(-57,-36,114,73,23,h,.6,2)
   if not kind:
    rc(-53,-51,106,13,6,h)
    for j in range(7):
     rc(-28+8*j,-51+(j%2)*6,8,6,0,ink,.95)
   else:
    line(-6,-2,6,-2,h,4)
   for s in [-1,1]:
    xx=s*24
    if kind:disk(xx,-2,19,h,.94,3.2)
    glow(xx,-3,20,h,.46)
    rc(xx-5,-13,10,20,5,F)
   path([(-6,13),(0,19,6,13)],h,3.3,.99)
   for i in range(12):
    line(-45,i*5-27,45,i*5-27,h,1,.085)
def route(a,b,h,t,dashed=False,rad=0):
 # Always draw from the worker towards the owner.
 pts=[]
 for i in range(45):
  v=i/44
  pts.append((lerp(a[0],b[0],sm(v)),lerp(a[1],b[1],v)-rad*4*v*(1-v)))
 path(pts,h,16,.056)
 path(pts,h,7,.1)
 if dashed:
  for i in range(0,43,4):path(pts[i:i+3],h,3.6,.83)
 else:path(pts,h,3.4,.87)
 x,y=b;path([(x-9,y+12),(x,y),(x+9,y+12)],h,3.8,.99)
 k=t%1
 for i in range(11):
  ix=int((k-.019*i)*44)
  if 0<=ix<=44:disk(*pts[ix],6.1-i*.49,h,.93-.076*i)
 q=pts[int(k*44)]
 spark(*q,15,h,.88)
def worker(x,y,kind,t,tag,job,scale=1,phase=1):
 h=[Y,PINK][kind]
 with local(x,y,scale*phase):
  head(0,0,kind,t)
  mid(tag,0,122,39,h,'mb')
  mid(job,0,166,32,F)
  if phase<1:
   for j in range(18):
    a=j*pi/9
    disk(103*cos(a),10+92*sin(a),3,h,1-phase)
def divider(x,y,h):
 for i in range(int(h/16)):line(x,y+i*16,x,y+i*16+5,ice,1.6,.33)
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
  txt('TEAMWORK   ×   AGENT SWARM',w-62,76,26,ice,'a','right',.92)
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
   with local(605,421,1+.04*sin(5*u)):
    glow(0,0,87,h,.47);disk(0,0,44,ink);disk(0,0,43,h,.12)
    disk(0,0,43,h,.98,3)
    mid('?',0,19,57,h,'h')
   for k,xx in enumerate([414,796]):worker(xx,568,k,t,'QA'+str(k+1),['執行','分析'][k],1,v)
  elif i==1:
   divider(605,369,361)
   for j in range(4):
    k=j//2;xx=[185,447,763,1025][j];center=[316,894][k]
    route((xx,500),(center+(j%2-.5)*125,352),[A,B][k],t*.61+.24*j)
    worker(xx,569,j%2,t+j*.5,'QA'+str(j+1),['執行','分析'][j%2],.97,v)
  else:
   divider(586,362,368)
   for j in range(2):
    xx=186+j*239
    with fade(.34):
     head(xx,549,j,t,.84)
    mid(['QA1n','QA2n'][j],xx,669,35,ice,'mb',.82)
   mid('目前無需派工',307,719,31,G)
   for j in range(3):
    xx=[708,888,1070][j];kind=int(j==2)
    p=po(u,.18+j*.26,.6)*(1-e(u,4.14+j*.13,4.55+j*.13))
    if p>0:
     route((xx,517),(894+(j-1)*79,352),[Y,PINK][kind],t*.6+.18*j)
     worker(xx,575,kind,t+.42*j,['QA3-A','QA3-B','QA4-A'][j],['390 px','430 px','判讀'][j],.815,p)
   for j,(sx,cap,cl) in enumerate([(801,'QA3n  ×2',Y),(1068,'QA4n  ×1',PINK)]):
    tab(cap,sx,427,cl,26,'mb',e(u,.84,1.21)*(1-e(u,4.08,4.32)))
  line(54,769,1154,769,h,1.6,.56)
  mid(['PM 和 DEV 共用兩位助手，回報容易混淆','誰派工，誰收結果。忙的排隊，閒的等候','n 代表實例數，可以是 0、1 或多個'][i],605,826,35,h)
def frame(s,t):
 i=min(2,int(t/5));u=t-5*i
 room(s,t,(0,1.74,10.48),(0,1.84,4),39.8,dof=.78)
 for k,sign in [(0,-1),(1,1)]:
  s.actor(k,sign*3.27,0,4,scale=.574,turn=-sign*.48,yaw=-sign*(.15+.12*sin(.96*t)),pitch=-.087+.061*sin(3.3*t+k),look=-sign*.85,halo=.76,reach=-sign*(.74+.23*sin(1.37*t+2*k)) if not k else -.38*e(u,1.,2.3),mode=0,blink=1 if u>2.1 and u<3.35 else None)
 b=s.shoot();layer(b);dust(s,t)
 for k,sign in enumerate([-1,1]):
  stamp(960+sign*788,1020,['PM','DEV'][k],COL[k],t,1,35)
 with local(960,500,.952):
  with local(-960,-500):board(s,t,i,u)
 lens.surface.flushAndSubmit()
 return b
if __name__=='__main__':
 proof='--proof' in sys.argv
 movie='--motion' in sys.argv
 w=1280 if proof else 1920 if movie else 2560
 s=Scene(w,w*9//16,2 if proof else 4,costume=fox_headset)
 if movie:
  enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgba','-s','1920x1080','-r','30','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-crf','16','-preset','fast','-threads','8','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(DEST/'Evolution.mp4')],stdin=subprocess.PIPE)
  for j in range(450):enc.stdin.write(memoryview(frame(s,j/30)))
  enc.stdin.close();sys.exit(enc.wait())
 for i,v in enumerate([2.7,7.82,12.9]):
  pic=Image.fromarray(frame(s,v)).convert('RGB')
  pic.save(('work/board%d.jpg' if proof else str(DEST/'0%d.png'))%(i+1),quality=96,subsampling=0)
