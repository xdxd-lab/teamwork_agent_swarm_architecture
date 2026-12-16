"""Create portable glTF 2.0 copies of the ray-traced meshes, with a static LED face."""
import io, json, struct
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import geometry as geom

def pack_u32(*x):
    return struct.pack('<'+'I'*len(x),*x)

def display(k, accent):
    im = Image.new('RGB',(1536,1152))
    d = ImageDraw.Draw(im)
    col = tuple(int(255*(.37+.63*v)**(1/2.2)) for v in accent)
    for sign in (-1,1):
        x=768+sign*300
        d.rounded_rectangle((x-64,382,x+64,642),radius=62,fill=col)
        if k==0:
            x=768+sign*465
            d.rounded_rectangle((x-77,665,x+77,713),radius=22,fill=(255,113,134))
        if k==2:
            x=768+sign*465
            d.rounded_rectangle((x-37,661,x+37,699),radius=15,fill=col)
    if k==1:
        d.rounded_rectangle((688,698,848,726),radius=13,fill=col)
    else:
        d.arc((642,480,894,732),50,130,fill=col,width=29)
    out=io.BytesIO()
    im.save(out,'PNG')
    return out.getvalue()

def write_glb(k,label):
    geom.make(k)
    data=bytearray()
    views=[]; access=[]; nodes=[]; meshes=[]; materials=[]
    def add(buf,target=None):
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(buf)}
        if target: view['target']=target
        views.append(view)
        data.extend(buf)
        data.extend(bytes(-len(data)%4))
        return len(views)-1
    def attr(a,kind,bounds=False):
        idx=kind=='SCALAR'
        acc=dict(bufferView=add(a.tobytes(),34963 if idx else 34962),
                 componentType=5125 if idx else 5126, count=len(a), type=kind)
        if bounds:
            acc.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        access.append(acc)
        return len(access)-1
    accent=[[.123,.85,.58],[.305,.382,.966],[1.,.488,.048],[.94,.34,.781],[.1,.72,.92]][k]
    base=[[.05,.27,.235],[.073,.082,.216],[.485,.112,.008],[.285,.091,.34],[.026,.126,.258]][k]
    for i,(name,tint,met,rough) in enumerate([
        ('shell',accent,.115,.32),('rim LED',accent,.115,.32),('trim',base,.38,.32),
        ('metal',[.48,.63,.79],.85,.22),('rubber',[.022,.027,.048],.37,.42),
        ('display',[.006,.012,.029],.07,.26),('beacon',[.12,1.,.81],.115,.32)]):
        m=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=tint+[1.0],
            metallicFactor=met,roughnessFactor=rough))
        if i in (1,6): m['emissiveFactor']=tint
        if i==5: m.update(emissiveFactor=[1.,1.,1.],emissiveTexture={'index':0})
        materials.append(m)
    for i,(name,material,v,n,f) in enumerate(geom.nodes):
        attrs={'POSITION':attr(v,'VEC3',True),'NORMAL':attr(n,'VEC3')}
        if material==5:
            uv=np.float32(v[:,:2]/[1.5,-1.125]+.5)
            attrs['TEXCOORD_0']=attr(uv,'VEC2')
        primitive=dict(attributes=attrs,indices=attr(f.ravel(),'SCALAR'),material=material)
        meshes.append(dict(name=name,primitives=[primitive]))
        nodes.append(dict(name=f'{label}_{i:02d}_{name}',mesh=i))
    if k!=4: face=add(display(k,accent))
    obj=dict(asset={'version':'2.0','generator':'Teamwork Film'},scene=0,
             scenes=[dict(name=label,nodes=list(range(len(nodes))))],
             nodes=nodes,meshes=meshes,accessors=access,bufferViews=views,
             buffers=[{'byteLength':len(data)}],materials=materials,
             images=[dict(bufferView=face,mimeType='image/png')] if k!=4 else [],textures=[dict(source=0)] if k!=4 else [])
    if k==4:
        del obj['images'],obj['textures']
        materials[5].pop('emissiveTexture')
    desc=json.dumps(obj,separators=(',',':')).encode()
    desc+=b' '*(-len(desc)%4)
    blob=b'glTF'+pack_u32(2,28+len(desc)+len(data))+pack_u32(len(desc))+b'JSON'+desc+pack_u32(len(data))+b'BIN\0'+data
    Path(f'models/{label}.glb').write_bytes(blob)

if __name__=='__main__':
    import rig
    Path('work/meshes').mkdir(exist_ok=True,parents=True)
    rig.export()
    stats=json.loads(Path('models/Rig.json').read_text())['models']
    stats.append(geom.build_event())
    write_glb(4,'Event')
    Path('models/Tessellation.json').write_text(json.dumps(stats,indent=2)+'\n')
