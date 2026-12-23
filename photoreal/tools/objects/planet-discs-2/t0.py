import sys, numpy as np, time
from light import *; import develop as V; from PIL import Image
t=time.time()
s=Scene(dict(env=0.0,cloud=0.0),shape=(300,96,256),streams=[],rmax=9000)
print('G',s.G.max((0,1,2)))
ims=[]
for inc in (5,55,88):
    c=Camera.orbit(20000,inc,width=500,w=640,h=400); a=s.image(c,VIS,passes=1,packets=200000)
    L=V.lum(a); print(inc,'lum pct',np.percentile(L,[5,25,50,75,95,99.9]),'pts',s.points)
    b=V.glare(splat(a,s.points),share=.02); m=np.percentile(L,70); ims.append(V.film(b,m,local=.6))
Image.fromarray((np.hstack(ims)*255).astype('u1')).save('cache/try.png'); print(time.time()-t)
