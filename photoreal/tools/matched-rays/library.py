"""library.py <view> <kind> ...: rays at every half pixel of a 640 x 400 px window of the 1280 x 800 frame.
kinds: true (filter half a pixel, an eighth of the step), p0 p2 p4 p6 (the renderer's march at that eighth of a step), h0 h4 (half steps), q0 q4 (quarter steps). Saved as (800, 1280, 4) tau r g b."""
import sys; from scene import *
WIN=dict(sun=(240,130),disc=(500,280),face=(320,200),edge=(320,200),star=(320,200))
def spec(k):
    if k=='true': return None,dict(fp=.5,y=.125,x=.03)
    return int(k[1])/8,dict(fp=2,y={'p':1,'h':.5,'q':.25}[k[0]],x=.12)
if __name__=='__main__':
    v=sys.argv[1]; texts(); x0,y0=WIN[v]
    for k in sys.argv[2:]:
        f=f'{D}/lib/{v}-{k}.npy'
        if os.path.exists(f): continue
        p,o=spec(k); r=np.random.default_rng(5).random((800,1280)) if p is None else np.full((800,1280),p); out=[]
        for a in range(0,800,160): out.append(grid(v,1280,800,x0+.5*np.arange(1280)+0.,y0+.5*np.arange(a,a+160),r[a:a+160],**o)[...,:4])
        np.save(f+'.part.npy',np.concatenate(out)); os.rename(f+'.part.npy',f); print('library',v,k,flush=True)
