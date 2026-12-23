"""extras.py stars|fly <view>: (stars) how well a star's dimming by dust is read from the rebuilt column; (fly) a camera that moves sideways, older rays reused at their own depth."""
import sys,json; from scene import *; import methods as M, solve as S; from compare import *
def stars(v,n=4000):
    from library import WIN,spec
    f=np.load(f'{D}/lib/{v}-true.npy'); k=np.fromfile(f'{SC}/{v}.0.obs','f4')[36:39]; lib=scene_lib(v); lib.ch=slice(0,1); P=S.load(KD+'rubin-1.f32'); R=[]
    r=np.random.default_rng(4); y=r.integers(40,2*lib.h-40,n); x=r.integers(40,2*lib.w-40,n); tau=f[y+MAR,x+MAR,0]; ok=(np.exp(-k[1]*tau)>.02)&(k[1]*tau>.1); y,x,tau=y[ok],x[ok],tau[ok]; want=np.exp(-k[None]*tau[:,None])
    def seen(T):
        got=np.zeros((len(y),3)); w0=0
        for a in range(-2,3):
            for b in range(-2,3):
                py,px=y//2+a,x//2+b; sp=lambda d:np.where(np.abs(d)<1,4-d*d*(6-3*np.abs(d)),np.maximum(2-np.abs(d),0)**3)/6; w=sp(py+.5-.5*y)*sp(px+.5-.5*x); got+=w[:,None]*np.exp(-k[None]*T[py,px]); w0=w0+w
        return got/w0[:,None]
    for s,step in ((2,1),(4,.25),(8,.0625)):
        lib=scene_lib(v,opts=dict(y=step),tag=f'-y{round(1/step)}' if step<1 else ''); lib.ch=slice(0,1); a=M.A(P,s); g=M.G(P,s,table(s,.577),None)
        V={'A one frame':M.up(M.tent(a.rays(lib,0,(0,0))),s,lib.h,lib.w),'A held':M.up(np.mean([a.rays(lib,j,(0,0)) for j in range(16)],0),s,lib.h,lib.w)}
        q=[g.px(lib,j,(0,0)) for j in range(16)]; V['G one frame']=q[0][...,:1]; V['G held']=g_merge(g,np.mean(q,0),q[0][...,:1])
        for n_,T in V.items(): e=100*(seen(T)/want-1); R.append(dict(s=s,step=step,version=n_,median=float(np.median(np.abs(e[:,1]))),p90=float(np.percentile(np.abs(e[:,1]),90)),bias=float(e[:,1].mean()))); print(v,'stars',len(y),R[-1],flush=True)
    json.dump(R,open(f'{D}/stars-{v}.json','w'))
def g_merge(g,a,first): g_=g.prior/16; return (a[...,1:2]+g_*first)/(a[...,-1:]+g_)
def fly(v,step,frames=12,keep=.1):
    """the eye slides right by `step` a frame and ends on the still view. A pixel's older light is fetched where its mean light depth says it was."""
    import os
    focal=float(np.fromfile(f'{SC}/{v}.0.obs','f4')[49]); base=scene_lib(v); P=S.load(KD+'rubin-1.f32'); T=base.true(P); J=Judge(T,Tone(T)); R=[]
    for s,y in ((2,1),(4,.25),(8,.0625)):
        a=M.A(P,s); g=M.G(P,s,table(s,.577),M.spot(P)[1])
        for m,keeps in ((a,False),(a,True),(g,False),(g,True)):
            acc=None
            for t in range(frames):
                o=(t-frames+1)*step; lib=scene_lib(v,opts=dict(dx=o,y=y),tag=(f'-fly{o:.5f}' if o else '')+(f'-y{round(1/y)}' if y<1 else '')); lib.ch=slice(1,5); q=m.px(lib,t,(0,0))
                if m is a: z=q[...,3]; q=np.delete(q,[3,7],-1)
                else: z=q[...,3]; q=np.concatenate([q[...,:3],q[...,4:7],q[...,8:]],-1)
                if acc is None or not keeps: acc=q
                else:
                    from scipy.ndimage import map_coordinates
                    yy,xx=np.mgrid[:lib.h,:lib.w].astype(float); xx+=focal*step/np.maximum(z,1e-3)                      # the eye went right: older light lies further right
                    h=np.stack([map_coordinates(acc[...,b],(yy,xx),order=3,mode='nearest') for b in range(acc.shape[-1])],-1); w=max(1/(t+1),keep); acc=(1-w)*h+w*q
            I=m.fin(acc,frames if keeps else 1); R.append(dict(s=s,y=y,version=m.name,reuse=keeps,shift_px=float(np.median(focal*step/np.maximum(z,1e-3))),**J(I))); print(v,step,s,m.name,'reuse' if keeps else 'alone',{k:round(x,2) for k,x in R[-1]['rays'].items()},round(R[-1]['shift_px'],2),flush=True)
    json.dump(R,open(f'{D}/fly-{v}-{step}.json','w'))
if __name__=='__main__': texts(); (stars if sys.argv[1]=='stars' else fly)(sys.argv[2],*map(float,sys.argv[3:]))
