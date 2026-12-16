"""Trace foot phase and screen pan with the actual shot functions, no GPU calls.
Used before the first full-resolution picture render has published its step list.
"""
from pathlib import Path
from math import pi, ceil
import json,os,sys
BASE=Path(__file__).resolve().parent
if __name__=='__main__':
    os.chdir(BASE.parents[1])
    sys.path[:0]=[str(BASE.parent),str(BASE.parents[1]/'src')]
    import stage, play, stations, memory

    class Trace:
        project=stage.Scene.project
        def start(self,t,eye,look,fov=41.,roll=0.,**kw):
            self.view=stage.camera(stage.arr(eye),stage.arr(look),roll)
            self.vp=stage.proj(fov,16/9)@self.view
            self.walks={}
            self.anchors={}
        def actor(self,k,x,y,z,*args,**kw):
            self.anchors[k]={'root':stage.arr((x,y,z))}
            return self.anchors[k]
        def add(self,*a,**kw): pass
    class EndOfBlocking(Exception):pass
    def stop(*a,**kw):raise EndOfBlocking()
    memory.draw=stations.draw=stop
    trace=Trace()
    fps=30;steps=[]
    for start,finish in [(14.35,18.77),(32.64,60.10)]:
        prev={}
        for j in range(ceil(start*fps),ceil(finish*fps)):
            t=j/fps
            trace.shot_time=t
            try:
                if t<36.92:memory.walk(trace,t,t>30.)
                else:stations.station(trace,t,int(t>=44.20)+int(t>=52.25))
            except EndOfBlocking:pass
            for k,(phase,amount,height) in trace.walks.items():
                if k in prev and int(phase/pi)>int(prev[k]/pi) and amount>.22 and height<.035:
                    x=trace.project(trace.anchors[k]['root'])[0]
                    steps.append([round(t,4),k,round(float(play.cut(x/1920)*1.5-.75),3),round(amount,3)])
            prev={k:params[0] for k,params in trace.walks.items()}
    (BASE/'contacts.json').write_text(json.dumps(steps,indent=1)+'\n')
    print(len(steps),'contacts',steps)
