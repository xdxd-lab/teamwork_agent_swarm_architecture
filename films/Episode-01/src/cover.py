"""Two portrait setups with the same rig, materials and lighting as the film."""
from cinema import *
import argparse
def storepic(buf,name,proof):
 lens.surface.flushAndSubmit()
 image=Image.fromarray(buf).convert('RGB')
 image.save('work/test-'+Path(name).name if proof else name,quality=96,subsampling=0)
 image.resize((1024,576),Image.Resampling.LANCZOS).save('work/look-'+Path(name).name,quality=94,subsampling=0)

def render_art(proof):
 w=1280 if proof else 2560
 s=Scene(w,w*9//16,2 if proof else 4)
 t=7.637
 for sample in [0,1]:
  z=5.72
  room(s,t,(0,1.68,z+8.28+sample*.19),(0,2.14-.18*sample,z),38.6,dof=.97)
  for i,k in enumerate([2,0,1,3]):
   side=1 if i<2 else -1
   outer=k>=2
   x=-side*(3.57 if outer else 1.388)
   zz=z+(-.72 if outer else .19)
   size=(.793 if outer else .953)
   s.actor(k,x,0,zz,turn=side*(.36 if outer else .27),scale=size,phase=(i+.17)*pi,walk=.13 if sample else .56,
           pitch=-.036,yaw=side*(-.11 if outer else .017),look=.42*side,
           reach=0 if outer else .94*side,wave=.82 if outer and not sample else 0,
           mode=1 if k in [2,1] and not sample else 0,halo=.65,blink=1,tilt=-side*.03)
  chip=(0,2.03,z+.72)
  s.chip(chip,.405,.55,.12,.42)
  buf=s.shoot();layer(buf);dust(s,t)
  cx,cy=s.project(chip)
  for i in range(2):
   x,y=plane(s,i,1 if i==0 else -1)
   flow((x,y),(cx,cy+32),.86 if i==0 else .74,COL[i],22,1.18,.46,.86)
   spark(x,y,24,COL[i],.92)
  with local(cx,cy,1,-17):
   oval(0,0,132,46,C,.41,2)
   spark(125,14,16,C)
   spark(-115,-24,12,A)
  if not sample:
   with glass(957,162,1132,243,t,A,1,.045,None,.8):
    mid('消失的「紀錄」',566,131,115,F)
    mid('TEAMWORK    ×    AGENT SWARM',569,201,42,A,'h')
   satin(0,880,1920,200,[(K,0),(K,.84)])
   mid('從一張截圖，看懂事件驅動與團隊分工',960,1031,45,F)
   storepic(buf,'Cover.jpg',proof)
  else:
   with glass(960,100,975,118,t,C,1,0,None,.82):
    mid('TEAMWORK    /    3D CAST',487,79,52,F,'h')
   for k in [0,1,2,3]:
    stamp(at(s,k,'root')[0],961,codes[k]+'  '+labels[k],COL[k],t,1,34)
   stamp(960,cy+230,'EVENT',C,t,.9,30)
   storepic(buf,'models/Preview.jpg',proof)
def details(proof):
 # Render four inspection portraits and two rack close-ups, outside the film.
 w=1280 if proof else 2560
 sc=Scene(w,w*9//16,4)
 img=Image.new('RGB',(w,w*9//16),(6,15,26));pad=w//154
 time=7.637
 for i in range(6):
  if i<4:
   x=[-1.3,1.75,1.36,1.21][i]
   room(sc,time,(x,2.73,3.79),(0,2.30,0),35.8,dof=.83)
   sc.actor(i,0,0,0,turn=x*.042,pitch=-.038,look=x*.31,blink=1.)
  elif i==4:
   room(sc,time,(1.73,3.48,.63),(4.637,3.24,.082),35.8,dof=.14)
  else:
   room(sc,time,(2.25,1.84,.71),(4.637,1.46,0),41.7,dof=.22)
  buf=sc.shoot()
  scene=Image.fromarray(buf).convert('RGB')
  row=i//3;col=i%3
  rect=(col*w//3+pad,row*img.height//2+pad,(col+1)*w//3-pad,(row+1)*img.height//2-pad)
  ww,hh=rect[2]-rect[0],rect[3]-rect[1]
  half=round(scene.height*.5*ww/hh)
  scene=scene.crop((w//2-half,0,w//2+half,scene.height))
  img.paste(scene.resize((ww,hh),Image.Resampling.LANCZOS),rect)
 img.save('work/detail.jpg' if proof else 'models/Details.jpg',quality=96,subsampling=0)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--proof',action='store_true')
 small=parser.parse_args().proof
 render_art(small)
 details(small)
