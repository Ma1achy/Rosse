import sys, time, os, math, numpy as np, fly as F, gas as G, camera as C, hole as H
o=os.environ['S']+'/r1/'; w,h=1280,720
job,tau,th,r,y,p,fov=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),*map(float,sys.argv[5:8]); a=float(sys.argv[8]) if len(sys.argv)>8 else .9
fl=F.Fly(a,th=math.radians(th),gas=G.Gas(a,tau=tau),r0=60,rend=H.rminus(a)*1.03 if a else .02)
s=fl.state(r); cam=C.Camera(F.aim(y,p),(0,0,1),fov=fov,w=w,h=h); t=time.time(); x=fl.frame(s,cam); t1=time.time()-t; k=F.meter(x); im,_=C.develop(x,cam.pix,0,k,.5); C.save(o+job+'.png',im); print(job,'%.1f s grey %.3g max %.3g'%(t1,k,x[...,1].max()))
