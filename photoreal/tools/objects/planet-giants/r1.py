import sys,time,numpy as np, giants as G
from light import *
S=sys.argv[1]; t=time.time()
kw=dict(eval('dict('+sys.argv[2]+')')); I,p=G.globe(parts=True,**kw); print('render',time.time()-t); e=G.exposure(kw.get('kind','jupiter')); save(S,film(glare(I),e)); np.save(S+'.npy',I.astype('f4'))
for k in 'cdh': print(k,np.percentile(p[k],[1,25,50,75,99]).round(2))
