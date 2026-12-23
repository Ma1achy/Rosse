"""The evaluator against the renderer's own march texture, frame for frame (software WebGPU)."""
import sys; from scene import *
texts()
for v in sys.argv[1:]:
    ref=np.fromfile(f'{SC}/{v}.out','f4').reshape(128,128,4); y,x=np.mgrid[:128,:128]; best=None
    for j in (0,1,2,15):
        s,jx,jy=jitter(v,j,128,128); r=np.stack([2*x+2*jx,2*y+2*jy,s],-1).reshape(-1,3); q=tiles(128,128); a=rays(v,256,256,r[q],froxel=1 if j==0 else 0,x=.12); z=np.empty_like(a); z[q]=a; z=z.reshape(128,128,5)[...,:4]
        e=np.abs(z-ref).mean((0,1))/ref.mean((0,1)); print(v,'jitter',j,'mean |difference| / mean',e,'mean ratio',z.mean((0,1))/ref.mean((0,1)))
