"""Restore 48 kHz lines from archived raw takes, with no model inference or downloads."""
import hashlib
import shutil
import soundfile as sf
from dry import write
from takes import fit
from phrases import ROOT,WORK,ROWS,json
from audit_release import main as audit
def main():
    destination=WORK/'restored'
    destination.mkdir(exist_ok=True, parents=True)
    choices=json.loads((ROOT/'Choices.json').read_text())
    expected=json.loads((ROOT/'audit.json').read_text())
    digests={r['id']:r['sha256'] for r in expected['lines']}
    for row in ROWS:
        key=row['id']
        spec=choices[key]
        src=ROOT/'Originals'/(key+'.wav')
        original=json.loads(src.with_suffix('.json').read_text())
        assert original['reading']==spec['take'] and original['role']==row['role']
        x,sr=sf.read(src)
        wave,tempo=fit(x,sr,row,spec.get('shift',1.),spec.get('duration'),spec.get('max_gap'))
        dst=destination/src.name
        write(wave,dst)
        actual=hashlib.sha256(dst.read_bytes()).hexdigest()
        if digests[key]!=actual:raise RuntimeError(f'Line {key}: digest mismatch. Check the FFmpeg, libsndfile and Python package versions.')
    for name in ['measure.json','timing.json']:shutil.copyfile(ROOT/name,destination/name)
    audit(destination)
    print(f'{len(ROWS)} unchanged SHA-256 digests. Files are in {destination}.')
if __name__=='__main__':main()
