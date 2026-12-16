"""Perform the locked cue prompts again on-device without overwriting the originals."""
from neural import *
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('ids',nargs='*')
    ids=p.parse_args().ids
    if ids and set(ids)-{r['id'] for r in ROWS}: p.error('Use two-digit line IDs 01 through 21.')
    destination=WORK/'rerecorded'
    destination.mkdir(exist_ok=True,parents=True)
    model=load_model(WORK/'model')
    for row in ROWS:
        key=row['id']
        if ids and key not in ids:continue
        md=json.loads((ROOT/'Originals'/(key+'.json')).read_text())
        mx.random.seed(md['seed'])
        pieces=list(model.generate(text=md['text'],voice=md['preset'],instruct=md['instruct'],
            temperature=md['temperature'],lang_code='chinese',max_tokens=math.ceil(12.5*(row['end']-row['start']+2.0)),
            top_p=.96,top_k=42,repetition_penalty=1.05))
        y=np.concatenate([np.asarray(z.audio,dtype='float32').ravel() for z in pieces])
        if not np.isfinite(y).all() or np.max(abs(y))<1.e-4:raise ValueError(key)
        dst=destination/(key+'.wav')
        sf.write(dst,y,pieces[0].sample_rate,subtype='FLOAT')
        import hashlib
        match=hashlib.sha256(dst.read_bytes()).digest()==hashlib.sha256((ROOT/'Originals'/dst.name).read_bytes()).digest()
        print(key,md['preset'],len(y)/pieces[0].sample_rate,'identical source' if match else 'new interpretation',flush=True)
