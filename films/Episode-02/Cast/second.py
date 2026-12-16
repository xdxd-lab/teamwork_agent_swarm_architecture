from asr_check import *
def para():
    a=WORK/'paraformer'
    return sherpa_onnx.OfflineRecognizer.from_paraformer(paraformer=str(a/'model.int8.onnx'),tokens=str(a/'tokens.txt'),num_threads=2,provider='cpu')
if __name__=='__main__':
    import sys
    m=para()
    paths=[Path(p) for p in sys.argv[1:]] or sorted((WORK/'chosen').glob('*.wav'))
    for path in paths:
        x,s=load(path)
        rec=decode(m,x,s)
        print(path.parent.name,path.stem,rec['text'],flush=True)
