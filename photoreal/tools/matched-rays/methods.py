"""The versions, on a library of rays traced at every half-pixel point of a window (truth, and the renderer's step length at eight phases).
A today; B rays aimed by the blur; C each ray spread by the blur; D C with dust filtered to the ray spacing; E core and wings; F split blur; G solved pattern, weights and finish.
Positions are half-pixel indices: pixel (n) has its centre at 2n + 1. Every function returns pixels after the point spread."""
import numpy as np, functools
from scipy.fft import rfft2,irfft2,next_fast_len
import solve as S
from scipy.ndimage import map_coordinates
FW=4
def conv(img,ker):
    """img (h,w[,3]) with centred ker (n,n) or (3,n,n); edges reflected"""
    r=ker.shape[-1]//2; r=min(r,img.shape[0]//2,img.shape[1]//2,120); c=ker.shape[-1]//2; k=ker[...,c-r:c+r+1,c-r:c+r+1]; k=k/k.sum((-1,-2),keepdims=True)
    a=np.pad(img,((r,r),(r,r))+((0,0),)*(img.ndim-2),'reflect'); sh=(next_fast_len(a.shape[0]+r),next_fast_len(a.shape[1]+r)); out=np.empty_like(img)
    for b in range(1 if img.ndim==2 else img.shape[2]):
        x=a if img.ndim==2 else a[...,b]; q=k if k.ndim==2 else k[b]
        y=irfft2(rfft2(x,sh,workers=FW)*rfft2(q,sh,workers=FW),sh,workers=FW)[2*r:2*r+img.shape[0],2*r:2*r+img.shape[1]]
        if img.ndim==2: out[:]=y
        else: out[...,b]=y
    return out
def coarse(P):
    """the point spread on pixels, from the half-pixel one (which already holds the pixel's box)"""
    c=P.shape[-1]//2; k=P[:,c%2::2,c%2::2]; return k/k.sum((1,2),keepdims=True)
