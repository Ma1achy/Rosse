"""How fine a march is converged: a block at half-pixel spacing under ever finer steps, blurred by a 2 px Gaussian spread. Cost as time."""
import sys,time; from scene import *; from solve import gaussian; from methods import conv
v=sys.argv[1]; x0,y0=map(int,sys.argv[2].split(',')); xs=x0+.5*np.arange(96); ys=y0+.5*np.arange(64); g=gaussian(.85,8); r=np.random.default_rng(0).random((64,96)); I={}
for n,o in dict(ref=dict(fp=.5,y=.0625,ph=2),y8=dict(fp=.5,y=.125,ph=1),y4=dict(fp=.5,y=.25,ph=1),y2=dict(fp=.5,y=.5,ph=1),y1=dict(fp=.5,y=1,ph=1),fp1=dict(fp=1,y=.25,ph=1),fp2=dict(fp=2,y=.25,ph=1),fp4=dict(fp=4,y=.25,ph=1),prod8=dict(fp=2,y=1,ph=8)).items():
    t=time.time(); a=grid(v,1280,800,xs,ys,r,x=.03 if n!='prod8' else .12,**o)[...,1:4]; t=time.time()-t; I[n]=conv(a,g)[8:-8,8:-8]; d=I[n]/I['ref'].mean((0,1))-I['ref']/I['ref'].mean((0,1)); print(v,f"{n:6s} {t:5.1f} s  rms {100*np.sqrt((d**2).mean()):6.3f}%  bias {100*d.mean():+7.3f}%",flush=True)
