"""Pitch statistics, voiced sections only."""
import numpy as np,soundfile as sf
from scipy import signal
from pathlib import Path

def pitch(y,s):
    # Short-time autocorrelation, corrected for the Hann window.
    if y.ndim>1:y=y.mean(axis=1)
    q=8000
    y=signal.resample_poly(y,q,s)
    w=380
    if len(y)<w: return np.array([])
    win=np.hanning(w); peak=np.quantile(abs(y),.90)
    mix=np.lib.stride_tricks.sliding_window_view(y,w)[::80].copy()
    mix=mix[(mix**2).mean(axis=1)>(.055*peak)**2]
    mix-=mix.mean(axis=1,keepdims=True)
    def corr(y):return np.fft.irfft(abs(np.fft.rfft(y,1024,axis=-1))**2,axis=-1)[...,:102]
    autocorr=corr(mix*win)/corr(win)
    r=autocorr/np.maximum(1e-14,autocorr[:,0:1])
    peaks=(r[:,1:-1]>r[:,2:])&(r[:,1:-1]>=r[:,:-2])
    peaks[:,:14]=False
    val=np.where(peaks,r[:,1:-1]-.06*np.log2(np.arange(1,r.shape[1]-1)/16),0.)
    ids=np.nonzero(val.max(axis=1)>.45)[0]
    lag=val.argmax(axis=1)[ids]+1
    a,b,c=r[ids,lag-1],r[ids,lag],r[ids,lag+1]
    lag=lag+.5*(a-c)/(a-2*b+c)
    return q/lag
def stats(x,s):
    f0=pitch(x,s)
    if len(f0)==0:return [0]*3
    return np.round(np.quantile(f0,[.10,.50,.90])).astype(int).tolist()
if __name__=="__main__":
    import sys
    for path in sys.argv[1:]:
        x,s=sf.read(path);print(path,round(len(x)/s,3),stats(x,s))
