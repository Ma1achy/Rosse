"""library.py <view> ...: the dense sets, a ray every half pixel of a 528 x 318 px window of the 1280 x 800 frame, step phase at random: `true` (filter half a pixel, a 32nd of the step) and `march` (the renderer's own steps). Then every ray compare.py will ask for."""
import sys; from scene import *
WIN=dict(sun=(296,171),disc=(556,321),face=(376,241),edge=(376,241),star=(376,241))
def spec(k):
    return dict(true=dict(fp=.5,y=1/32,x=.03),march=dict(fp=2,y=1,x=.12),half=dict(fp=2,y=.5,x=.12),quarter=dict(fp=2,y=.25,x=.12),wide=dict(fp=4,y=1,x=.12))[k]
def dense(v,k):
    f=f'{D}/lib/{v}-{k}.npy'
    if not os.path.exists(f):
        x0,y0=WIN[v]; r=np.random.default_rng(5).random((636,1056)); out=[grid(v,1280,800,x0+.5*np.arange(1056),y0+.5*np.arange(a,min(a+106,636)),r[a:a+106],**spec(k))[...,:4] for a in range(0,636,106)]; np.save(f+'.part.npy',np.concatenate(out)); os.rename(f+'.part.npy',f)
    return np.load(f)[...,1:4].astype('f8')
if __name__=='__main__':
    texts()
    for v in sys.argv[1:]:
        for k in ('true','march'): dense(v,k); print('dense',v,k,flush=True)
        import compare; compare.prepare(v); print('rays',v,flush=True)
        for tag,y,sp in compare.MIXES[1:]: compare.prepare(v,sp,opts=dict(y=y),tag=tag); print('rays',v,tag,flush=True)
