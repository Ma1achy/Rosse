"""swap.py <capture tag> [psf fwhm]: 'camera minus march' tested alone. One march frame's error (tent, blur) plus Gaussian camera noise of a chosen level:
full camera noise; the per-band missing variance; the missing covariance (rank-one form). Best case: the march's variance and covariance are known exactly, per block.
Prints total variance, low and high frequency power, and colour correlation, all against the camera's own noise (1, 1, 1, 0)."""
import sys
from table import *
c=Cap(sys.argv[1]); P=8; rng=np.random.default_rng(3); b,m=march(c,pick(c,coarse(c)),[f'p{j},x=.12,j={j}' for j in range(P)])
def meas(z):
    n=z.shape[1]; F=np.abs(np.fft.fft2(z,axes=(1,2)))**2/n**4*n*n; f=np.hypot(*np.meshgrid(np.fft.fftfreq(n),np.fft.fftfreq(n))); lo,hi=(f>0)&(f<.08),f>.3; C=np.einsum('jyxa,jyxb->ab',z,z)/z[...,0].size; return np.trace(C)/3,F[:,lo].mean(),F[:,hi].mean(),(C[0,1]/np.sqrt(C[0,0]*C[1,1])+C[1,2]/np.sqrt(C[1,1]*C[2,2]))/2
for R in (.1,.3,.6,.9):
    rows={k:[] for k in ('full','per band','covariance')}
    for x in m:
        f=x[...,1:4].astype('f8'); e,_=trim((f-f.mean(2,keepdims=True))*np.sqrt(P/(P-1))); r=np.stack([blur(rebuild(e[:,:,j]),c.psf)[8:-8,8:-8] for j in range(P)]); r-=r.mean((1,2),keepdims=True); s=r.reshape(-1,3).std(0); M=r/s*np.sqrt(R); C=np.cov(M.reshape(-1,3).T); w,U=np.linalg.eigh(np.eye(3)-C); L=U@np.diag(np.sqrt(np.maximum(w,0)))@U.T; g=rng.standard_normal(M.shape)
        for k,v in (('full',M+g),('per band',M+g*np.sqrt(1-R)),('covariance',M+g@L.T)): rows[k].append(meas(v))
    for k,v in rows.items(): a=np.median(v,0); print(f"march share {R:.1f} {k:11s} variance {a[0]:.2f} low f {a[1]:.2f} high f {a[2]:.2f} colour corr {a[3]:+.2f}",flush=True)
