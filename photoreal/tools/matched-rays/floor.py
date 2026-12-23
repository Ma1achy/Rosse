"""floor.py <view> x0,y0: where the error that no ray pattern removes comes from. An 80 x 48 px block after a point spread, for finer steps, filters and repeated random phases, against a march of 1/64 step."""
import sys; from scene import *; import methods as M, solve as S; from tone import Tone
v=sys.argv[1]; x0,y0=map(int,sys.argv[2].split(',')); P=S.load(D+'/kernels/rubin-1.f32'); xs=x0+.5*np.arange(160); ys=y0+.5*np.arange(96); I={}
def go(n,seed,**o): r=np.random.default_rng(seed).random((96,160)); a=np.concatenate([grid(v,1280,800,xs,ys[k:k+32],r[k:k+32],**o) for k in (0,32,64)])[...,1:4]; I[n]=M.conv(a.astype('f8'),P)[17:-16:2,17:-16:2]
go('1/64 step',1,fp=.5,y=1/64,x=.03)
for k in sys.argv[3:]:
    y,x,ph,fp=(float(a) for a in k.split(',')); go(f'y={y:g} x={x:g} fp={fp:g} x{ph:g}',2,fp=fp,y=y,x=x,ph=int(ph))
R=I['1/64 step']; t=Tone(R); m=R.mean((0,1))
for n,a in I.items():
    d=(a-R)/m; e=np.sqrt(((t.lab(a)-t.lab(R))**2).sum(-1)); print(f'{v} {n:26s} rms {100*np.sqrt((d**2).mean()):6.2f}%  bias {100*d.mean():+6.2f}%  local (bias out) {100*(d-d.mean((0,1))).std():6.2f}%  seen {100*(e>2.3).mean():5.1f}%',flush=True)
