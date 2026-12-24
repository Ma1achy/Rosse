import time; from cells import *
kinds(WHOLE,OLD,BURST,YOUNG); g=np.random.default_rng(2)
scene([body((-13,0,0),5,face((-.4,-1,.25)),0),body((0,0,0),5,face((1,.6,.3)),1),body((13,0,0),5.2,face((1,1,0)),2),body((26,0,0),4.4,face((-1,-1,0)),3)])
c=Cam((6.5,-60,-14),(6.5,0,0),44,1000,360); T=time.time(); a=draw(c,world(core=.02),40)[...,:3]; print(time.time()-T)
D.save(OUT+'/cells.png',D.develop(a,.6,.12,c.deg,.5))
