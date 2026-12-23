"""Known-answer test on SYNTHETIC input. python3 -I test_measure.py"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, measure as M
from scipy import ndimage as nd
rng=np.random.default_rng(1); n=1200; c=(610.,590.); t0=time.time(); fails=0
def chk(name,got,want,tol):
    global fails; ok=abs(got-want)<=tol; fails+=not ok; print('ok  ' if ok else 'FAIL',name,'got %.4g want %.4g +- %.2g'%(got,want,tol))
inc,pa,h=40.,30.,80.
u,v=M.axes((n,n),c,pa); v=v/np.cos(np.radians(inc)); r=np.hypot(u,v); th=np.arctan2(v,u)
disc=.6*np.exp(-r/h); con=2.0; arm=1+(con-1)/(con+1)*np.cos(2*(th-4*np.log(r/50+.1)))
rgb=lambda L,cR,cB: np.stack([L*cR,L,L*cB],-1).astype(np.float32)
m=M.measure(rgb(disc*arm,1.2,.8),10,c,inc,pa,mask_stars=False)
chk('half-light radius px',m['r50_px'],1.678*h,5); chk('arm contrast',m['arms']['contrast_p16_50_84'][1],con,.15); chk('arm count',m['arms']['crossings_per_circle'],2,0)
chk('R/B',m['profile'][3]['R_over_B'],1.5,.02); chk('no knots on smooth disc',m['knots']['blue']['count']+m['knots']['pink']['count'],0,0)
# grain: 4% multiplicative noise
m=M.measure(rgb(disc*(1+.04*rng.standard_normal((n,n))),1,1),10,c,inc,pa,mask_stars=False); chk('grain',m['grain'][2]['sigma_over_level'],.04,.004)
# dust strips: depth .4, 6 px wide, 120 long
flat=np.full((n,n),.3); cen=[(300+90*i,350+37*i) for i in range(6)]
for y,x in cen: flat[y:y+6,x:x+120]*=.6
d,_=M.dust(flat,0,np.ones((n,n),bool),10,300); chk('dust pieces',d['pieces'],6,0); chk('dust depth',d['depth_p16_50_84'][1],.4,.03); chk('dust width pc',d['width_pc'][1],60,12); chk('dust length pc',d['length_pc'][1],1200,150)
# knots
B=np.full((n,n,3),.1,np.float32); P=np.zeros((n,n)); Q=P.copy()
g=np.arange(60,n-60,60); pts=[(y,x) for y in g for x in g]; 
for i,(y,x) in enumerate(pts): (P if i%2 else Q)[y,x]=1
P,Q=[nd.gaussian_filter(k,2.)*2*np.pi*4*.2 for k in (P,Q)]
B[...,2]+=P;B[...,1]+=.6*P;B[...,0]+=.3*P;B[...,0]+=Q;B[...,1]+=.25*Q;B[...,2]+=.45*Q
k=M.knots(B,0,np.ones((n,n),bool),10,300); chk('blue knots',k['blue']['count'],len(pts)//2,3); chk('pink knots',k['pink']['count'],len(pts)-len(pts)//2,3)
a=10*(1-rng.random(4000))**(-1/.8); chk('power-law slope',M.slope(a,10.)['alpha'],1.8,.06)
# band response: sinusoid of period 32 px peaks in 16..64 px band
x=np.arange(n); s=np.tile(.3*(1+.2*np.sin(2*np.pi*x/32)),(n,1)).astype(np.float32); b=M.bands(s,0,np.ones((n,n),bool),10); print('     sine period 32 px peaks in band',max(b,key=lambda q:q['rms'])['px'],'rms',round(max(q['rms'] for q in b),3))
# edge-on: Gaussian lane depth .6, FWHM 12 px, tilted pa
u,v=M.axes((n,n),c,70.); I=.5*np.exp(-np.abs(u)/200)*np.exp(-np.abs(v)/30)*(1-.6*np.exp(-v**2/2/(12/2.3548)**2))
e=M.edge(rgb(I,1,1),0,c,70.,10); chk('scale height pc',e['scale_height_pc'],300,25); chk('columns with lane',e['lane']['columns_with_lane'],1,.05)
chk('lane FWHM pc (flanks clip it)',e['lane']['fwhm_pc'][1],120,25); chk('lane depth (flank reference)',e['lane']['depth'][1],1-.4/np.interp(0,[0],[1])/max((np.exp(-z/30)*(1-.6*np.exp(-z**2/2/5.096**2)) for z in np.linspace(0,60,600))),.05)
big=np.clip(rng.random((1600,1600,3)).astype(np.float32)*.02+.4*np.exp(-np.hypot(*np.ogrid[-800:800,-800:800])/300)[...,None].astype(np.float32),0,1)
t=time.time(); M.measure(big,10,(800,800),0,0); print('     1600 px frame: %.0f s'%(time.time()-t)); print('fails',fails,'total %.0f s'%(time.time()-t0)); sys.exit(fails>0)
