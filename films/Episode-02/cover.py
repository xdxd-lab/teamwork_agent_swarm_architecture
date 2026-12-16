"""Title tableau, using the original production sets, puppets and glass. No outside art."""
from direct import *
import sys
def tableau(s,trial=0):
    # Left and right background workers stepping out of parallel lanes.
    t=BEATS["look"]
    lock(s,t)
    z=-7.45
    s.start(t,(-.09,1.61,z+9.13+trial*.08),(0,2.491,z),35.9,dof=.91)
    for k,i in [(2,-1),(3,1)]:
        a=8.20-.04*(k-2)
        player(s,k,i*3.637,z-.47,-i*.35,.747,yaw=.21*i,pitch=.028,look=-i*.46,halo=.98,smile=k==2,
               jump=(a,a+.83,.48+.18*(k-2)),gesture=('thumb' if k==2 else 'wave',1,i),bank=i*.068)
    player(s,0,-1.33,z+.15,.255,1.083,yaw=-.156,pitch=.06,look=.32,blink=1,halo=.7,bank=.073,
          ears=(.15,-.13),gesture=('offer',1.,1))
    player(s,1,1.452,z+.10,-.306,1.,yaw=.04,pitch=-.027,look=-.8,blink=1,mode=8,bank=-.04,
          gesture=('think',.98,-1))
    p0=s.anchors[0]['palm+']+arr([.135,.49,.087])
    s.chip(p0,.384,-.51,.24,-.24)
    buf=draw(s)
    for k,sg in [(2,-1),(3,1)]:
        x,y=s.project((sg*3.637,.042,z-.47))
        cl=[Y,PINK][k-2]
        portal(x,y,1.29,cl,t-.183*k)
        foldout(x,y,t,.49)
    x,y=s.project(p0)
    with local(x,y,1,17):
        oval(0,0,139,50,C,.6,2.8)
        spark(133,15,23,A);spark(-126,-18,14,F)
    for k in [2,3]:
        xy=at(s,k,'chest')
        with fade(.78):
            flow((x,y+77),(xy[0],xy[1]+194),.31 if k==2 else .68,COL[k],-126,1.07,.39,.52)
    satin(0,0,1920,382,[(K,.85),(K,.0)])
    with glass(960,133,1473,192,t,A,1.,.045,None,.893):
        mid('昨天四個人，今天怎麼只剩我們兩個？',737,140,79,F)
        mid('02     /     TEAMWORK    ×    AGENT SWARM',738,54,35,A,'h')
    satin(0,858,1920,222,[(K,0),(K,.92)])
    with local(960,1017):
        rc(-493,-43,986,82,23,DARK,.76)
        mid('常駐的夥伴，隨任務來去的助手',0,15,49,F)
    lens.surface.flushAndSubmit()
    return Image.fromarray(buf).convert('RGB')
if __name__=='__main__':
    draft='--proof' in sys.argv
    s=Floor(1280 if draft else 2560,4)
    frame=tableau(s)
    if draft:frame.save(WORK/'frames/cover.jpg',quality=95,subsampling=0)
    else:
        frame.save(ROOT/'Cover.jpg',quality=96,subsampling=0)
        frame.resize((880,495),Image.Resampling.LANCZOS).save(ROOT/'Cover-small.jpg',quality=91,subsampling=0)
