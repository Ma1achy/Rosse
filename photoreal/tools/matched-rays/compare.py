"""compare.py <view> [spacings] [point spreads ...]: every version on one scene, against truth and against the converged march of the renderer's own steps. Writes out/cmp-<view>-<spread>.json.
Rays a pixel = frames / spacing^2. Errors: rms % of the mean, share of pixels a person could see (CIELAB difference over 2.3 after the display curve), its 99th percentile."""
import sys,json,time,zlib,pickle; from scene import *; import methods as M, solve as S; from table import solve_table; from tone import Tone
KD=D+'/kernels/'; ALL=[f'{n}-{z}' for n in ('hst','jwst','sdss','rubin','eye') for z in ('4','1','0.25')]+['film-1']
MAR=48
# steps: file tag, step scale, spacings traced
MIXES=(('',1,(2,4,8)),('-y2',.5,(4,8)),('-y4',.25,(4,8)),('-y8',.125,(8,)))
def cached(f,make):
    os.makedirs(os.path.dirname(f),exist_ok=True)
    if not os.path.exists(f): t=make(); pickle.dump(t,open(f+str(os.getpid()),'wb')); os.rename(f+str(os.getpid()),f)
    return pickle.load(open(f,'rb'))
WIDE={2:'rubin-1',4:'rubin-1',8:'rubin-0.25'}                                       # the spread each spacing's places are solved for
def places(s,noise=.3): return cached(f'{D}/tab/places-{s}-{noise}.pkl',lambda:solve_table(S.load(KD+WIDE[s]+'.f32'),s,noise=noise,weights=False))
def table(s,sg,noise=.3,wn=None):
    """places are one set a spacing; weights depend on the spot's width and the rays' own noise only"""
    wn=noise if wn is None else wn; t=places(s,noise); return cached(f'{D}/tab/w-{s}-{sg:.3f}-{noise}-{wn}.pkl',lambda:solve_table(None,s,sigma_a=sg,noise=wn,given=t))
def scene_lib(v,kind='march',opts={},tag=''):
    from library import WIN,dense
    x0,y0=WIN[v]; M.BLUE=blue(v); return M.Traced(dense(v,'true'),dense(v,kind),MAR,v,(x0+MAR/2,y0+MAR/2),opts,tag)
def prepare(v,spacings=(2,4,8),modes=('still','move'),**k):
    lib=scene_lib(v,**k); P=S.load(KD+'rubin-1.f32')
    for s in spacings:
        for m in (M.A(P,s),M.G(P,s,places(s),None)):
            if 'still' in modes: [m.rays(lib,j,(0,0)) for j in range(16)]
            if 'move' in modes: [m.rays(lib,t,o) for t,o in M.path()]
class Judge:
    """Against truth; and with the march's own brightness error taken out (its ratio to truth over 20 px, `field`), which leaves what rays and rebuild do."""
    def __init__(s,T,tone,field): s.T=T[20:-20,20:-20]; s.tone=tone; s.L=tone.lab(s.T); s.m=s.T.mean((0,1)); s.f=field[20:-20,20:-20]
    def one(s,I): d=(I-s.T)/s.m; e=np.sqrt(((s.tone.lab(I)-s.L)**2).sum(-1)); return dict(rms=float(100*np.sqrt((d**2).mean())),bias=float(100*d.mean()),seen=float(100*(e>2.3).mean()),de99=float(np.percentile(e,99)))
    def __call__(s,I): I=I[20:-20,20:-20]; return dict(true=s.one(I),rays=s.one(I/s.f))
def bias_field(L,X,sigma=20):
    g=S.gaussian(sigma,int(5*sigma),.5); return (M.conv(X,g)/M.conv(L,g))[MAR+1:-MAR:2,MAR+1:-MAR:2]
def run(v,name,spacings,noise,which=None,lib=None):
    lib=lib or scene_lib(v); P=S.load(KD+name+'.f32'); T=lib.true(P); tone=Tone(T); J=Judge(T,tone,bias_field(lib.L,lib.dense)); R=dict(view=v,spread=name,rows=[]); C=M.conv(lib.dense,P)[MAR+1::2,MAR+1::2][:lib.h,:lib.w]; R['dense']=J(C)
    sg,B,st,li=M.spot(P); R.update(spot=sg,star=st,light=li)
    for s in spacings:
        ms=[c(P,s) for c in (M.A,M.B,M.C,M.E,M.F)]+[M.G(P,s,table(s,sg,noise),B)]
        for m in ms:
            if which and m.name[0] not in which: continue
            for n,I in {**M.still(m,lib,(1,2,4,8,16)),'move':M.moving(m,lib)}.items(): R['rows'].append(dict(version=m.name,s=s,n=n,**J(I)))
    return R
def line(r): return f"{r['version']:16s} s={r['s']} n={r['n']!s:4s} rays and rebuild: rms {r['rays']['rms']:6.2f}% seen {r['rays']['seen']:5.1f}% dE99 {r['rays']['de99']:5.1f} | against truth: rms {r['true']['rms']:6.2f}% bias {r['true']['bias']:+6.2f}% seen {r['true']['seen']:5.1f}%"
if __name__=='__main__':
    v=sys.argv[1]; sp=[int(x) for x in sys.argv[2].split(',')]; tag=os.environ.get('TAG','cmp')
    for name in sys.argv[3:] or ALL:
        t=time.time(); R=run(v,name,sp,float(os.environ.get('NOISE','.3')),os.environ.get('WHICH')); json.dump(R,open(f'{D}/{tag}-{v}-{name}.json','w'),indent=0); print(v,name,'spot',R['spot'],'light',np.round(R['light'],4),'dense',{k:round(x,2) for k,x in R['dense']['true'].items()},round(time.time()-t),'s',flush=True)
        if os.environ.get('SHOW'): [print(line(r)) for r in R['rows']]
