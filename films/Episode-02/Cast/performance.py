"""Independent acoustic review. Compare each take against the OTHER lines for the same voice."""
from consistency import *
from second import para
from check_la import la_detail
chosen=WORK/'chosen'
def main():
    byrole=defaultdict(list)
    data={}
    q={r['id'] for r in ROWS if '？' in r['text']}
    m=para()
    for row in ROWS:
        key=row['id']
        path=chosen/(key+'.wav')
        e,p=analysis(path)
        x,s=sf.read(path)
        f=pm.Sound(x,s).to_pitch(pitch_floor=75,pitch_ceiling=535)
        t=f.xs()
        hz=f.selected_array['frequency']
        a=hz>0
        h=hz[a];t=t[a]
        end=t[-1]
        last=[int(np.median(h[(t>(end-offset-.115)) & (t<=(end-offset))])) for offset in (.24,.12,0.) if np.any((t>(end-offset-.115)) & (t<=(end-offset)))]
        data[key]=dict(role=row['role'],pitchHz_P10_P50_P90=p,last_voiced_windows_hz=last,question=key in q,paraformer=decode(m,x,s)['text'])
        byrole[row['role']].append((key,e))
    for role,group in byrole.items():
        for key,e in group:
            centroid=unit(np.mean([z for k,z in group if k!=key],axis=0))
            other=unit(np.mean([z for r,items in byrole.items() if r!=role for k,z in items],axis=0))
            d=data[key]
            d.update(same_voice_cosine=round(float(e@centroid),3),other_voice_cosine=round(float(e@other),3))
            print(key,d['role'],d['pitchHz_P10_P50_P90'],d['last_voiced_windows_hz'],d['same_voice_cosine'],d['other_voice_cosine'],d['paraformer'])
    rec=json.loads((chosen/'asr.json').read_text())['02']
    data['02']['first_clause_particle']=la_detail(asr(),m,chosen/'02.wav',rec)
    (chosen/'performance.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
