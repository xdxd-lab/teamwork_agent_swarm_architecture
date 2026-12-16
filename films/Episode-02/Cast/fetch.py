"""Fetch only public Qwen3 TTS tensors and tokenizer assets, with integrity checks."""
import json,hashlib,subprocess,concurrent.futures,os,time
from pathlib import Path
HERE=Path(__file__).parent
models=json.loads((HERE/'Models.json').read_text())
def get(*params):
    return subprocess.check_output(['curl','--retry','3','--max-time','100','-fsSL',*params])
B=16*1024*1024
def chunk(f):
    file,start,end=f
    dst=root/file
    temp=dst.with_name(dst.name+f'.{start}')
    if not temp.exists() or temp.stat().st_size!=end-start+1:
        url=f'https://huggingface.co/{model}/resolve/{sha}/{file}'
        cmd=['-r',f'{start}-{end}'] if start or end==B-1 else []
        get(*cmd,'-o',str(temp),url)
        if temp.stat().st_size!=end-start+1:raise ValueError(str(temp)+' mismatched bytes '+str(temp.stat().st_size))
    return f
def main(kind='model'):
    global root,model,sha
    meta=models[kind]
    root=HERE/'work'/kind
    model=meta['id']
    sha=meta['sha']
    root.mkdir(exist_ok=True,parents=True)
    fs={}
    items=[]
    for f in meta['siblings']:
        name=f['rfilename']
        dst=root/name
        if name.startswith('.') or Path(name).is_absolute() or '..' in Path(name).parts:raise ValueError(name)
        if dst.is_file():
            with dst.open('rb') as stream:
                if hashlib.file_digest(stream,'sha256').hexdigest()!=f['sha256']:raise ValueError(name+' checksum mismatch')
            continue
        dst.parent.mkdir(parents=True,exist_ok=True)
        fs[name]=f
        for i in range(0,f['size'],B):
            items.append((name,i,min(i+B,f['size'])-1))
    now=time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        jobs=[ex.submit(chunk,k) for k in items]
        for j,res in enumerate(concurrent.futures.as_completed(jobs)):
            result=res.result()
            if j%8==0: print(j+1,len(jobs),round(time.time()-now,1),result,flush=True)
    for name,f in fs.items():
        dst=root/name
        tmp=dst.with_suffix('.tmp')
        digest=hashlib.sha256()
        with tmp.open('wb') as out:
            for i in range(0,f['size'],B):
                file=dst.with_name(dst.name+f'.{i}')
                block=file.read_bytes()
                out.write(block)
                digest.update(block)
        if f['sha256']!=digest.hexdigest():raise ValueError(name+' mismatched checksum')
        tmp.replace(dst)
        for i in range(0,f['size'],B):dst.with_name(dst.name+f'.{i}').unlink()
        print(name,'ok',flush=True)
if __name__=='__main__':main()
