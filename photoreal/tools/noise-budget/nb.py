"""Shared pieces of the noise-budget study: captures, the CPU march, its rebuild, the point spread, the meter, the detector and the display.
Arrays are (h, w, 3). Flux is nMgy per render pixel, as in the renderer. Needs numpy and scipy; build.sh first; NB_DIR holds the captures."""
import numpy as np, json, os, subprocess, tempfile
from scipy.fft import rfft2, irfft2, next_fast_len
H=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('NB_DIR','.'); NP=os.environ.get('NP','4')
TMP=tempfile.mkdtemp(prefix='nb-'); LU=np.array([.2126,.7152,.0722])
class Cap:
    """One captured view and mode."""
    def __init__(s,t):
        s.t=t; s.p=f'{D}/{t}'; s.j=json.load(open(s.p+'.json')); s.cam=np.fromfile(s.p+'.cam','f4'); s.ae=np.fromfile(s.p+'.ae','f4'); s.obs=np.fromfile(s.p+'.0.obs','f4')
        s.W,s.H=int(s.obs[24]),int(s.obs[25]); s.area=s.obs[28]; c=s.cam
        s.conv,s.bg,s.pitch,s.units,s.count=c[16:19],c[20:23],c[24],c[25],int(c[27]); s.gain,s.read,s.well,s.dark=c[44:47],c[48:51],c[52:55],c[56:59]; s.ideal=c[4]>.5; s.eye=c[13]>.5; s.program=c[43]; s.fn,s.sec=c[40],c[41]
        s.psf=None
        if os.path.exists(s.p+'.psfj'): s.j.update(json.load(open(s.p+'.psfj')))
        if os.path.exists(s.p+'.psf'): r=s.j['radius']; s.psf=np.fromfile(s.p+'.psf','f4').reshape(3,2*r+1,2*r+1).astype('f8')
def march(cap,blocks,settings):
    """blocks [(x,y,w,h)] in half-resolution texels (snapped to 16 x 8 tiles). Returns per block (h,w,setting,12): tau, rgb, counters."""
    f=TMP+'/m.f32'; b=[((x//16)*16,(y//8)*8,(w+15)//16*16,(h+1)//2*2) for x,y,w,h in blocks]
    subprocess.run([H+'/../transport-split/build/'+os.environ.get('MARCH','march'),D,cap.t,'0',';'.join('%d:%d:%d:%d'%q for q in b),f,*settings],check=True,env={**os.environ,'NP':NP})
    a=np.fromfile(f,'f4').reshape(-1,len(settings),12); out=[]; o=0
    for x,y,w,h in b: out.append(a[o:o+w*h].reshape(h,w,len(settings),12)); o+=w*h
    return b,out
def tent(a):
    """dust-volume-spatial.wgsl"""
    for ax in (0,1):
        p=np.pad(a,[(1,1) if i==ax else (0,0) for i in range(a.ndim)],'edge'); n=a.shape[ax]; t=lambda i:np.take(p,range(i,i+n),ax); a=.25*t(0)+.5*t(1)+.25*t(2)
    return a
def up(a):
    """Bilinear to the render grid, as tile-radiative-raster.wgsl dv_setup: u = pixel/2 - 1/4."""
    for ax in (0,1):
        n=a.shape[ax]; u=np.arange(2*n)*.5-.25; j=np.floor(u).astype(int); f=(u-j).reshape([-1 if i==ax else 1 for i in range(a.ndim)]); a=np.take(a,np.clip(j,0,n-1),ax)*(1-f)+np.take(a,np.clip(j+1,0,n-1),ax)*f
    return a
def rebuild(a,first=True): return up(tent(a) if first else a)
def blur(a,psf,edge='reflect'):
    """Point spread per band. The frame edge is reflected (the renderer renormalises the flux that leaves)."""
    if psf is None: return a
    r=psf.shape[-1]//2; r=min(r,min(a.shape[:2])-1); c=psf.shape[-1]//2; k=psf[:,c-r:c+r+1,c-r:c+r+1]; p=np.pad(a,((r,r),(r,r),(0,0)),edge); s=[next_fast_len(n+2*r) for n in p.shape[:2]]
    return np.stack([irfft2(rfft2(p[...,b],s)*rfft2(k[b]/k[b].sum(),s),s)[2*r:2*r+a.shape[0],2*r:2*r+a.shape[1]] for b in range(3)],-1)
def f4(a): return np.concatenate([a,np.zeros(a.shape[:2]+(1,))],-1).astype('f4')
def meter(cap,img):
    """The eight auto-exposure state words for an optical image the size of the frame."""
    f4(img).tofile(TMP+'/o.f32'); return np.array([float(x) for x in subprocess.run([H+'/build/meter',cap.p,TMP+'/o.f32'],check=True,capture_output=True,text=True).stdout.split()])
def camera(cap,state,img,seed=0,mean=False):
    """Detector and display shaders on an optical image of any size. Returns calibrated flux and display values 0..1."""
    h,w=img.shape[:2]; f4(img).tofile(TMP+'/o.f32'); a=[H+'/build/display',cap.p,TMP+'/o.f32',TMP+'/d.f32',','.join('%.9g'%x for x in state),str(seed),'1' if mean else '0',str(w),str(h)]
    subprocess.run(a,check=True); o=np.fromfile(TMP+'/d.f32','f4').reshape(h,w,6); return o[...,:3].astype('f8'),o[...,3:].astype('f8')
def exposure(cap,state):
    """Electrons per nMgy per detector sample of one read, background electrons of one read, reads. expose(), detector.wgsl."""
    prog=cap.program>.5; dose=(cap.fn/state[1])**2*state[0]/cap.sec if prog else 1.; time=state[0]/cap.sec if prog else 1.; n=int(state[4]) if prog else cap.count
    units=1. if cap.ideal else cap.units; return cap.conv*units*dose, cap.bg*dose+cap.dark*(time-dose), max(1,n)
def camera_variance(cap,state,flux):
    """Variance of the calibrated image per detector sample (nMgy per render pixel)^2, and the sample's size in render pixels."""
    k,bg,n=exposure(cap,state); mu=np.maximum(flux,0)*k+bg; pitch=1. if cap.ideal else cap.pitch; area=1/pitch**2 if pitch<.25 else 1.
    well=cap.well>0; adc=np.where(well,cap.gain**2/12+cap.read**2,0); full=np.where(well,np.minimum(mu,cap.well),mu); return (full+adc)/(n*area)/k**2, max(pitch,1. if pitch<.25 else pitch), mu*n*area, k*n*area
