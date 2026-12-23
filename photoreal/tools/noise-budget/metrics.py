"""metrics.py <capture tag> <variant,...>: after inject.js has drawn the variants and 'same-step' (the converged march at the same step).
Each optical image goes through the detector with fresh noise and is compared with the truth: 'same-step' plus the true camera noise.
Inside the 1024 x 640 window: noise level, spectrum in four bands, distribution and colour correlation, over 64-pixel blocks of lit frame; then display levels."""
import sys
from nb import *
def opt(c,v): return np.fromfile(f'{c.p}.{v}.opt','f4').reshape(c.H,c.W,4)[...,:3].astype('f8')
def stats(n,sd,B=64):
    """n: noise image in units of the true camera sigma per band."""
    h,w=n.shape[0]//B*B,n.shape[1]//B*B; b=n[:h,:w].reshape(h//B,B,w//B,B,3).transpose(0,2,1,3,4).reshape(-1,B,B,3); b=b[sd[:h,:w].reshape(h//B,B,w//B,B).all((1,3)).ravel()]; b=b-b.mean((1,2),keepdims=True)
    F=np.abs(np.fft.fft2(b,axes=(1,2)))**2/B**4; f=np.hypot(*np.meshgrid(np.fft.fftfreq(B),np.fft.fftfreq(B))); P=[np.median(F[:,(f>=lo)&(f<hi)].sum(1).mean(-1)) for lo,hi in ((.01,.06),(.06,.15),(.15,.3),(.3,.8))]
    z=b/np.sqrt(np.maximum((b**2).mean((1,2),keepdims=True),1e-30)); C=[np.mean(z[...,i]*z[...,k]) for i,k in ((0,1),(1,2))]; big=np.mean(np.abs(b/np.sqrt(np.median((b**2).mean((1,2)))))>4); return np.sqrt(np.median((b**2).mean((1,2,3)))),P,np.median((z**4).mean((1,2,3))),C,big,len(b)
if __name__=='__main__':
    t=sys.argv[1]; c=Cap(t); st=np.fromfile(c.p+'.same-step.state','f4'); T=opt(c,'same-step'); x0,y0=(c.W-1024)//2,(c.H-640)//2; W=np.s_[y0:y0+640,x0:x0+1024]
    V,p,_,_=camera_variance(c,st,T); s=np.sqrt(V); lit=T.sum(-1)>.02*np.quantile(T.sum(-1),.9); m0,d0=camera(c,st,T,0,True)
    def row(name,I,seed):
        e,d=camera(c,st,I,seed); q=stats(((e-T)/s)[W],lit[W]); L=(d-d0)[W]*255; return name,q,np.sqrt(np.median(L[lit[W]]**2)),I
    ref=row('truth + camera',T,1); print(t,c.j['name'],'blocks',ref[1][5]); 
    for name,q,l,I in [ref]+[row(v,opt(c,v),2+k) for k,v in enumerate(sys.argv[2].split(','))]:
        r=ref[1]; only=np.sqrt(np.mean((((I-T)/s)[W][lit[W]])**2)); md=np.median(np.abs(((I-T)/s)[W][lit[W]])); print(f"  {name:16s} noise {q[0]/r[0]:.3f} x | power by band "+' '.join('%.2f'%(a/b) for a,b in zip(q[1],r[1]))+f" | kurtosis {q[2]:.2f} beyond 4 sigma {1e4*q[4]:.1f}e-4 | colour corr {q[3][0]:+.3f} {q[3][1]:+.3f} | march error alone, camera sigma: median {md:.3f} rms {only:.3f} | median display difference {l:.2f}",flush=True)
