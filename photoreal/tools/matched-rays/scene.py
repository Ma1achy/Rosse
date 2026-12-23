"""Shared pieces: running the ray evaluator, scene files, display tone. Images are (y, x, band)."""
import numpy as np,json,os,subprocess,glob,tempfile
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('MR_DATA',os.path.join(H,'out')); SC=os.path.join(D,'scene')
def texts():
    for f in glob.glob(SC+'/*.meta.json'):
        if not os.path.getsize(f): continue
        m=json.load(open(f)); t=f[:-10]
        with open(t+'.txt','w') as o:
            for n,x in m['tex'].items(): o.write(f"{n} {x['format']} {len(x['dims'])} "+' '.join(' '.join(map(str,q)) for q in x['dims'])+'\n')
def rays(view,W,Hh,xyp,frame=0,**o):
    """xyp: (n,3) x y phase; returns (n,5) tau r g b depth"""
    with tempfile.TemporaryDirectory(dir=D) as d:
        np.asarray(xyp,'f4').tofile(d+'/i'); subprocess.run([H+'/build/rays',SC,view,str(frame),str(W),str(Hh),d+'/i',d+'/o',*[f'{k}={v}' for k,v in o.items()]],check=True)
        return np.fromfile(d+'/o','f4').reshape(-1,5)
def tiles(h,w,th=2,tw=16):
    """order that visits an h x w grid in th x tw tiles, so 32 consecutive rays are neighbours; h, w multiples"""
    i=np.arange(h*w).reshape(h,w); return i.reshape(h//th,th,w//tw,tw).transpose(0,2,1,3).ravel()
def grid(view,W,Hh,xs,ys,phase,**o):
    """rays on the grid xs by ys (px), phase scalar or (h,w); returns (h,w,5)"""
    h,w=len(ys),len(xs); assert h%2==0 and w%16==0; q=tiles(h,w); X,Y=np.meshgrid(xs,ys); P=np.broadcast_to(phase,(h,w)); r=np.stack([X,Y,P],-1).reshape(-1,3)[q]
    a=rays(view,W,Hh,r,**o); z=np.empty_like(a); z[q]=a; return z.reshape(h,w,5)
def blue(view): return np.fromfile(f'{SC}/{view}.blue','<u2')[:4096].reshape(64,64)
def halton(i,b):
    f,r=1.,0.
    while i: f/=b; r+=f*(i%b); i//=b
    return r
def jitter(view,j,h,w):
    """the renderer's jitter (dust-volume-jitter.wgsl): step, x, y in [0,1) for frame j"""
    B=blue(view); y,x=np.mgrid[:h,:w]; p=[halton(j%16+1,b) for b in (5,2,3)]
    return [(p[d]+(B[(y+s[1])%64,(x+s[0])%64]+.5)/4096)%1 for d,s in enumerate(((0,0),(23,41),(47,13)))]
