"""The versions, on a library of rays traced at every half-pixel point of a window (truth, and the renderer's step length at eight phases).
A today; B rays aimed by the blur; C each ray spread by the blur; D C with dust filtered to the ray spacing; E core and wings; F split blur; G solved pattern, weights and finish.
Positions are half-pixel indices: pixel (n) has its centre at 2n + 1. Every function returns pixels after the point spread."""
import numpy as np, functools
from scipy.fft import rfft2,irfft2,next_fast_len
import solve as S
from scipy.ndimage import map_coordinates
FW=1
def conv(img,ker):
    """img (h,w[,3]) with centred ker (n,n) or (3,n,n); edges reflected"""
    r=ker.shape[-1]//2; r=min(r,img.shape[0]//2,img.shape[1]//2,120); c=ker.shape[-1]//2; k=ker[...,c-r:c+r+1,c-r:c+r+1]; k=k/k.sum((-1,-2),keepdims=True)
    a=np.pad(img.astype('f4'),((r,r),(r,r))+((0,0),)*(img.ndim-2),'reflect'); k=k.astype('f4'); sh=(next_fast_len(a.shape[0]+r),next_fast_len(a.shape[1]+r)); out=np.empty_like(img)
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
    """Dense light: L truth (2H,2W,3), X the march at eight or fewer phases (synthetic tests only)."""
    def __init__(s,L,X,margin=0): s.L,s.X,s.m=L,X,margin; s.h=(L.shape[0]-2*margin)//2; s.w=(L.shape[1]-2*margin)//2
    def take(s,ky,kx,p,off=(0,0),key=None):
        y=np.clip(ky+s.m+off[0],0,s.L.shape[0]-1); x=np.clip(kx+s.m+off[1],0,s.L.shape[1]-1); return s.X[np.minimum((p*s.X.shape[0]).astype(int),s.X.shape[0]-1),y,x]
    def true(s,P): return conv(s.L,P)[s.m+1::2,s.m+1::2][:s.h,:s.w]
