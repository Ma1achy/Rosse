"""sheets.py <view> <spread> <version spacing tag,...> <frames or move>, e.g. sun sdss-1 A2,C8-y16,G8-y16 16: truth and versions side by side, then the difference from truth raised. Each view is 3 x the pixels (1440 wide), nearest pixels, so what is shown is what was drawn."""
import sys; from compare import *; from PIL import Image,ImageDraw,ImageFont
def picture(I,t): return np.clip(np.round(t.codes(I)),0,255).astype('u1')
def difference(I,T,t,gain=6): d=t.codes(I)-t.codes(T); return np.clip(128+gain*d,0,255).astype('u1')
def label(a,s,zoom=3):
    im=Image.fromarray(a).resize((a.shape[1]*zoom,a.shape[0]*zoom),0); w,h=im.size; o=Image.new('RGB',(w,h+44),(16,16,16)); o.paste(im,(0,44)); ImageDraw.Draw(o).text((10,8),s,fill=(235,235,235),font=ImageFont.load_default(24)); return o
def sheet(cells,cols,f):
    w=max(c.size[0] for c in cells); h=max(c.size[1] for c in cells); o=Image.new('RGB',(cols*(w+8),-(-len(cells)//cols)*(h+8)))
    for i,c in enumerate(cells): o.paste(c,((i%cols)*(w+8),(i//cols)*(h+8)))
    os.makedirs(os.path.dirname(f),exist_ok=True); o.save(f,quality=90)
def star(P,lib,s,G=None,tau=None,flux=30000.,at=(150,250)):
    """a bright star behind all the dust at a pixel corner off the lane's middle: truth takes the dust at its own place; the versions read it from their rebuilt column under the star's spline"""
    k=np.fromfile(f'{SC}/{lib.view}.0.obs','f4')[36:39]; y,x=at; o=np.zeros((lib.h,lib.w,3))
    if tau is None:
        f=np.load(f'{D}/lib/{lib.view}-true.npy',mmap_mode='r'); t=float(f[MAR+2*y+1,MAR+2*x+1,0]); o[y,x]=np.exp(-k*t)
        return flux*M.conv(o,M.coarse(P))
    sp=lambda d:np.where(np.abs(d)<1,4-d*d*(6-3*np.abs(d)),np.maximum(2-np.abs(d),0)**3)/6
    for a in (-1,0,1):
        for b in (-1,0,1): o[y+a,x+b]=sp(np.array(a*1.))*sp(np.array(b*1.))*np.exp(-k*tau[y+a,x+b])
    return flux*M.conv(o,M.coarse(P) if G is None else G)
def draw(v,name,mix,n,lit=''):
    y={t:a for t,a,_ in MIXES}; P=S.load(KD+name+'.f32'); b=scene_lib(v); T0=b.true(P); m=T0.mean((0,1)); cut=lambda I:I[16:-16,16:-16]; T=cut(T0+(m*star(P,b,2) if lit else 0)); t=Tone(cut(T0)); cells=[label(picture(T,t),f'{v}, {name}: truth'),label(np.full_like(picture(T,t),128),'difference from truth, 6 x display levels, grey = none')]; sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P))
    for q in mix.split(','):                                                       # e.g. A2, G8-y16
        c,s,tag=q[0],int(q[1]),q[2:]; lib=scene_lib(v,opts=dict(y=y[tag]),tag=tag); x=M.G(P,s,table(s,sg),B) if c=='G' else {'A':M.A,'B':M.B,'C':M.C,'E':M.E,'F':M.F}[c](P,s); I=M.moving(x,lib) if n=='move' else M.still(x,lib,(int(n),))[int(n)]
        if lit:
            lib.ch=slice(0,1); z=M.A(P,s)
            if c=='G': f=[x.px(lib,j,(0,0)) for j in range(int(n))]; u=(sum(f)[...,1:2]/int(n)+.1/int(n)*f[0][...,:1])/(sum(f)[...,-1:]/int(n)+.1/int(n)) if int(n)>1 else f[0][...,:1]
            else: u=M.up(np.mean([z.rays(lib,j,(0,0)) for j in range(int(n))],0),s,lib.h,lib.w)
            lib.ch=slice(1,4); I=I+m*star(P,lib,s,x.B if c=='G' else None,u)
        I=cut(I); cells+=[label(picture(I,t),f"{x.name}, a ray per {s} x {s} px, step x {y[tag]:g}, {'moving' if n=='move' else str(n)+' frame'+'s'*(n!='1')}"),label(difference(I,T,t),'difference')]
    sheet(cells,2,f"{D}/sheets/{v}-{name}-{'moving' if n=='move' else 'frames-'+str(n)}{'-star' if lit else ''}.jpg")
if __name__=='__main__': draw(*sys.argv[1:])
