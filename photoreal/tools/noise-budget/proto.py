"""proto.py march <capture tag> <out dir>      : the CPU marches of a view: 16 frames as shipped, 16 with one field filter, a fine-step reference.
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
if __name__=='__main__':
    if sys.argv[1]=='march': do_march(*sys.argv[2:4])
