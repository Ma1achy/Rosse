"""One small picture of the whole thing: name r yaw pitch fov spin th tau"""
import sys, time, os, math, numpy as np, fly as F, gas as G, camera as C, hole as H
o=os.environ['S']+'/r1/'; w,h=1280,720
for q in sys.argv[1:]:
    v=q.split(','); job=v[0]; r,y,p,fov,a,th,tau=map(float,v[1:8]); on=float(v[8]) if len(v)>8 else 1.
    t=time.time(); fl=F.Fly(a,th=math.radians(th),gas=G.Gas(a,tau=tau) if tau else None,rend=H.rminus(a)*1.02 if a else .01); cam=C.Camera(F.aim(y,p),(0,0,1),fov=fov,w=w,h=h); x=fl.frame(fl.state(r),cam,on=on); k=F.meter(x); im,_=C.develop(x,cam.pix,0,k,.6); C.save(o+job+'.png',im); np.save(o+job+'.npy',x.astype(np.float32)); print(job,'%.1f s grey %.3g max %.3g'%(time.time()-t,k,x[...,1].max()),flush=True)
