import sys, time, os, math, numpy as np, fly as F, gas as G, camera as C, hole as H
o=os.environ['S']+'/r1/'; w,h=1280,720
for q in sys.argv[1:]:
    job,tau,th,r,y,p,fov,a=q.split(','); tau,th,r,y,p,fov,a=map(float,(tau,th,r,y,p,fov,a)); g=G.Gas(a,tau=tau); P=H.Path(H.start(60.,math.radians(th),a),a,H.rminus(a)*1.03 if a else .02); s=P.at(P.time_of(r)); cam=C.Camera(F.aim(y,p),(0,0,1),fov=fov,w=w,h=h); d,_=cam.grid()
    t=time.time(); R=G.look(s,d@F.B.T,g,36,cam.pix,ref=1.); x=R[4]; t=time.time()-t; k=F.meter(x); im,_=C.develop(x,cam.pix,0,k,.5); C.save(o+job+'.png',im); print(job,'%.1f s grey %.3g max %.3g'%(t,k,x[...,1].max()),flush=True)
