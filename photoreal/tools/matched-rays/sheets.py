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
def draw(v,name,mix,n,which=''):
    y={t:a for t,a,_ in MIXES}; P=S.load(KD+name+'.f32'); b=scene_lib(v); T=b.true(P)[16:-16,16:-16]; t=Tone(T); cells=[label(picture(T,t),f'{v}, {name}: truth'),label(np.full_like(picture(T,t),128),'difference from truth, 6 x display levels, grey = none')]; sg,B,_,_=M.spot(P)
    for m in mix.split(','):                                                       # e.g. A2, G8-y16
        which,s,tag=m[0],int(m[1]),m[2:]; lib=scene_lib(v,opts=dict(y=y[tag]),tag=tag)
        for c in which:
            x=M.G(P,s,table(s,sg),B) if c=='G' else {'A':M.A,'B':M.B,'C':M.C,'E':M.E,'F':M.F}[c](P,s); I=(M.moving(x,lib) if n=='move' else M.still(x,lib,(int(n),))[int(n)])[16:-16,16:-16]
            cells+=[label(picture(I,t),f"{x.name}, a ray per {s} x {s} px, step x {y[tag]:g}, {'moving' if n=='move' else str(n)+' frame'+'s'*(n!='1')}"),label(difference(I,T,t),'difference')]
    sheet(cells,2,f"{D}/sheets/{v}-{name}-{'moving' if n=='move' else 'frames-'+str(n)}.jpg")
if __name__=='__main__': draw(*sys.argv[1:])
