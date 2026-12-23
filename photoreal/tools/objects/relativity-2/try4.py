import os,time,math,numpy as np,flyby as P,camera as C,observer as O,fly as F
o=os.environ['S']+'/r1/'; w,h=960,540; L=[.75,-.35,.45]
for n,kind,v,tau,miss,fov in (('p0',0,0.,0,[3.6,-3,.9],58),('p1',0,.9,.7,[3.6,0,.9],60),('s0',1,0.,0,[7,-11,4.5],72),('s1',1,.9,.6,[8,0,3.5],84)):
    b=np.array([0,v,0]) if kind==0 else np.array([v,0,0]); eye=P.eye_at(tau,miss,b) if kind==0 else P.eye_at(tau,[0,miss[0],miss[2]],b) if v else np.array([-7,10,5.]); l=L if kind==0 else [-.35,.75,.5]
    d=O.to_ship(O.unit(-eye)[None],b)[0][0]; cam=C.Camera(d,(0,0,1),fov=fov,w=w,h=h); t=time.time(); x=P.view(kind,cam,eye,b,l,ss=2,sky=None); k=F.meter(x,97 if kind else 85); im,_=C.develop(x,cam.pix,0,k,.5); C.save(o+n+'.png',im); print(n,'%.1f s %.3g %.3g'%(time.time()-t,k,x[...,1].max()),flush=True)
