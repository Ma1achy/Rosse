"""check_gpu.py <view>: the light the shader rebuilt (gpu.js) against this folder's own rebuild of the same rays, after one frame and after sixteen. 256 x 256 px."""
import sys; from scene import *; import methods as M; from compare import table
v=sys.argv[1]; t=table(2,.577,.3); cy,cx=np.mgrid[:128,:128]; py,px=np.mgrid[:256,:256]; first=None; S={}; acc=0; den=0; q=tiles(128,128)
for j in range(16):
    r=np.stack([2*cx+.5*t['x'][j][cy%8,cx%8],2*cy+.5*t['y'][j][cy%8,cx%8],t['ph'][j][cy%8,cx%8]/64],-1).reshape(-1,3)[q]; a=rays(v,256,256,r,x=.12 if j==0 else .03); V=np.empty_like(a); V[q]=a; V=V.reshape(128,128,5)[...,:4].astype('f8')
    def add(k,w):
        o=0
        for i in range(k.shape[-1]): e=k[py%16,px%16,i]; o=o+w[py%16,px%16,i][...,None]*V[np.clip(py//2+e//5-2,0,127),np.clip(px//2+e%5-2,0,127)]
        return o
    if j==0: first=add(t['k'][0],t['w'][0]); acc=.1/16*first; den=.1/16
    acc=acc+add(t['kr'][j],t['wr'][j]); den=den+t['wr'][j].sum(-1)[py%16,px%16][...,None]; S[j+1]=first if j==0 else acc/den
early=int(sys.argv[2]) if len(sys.argv)>2 else 1        # frames in the first read (the log says)
for n,I in (('f1',S[early]),('f16',S[16])):
    g=np.fromfile(f'{D}/gpu/{v}.{n}','f4').reshape(256,256,4); d=np.abs(g-I); m=I.mean((0,1)); print(v,n,'mean |difference| / mean',np.round(d.mean((0,1))/m,5),'median',np.round(np.median(d,(0,1))/m,6),'ratio of means',np.round(g.mean((0,1))/m,5))
