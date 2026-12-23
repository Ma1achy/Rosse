"""check_gpu.py <view> <spacing> <frames in the first read (the log says)> [dir]: the light the shader rebuilt (gpu.js) against this folder's own rebuild of the same rays, early and after sixteen frames. 256 x 256 px."""
import sys; from scene import *; import methods as M; from compare import table
v=sys.argv[1]; s=int(sys.argv[2]); early=int(sys.argv[3]); G=sys.argv[4] if len(sys.argv)>4 else 'gpu'; t=table(s,.577); m=t['m']; T_=m*s; n=256//s; cy,cx=np.mgrid[:n,:n]; py,px=np.mgrid[:256,:256]; first=None; A={}; acc=0; den=0; q=tiles(n,n)
for j in range(16):
    r=np.stack([s*cx+.5*t['x'][j][cy%m,cx%m],s*cy+.5*t['y'][j][cy%m,cx%m],(halton(j+1,5)+(blue(v)[cy%64,cx%64]+.5)/4096)%1],-1).reshape(-1,3)[q]; a=rays(v,256,256,r,y=4/s**2); V=np.empty_like(a); V[q]=a; V=V.reshape(n,n,5)[...,:4].astype('f8')
    def add(k,w):
        o=0
        for i in range(k.shape[-1]): e=k[py%T_,px%T_,i]; o=o+w[py%T_,px%T_,i][...,None]*V[np.clip(py//s+e//5-2,0,n-1),np.clip(px//s+e%5-2,0,n-1)]
        return o
    if j==0: first=add(t['k'][0],t['w'][0]); acc=.1/16*first; den=.1/16
    acc=acc+add(t['kr'][j],t['wr'][j]); den=den+t['wr'][j].sum(-1)[py%T_,px%T_][...,None]; A[j+1]=first if j==0 else acc/den
for f,I in (('f1',A[early]),('f16',A[16])):
    g=np.fromfile(f'{D}/{G}/{v}.{f}','f4').reshape(256,256,4); d=np.abs(g-I); mu=I.mean((0,1)); print(v,'spacing',s,f,'mean |difference| / mean',np.round(d.mean((0,1))/mu,4),'median',np.round(np.median(d,(0,1))/mu,4),'ratio of means',np.round(g.mean((0,1))/mu,4))