class Traced(Lib):
    """The renderer's march at exactly the rays a version asks for (rays.cpp), kept on disk. (x0, y0): the picture's corner in the frame."""
    def __init__(s,L,dense,margin,view,corner,opts={},tag=''): Lib.__init__(s,L,None,margin); s.dense=dense; s.view=view; s.c=corner; s.o=opts; s.tag=tag
    def take(s,ky,kx,p,off=(0,0),key=None):
        if key is None:                                                             # rays aimed by the blur: from the dense set, whose phases are random
            y=np.clip(ky+s.m+off[0],0,s.L.shape[0]-1); x=np.clip(kx+s.m+off[1],0,s.L.shape[1]-1); return s.dense[y,x]
        import scene,os
        f=f"{scene.D}/rays/{s.view}{s.tag}-{key}-{off[0]}_{off[1]}.npy"
        if not os.path.exists(f):
            h,w=ky.shape; H,W=-(-h//2)*2,-(-w//16)*16; pad=lambda a:np.pad(a,((0,H-h),(0,W-w)),'edge'); q=scene.tiles(H,W); r=np.stack([s.c[0]+.5*(pad(kx)+off[1]),s.c[1]+.5*(pad(ky)+off[0]),pad(p)],-1).reshape(-1,3)[q]
            a=scene.rays(s.view,1280,800,r,**{'fp':2,'y':1,'x':.12,**s.o}); z=np.empty_like(a); z[q]=a; os.makedirs(scene.D+'/rays',exist_ok=True); p_=f'{f}.{os.getpid()}.npy'; np.save(p_,z.reshape(H,W,5)[:h,:w]); os.rename(p_,f)
        return np.load(f)[...,s.ch].astype('f8')
    ch=slice(1,4)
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
    return 2*s*y+(r[2]*2*s).astype(int),2*s*x+(r[1]*2*s).astype(int),r[0]
# ---- Each version: px(lib, frame, off) is that frame's image on pixels, a sum that may be averaged over frames or kept between them; fin(sum, n) is the picture after n frames.
class A:
    name='A today'; seam=True
    def __init__(s,P,sp,**k): s.K=coarse(P); s.sp=sp; s.P=P; s.B={}
    def rays(s,lib,j,off): return lib.take(*lattice(j,s.sp,lib.h,lib.w),off,f'L{s.sp}-{j%16}')
    def px(s,lib,j,off):
        V=s.rays(lib,j,off); u=lambda v:up(v,s.sp,lib.h,lib.w); return np.concatenate([u(V),u(tent(V))],-1)
    def fin(s,a,n): return conv(a[...,3:] if n==1 else a[...,:3],s.K)
class F(A):
    name='F split blur'
    def finish(s,first):
        if first not in s.B:
            # the rebuild as it is: the cell's box, the bilinear step, and on a first frame the 3 x 3 tent, on the half-pixel lattice
            q=2*s.sp; box=np.ones(q)/q; k=np.convolve(box,np.convolve(box,box))
            if first: z=np.zeros(2*q+1); z[[0,q,2*q]]=.25,.5,.25; k=np.convolve(k,z)
            if len(k)%2==0: k=np.convolve(k,[.5,.5])
            s.B[first]=nonneg(s.P,np.outer(k,k))
        return s.B[first]
    def fin(s,a,n): return conv(a[...,3:] if n==1 else a[...,:3],s.finish(n==1))
def nonneg(P,A,n=256,it=120):
    """pixel-grid B >= 0 with A * B nearest P; A on the half-pixel lattice"""
    Bs=[]; Ah=np.fft.rfft2(S.embed(A,n))
    for p in P:
        p=S.embed(p,n); p/=p.sum(); b=p.copy()
        for _ in range(it): b*=np.maximum(np.fft.irfft2(np.fft.rfft2(p/np.maximum(np.fft.irfft2(np.fft.rfft2(b)*Ah,(n,n)),1e-14))*np.conj(Ah),(n,n)),0); b/=b.sum()
        Bs.append(np.fft.fftshift(b))
    r=n//2-2; c=n//2; return coarse(np.array(Bs)[:,c-r:c+r+1,c-r:c+r+1])
class B:
    name='B aimed rays'
    def __init__(s,P,sp,**k):
        s.sp=sp; m=np.tensordot((.2126,.7152,.0722),P,1); s.m=m; s.P=P; s.r=P.shape[-1]//2; s.cy=np.cumsum(m.sum(1)); s.cx=np.cumsum(m,1)/np.maximum(m.sum(1,keepdims=True),1e-30)
    def px(s,lib,j,off):
        from scene import halton
        ch,cw=-(-lib.h//s.sp),-(-lib.w//s.sp); y,x=np.mgrid[:ch,:cw]; u=[(halton(j%16+1,b)+(BLUE[(y+d[1])%64,(x+d[0])%64]+.5)/4096)%1 for b,d in ((5,(0,0)),(2,(23,41)),(3,(47,13)))]
        iy=np.minimum(np.searchsorted(s.cy,u[2]*s.cy[-1]),2*s.r); ix=np.minimum((s.cx[iy]<u[1][...,None]).sum(-1),2*s.r)
        w=np.stack([s.P[b][iy,ix] for b in range(3)],-1)/np.maximum(s.m[iy,ix],1e-30)[...,None]
        V=lib.take(2*s.sp*y+s.sp+iy-s.r,2*s.sp*x+s.sp+ix-s.r,u[0],off); return up(np.concatenate([V*w,w],-1),s.sp,lib.h,lib.w)
    def fin(s,a,n): return a[...,:3]/np.maximum(a[...,3:],1e-9)
class C:
    name='C spread rays'
    def __init__(s,P,sp,**k): s.sp=sp; s.P=P; g=S.gaussian(.6*sp,int(5*sp)); s.g=np.stack([g]*3); s.K=P
    def raw(s,lib,j,off):
        """the frame's rays on the half-pixel lattice: light and a count"""
        ky,kx,p=lattice(j,s.sp,lib.h,lib.w); V=lib.take(ky,kx,p,off,f'L{s.sp}-{j%16}'); z=np.zeros((2*lib.h,2*lib.w,4),'f4'); ok=(ky<2*lib.h)&(kx<2*lib.w); z[ky[ok],kx[ok],:3]=V[ok]; z[ky[ok],kx[ok],3]=(2*s.sp)**2; z[...,:3]*=(2*s.sp)**2; return z
    def spread(s,z): c=np.repeat(z[...,3:],3,-1); return np.concatenate([conv(q,K)[1::2,1::2] for K in (s.K,s.g) for q in (z[...,:3],c)],-1)
    def px(s,lib,j,off): return s.spread(s.raw(lib,j,off))
    def fin(s,a,n):
        # where the spread has not reached a ray yet, a wider one does
        d=np.maximum(a[...,3:6],1e-12); t=np.clip(4*n*d-.0,0,1); return a[...,:3]/d*t+(1-t)*a[...,6:9]/np.maximum(a[...,9:],1e-12)
class D(C): name='D filtered dust'
class E(C):
    name='E core and wings'
    def __init__(s,P,sp,**k):
        C.__init__(s,P,sp); r=P.shape[-1]//2; y=np.abs(np.arange(-r,r+1))*.5; d=np.hypot(y[:,None],y[None]); R=max(2.5*sp,4); t=np.clip((R-d)/(.5*R)+.5,0,1); core=P*(t*t*(3-2*t)); s.f=core.sum((1,2)); s.K=core/s.f[:,None,None]; w=P-core; s.wing=coarse(w)
    def fin(s,a,n): c=C.fin(s,a,n); return s.f*c+(1-s.f)*conv(c,s.wing)
# ---- G
def spline(h=.5):
    a=np.abs(np.arange(-5,6)*h); k=np.where(a<1,4-a*a*(6-3*a),np.maximum(2-a,0)**3)/6; k=np.outer(k,k); return k/k.sum()
SPOTS=((.577,'spline'),(.45,.45),(.35,.35),(.29,'box'))
def spot_kernel(k):
    if k=='spline': return spline()
    if k=='box': b=np.array([.25,.5,.25]); return np.outer(b,b)
    return S.gaussian(k,8)
def leftover(P,B,A,n=256):
    """what A * B misses of P: share of a star's light misplaced, and the error (rms, of the light's own rms) on light with the dust's k^-3 spectrum, per band"""
    f=np.fft.fftfreq(n)*2; W=(np.hypot(f[:,None],f)**2+(1/64)**2)**-1.5; W[0,0]=0; star=[];light=[]
    for b,p in zip(B,P):
        z=np.zeros((2*b.shape[0]-1,)*2); z[::2,::2]=b; q=np.fft.fft2(S.embed(z,n))*np.fft.fft2(S.embed(A,n)); p=np.fft.fft2(S.embed(p/p.sum(),n)); q=q/q[0,0].real
        # pixels see the light at every second lattice point only, so B's repeats beyond the pixel's band act on what A passes there: count them as error
        star.append(.5*np.abs(np.fft.ifft2(q-p).real).sum()); light.append(float(np.sqrt((W*np.abs(q-p)**2).sum()/W.sum())))
    return star,light
def spot(P,limit=.01):
    """The light spot marched light is rebuilt with, so that a finish B >= 0 on pixels then gives P: the widest (up to the renderer's star spline) that leaves under `limit` on dust light, else the best.
    returns sigma, finish, leftover on stars, on light"""
    best=None
    for sg,k in SPOTS:
        A=spot_kernel(k); B=nonneg(P,A); st,li=leftover(P,B,A)
        if max(li)<=limit: return sg,B,st,li
        if best is None or max(li)<max(best[3]): best=(sg,B,st,li)
    return best
class G:
    """table: see table.py; B: the finish on pixels"""
    name='G solved'
    def __init__(s,P,sp,table,B,**k): s.sp=sp; s.t=table; s.B=B
    def rays(s,lib,j,off):
        t=s.t; m=t['x'].shape[1]; sp=s.sp; ch,cw=-(-lib.h//sp),-(-lib.w//sp); R=t['reach']; cy,cx=np.mgrid[-R:ch+R,-R:cw+R]; j%=t['x'].shape[0]
        # the step: the renderer's own 64 x 64 blue-noise mask turned by the frame's Halton point. A phase solved on the small tile repeats every tile, which shows on smooth light.
        from scene import halton
        old=t.get('phases')=='tile'; ph=t['ph'][j][cy%m,cx%m]/64 if old else (halton(j+1,5)+(BLUE[cy%64,cx%64]+.5)/4096)%1
        return lib.take(2*sp*cy+t['y'][j][cy%m,cx%m],2*sp*cx+t['x'][j][cy%m,cx%m],ph,off,f"{t.get('name','G' if old else 'M')}{sp}-{j}")
    def px(s,lib,j,off):
        V=s.rays(lib,j,off); t=s.t; F=t['x'].shape[0]; j%=F; m=t['x'].shape[1]; sp=s.sp; R=t['reach']; T=m*sp; py,px=np.mgrid[:lib.h,:lib.w]; o=2*R+1; c=V.shape[-1]; out=np.zeros((lib.h,lib.w,2*c+1))
        for k,w,z in ((t['k'][j],t['w'][j],0),(t['kr'][j],t['wr'][j]*F,c)):                 # rebuilt from this frame alone; and this frame's share of a sum over kept rays
            for q in range(k.shape[-1]):
                kk=k[py%T,px%T,q]; g=w[py%T,px%T,q][...,None]; out[...,z:z+c]+=g*V[py//sp+kk//o,px//sp+kk%o]
                if z: out[...,-1:]+=g
        return out
    prior=.1
    def merge(s,a,n,first):
        """the kept sum over its coverage. What it does not cover yet comes from the first frame rebuilt alone, which stays in the sum at `prior` of one frame's weight: one buffer on the GPU"""
        c=(a.shape[-1]-1)//2
        if n<=1: return a[...,:c]
        g=s.prior/n; return (a[...,c:2*c]+g*first)/(a[...,-1:]+g+1e-9)
    def fin(s,a,n,first=None): return conv(s.merge(a,n,a[...,:3] if first is None else first),s.B)
# ---- playing frames
def still(m,lib,ns=(16,)):
    """held view after n frames; sums are linear, so what is spread or stretched afterwards is done once"""
    acc=0; out={}; late=isinstance(m,C)
    for j in range(max(ns)):
        q=m.raw(lib,j,(0,0)) if late else m.px(lib,j,(0,0)); acc=acc+q
        if j==0: x=dict(first=q[...,:3]) if isinstance(m,G) else {}
        if j+1 in ns: q=acc/(j+1); out[j+1]=m.fin(m.spread(q) if late else q,j+1,**x)
    return out
def cubic(a,dy,dx):
    """a(y+dy, x+dx): the Catmull-Rom history fetch"""
    for ax,d in ((0,dy),(1,dx)):
        i=int(np.floor(d)); f=d-i
        if f==0: a=np.take(a,np.clip(np.arange(a.shape[ax])+i,0,a.shape[ax]-1),ax); continue
        w=[-.5*f+f*f-.5*f**3,1-2.5*f*f+1.5*f**3,.5*f+2*f*f-1.5*f**3,-.5*f*f+.5*f**3]; n=a.shape[ax]; a=sum(c*np.take(a,np.clip(np.arange(n)+i-1+q,0,n-1),ax) for q,c in enumerate(w))
    return a
def path(v=(1,3),frames=14): return [(t,((t-frames+1)*v[0],(t-frames+1)*v[1])) for t in range(frames)]
def moving(m,lib,v=(1,3),frames=14,keep=.1):
    """A panning camera, v half pixels a frame, older rays carried in the running sum; the last frame lands on off = 0. Spread rays keep their exact places; the others fetch their history with a cubic."""
    acc=None; late=isinstance(m,C)
    for t,o in path(v,frames):
        q=m.raw(lib,t,o) if late else m.px(lib,t,o); a=max(1/(t+1),keep)
        if acc is None: acc=q; continue
        if late: h=np.zeros_like(acc); h[:-v[0] or None,:-v[1] or None]=acc[v[0]:,v[1]:]
        else: h=cubic(acc,v[0]/2,v[1]/2)
        acc=(1-a)*h+a*q
    return m.fin(m.spread(acc) if late else acc,min(frames,16))
