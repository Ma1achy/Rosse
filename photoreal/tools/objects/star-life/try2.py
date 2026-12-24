import sys, time; from arc import *; import scenes as SC
z=float(sys.argv[1]); L=sun(); M=Mat(L,.36); T=time.time()
m0,ax,s=SC.region(L,0); m=unit(m0+.10*np.cross(m0,ax)); C=Close(M,m,.22,n=2000); print('patch',time.time()-T, C.tau[0].mean())
D.save(OUT+'/map.png', np.repeat(np.exp(-C.tau[0])[::-1,:,None],3,2))
cam=SC.over_view(m,ax,.26,44,int(1600*z),int(1000*z),tilt=.80,ss=2); T=time.time(); ph=L.photosphere(cam,.2)[...,:3]; print('ph',time.time()-T); T=time.time(); v=C.view(cam,64); print('mat',time.time()-T)
im=ph*v[...,:1]+L.white*v[...,2:3]; D.save(OUT+'/near.png',D.develop(im,1.9,L.white.max(),cam.deg*.5,1.,1.1,fill=True))
