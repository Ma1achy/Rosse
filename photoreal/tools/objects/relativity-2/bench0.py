import time, sys, numpy as np, hole as H, sky2 as Y, camera as C, os
OUT=sys.argv[1]
t=time.time(); s=Y.Sky(3072); print('sky',time.time()-t)
P=H.Path(H.start(60.,np.pi/2,0.),0.,.01); TURN=np.array([[1,0,0],[0,.94,-.34],[0,.34,.94]])
for r,look in ((6.,(-1,.2,0)),(1.,(-1,.2,0)),(1.,(1,.2,0)),(.1,(0,1,0))):
    st=P.at(P.time_of(r)); cam=C.Camera(look,(0,-1,0) if 0 else (0,0,1),fov=100,w=1280,h=720)
    B=np.array([[1,0,0],[0,0,-1.],[0,1,0]])   # scene x,y,z -> out, theta, phi
    f=lambda d,k: (lambda q:(q[0],q[1],q[2],1.*np.ones(d.shape[:-1]),np.zeros(d.shape)))(H.look(st,d@B.T,0.,40))
    t=time.time(); x=Y.view(s,cam,f,turn=TURN); print(r,'view %.1f s'%(time.time()-t)); 
    im,k=C.develop(x,cam.pix,0,float(np.percentile(x[...,1][x[...,1]>0],90))); C.save(f'{OUT}/b-{r}-{look[0]}.png',im); print(k,time.time()-t)
