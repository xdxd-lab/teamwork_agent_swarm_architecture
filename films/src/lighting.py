"""Prepare world-space rest meshes for self-occlusion baking.
The rest pose is used only for short-distance contact around seams and joints."""
from stage import readchip
import rig,numpy as np,json,struct
from pathlib import Path
def data(k):
 if k==4:return readchip(4)
 return rig.build(k)
def shape(k,pieces):
 pose={'head':np.eye(4)} if k==4 else rig.pose(k,clock=0)
 xyz=[];norm=[];ix=[];nn=0
 for name,label,mat,pos,n,idx in pieces:
  mat=pose[name]
  xyz.append(pos@mat[:3,:3].T+mat[:3,3])
  norm.append(n@mat[:3,:3].T)
  ix.append(idx.reshape(-1,3)+nn);nn+=len(pos)
 p=np.concatenate(xyz).astype('<f4');no=np.concatenate(norm).astype('<f4');f=np.concatenate(ix).astype('<u4')
 return p,no,f
if __name__=='__main__':
 Path('work/lighting').mkdir(exist_ok=True,parents=True)
 for k in range(5):
  p,no,f=shape(k,data(k))
  dst=Path(f'work/lighting/{k}.mesh')
  dst.write_bytes(struct.pack('<II',len(p),len(f))+p.tobytes()+no.tobytes()+f.tobytes())
  print('Rest pose',k,len(p),len(f))
