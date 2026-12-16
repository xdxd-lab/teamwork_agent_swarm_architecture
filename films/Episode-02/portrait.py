"""Native front and three-quarter lighting references for the PM headset."""
from pathlib import Path
import sys
from PIL import Image
from stage import Scene
import fox_headset
dest=Path('Episode-02/Boards')
proof='--proof' in sys.argv
if not proof:
    dest.mkdir(exist_ok=True)
w=1280 if proof else 2560
stage=Scene(w,w*9//16,2 if proof else 4,costume=fox_headset)
for j,(title,yaw,eye,mode) in enumerate([('PM-Fox',-.30,.54,1),('PM-Fox-Profile',-.967,.9,0)]):
    stage.start(1.82,(.11,2.98,9.16),(0,2.585,5.1),37.1,focus=3.72,dof=1.22)
    stage.actor(0,.055 if j else 0,0,5.1,turn=yaw*.80,yaw=yaw*.2,pitch=-.079,look=eye,
                mode=mode,blink=1,halo=.56,tilt=-.026 if not j else .016)
    pic=Image.fromarray(stage.shoot()).convert('RGB')
    pic.save(Path('work')/(title+'.jpg') if proof else dest/(title+'.png'),quality=96)
