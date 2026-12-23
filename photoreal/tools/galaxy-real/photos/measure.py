"""Appearance measures for galaxy pictures; same code for photographs and renders.

    from measure import load, measure
    m = measure(load('x.jpg'), pc_per_px, (x0,y0), inclination_deg, pa_deg, kind='face'|'edge', bar_pa=None)

rgb: linear float array (H,W,3). centre: pixels (x right, y down). pa: major axis, degrees counter-clockwise from image UP.
bar_pa: same convention, on the picture. Photographs are processed (stretch, saturation, sharpening), so sRGB->linear gives
display-linear light, not photometry: compare renders after the same tone curve. Definitions are in each function."""
import json,sys
import numpy as np
from scipy import ndimage as nd
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
G=lambda a,s: nd.gaussian_filter(a,s,truncate=3,mode='nearest')
EPS=1e-5
def srgb_to_linear(a): a=np.asarray(a,np.float32); return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).astype(np.float32)
def load(path,max_side=1600):
    """Returns linear RGB; averages in LINEAR light when shrinking. Multiply pc_per_px by the factor from load_scale()."""
    a=srgb_to_linear(np.asarray(Image.open(path).convert('RGB'),np.float32)/255); k=load_scale(path,max_side)
    if k>1:
        h,w=(a.shape[0]//k)*k,(a.shape[1]//k)*k; a=a[:h,:w].reshape(h//k,k,w//k,k,3).mean((1,3))
    return a
def load_scale(path,max_side=1600): return int(np.ceil(max(Image.open(path).size)/max_side))
def lum(a): return a@np.array([.2126,.7152,.0722],np.float32)
def axes(shape,c,pa):
    y,x=np.mgrid[:shape[0],:shape[1]].astype(np.float32); x-=c[0]; y-=c[1]; p=np.radians(pa)
    return -x*np.sin(p)-y*np.cos(p), x*np.cos(p)-y*np.sin(p)          # along major, along minor
def pct(v,q=(16,50,84)): return [float(z) for z in np.percentile(v,q)] if len(v) else None
def sky_level(L):
    b=max(4,min(L.shape)//40); e=np.concatenate([L[:b].ravel(),L[-b:].ravel(),L[:,:b].ravel(),L[:,-b:].ravel()]); return float(np.percentile(e,20))
def star_mask(L):
    """Compact points far above a 9 px median, grown 3 px. Also catches the very brightest clusters."""
    m=nd.median_filter(L,9); d=L-m; s=1.48*np.median(np.abs(d))+EPS
    return nd.binary_dilation((d>12*s)&(L>2.5*m+.02),iterations=3)
def radial(rgb,sky,r,mask,n=40):
    """Mean light and median colour in deprojected annuli; half-light radius inside the frame (a lower limit if galaxy is cropped)."""
    L=lum(rgb); H,W=L.shape; ok=~mask; rmax=np.percentile(r,90); k=np.minimum((r/rmax*200).astype(int),200)
    s=np.bincount(k[ok],np.clip(L-sky,0,None)[ok],201)[:200]; c=np.maximum(np.bincount(k[ok],minlength=201)[:200],1); full=np.bincount(k.ravel(),minlength=201)[:200]
    cog=np.cumsum(s/c*full); r50=(np.searchsorted(cog,cog[-1]/2)+.5)/200*rmax; prof=[]
    for a in np.arange(0,min(rmax/r50,4),.2):
        q=(r>=a*r50)&(r<(a+.2)*r50)&ok
        if q.sum()<20: continue
        R,Gr,B=[float(np.median(rgb[...,i][q])) for i in range(3)]
        prof.append(dict(r_over_r50=round(float(a)+.1,2),lum=float(L[q].mean()-sky),R_over_B=R/max(B,EPS),G_over_B=Gr/max(B,EPS)))
    return float(r50),prof
def arms(L,sky,c,inc,pa,r50,mask):
    """Unwrap r=0.5..2 r50, smooth 6 deg; each local maximum above both neighbouring minima by >8% is an arm crossing.
    contrast = peak/mean(two troughs). scatter_dex = sd of log10 contrast over all crossings (azimuth and radius)."""
    p=np.radians(pa); ci=np.cos(np.radians(inc)); th=np.linspace(0,2*np.pi,720,endpoint=False); rs=np.linspace(.5,2,60)*r50
    a=rs[:,None]*np.cos(th); b=rs[:,None]*np.sin(th)*ci
    x=c[0]-a*np.sin(p)+b*np.cos(p); y=c[1]-a*np.cos(p)-b*np.sin(p)
    P=nd.map_coordinates(np.where(mask,nd.median_filter(L,15),L)-sky,[y,x],order=1,cval=np.nan)
    P=P[np.isfinite(P).all(1)]
    if len(P)<5: return None
    P=np.clip(nd.gaussian_filter(P,(1,12),mode=('nearest','wrap')),EPS,None); con=[];cnt=[]
    for q in P:
        mx=np.where((q>np.roll(q,1))&(q>=np.roll(q,-1)))[0]; mn=np.where((q<np.roll(q,1))&(q<=np.roll(q,-1)))[0]; k=0
        for i in mx:
            if len(mn)<1: continue
            lo=q[mn[np.argmin((i-mn)%720)]]; hi=q[mn[np.argmin((mn-i)%720)]]
            if q[i]>1.08*max(lo,hi): con.append(q[i]/((lo+hi)/2)); k+=1
        cnt.append(k)
    F=np.abs(np.fft.rfft(P,axis=1)); F=np.median(2*F[:,1:9]/F[:,:1],0)
    con=np.array(con)
    return dict(contrast_p16_50_84=pct(con),scatter_dex=float(np.log10(con).std()) if len(con) else None,crossings_per_circle=float(np.median(cnt)),
        fourier_m1_to_8=[float(v) for v in F])
def bands(L,sky,use,pcpp):
    """Octave band around size s px: D=(G(s/4)-G(s/2))/G(s/2) with G Gaussian sigma. rms, robust sigma (1.48 MAD), skew (dark<0<bright)."""
    I=np.clip(L-sky,EPS,None); out=[]; s=2
    while s<=256 and s*3<min(L.shape):
        a,b=G(I,s/4),G(I,s/2); d=((a-b)/np.maximum(b,EPS))[use]; m=np.median(d); sd=d.std()
        out.append(dict(px=s,pc=s*pcpp,rms=float(sd),robust=float(1.48*np.median(np.abs(d-m))),skew=float(((d-d.mean())**3).mean()/max(sd,1e-9)**3))); s*=2
    return out
def strips(m,lab,n,minlen=3):
    """Width = 4*mean(edge distance)-2; length = area/width of the connected piece; keeps length > minlen*width."""
    e=nd.distance_transform_edt(m); i=np.arange(1,n+1); A=nd.sum(m,lab,i); w=np.maximum(4*nd.mean(e,lab,i)-2,1); l=A/w; k=(l>minlen*w)&(A>12)
    return k,l,w
def dust(L,sky,use,pcpp,size_pc=None):
    """depth = 1 - I/closing(I): closing fills dark strips narrower than a size x size square (default 1/40 of frame, odd px). Lanes: depth>0.15."""
    n=int(size_pc/pcpp) if size_pc else min(L.shape)//40; n=max(5,n|1)
    I=np.clip(G(L,.7)-sky,EPS,None); cl=G(nd.grey_closing(I,(n,n)),n/6)
    d=np.where(use,1-I/np.maximum(cl,EPS),0); m=nd.binary_opening(d>.15,np.ones((2,2))); lab,k=nd.label(m,np.ones((3,3)))
    if not k: return dict(area_fraction=0.,pieces=0),d
    q,l,w=strips(m,lab,k); dep=nd.maximum(d,lab,np.arange(1,k+1))[q]; l,w=l[q],w[q]; o=np.argsort(l)[::-1][:20]
    return dict(closing_px=n,area_fraction=float(m.sum()/use.sum()),pieces=int(q.sum()),depth_p16_50_84=pct(dep),width_pc=pct(w*pcpp),
        length_pc=pct(l*pcpp),longest20_length_pc=pct(l[o]*pcpp) if len(o) else None,longest20_width_pc=pct(w[o]*pcpp) if len(o) else None),d
def slope(v,vmin):
    """Maximum-likelihood differential power law dN/dA ~ A^-alpha for A>=vmin."""
    v=v[v>=vmin]; return dict(alpha=float(1+len(v)/np.log(v/vmin).sum()),err=float(len(v)**.5/np.log(v/vmin).sum()),n=int(len(v))) if len(v)>15 and np.log(v/vmin).sum()>0 else None
def knots(rgb,sky,use,pcpp,rout):
    """Local excess over a sigma=8 px smooth in B (blue) or R relative to G (pink/red HII); area = pixels above 40% of the excess peak."""
    out={}; C=[np.clip(rgb[...,i]-sky,EPS,None) for i in range(3)]; S=[G(c,8) for c in C]; X=[G(c,.8)/np.maximum(s,.004) -1 for c,s in zip(C,S)]
    for name,e,cond in (('blue',X[2],X[2]>1.15*X[0]),('pink',X[0]-X[1],X[0]>.2)):
        s=1.48*np.median(np.abs(e[use]-np.median(e[use])))+1e-4
        pk=(e==nd.maximum_filter(e,5))&(e>max(5*s,.2))&cond&use; m=(e>.4*nd.maximum_filter(np.where(pk,e,0),17))&(e>.08)&use; lab,_=nd.label(m)
        ids=np.unique(lab[pk]); ids=ids[ids>0]
        A=np.bincount(lab.ravel())[ids].astype(float) if len(ids) else np.zeros(0); d=2*np.sqrt(A/np.pi)*pcpp
        out[name]=dict(count=len(A),per_r50_area=float(len(A)/max(use.sum()/(np.pi*rout**2),1e-9)),diameter_pc=pct(d),
            hist_px_diam={f'{a}-{b}':int(((d/pcpp>=a)&(d/pcpp<b)).sum()) for a,b in ((0,3),(3,5),(5,8),(8,13),(13,99))},area_slope=slope(A,10.),
            peak_excess=pct(e[pk]))
    return out
def cut(rgb,c,pa,rmax,w=2,n=121):
    p=np.radians(pa); t=np.linspace(-rmax,rmax,n); B=[G(rgb[...,i],w) for i in range(3)]
    v=[nd.map_coordinates(b,[c[1]-t*np.cos(p),c[0]-t*np.sin(p)],order=1,cval=0) for b in B]
    return dict(offset_px=[round(float(z),1) for z in t],R=[float(z) for z in v[0]],G=[float(z) for z in v[1]],B=[float(z) for z in v[2]])
def grain(L,use):
    """Pixel noise by the Immerkaer 3x3 operator (blind to planes and slopes), as fraction of local light, by brightness quartile."""
    K=np.array([[1,-2,1],[-2,4,-2],[1,-2,1]],np.float32)/6; d=nd.convolve(L,K); S=np.maximum(G(L,3),EPS); q=np.percentile(S[use],[0,25,50,75,100]); out=[]
    for a,b in zip(q,q[1:]):
        k=use&(S>=a)&(S<=b); out.append(dict(level=float(np.median(S[k])),sigma_over_level=float(1.48*np.median(np.abs(d[k]))/np.median(S[k])))) 
    return out
def edge(rgb,sky,c,pa,pcpp,half_len=None):
    """Rotates disc horizontal. Per column (averaged over 3 px): lane = lowest point between the brightest points on either side of the
    plane; depth = 1-min/mean(flanks); thickness = FWHM of the dip; height of filaments = |z| of depth>0.1 pixels off the lane centre."""
    h=int(half_len or min(c[0],rgb.shape[1]-c[0],1e9)*.8); hz=max(20,int(.35*h)); p=np.radians(pa)
    a=np.arange(-h,h+1)[None,:]; z=np.arange(-hz,hz+1)[:,None]
    x=c[0]-a*np.sin(p)+z*np.cos(p); y=c[1]-a*np.cos(p)-z*np.sin(p)
    L=lum(rgb); R=np.clip(nd.map_coordinates(L,[y,x],order=1,cval=sky)-sky,EPS,None); S=nd.gaussian_filter(R,(1,1.5)); w=max(6,hz//3); rows=[]
    for j in range(0,2*h+1,3):
        q=S[:,j]; i0=hz; up=i0-w+np.argmax(q[i0-w:i0]); dn=i0+1+np.argmax(q[i0+1:i0+w+1]); i=up+np.argmin(q[up:dn+1]); fl=(q[up]+q[dn])/2; dep=1-q[i]/fl
        if dep<.1 or fl<4e-3: continue
        base=np.interp(np.arange(up,dn+1),[up,dn],[q[up],q[dn]]); dd=1-q[up:dn+1]/base; f=dd>=dd.max()/2; k=i-up; lo=k
        while lo>0 and f[lo-1]: lo-=1
        hi=k
        while hi<len(f)-1 and f[hi+1]: hi+=1
        def cross(m,o): # linear sub-pixel half-depth crossing between inside m and outside o
            return m if o<0 or o>=len(dd) or dd[m]==dd[o] else m+(o-m)*(dd[m]-dd.max()/2)/(dd[m]-dd[o])
        rows.append((j-h,dep,cross(hi,hi+1)-cross(lo,lo-1),i-hz))
    vp=[]
    for f0 in (0,.25,.5,.75):
        k=np.abs(np.abs(a[0])/h-f0)<.06; vp.append(dict(at_fraction=f0,z_pc=[float(v) for v in z[::2,0]*pcpp],light=[float(v) for v in np.median(R[:,k],1)[::2]]))
    prof=np.median(R,1); zz=np.abs(z[:,0]); k=(zz>.25*hz)&(zz<.8*hz)&(prof>5*EPS); hs=-1/np.polyfit(zz[k],np.log(prof[k]),1)[0] if k.sum()>5 else np.nan
    out=dict(vertical_profiles=vp,scale_height_pc=float(hs*pcpp))
    if rows:
        r=np.array(rows); n=max(7,hz//6)|1; cl=nd.grey_closing(R,(n,n)); d=1-G(R,.7)/cl; mid=np.interp(a[0],r[:,0],r[:,3])
        use=(cl>4e-3); far=np.abs(z-mid)[(d>.1)&use&(np.abs(z-mid)>np.median(r[:,2]))]
        core=np.abs(a[0])<.08*h; out.update(lane=dict(columns_with_lane=float(len(r)/((2*h+1)/3)),depth=pct(r[:,1]),fwhm_pc=pct(r[:,2]*pcpp),
            fwhm_scatter_frac=float(r[:,2].std()/r[:,2].mean()),midline_wander_pc=float((r[:,3]-np.polyval(np.polyfit(r[:,0],r[:,3],1),r[:,0])).std()*pcpp),
            min_over_bulge_peak=float(np.min(S[hz-w:hz+w+1][:,core].mean(1)[max(0,w-5):w+6])/np.max(S[:,core].mean(1)))),
            filament_height_pc_p50_84_95=pct(far*pcpp,(50,84,95)))
    return out
def measure(rgb,pc_per_px,centre,inclination,pa,kind='face',bar_pa=None,mask_stars=True,dust_size_pc=None):
    L=lum(rgb); sky=sky_level(L); mk=star_mask(L) if mask_stars else np.zeros(L.shape,bool)
    q=max(np.cos(np.radians(inclination)),.15); u,v=axes(L.shape,centre,pa); r=np.hypot(u,v/q); r50,prof=radial(rgb,sky,r,mk)
    use=(r<2*r50)&~mk&(G(L,2)-sky>3e-3)
    d,_=dust(L,sky,use,pc_per_px,dust_size_pc)
    o=dict(pc_per_px=pc_per_px,sky=sky,r50_px=r50,r50_pc=r50*pc_per_px,profile=prof,bands=bands(L,sky,use,pc_per_px),dust=d,
        grain=grain(L,use),saturated_fraction=float((L>.97).mean()),black_fraction=float((L<.0005).mean()))
    if kind=='edge': o['edge']=edge(rgb,sky,centre,pa,pc_per_px)
    else: o.update(arms=arms(L,sky,centre,inclination,pa,r50,mk),knots=knots(rgb,sky,(r<2*r50)&(G(L,2)-sky>3e-3),pc_per_px,r50))
    if bar_pa is not None: o['bar_major']=cut(rgb,centre,bar_pa,r50); o['bar_minor']=cut(rgb,centre,bar_pa+90,r50)
    return o
if __name__=='__main__':   # python3 -I measure.py image pc_per_px x0 y0 inc pa face|edge [bar_pa]   (x0,y0,pc for the ORIGINAL pixels)
    a=sys.argv[1:]; k=load_scale(a[0]); f=[float(v) for v in a[1:6]]
    print(json.dumps(measure(load(a[0]),f[0]*k,(f[1]/k,f[2]/k),f[3],f[4],a[6],float(a[7]) if len(a)>7 else None),indent=1))
