"""Total light of the whole near view with the stored pattern against the plain march, at four moments. A crop judged on pixels lit in the reference misleads:
any pattern that differs a little looks darker there. python stored_total.py"""

import link,shots as S,model as M,march as X,numpy as np,develop as V
v=S.VIEWS['near']; eye=X.orbit_eye(v['dist'],v['inc']); K=dict(fov=v['fov'],w=160,h=90,step=.4,dtau=.45,stop=6.,leap=True); A=[]
for t in (1e5,1.3e5,1.7e5,2.2e5):
    sc=X.Scene(M.Disc(**S.HERO),t=t,nr=80,npn=384,nq=48); q=[]
    for st in (None,dict(eye=eye),{}):
        sc.map=X.NOMAP
        if st is not None: sc.store(nz=9,fine=4,nr=512,npn=512,**st)
        q.append(sc.shoot(eye,**K)[1][0]@V.LUMA)
    a,b,c=q; k=a>.01*np.percentile(a,99); k2=b>.01*np.percentile(b,99); A.append([b.mean()/a.mean(),c.mean()/a.mean()]); print(t,'whole frame: eye %.3f, one moment %.3f'%tuple(A[-1]),'| lit in the true one %.3f'%(b[k].mean()/a[k].mean()),'lit in the stored one %.3f'%(b[k2].mean()/a[k2].mean()),flush=True)
print('mean',np.mean(A,0).round(3),'+-',(np.std(A,0)/2).round(3))