def truth(L,P): return conv(L,P)[1::2,1::2]
class Lib:
    """L: truth (2H,2W,3); X[k]: the renderer's march at phase k/8 (2H,2W,ch). A view shifted by `off` half pixels stands for a panning camera."""
    def __init__(s,L,X,margin=0): s.L,s.X,s.m=L,X,margin; s.h=(L.shape[0]-2*margin)//2; s.w=(L.shape[1]-2*margin)//2
    def take(s,ky,kx,p,off=(0,0)):
        y=np.clip(ky+s.m+off[0],0,s.L.shape[0]-1); x=np.clip(kx+s.m+off[1],0,s.L.shape[1]-1); return s.X[p%8,y,x]
    def true(s,P,off=(0,0)):
        return truth(s.L,P)[(s.m+off[0])//2:,(s.m+off[1])//2:][:s.h,:s.w] if (off[0]+s.m)%2==0 and (off[1]+s.m)%2==0 else conv(s.L,P)[s.m+off[0]+1::2,s.m+off[1]+1::2][:s.h,:s.w]
def up(V,s,h,w,shift=0.):
    """bilinear from cell centres to pixels, as the raster does"""
    y=(np.arange(h)+.5)/s-.5; x=(np.arange(w)+.5)/s-.5; g=np.meshgrid(y,x,indexing='ij'); return np.stack([map_coordinates(V[...,b],g,order=1,mode='nearest') for b in range(V.shape[-1])],-1)
def tent(a):
    for ax in (0,1):
        p=np.pad(a,[(1,1) if i==ax else (0,0) for i in range(a.ndim)],'edge'); n=a.shape[ax]; t=lambda i:np.take(p,range(i,i+n),ax); a=.25*t(0)+.5*t(1)+.25*t(2)
    return a
BLUE=None
def lattice(j,s,h,w):
    """today's jitter for spacing s: one ray in each s x s cell, Halton point rotated by blue noise"""
    from scene import halton
    ch,cw=-(-h//s),-(-w//s); y,x=np.mgrid[:ch,:cw]; r=[(halton(j%16+1,b)+(BLUE[(y+d[1])%64,(x+d[0])%64]+.5)/4096)%1 for b,d in ((5,(0,0)),(2,(23,41)),(3,(47,13)))]
    return 2*s*y+(r[2]*2*s).astype(int),2*s*x+(r[1]*2*s).astype(int),(r[0]*8).astype(int)
# ---- each version gives, for one frame, a pair (numerator, denominator) or an image to be averaged over frames, and a finish
class A:
    name='A today'
    def __init__(s,P,sp,**k): s.K=coarse(P); s.sp=sp
    def frame(s,lib,j,off): return lib.take(*lattice(j,s.sp,lib.h,lib.w),off)
    def show(s,V,lib,n): return conv(up(tent(V) if n==1 else V,s.sp,lib.h,lib.w),s.K)
class F(A):
    name='F split blur'
    def __init__(s,P,sp,**k):
        s.sp=sp; s.P=P; s.B={}
    def finish(s,first):
        if first not in s.B:
            # the rebuild as it is: the cell's box, the bilinear step, and on a first frame the 3 x 3 tent, measured on the half-pixel lattice
            q=2*s.sp; box=np.ones(q)/q; tri=np.convolve(box,box); k=np.convolve(box,tri)
            if first: z=np.zeros(2*q+1); z[[0,q,2*q]]=.25,.5,.25; k=np.convolve(k,z)
            if len(k)%2==0: k=np.convolve(k,[.5,.5])
            s.B[first]=nonneg(s.P,np.outer(k,k))
        return s.B[first]
    def show(s,V,lib,n): return conv(up(tent(V) if n==1 else V,s.sp,lib.h,lib.w),s.finish(n==1))
def nonneg(P,A,n=256,it=120):
    """pixel-grid B >= 0 with A * B nearest P; A on the half-pixel lattice"""
    Bs=[]; Ah=np.fft.rfft2(S.embed(A,n)); 
    for p in P:
        p=S.embed(p,n); p/=p.sum(); b=p.copy()
        for _ in range(it): b*=np.maximum(np.fft.irfft2(np.fft.rfft2(p/np.maximum(np.fft.irfft2(np.fft.rfft2(b)*Ah,(n,n)),1e-14))*np.conj(Ah),(n,n)),0); b/=b.sum()
        Bs.append(np.fft.fftshift(b))
    r=n//2-2; c=n//2; B=np.array(Bs)[:,c-r:c+r+1,c-r:c+r+1]; return coarse(B)
class B:
    name='B aimed rays'
    def __init__(s,P,sp,**k):
        s.sp=sp; r=P.shape[-1]//2; m=np.tensordot((.2126,.7152,.0722),P,1); rng=np.random.default_rng(3); s.m=m; s.P=P; s.r=r
        # inverse table of the mean spread along rows then columns, read with the renderer's own jitter
        s.cy=np.cumsum(m.sum(1)); s.cx=np.cumsum(m,1)/np.maximum(m.sum(1,keepdims=True),1e-30)
    def frame(s,lib,j,off):
        from scene import halton
        ch,cw=-(-lib.h//s.sp),-(-lib.w//s.sp); y,x=np.mgrid[:ch,:cw]; u=[(halton(j%16+1,b)+(BLUE[(y+d[1])%64,(x+d[0])%64]+.5)/4096)%1 for b,d in ((5,(0,0)),(2,(23,41)),(3,(47,13)))]
        iy=np.minimum(np.searchsorted(s.cy,u[2]*s.cy[-1]),2*s.r); ix=np.minimum((s.cx[iy]<u[1][...,None]).sum(-1),2*s.r)
        w=np.stack([s.P[b][iy,ix] for b in range(3)],-1)/np.maximum(s.m[iy,ix],1e-30)[...,None]
        V=lib.take(2*s.sp*y+s.sp+iy-s.r,2*s.sp*x+s.sp+ix-s.r,(u[0]*8).astype(int),off); return np.concatenate([V*w,w],-1)
    def show(s,V,lib,n): u=up(V,s.sp,lib.h,lib.w); return u[...,:3]/np.maximum(u[...,3:],1e-9)
class C:
    name='C spread rays'
    def __init__(s,P,sp,**k): s.P=P; s.sp=sp
    def frame(s,lib,j,off):
        ky,kx,p=lattice(j,s.sp,lib.h,lib.w); V=lib.take(ky,kx,p,off); z=np.zeros((2*lib.h,2*lib.w,4)); ok=(ky<2*lib.h)&(kx<2*lib.w); z[ky[ok],kx[ok],:3]=V[ok]; z[ky[ok],kx[ok],3]=1; return z
    def show(s,z,lib,n,P=None):
        P=s.P if P is None else P; num=conv(z[...,:3],P)[1::2,1::2]; den=conv(np.repeat(z[...,3:],3,-1),P)[1::2,1::2]
        # where the spread does not reach a ray, a wider one does
        out=num/np.maximum(den,1e-12); g=S.gaussian(.6*s.sp,6*s.sp); g=np.stack([g]*3); n2=conv(z[...,:3],g)[1::2,1::2]/np.maximum(conv(np.repeat(z[...,3:],3,-1),g)[1::2,1::2],1e-12); t=np.clip(den*(2*s.sp)**2/.25,0,1); return out*t+n2*(1-t)
class D(C): name='D filtered dust'
class E(C):
    name='E core and wings'
    def __init__(s,P,sp,**k):
        C.__init__(s,P,sp); r=P.shape[-1]//2; y=np.abs(np.arange(-r,r+1))*.5; d=np.hypot(y[:,None],y[None]); R=2.5*sp; t=np.clip((R-d)/(.5*R)+.5,0,1); core=P*(t*t*(3-2*t)); s.f=core.sum((1,2)); s.core=core/s.f[:,None,None]; wg=P-core; s.wing=coarse(wg)*(1-s.f)[:,None,None]
    def show(s,z,lib,n): c=C.show(s,z,lib,n,s.core); return s.f*c+conv(c,s.wing)*wsum(s.wing)
def wsum(k): return k.sum((1,2))
# ---- G
def spline(h=.5):
    x=np.arange(-5,6)*h; a=np.abs(x); k=np.where(a<1,4-a*a*(6-3*a),np.maximum(2-a,0)**3)/6; k=np.outer(k,k); return k/k.sum()
class G:
    """table: dict x, y, ph (frames, m, m), k, w (frames, T, T, keep), reach; B: finish (3,n,n) on pixels"""
    name='G solved'
    def __init__(s,P,sp,table=None,B=None,**k): s.sp=sp; s.t=table; s.B=nonneg(P,spline()) if B is None else B
    def frame(s,lib,j,off):
        t=s.t; F=t['x'].shape[0]; j%=F; m=t['x'].shape[1]; sp=s.sp; ch,cw=-(-lib.h//sp),-(-lib.w//sp); R=t['reach']; cy,cx=np.mgrid[-R:ch+R,-R:cw+R]
        ky=2*sp*cy+t['y'][j][cy%m,cx%m]; kx=2*sp*cx+t['x'][j][cy%m,cx%m]; V=lib.take(ky,kx,t['ph'][j][cy%m,cx%m],off); T=m*sp; py,px=np.mgrid[:lib.h,:lib.w]; o=2*R+1
        c=V.shape[-1]; out=np.zeros((lib.h,lib.w,2*c+1))
        for k,w,z in ((t['k'][j],t['w'][j],0),(t['kr'][j],t['wr'][j]*F,c)):                 # rebuilt from this frame alone; and this frame's share of a sum over kept rays
            for q in range(k.shape[-1]):
                kk=k[py%T,px%T,q]; g=w[py%T,px%T,q][...,None]; out[...,z:z+c]+=g*V[py//sp+kk//o,px//sp+kk%o]
                if z: out[...,-1:]+=g
        return out
    def merge(s,a,n):
        """alone, kept sum and its coverage, all averaged over n frames; what the kept rays do not cover yet comes from the lone frames"""
        c=(a.shape[-1]-1)//2
        if n<=1: return a[...,:c]
        g=s.lean*max(0.,1/n-1/16); return (a[...,c:2*c]+g*a[...,:c])/(a[...,-1:]+g+1e-9)
    lean=4.
    def show(s,a,lib,n): return conv(s.merge(a,n),s.B)
# ---- playing frames
def still(m,lib,n=16,at=0,off=(0,0)):
    acc=0
    for j in range(n): acc=acc+m.frame(lib,j+at,off)
    return m.show(acc/n,lib,n)
def alone(m,lib,j=0,off=(0,0)): return m.show(m.frame(lib,j,off),lib,1)
def cubic(a,dy,dx):
    """a(y+dy, x+dx), dy dx multiples of a half: the Catmull-Rom history fetch"""
    for ax,d in ((0,dy),(1,dx)):
        i=int(np.floor(d)); f=d-i; w=[-.5*f+f*f-.5*f**3,1-2.5*f*f+1.5*f**3,.5*f+2*f*f-1.5*f**3,-.5*f*f+.5*f**3]; n=a.shape[ax]; a=sum(c*np.take(a,np.clip(np.arange(n)+i-1+q,0,n-1),ax) for q,c in enumerate(w))
    return a
