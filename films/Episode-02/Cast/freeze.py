"""Save original float takes and publish the validated dialogue to Cast/."""
from dry import publish
from phrases import *
import shutil,hashlib
def main():
    choices=json.loads((ROOT/'Choices.json').read_text())
    chosen=WORK/'chosen'
    audit=json.loads((chosen/'audit.json').read_text())
    spans=json.loads((chosen/'timing.json').read_text())
    measure=json.loads((chosen/'measure.json').read_text())
    dst=ROOT/'Originals'
    dst.mkdir(exist_ok=True)
    for row,check in zip(ROWS,audit['lines'],strict=True):
        key=row['id']
        assert check['id']==key and check['role']==row['role']
        assert check['lead_ms']<=40 and check['tail_ms']<=90
        assert check['sha256']==hashlib.sha256((chosen/(key+'.wav')).read_bytes()).hexdigest()
        assert measure[key]['source']==choices[key]
        assert ''.join(q[2] for q in spans[key])==row['text']
        src=WORK/'readings'/choices[key]['take']
        if not (src/(key+'.json')).exists():src=dst
        item=json.loads((src/(key+'.json')).read_text())
        assert item['reading']==choices[key]['take']
        assert item['preset']==('serena' if row['role']=='PM' else 'ryan')
        if src!=dst:
            for ext in ('.wav','.json'):shutil.copy2(src/(key+ext),dst/(key+ext))
    publish(chosen)
    for fn in ['asr.json','audit.json','performance.json']:shutil.copy2(chosen/fn,ROOT/fn)
    print('Published',len(ROWS),'lines.')
if __name__=='__main__':main()
