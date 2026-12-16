"""TEAMWORK / original vector motion design. All coordinates in a 1920x1080 stage."""
import skia as S
import math, functools, random, json, sys, os, subprocess, time
from pathlib import Path
from math import sin,cos,pi
from contextlib import contextmanager
from functools import lru_cache
from PIL import Image,ImageDraw
W,H=1920,1080
A='#7EFFD5';B='#B4BFFF';Y='#FFCF79';R='#FF907F';F='#F5FCFF';G='#B7D3E7';L='#44637E';K='#061023';D='#112341';U='#1D344D';WHT='#FFFFFF';PINK='#FFABEB';C='#70E5FF'
COL=[A,B,Y,PINK]

def cut(v):return min(max(v,0.),1.)
def sm(v):v=cut(v);return v*v*(3-2*v)
def e(t,a,b):return sm((t-a)/(b-a))
def out(t,a,d=.6):return 1-(1-cut((t-a)/d))**4
def po(t,a,d=.65):
 v=cut((t-a)/d)-1
 return 1+2.5*v**3+1.5*v*v
def lerp(a,b,k):return a+(b-a)*k
def gate(t,a,b,d=.3):return min(e(t,a,a+d),1-e(t,b-d,b))
@lru_cache(None)
def rgb(h):return int(h.lstrip('#'),16)
def color(h,alpha=1):return rgb(h)+ (round(cut(alpha)*255)<<24)
def paint(h,a=1,w=0):
 p=S.Paint(Color=color(h,a),AntiAlias=True)
 if w:
  p.setStyle(S.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeCap(S.Paint.kRound_Cap);p.setStrokeJoin(S.Paint.kRound_Join)
 return p
def rc(x,y,w,h,r,f,a=1,stroke=0):
 if w>0 and h>0 and a>0:c.drawRoundRect(S.Rect.MakeXYWH(x,y,w,h),r,r,paint(f,a,stroke))
def disk(x,y,r,f,a=1,stroke=0):
 if r>0 and a>0:c.drawCircle(x,y,r,paint(f,a,stroke))
def line(x,y,x2,y2,f,w=3,a=1):c.drawLine(x,y,x2,y2,paint(f,a,w))
def path(pts,f,w=0,a=1,close=False):
 p=S.Path();p.moveTo(*pts[0])
 for z in pts[1:]:
  if len(z)==2:p.lineTo(*z)
  elif len(z)==4:p.quadTo(*z)
  else:p.cubicTo(*z)
 if close:p.close()
 c.drawPath(p,paint(f,a,w))
def arc(x,y,r,ang,sweep,f,w,a=1):
 c.drawArc(S.Rect.MakeXYWH(x-r,y-r,r*2,r*2),ang,sweep,False,paint(f,a,w))
def glow(x,y,r,h,a):
 if r<=1 or a<=0:return
 p=S.Paint();p.setShader(S.GradientShader.MakeRadial((x,y),r,[color(h,a),color(h,0)]));c.drawCircle(x,y,r,p)
def clip(x,y,w,h):c.clipRect(S.Rect.MakeXYWH(x,y,w,h))
@contextmanager
def local(x=0,y=0,z=1,ang=0):
 c.save();c.translate(x,y);c.scale(max(.0001,z),max(.0001,z))
 if ang:c.rotate(ang)
 try:yield
 finally:c.restore()
@contextmanager
def fade(a):
 if a>=.999:yield;return
 c.saveLayerAlpha(None,round(cut(a)*255))
 try:yield
 finally:c.restore()
@lru_cache(None)
def face(kind):
 family,weight={'b':('PingFang TC',630),'r':('PingFang TC',440),'m':('Menlo',500),'mb':('Menlo',700),'h':('Avenir Next',880),'a':('Avenir Next',620)}[kind]
 return S.Typeface.MakeFromName(family,S.FontStyle(weight,5,S.FontStyle.kUpright_Slant))
@lru_cache(600)
def font(kind,size):
 o=S.Font(face(kind),size);o.setSubpixel(True);o.setHinting(S.FontHinting.kNone);o.setEdging(S.Font.Edging.kAntiAlias)
 return o
def tw(s,size,kind='b'):return font(kind,size).measureText(s)
def txt(s,x,y,size,h=F,kind='b',align='left',a=1):
 if a<=0:return
 ft=font(kind,size)
 x-=ft.measureText(s)*{'left':0,'c':.5,'right':1}[align]
 c.drawString(s,x,y,ft,paint(h,a))
def mid(s,x,y,size,h=F,kind='b',a=1):txt(s,x,y,size,h,kind,'c',a)
def badge(s,x,y,col=A,solid=False,fsize=26,kind='mb',pad=20):
 w=tw(s,fsize,kind)+pad*2;h=fsize+23
 rc(x-w/2,y-h/2,w,h,h/2,col,1 if solid else .11)
 if not solid:rc(x-w/2,y-h/2,w,h,h/2,col,.55,1.6)
 mid(s,x,y+fsize*.35,fsize,K if solid else col,kind)
def check(x,y,r,cl=A,p=1):
 disk(x,y,r,cl,.14)
 line(x-r*.45,y,x-r*.105,y+r*.35,cl,4)
 if p>.3:line(x-r*.105,y+r*.35,x+r*.5,y-r*.34,cl,4)
def cross(x,y,r,cl):line(x-r,y-r,x+r,y+r,cl,5);line(x-r,y+r,x+r,y-r,cl,5)
def cursor(x,y,k=1):
 with local(x,y,k,-8):path([(0,0),(7,62),(22,46),(33,72),(44,67),(32,42),(55,42)],F,0,1,True);path([(0,0),(7,62),(22,46),(33,72),(44,67),(32,42),(55,42),(0,0)],K,3)
def pulse(x,y,t,start,col,r=100):
 p=cut((t-start)/.8)
 if p>0 and p<1:disk(x,y,12+p*r,col,(1-p)**2,6)
def dot(x,y,col,z=1):
 glow(x,y,38*z,col,.38);disk(x,y,10*z,col);disk(x,y,4*z,F)
def err(x,y,v):
 with local(x,y,v):
  disk(0,0,28,R);mid('!',0,13,39,K,'h')
import numpy as np
from stage import Scene,apply,arr
def layer(buf):
 global surface,c,ratio
 h,w,_=buf.shape
 surface=S.Surface.MakeRasterDirect(S.ImageInfo.Make(w,h,S.ColorType.kRGBA_8888_ColorType,S.AlphaType.kOpaque_AlphaType),buf,buf.strides[0])
 c=surface.getCanvas();ratio=w/1920;c.scale(ratio,ratio)
def satin(x,y,w,h,shades,fracs=None,horiz=False):
 p=S.Paint(AntiAlias=True);p.setShader(S.GradientShader.MakeLinear([(x,y),(x+w,y) if horiz else (x,y+h)],[color(hc,al) for hc,al in shades],fracs))
 c.drawRect(S.Rect.MakeXYWH(x,y,w,h),p)
def oval(x,y,rx,ry,h,a=1,w=0):
 c.drawOval(S.Rect.MakeXYWH(x-rx,y-ry,2*rx,2*ry),paint(h,a,w))
def poly(pts):
 p=S.Path();p.moveTo(*pts[0])
 for xy in pts[1:]:p.lineTo(*xy)
 p.close();return p
def spark(x,y,r,h=C,alpha=1):
 if r<.1 or alpha<=0:return
 glow(x,y,4*r,h,.36*alpha);glow(x,y,1.6*r,h,.57*alpha)
 with local(x,y):
  c.scale(1,.055);glow(0,0,r*8,h,.72*alpha)
 disk(x,y,r*.22,F,.94*alpha)
def ringpulse(x,y,col,k,r=120):
 if 0<=k<1:
  oval(x,y,10+k*r,4+(.53*k)*r,col,(1-k)**1.5,4)
  spark(x,y,25,col,1-k)
def landing(x,y,cl,k,r):
 if not 0<=k<1:return
 # An expanding double wave on the floor, with short ballistic ion trails.
 for lag,mag in [(0.,1.),(.13,.72)]:
  v=cut((k-lag)/(1.-lag));a=1-(1-v)**2
  if v<=0:continue
  oval(x,y,12+r*a*mag,4+.26*r*a*mag,cl,.87*(1-v)**1.7,6-4*v)
 for i in range(19):
  theta=2*pi*i/19
  span=(.38+.58*(.5+.5*cos(i*4.48)))*r
  def xy(v):
   return (x+cos(theta)*span*v,y+sin(theta)*span*.28*v-r*(.19+.14*sin(i*11.9))*4*v*(1-v))
  line(*xy(max(0,k-.075)),*xy(k),cl,2.7,.84*(1-k))
  disk(*xy(k),3.8*(1-k),F,.8*(1-k))
 spark(x,y,r*.18,cl,(1-k)**2)
def portal(x,y,z,h,t,tilt=.26):
 if z<=.001:return
 with local(x,y,z):
  glow(0,0,130,h,.21)
  with local():
   c.scale(1,tilt)
   for j in range(4):
    r=126-j*16
    disk(0,0,r,h,.08);disk(0,0,r,h,.49,3)
    for n in [0,180]:arc(0,0,r,n+123*t*(-1)**j,55,h,6,.88)
   for j in range(32):
    a=j*pi/16+t*.62
    line(131*cos(a),131*sin(a),(149 if j%4==0 else 139)*cos(a),(149 if j%4==0 else 139)*sin(a),h,3,.76)
  spark(0,0,40,h,.77)
def wire2(a,b,h=C,width=3,alpha=1):
 line(*a,*b,h,width+9,.09*alpha);line(*a,*b,h,width,alpha)
def flow(a,b,k,h=C,arch=76,scale=1,ghost=.0,tail=.38):
 # cubic pulse with a ribbon of particles in its wake
 if not 0<=k<=1:return
 def pt(u):
  return np.array((lerp(a[0],b[0],u),lerp(a[1],b[1],u)-4.*u*(1-u)*arch))
 if ghost:path([pt(i/30) for i in range(31)],h,1.7,ghost)
 head=pt(k)
 for j in range(1,20):
  u=k-j*tail/20.
  if u<=0:continue
  v=1.-j/20
  wire2(pt(u),pt(u+tail/20),h,(6*v+1)*scale,.79*v)
  x,y=pt(u)
  disk(x+sin(59*j)*14*scale,y+sin(1.3*j)*24*scale,2.7*v*scale,h,.8*v)
 spark(*head,24*scale,h)
def beam(a,b,d,h,t,amount=1):
 if amount<.01:return
 a=arr(a);b=arr(b);d=arr(d)
 path([a,b,d],h,0,.079*amount,True)
 for j in range(11):
  u=.5+.5*sin(j*17.55+t*.32)
  p=b*(1-u)+d*u
  line(*a,*p,h,1.2,.072*amount)
  z=(t*.79+j*.275)%1
  x,y=a*(1-z)+p*z
  disk(x,y,(1.1+j%3*.7),h,.69*sin(z*pi)*amount)
 for p in (b,d):line(*a,*p,h,1.4,.43*amount)
 spark(*a,21*amount,h,.91)
def scanner(x,y,w,col,level):
 line(x,y,x+w,y,col,2.2,level*.72)
 satin(x,y-16,w,16,[(col,0),(col,.2*level)])
 spark(x+w*.75,y,16,col,level*.7)
@contextmanager
def glass(x,y,w,h,t,col=C,level=1,angle=1,source=None,dim=.82,depth=1,seed=0,vertical=False):
 # Semi-transparent frustum fitted to its projector, with pitched, bevelled glass.
 # Content lives in panel-local coordinates beginning at its top left.
 if level<=.004:
  with local():
   clip(0,0,0,0);yield
  return
 g=cut(level);anim=1-g
 jitter=sin(t*1.4+seed)
 x=x+5*jitter;y=y+7*cos(t*1.18+seed)
 if source is not None:
  x=lerp(source[0],x,1-anim**2)
  y=lerp(source[1],y,1-anim**2)
 sw=.044+.956*cut(g*1.32);sh=.018+.982*e(g,.16,1)
 sy=(.047*angle+.005*sin(t+seed)+.07*anim)*w
 tilt=(.031*angle+.014*cos(t*.56+seed))*h
 w0=w*sw;h0=h*sh
 tl=(x-w0/2+tilt,y-h0/2+sy*.48*sh)
 tr=(x+w0/2+tilt*.5,y-h0/2-sy*.48*sh)
 br=(x+w0/2-tilt,y+h0/2+sy*.23*sh)
 bl=(x-w0/2-tilt*.6,y+h0/2-sy*.23*sh)
 if .04<g<.999:
  # Particles are in screen space, so they retain their width as the plane folds.
  energy=sin(g*pi)**.67
  for a,b,sign in [(tl,tr,-1),(bl,br,1)]:
   for j in range(16):
    k=(j*.618+t*.15)%1
    xx=lerp(a[0],b[0],k)
    yy=lerp(a[1],b[1],k)+sign*energy*(11+35*(.5+.5*cos(j*2.4+t*8)))
    line(xx,yy,xx,yy-sign*energy*(6+2*(j%6)),col,2,.69*energy)
   spark(*a,18,col,energy);spark(*b,18,col,energy)
 if source is not None:
  if vertical:beam(source,tl,bl,col,t,g)
  elif source[0]<tl[0] and source[1]<bl[1]:beam(source,tl,bl,col,t,g)
  elif source[0]>tr[0] and source[1]<br[1]:beam(source,tr,br,col,t,g)
  else:beam(source,bl,br,col,t,g)
 mat=S.Matrix()
 mat.setPolyToPoly([S.Point(*pt) for pt in [(0,0),(w,0),(w,h),(0,h)]],[S.Point(*pt) for pt in [tl,tr,br,bl]])
 with local():
  c.concat(mat)
  q=[(0,20),(20,0),(w-56,0),(w,56),(w,h-20),(w-20,h),(63,h),(0,h-63)]
  edge=poly(q)
  if depth:
   with local(12*angle,12):
    c.drawPath(edge,paint(col,.066));c.drawPath(edge,paint(col,.36,2))
  c.drawPath(edge,paint(col,.07,26));c.drawPath(edge,paint(col,.13,11))
  with local():
   c.clipPath(edge,doAntiAlias=True)
   satin(0,0,w,h,[('#0D2F48',dim-.035),('#06142A',dim),('#041529',dim+.046),('#09273D',dim-.05)],[0,.28,.79,1.])
   glow(w*.04,h*.1,w*.38,col,.12)
   for xx in range(0,int(w),58):line(xx,0,xx,h,col,1,.045)
   for yy in range(0,int(h),58):line(0,yy,w,yy,col,1,.048)
   for yy in range(0,int(h),8):line(0,yy,w,yy,col,.8,.028)
   dx=((t*.23+seed*.51)%1.)*(w+450)-300.
   path([(dx,0),(dx+228,0),(dx-10,h),(dx-238,h)],F,0,.033,True)
   path([(dx+237,0),(dx+252,0),(dx+12,h),(dx-3,h)],F,0,.053,True)
   for i in range(6):
    yy=(seed*33+t*(42+18*i)+i*29)%h
    line(w-10,yy,w-10,yy+38,col,3,.52)
   if anim>0:
    scanner(0,g*h,w,col,.83);satin(0,0,w,h,[(col,.46*anim),(col,.11*anim)])
   if g<.91:clip(0,0,w,h*e(g,.48,.91))
   yield
  c.drawPath(edge,paint(col,.78,2.5))
  path([(0,74),(0,20),(20,0),(104,0)],F,3.4,.93)
  path([(w-120,h),(w-20,h),(w,h-20),(w,h-62)],col,4,.96)
  path([(w-105,0),(w-56,0),(w,56),(w,108)],col,4,.93)
  for j in range(4):line(w-44+j*8,4,w-31+j*8,17,col,3,.55)
  spark(17+(w-87)*((t*.23+seed*.26)%1),1,12,col)
  line(91,h-7,w*.29,h-7,col,2,.79)
  for j in range(13):line(w*.71+10*j,h-8,w*.71+10*j,h-14,col,1.9,.57)
def tab(label,x,y,co=C,sz=30,kind='mb',a=1):
 w=tw(label,sz,kind)+36
 rc(x-w/2,y-sz*.87,w,sz*1.7,9,K,.84*a)
 rc(x-w/2,y-sz*.87,w,sz*1.7,9,co,.145*a)
 rc(x-w/2,y-sz*.87,w,sz*1.7,9,co,.65*a,1.6)
 mid(label,x,y+sz*.345,sz,co,kind,a)
def top(w,title,sub='',col=C):
 disk(45,48,6,col);glow(45,48,28,col,.46)
 txt(title,68,61,34,col)
 if sub:txt(sub,w-54,60,29,F,'mb','right')
 line(35,88,w-37,88,col,1.5,.5)
def stamp(x,y,s,col,t,level=1,sz=33):
 if not level:return
 with local(x,y+sin(t*2.33)*3,level):
  w=tw(s,sz)+61
  path([(-w*.5,-34),(w*.5-18,-34),(w*.5,-16),(w*.5,34),(-w*.5,34)],K,0,.83,True)
  line(-w*.5,-31,-w*.5,31,col,5)
  line(-w*.5,34,w*.5,34,col,2,.74)
  mid(s,5,sz*.35,sz,F)
  spark(-w*.5,34,11,col)
def dust(s,t):
 # Suspended points in world space. Actual camera parallax rather than static stars.
 p=s.tar
 for j in range(51):
  x=-4.38+(j*3.57+sin(j*7+t*.13)*.13)%8.76
  y=(j*1.817+.143*t)%5.45
  z=(j*.93874)%9.24-5.4+p[2]
  u,v=s.project((x,y,z))
  if 0<u<1920 and 0<v<1080:
   a=.29+.27*cos(t*1.6+.27*j);disk(u,v,1.65+j%3*.51,C,a)
   if j%7==0:glow(u,v,13,C,a*.58)
def subtitles(t,cues,actors):
 satin(0,823,1920,257,[(K,0),('#02091B',.2),('#02081A',.81)],[0,.35,1])
 for a,b,st in cues:
  if a<=t<b:
   p=min(e(t,a,a+.064),1-e(t,b-.075,b))
   speaker=next((k for u,v,k,_ in actors if u<=(a+b)*.5<=v),-1)
   label=['PM','DEV','QA3-A','QA4-B'][speaker] if speaker>=0 else ''
   sz=48
   w=tw(st,sz)
   cw=tw(label,32,'mb')+46 if label else 0
   x=960-(w+cw)/2
   y=996+5*(1-p)
   rc(x-32,y-62,w+64+cw,87,15,'#020A18',p*.77)
   if label:
    txt(label,x,y-4,32,COL[speaker],'mb',a=p)
    line(x+cw-22,y-35,x+cw-22,y+1,COL[speaker],2,.64*p)
   txt(st,x+cw,y,sz,F,a=p)
   break
def progress(x,y,w,k,cl=C,h=15):
 rc(x,y,w,h,h/2,cl,.21)
 rc(x,y,w*cut(k),h,h/2,cl,.84)
 spark(x+w*cut(k),y+h/2,12,cl)
def picture(x,y,w,h,mode=0,verified=False):
 # Single 320px mobile viewport. Simulated captures are never labelled as device tests.
 with local(x,y,w/320):
  height=h*320/w
  rc(0,0,320,height,14,'#F3FAFF',.98)
  rc(14,16,4,height-32,2,'#2888CC')
  if not mode:
   txt('開發團隊的驗收',31,49,34,K)
   txt('…',273,48,32,'#A82B2B');line(269,57,303,57,'#CC6145',2)
  elif mode==1:
   txt('開發團隊的驗收紀錄',31,49,25,K)
  else:
   txt('開發團隊的驗收',31,49,34,K);txt('紀錄',31,91,34,'#1658A9')
  if verified:check(273,81,17,'#0C715A')
