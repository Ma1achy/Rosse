"""First look on made-up light (k^-3 spectrum, lognormal, plus a phase-dependent march error), before any scene."""
import sys,os,time; import numpy as np, methods as M, solve as S; from table import solve_table
K=os.environ['MR_DATA']+'/kernels/'
def field(n,alpha,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)*2; k=np.hypot(f[:,None],f); a=np.fft.ifft2(np.fft.fft2(r.normal(size=(n,n)))*(k**2+(1/64)**2)**(-alpha/4)).real; return a/a.std()
n=512+64; g=field(n,3.,0); L=np.exp(.5*g)[...,None]*np.array([1.,.8,.6]); e=[field(n,1.,7)*.03,field(n,1.,8)*.03]; c=2*np.pi*np.arange(8)/8
X=np.array([L*(1+np.cos(q)*e[0]+np.sin(q)*e[1])[...,None] for q in c]); lib=M.Lib(L,X,32); M.BLUE=np.random.default_rng(0).permutation(4096).reshape(64,64)
if os.path.exists(os.environ['MR_DATA']+'/scene/sun.blue'): from scene import blue; M.BLUE=blue('sun')
for name in sys.argv[1:]:
    P=S.load(K+name+'.f32'); T=lib.true(P); err=lambda I:100*np.sqrt((((I-T)/T.mean((0,1)))[16:-16,16:-16]**2).mean())
    for s in (2,4):
        t0=time.time(); ms=[c(P,s) for c in (M.A,M.B,M.C,M.F)]
        ms+=[M.G(P,s,solve_table(P,s,optimise=False)),M.G(P,s,solve_table(P,s))]; ms[-2].name='G random pattern'
        for m in ms: print(f'{name} s={s} {m.name:18s} one frame {np.mean([err(M.alone(m,lib,j)) for j in range(3)]):6.3f}%  held 2 {err(M.still(m,lib,2)):6.3f}%  4 {err(M.still(m,lib,4)):6.3f}%  8 {err(M.still(m,lib,8)):6.3f}%  16 {err(M.still(m,lib)):6.3f}%',flush=True)
        print(round(time.time()-t0,1),'s')
