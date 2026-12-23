"""Solves G ahead of time: for a point spread P (three bands, half-pixel grid), a ray spacing and a noise level,
(1) ray positions and step phases over a tile and over frames, (2) the weights that rebuild the marched light, (3) the finishing blur.
Lengths are pixels; positions sit on a half-pixel lattice. Everything downstream uses P = A * B: rays are rebuilt to A * light, stars are drawn as A, B is one pass over the sum."""
import numpy as np
F2=np.fft.rfft2; I2=np.fft.irfft2
def load(path):
    a=np.fromfile(path,'f4').astype('f8'); n=int(round((a.size//3)**.5)); k=a.reshape(3,n,n); b=np.array([.25,.5,.25])   # half-pixel box in the file; complete it to the pixel's box
    for ax in (1,2): k=.25*np.roll(k,1,ax)+.5*k+.25*np.roll(k,-1,ax)
    return k/k.sum((1,2),keepdims=True)
def gaussian(sigma,r,h=.5):
    x=np.arange(-r,r+1)*h; g=np.exp(-.5*(x/max(sigma,1e-3))**2); g=g[:,None]*g; return g/g.sum()
def embed(k,n):
    """centred kernel to an n x n periodic one"""
    r=k.shape[-1]//2; z=np.zeros((n,n))
    if 2*r+1>n: c=n//2-1; k=k[r-c:r+c+1,r-c:r+c+1]; r=c
    z[:2*r+1,:2*r+1]=k; return np.roll(z,(-r,-r),(0,1))
# ---------------------------------------------------------------- the finishing blur
def finish(P,sigma,n=512,it=200):
    """B >= 0 of unit sum with A * B nearest to P in least squares, A a Gaussian of `sigma` px. Returns B per band and the share of light misplaced, |A*B - P|_1 / 2."""
    Bs=[];err=[]; Ah=F2(embed(gaussian(sigma,min(n//2-1,int(12*sigma)+4)),n)).real
    for p in P:
        p=embed(p,n); p/=p.sum(); Ph=F2(p)
        # start from the regularised quotient, then multiply up (Richardson-Lucy keeps B >= 0 and the sum)
        b=np.maximum(I2(Ph*Ah/(Ah*Ah+1e-3),(n,n)),0)+1e-9*p.max(); b/=b.sum()
        for _ in range(it): b*=np.maximum(I2(F2(p/np.maximum(I2(F2(b)*Ah,(n,n)),1e-14))*Ah,(n,n)),0); b/=b.sum()
        Bs.append(b); err.append(.5*np.abs(I2(F2(b)*Ah,(n,n))-p).sum())
    return np.array(Bs),np.array(err)
def split(P,limit=.01,sigmas=(.35,.5,.6,.7,.85,1,1.2,1.4,1.7,2,2.4,2.8,3.4,4),floor=None):
    """the widest A the limit allows"""
    best=None
    for s in sigmas:
        B,e=finish(P,s,n=256,it=80)
        if e.max()>limit: break
        best=(s,B,e)
    return best
# ---------------------------------------------------------------- the pattern
def potential(P,period,alpha=3.,a_phase=.5):
    """kappa(dx): cost of two rays dx apart, from the light's spectrum k^-alpha beaten down into what P passes. Lattice step half a pixel, on the periodic tile."""
    n=period; m=max(1,int(np.ceil(256/n))); N=n*m; f=np.fft.fftfreq(N)*2; k=np.hypot(f[:,None],f[None,:])       # cycles a pixel
    W=(k**2+(1/64)**2)**(-alpha/2); W/=W.sum(); T=sum(w*np.abs(np.fft.fft2(embed(p,N)))**2 for w,p in zip((.2126,.7152,.0722),P))
    # error power of a pattern whose spectrum has a spike at g: sum_f T(f) W(f - g)
    K=np.fft.ifft2(np.fft.fft2(T)*np.conj(np.fft.fft2(W))).real; K=np.maximum(K,0)[::m,::m]   # at the tile's own frequencies
    kap=np.fft.ifft2(K).real; return kap/kap[0,0]
def pattern(P,s,m=8,frames=16,decay=.8,noise=.3,sweeps=12,seed=1,still=1.):
    """One ray in every s x s px cell of an m x m cell tile, for each frame. Greedy descent on the sum over pairs of kappa(dx) and, for the step phase, noise * kappa(dx) cos(2 pi dphase),
    each times decay^|dt| (moving, older rays reused) plus still / frames (held view). Returns x, y (half px inside the cell) and phase (eighths), arrays (frames, m, m)."""
    n=2*s*m; kap=potential(P,n); rng=np.random.default_rng(seed); q=2*s
    x=rng.integers(0,q,(frames,m,m)); y=rng.integers(0,q,(frames,m,m)); ph=rng.integers(0,8,(frames,m,m))
    dt=np.minimum(np.arange(frames),frames-np.arange(frames)); wt=decay**dt+still/frames
    c=np.cos(2*np.pi*np.arange(8)/8); si=np.sin(2*np.pi*np.arange(8)/8); K=np.fft.rfft2(kap)
    imp=np.zeros((3,frames,n,n)); I,J=np.mgrid[:m,:m]
    def put(t,j,i,sg): 
        a,b,p=j*q+y[t,j,i],i*q+x[t,j,i],ph[t,j,i]; imp[0,t,a,b]+=sg; imp[1,t,a,b]+=sg*c[p]; imp[2,t,a,b]+=sg*si[p]
    for t in range(frames):
        for j in range(m):
            for i in range(m): put(t,j,i,1)
    fld=np.fft.irfft2(np.fft.rfft2(imp)*K,(n,n))                                # each frame's field
    kk=np.tile(kap,(2,2))
    def move(t,j,i,sg):
        a,b,p=j*q+y[t,j,i],i*q+x[t,j,i],ph[t,j,i]; z=sg*kk[(n-a)%n:(n-a)%n+n,(n-b)%n:(n-b)%n+n]; fld[0,t]+=z; fld[1,t]+=c[p]*z; fld[2,t]+=si[p]*z
    order=[(t,j,i) for t in range(frames) for j in range(m) for i in range(m)]; last=None
    for sw in range(sweeps):
        rng.shuffle(order); moved=0
        for t,j,i in order:
            move(t,j,i,-1); w=wt[(np.arange(frames)-t)%frames]; sl=(slice(None),slice(None),slice(j*q,j*q+q),slice(i*q,i*q+q)); U=np.tensordot(w,fld[sl],(0,1))   # (3,q,q)
            E=U[0][...,None]+noise*(U[1][...,None]*c+U[2][...,None]*si); k=int(E.argmin()); a,b,p=np.unravel_index(k,E.shape)
            if E[a,b,p]<E[y[t,j,i],x[t,j,i],ph[t,j,i]]-1e-12: y[t,j,i],x[t,j,i],ph[t,j,i]=a,b,p; moved+=1
            move(t,j,i,1)
        if moved==0: break
    return x,y,ph
# ---------------------------------------------------------------- the rebuild weights
def covariance(sigma_a,noise,rmax=48.,h=.125,L=64.):
    """light: C(r) = exp(-r/L), the k^-3 spectrum of dust lanes. Tables of C, and of C blurred by A, on r; noise in units of the light's own mean square step over one pixel"""
    N=1024; g=.25; x=(np.arange(N)-N//2)*g; r=np.hypot(x[:,None],x[None,:]); C=np.exp(-r/L); f=np.fft.fftfreq(N,g); G=np.exp(-2*np.pi**2*sigma_a**2*f*f); H=G[:,None]*G
    Cf=np.fft.fft2(np.fft.ifftshift(C)); one=np.fft.fftshift(np.fft.ifft2(Cf*H).real); row=lambda a:a[N//2,N//2:]; X=np.arange(N//2)*g
    return X,row(C),row(one),noise*2*(1-np.exp(-1/L))
def weights(x,y,s,sigma_a,noise,reach=2,keep=16,positive=True):
    """For every pixel of the tile, the best weights (sum 1) on its `keep` nearest rays of the (2 reach + 1)^2 cells about it, aimed at A * light.
    x, y: (m,m) half px in the cell. Returns idx (T,T,keep) into the cell window and w (T,T,keep)."""
    m=x.shape[0]; T=m*s; X,C,CA,nug=covariance(sigma_a,noise); py,px=np.mgrid[:T,:T]; cy,cx=py//s,px//s; o=np.arange(-reach,reach+1); oy,ox=[a.ravel() for a in np.meshgrid(o,o,indexing='ij')]
    jj=(cy[...,None]+oy); ii=(cx[...,None]+ox); ry=jj*s+.5*y[jj%m,ii%m]; rx=ii*s+.5*x[jj%m,ii%m]                                # ray positions, px (left edge 0)
    dy=ry-(py[...,None]+.5); dx=rx-(px[...,None]+.5); d=np.hypot(dx,dy); k=np.argsort(d,-1,kind='stable')[...,:keep]
    tk=lambda a:np.take_along_axis(np.broadcast_to(a,d.shape),k,-1); X_,Y_,D=tk(dx),tk(dy),tk(d); K=k.shape[-1]
    c=lambda r,t:np.interp(r,X,t); M=np.zeros((T,T,K+1,K+1)); M[...,:K,:K]=c(np.hypot(X_[...,:,None]-X_[...,None,:],Y_[...,:,None]-Y_[...,None,:]),C)+nug*np.eye(K); M[...,K,:K]=M[...,:K,K]=1
    b=np.ones((T,T,K+1)); b[...,:K]=c(D,CA)
    on=np.ones((T,T,K),bool); w=np.linalg.solve(M,b[...,None])[...,:K,0]
    if positive:
        for _ in range(K):                                                       # active set: drop negative weights, solve again
            bad=on&(w<-1e-9)
            if not bad.any(): break
            on&=~bad; Q=M.copy(); g=np.concatenate([on,np.ones((T,T,1),bool)],-1); Q*=(g[...,:,None]&g[...,None,:]); Q+=np.eye(K+1)*(~g)[...,None]; w=np.linalg.solve(Q,(b*g)[...,None])[...,:K,0]
        w=np.maximum(w,0); w/=w.sum(-1,keepdims=True)
    return k,w

def reuse_weights(x,y,s,sigma_a,noise,reach=2,keep=12,near=5):
    """Weights for rays that are kept: solved for all frames of the cycle together, so each ray lands narrowly and the sum over the cycle is 1 at every pixel.
    From every frame a pixel sees its `near` nearest rays. Returns k, w (frames,T,T,near); a running sum of w is the coverage so far."""
    Fr,m,_=x.shape; T=m*s; X,C,CA,nug=covariance(sigma_a,noise); py,px=np.mgrid[:T,:T]; cy,cx=py//s,px//s; o=np.arange(-reach,reach+1); oy,ox=[a.ravel() for a in np.meshgrid(o,o,indexing='ij')]
    jj=cy[...,None]+oy; ii=cx[...,None]+ox; ry=jj*s+.5*y[:,jj%m,ii%m]; rx=ii*s+.5*x[:,jj%m,ii%m]; dy=ry-(py[...,None]+.5); dx=rx-(px[...,None]+.5); d=np.hypot(dx,dy)
    k=np.argsort(d,-1,kind='stable')[...,:near]; q=lambda a:np.take_along_axis(a,k,-1).transpose(1,2,0,3).reshape(T*T,Fr*near); X_,Y_,D=q(dx),q(dy),q(d); w=np.zeros((T*T,Fr*near)); c=lambda r,t:np.interp(r,X,t); K=Fr*near
    for a in range(0,T*T,64):
        u=slice(a,min(a+64,T*T)); x_,y_=X_[u],Y_[u]; M=np.zeros((x_.shape[0],K+1,K+1)); M[:,:K,:K]=c(np.hypot(x_[:,:,None]-x_[:,None,:],y_[:,:,None]-y_[:,None,:]),C)+nug*np.eye(K); M[:,K,:K]=M[:,:K,K]=1
        b=np.ones((x_.shape[0],K+1)); b[:,:K]=c(D[u],CA); g=np.ones_like(b,bool)
        for _ in range(12):
            Q=M*(g[:,:,None]&g[:,None,:])+np.eye(K+1)*(~g)[:,None]; v=np.linalg.solve(Q,(b*g)[...,None])[:,:K,0]; bad=g[:,:K]&(v<-1e-9)
            if not bad.any(): break
            g[:,:K]&=~bad
        v=np.maximum(v,0); w[u]=v/v.sum(1,keepdims=True)
    return k,w.reshape(T,T,Fr,near).transpose(2,0,1,3)
