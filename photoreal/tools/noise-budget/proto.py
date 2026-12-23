"""proto.py march <capture tag> <out dir>      : the CPU marches of a view: 16 frames as shipped, 16 with the first frame's field filter (the noise reference), a fine-step reference.
proto.py planes <capture tag> <out dir> <share> [film variance r,g,b] : the half-resolution planes the raster reads, for inject.js, and what the budget decided.
Marches cover a centred 1024 x 640 pixel window; outside it every picture shows frame 0. The budget is dust-volume-spatial.wgsl and tile_class (dust-volume.ts), in numpy."""
import sys
from nb import *
from nb import march as run
WIN=(1024,640); F16=16
def window(c): w,h=WIN[0]//2,WIN[1]//2; return ((c.W//2-w)//2//16*16,(c.H//2-h)//2//8*8,w,h)
def frame(c,s,b):
    os.environ['KNOTS']='1'; _,m=run(c,[b],s); return m[0]
def do_march(t,o):
    c=Cap(t); w=window(c); full=(0,0,c.W//2,c.H//2); os.makedirs(o,exist_ok=True)
    jobs=[('zero',full,['z,x=.12,j=0'])]+[(f'same{k}',w,[f'a{j},x=.12,j={j}' for j in range(4*k,4*k+4)]) for k in range(4)]+[(f'today{k}',w,[f'a{j},x=.03,j={j}' for j in range(4*k,4*k+4)]) for k in range(4)]+[(f'ref{k}',w,[f'r,x=.12,y=.125,ph=1,j={20+k}']) for k in range(3)]
    for n,b,s in jobs:
        f=f'{o}/{t}.{n}.npy'
        if os.path.exists(f): continue
        os.environ['MARCH']='march-uncapped' if n.startswith('ref') else 'march'
        np.save(f+'.part.npy',frame(c,s,b).astype('f4')); os.replace(f+'.part.npy',f); print(t,n,flush=True)
def fold(a,b,w):
    """Running mean as the march writes it: light and column plain, depths weighted by column."""
    o=np.empty_like(a); o[...,:4]=a[...,:4]*(1-w)+b[...,:4]*w; p=(1-w)*a[...,:1]; q=w*b[...,:1]; k=q/np.maximum(p+q,1e-30); o[...,4:]=np.where(p+q>0,a[...,4:]*(1-k)+b[...,4:]*k,b[...,4:]); return o
def tented(a):
    m=a[...,:1]; o=np.empty_like(a); o[...,:4]=tent(a[...,:4]); d=tent(m); o[...,4:]=np.where(d>0,tent(a[...,4:]*m)/np.maximum(d,1e-30),a[...,4:]); return o
def shown(cap,flux,power,n):
    tot=np.maximum(flux,0).sum(-1); s=tot**2/np.maximum(power.sum(-1),1e-30); c=cap.cam; g=np.ones_like(s)
    if 1.5<c[43]<2.5 and c[3]==2: g=s/(s+25)*s/(s+400)
    elif .5<c[43]<1.5 and c[4]<.5 and c[42]>=0 and n>1: g=s/(s+400)
    return g[...,None]**2
def detector_power(cap,state,flux):
    k,bg,n=exposure(cap,state); mu=np.maximum(flux,0)*k+bg; pitch=1. if cap.ideal else cap.pitch; well=cap.well>0; v=np.where(well,np.minimum(mu,np.where(well,cap.well,1))+cap.read**2+cap.gain**2/12,mu); p=v*pitch**2/(n*np.maximum(k*k,1e-30)); return p*shown(cap,flux,p,n)
def ratio(cap,state,a,film=None):
    """March noise power over the camera's per 8 x 4 block, at texel resolution."""
    f=a[...,1:4].astype('f8'); p=np.pad(f,((1,1),(1,1),(0,0)),'edge'); L=lambda q,ax:2*np.take(q,range(1,q.shape[ax]-1),ax)-np.take(q,range(q.shape[ax]-2),ax)-np.take(q,range(2,q.shape[ax]),ax); e=L(L(p,0),1)**2/36
    h,w=f.shape[:2]; H4,W8=(h+3)//4,(w+7)//8; P=lambda q:np.pad(q,((0,H4*4-h),(0,W8*8-w),(0,0))).reshape(H4,4,W8,8,3).sum((1,3)); n=P(np.ones_like(f)); er,m=P(e)/n,P(f)/n
    V=np.array(film)*m*m if film is not None else detector_power(cap,state,m)
    return np.repeat(np.repeat((4*er/np.maximum(V,1e-37)).max(-1),4,0),8,1)[:h,:w]
def soften(a,r,share): x=np.clip((r/share-.5)/.5,0,1); s=(x*x*(3-2*x))[...,None].astype('f4'); return a*(1-s)+tented(a)*s
def tiles(ok):
    h,w=ok.shape; T=np.pad(ok,((0,-h%2),(0,-w%16)),constant_values=True); return np.repeat(np.repeat(T.reshape(T.shape[0]//2,2,-1,16).all((1,3)),2,0),16,1)[:h,:w]
def budget(cap,state,frames,share,film=None):
    """The sixteen budgeted frames. Returns what the first frame shows, what the last shows, and the frames each texel marched."""
    r=ratio(cap,state,frames[0],film); half=soften(frames[0],r,share); first=half; ok=r<=share; n=np.ones(ok.shape); mean=frames[0]
    for j in range(1,16):
        stop=tiles(ok); new=fold(half if j==1 else mean,frames[j],1/(j+1)); mean=np.where(stop[...,None],mean,new); n+=~stop; r=ratio(cap,state,mean,film); ok|=r<=share; half=soften(mean,r,share) if j<15 else mean
    return first,half,n
def average(fr,first=True):
    """As shipped: frame 0 through the tent, then plain means."""
    m=tented(fr[0]) if first else fr[0]
    for j in range(1,len(fr)): m=fold(m,fr[j],1/(j+1))
    return m
def load(t,o,n): return np.concatenate([np.load(f'{o}/{t}.{n}{k}.npy') for k in range(4)],2)
def planes(t,o,share,film=None,state=None):
    """Write <t>.<variant>.planes for inject.js; print the budget's decisions."""
    c=Cap(t); x,y,w,h=window(c); z=np.load(f'{o}/{t}.zero.npy')[:c.H//2,:c.W//2,0]; S,T=load(t,o,'same'),load(t,o,'today'); S=[S[:,:,j] for j in range(16)]; T=[S[0]]+[T[:,:,j] for j in range(1,16)]
    if state is None: q=blur(rebuild(z[...,1:4].astype('f8'))[:c.H,:c.W],c.psf,'edge'); state=meter(c,q)
    ref=[np.load(f'{o}/{t}.ref{k}.npy')[:,:,0] for k in range(3)]; first,last,n=budget(c,state,T,share,film); same=average(S,False); R0=ratio(c,state,S[0],film)
    V={'today-moving':tented(S[0]),'new-moving':first,'today-still':average(T),'new-still':last,'same-step':same,'truth':average(ref,False)}
    for k,a in V.items():
        q=(tented(z) if k.startswith('today') else z).copy(); q[y:y+h,x:x+w]=a[:h,:w]; q.astype('f4').tofile(f'{D}/{t}.{k}.planes')
    lit=S[0][...,1:4].sum(-1)>1e-3*np.median(S[0][...,1:4].sum(-1)[S[0][...,1:4].sum(-1)>0]); print(f"{t} {c.j['name']} share {share} state {np.round(state[:5],3)}: lit texels {100*lit.mean():.0f}%; ratio median {np.median(R0[lit]):.3g}; first frame within budget {100*(R0[lit]<=share).mean():.1f}% of texels; marches per tile over 16 frames: mean {n[lit].mean():.2f}, one frame {100*(n[lit]==1).mean():.0f}%, all sixteen {100*(n[lit]==16).mean():.0f}%",flush=True)
    return V,n,state
if __name__=='__main__':
    if sys.argv[1]=='march': do_march(*sys.argv[2:4])
    else: planes(sys.argv[2],sys.argv[3],float(sys.argv[4]),[float(v) for v in sys.argv[5].split(',')] if len(sys.argv)>5 else None)
