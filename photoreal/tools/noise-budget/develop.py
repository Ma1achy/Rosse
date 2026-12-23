"""develop.py <capture tag> : telescope pictures of proto.py's planes on the CPU, in the files draw.mjs writes (.opt, .state, .rgba).
Light is the march alone plus, if <tag>.real.opt holds the renderer's own telescope image of 'same-step' (draw.mjs, renamed), everything else in that picture (stars, galaxies, sky). Checked against the renderer: within half a display level."""
import sys
from nb import *
t=sys.argv[1]; c=Cap(t); P=lambda v:rebuild(np.fromfile(f'{c.p}.{v}.planes','f4').reshape(c.H//2,c.W//2,12)[...,1:4].astype('f8'),False)
f=c.p+'.real.opt'; real=os.path.exists(f); s=P('same-step'); m=blur(s,c.psf,'edge'); rest=0
if real: # everything that is not marched; the two blurs differ by a few percent of a bright point, so keep only what clearly exceeds that
    q=np.fromfile(f,'f4').reshape(c.H,c.W,4)[...,:3].astype('f8')-m; rest=np.where(q>.05*m,q,0)
for v in ('same-step','today-moving','new-moving','today-still','new-still','truth'):
    o=(m if v=='same-step' else blur(P(v),c.psf,'edge'))+rest; st=meter(c,o); _,d=camera(c,st,o)
    f4(o).tofile(f'{c.p}.{v}.opt'); st.astype('f4').tofile(f'{c.p}.{v}.state')
    a=np.full((c.H,c.W,4),255,'u1'); a[...,:3]=np.clip(np.round(d*255),0,255); a.tofile(f'{c.p}.{v}.rgba')
