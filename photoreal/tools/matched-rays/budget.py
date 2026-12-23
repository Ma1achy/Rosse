"""budget.py <view> <spread>: G with and without a noise budget. The camera adds noise of `sigma` (% of the view's mean, at mean light, photon-like: variance follows light).
Without: frames until the picture passes on its own (at most 1% of pixels over 2.3). With: frames until the march's own error (slow brightness error aside) holds at most a tenth of the camera's variance, after which a tile may stop."""
import sys; from compare import *
v,name=sys.argv[1:3]; R=json.load(open(f'{D}/cmp-{v}-{name}.json')); out=[]
P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); g=S.gaussian(20,60,1.); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P)); ns=(1,2,4,8,16)
for s,y,tag in ((2,1,''),(4,.25,'-y4'),(8,.0625,'-y16')):
    lb=scene_lib(v,opts=dict(y=y),tag=tag)
    for m in (M.A(P,s),M.G(P,s,table(s,sg),B)):
        E={}
        for n,I in M.still(m,lb,ns).items(): I=I/(M.conv(I,g)/M.conv(T,g)); e=((I-T)[20:-20,20:-20])**2/np.maximum(T*T.mean((0,1)),1e-30)[20:-20,20:-20]; H,W,_=e.shape; b=e[:H//16*16,:W//16*16].reshape(H//16,16,W//16,16,3).mean((1,3)).max(-1); E[n]=b      # per 16 px tile, worst band, of light x mean light
        for sigma in (1,3,10,30):
            need=np.full(E[1].shape,99)
            for n in reversed(ns): need=np.where(E[n]<=.1*(sigma/100)**2,n,need)
            r=dict(version=m.name[0],s=s,y=y,sigma=sigma,never=float((need==99).mean()),frames=float(np.where(need==99,16,need).mean())); out.append(r); print(v,name,f"{r['version']} s={s} step {y} camera noise {sigma:2d}%: tiles that never fall under it {100*r['never']:5.1f}%, mean frames {r['frames']:5.1f}",flush=True)
json.dump(out,open(f'{D}/budget-{v}-{name}.json','w'))
