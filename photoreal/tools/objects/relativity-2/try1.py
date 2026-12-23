import sys, time, os, numpy as np, fly as F, gas as G, camera as C, hole as H
o=os.environ['S']+'/r1/'; w,h=960,540
def put(n,x,cam,pc=93,stops=0,amount=.6):
    k=F.meter(x,pc); im,_=C.develop(x,cam.pix,stops,k,amount); C.save(o+n+'.png',im); print(n,'grey %.3g max %.3g'%(k,x[...,1].max()),flush=True)
job=sys.argv[1]
if job=='a': fl=F.Fly(.9,gas=G.Gas(.9,tau=6.),r0=60,rend=.6); L=[(30,0,0,60),(12,20,-5,90),(4,40,0,100)]
if job=='b': fl=F.Fly(.9,gas=G.Gas(.9,tau=2e-10,thick=.10),r0=60,rend=.6); L=[(30,0,0,60),(8,20,0,95),(1.2,60,0,110)]
for r,y,p,fov in L:
    s=fl.state(r); cam=C.Camera(F.aim(y,p),(0,0,1),fov=fov,w=w,h=h); t=time.time(); x=fl.frame(s,cam); print('%.1f s'%(time.time()-t)); put(f'{job}-{r}',x,cam)
