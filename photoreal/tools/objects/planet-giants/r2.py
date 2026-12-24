import sys, numpy as np, giants as G, rings as R, time
from light import *
t=time.time(); S,px,ss=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); kw=dict(lon=20,lat=24,phase=28,tilt=-20,half=2.45); kw.update(eval('dict('+(sys.argv[4] if len(sys.argv)>4 else '')+')')); ex=kw.pop('ex',1.)
I=G.globe('saturn',px=px,ss=ss,rings=R.Rings(),**kw); e=G.exposure('saturn')*ex; save(S,film(glare(I),e)); np.save(S+'.npy',I.astype('f4')); print(time.time()-t)
