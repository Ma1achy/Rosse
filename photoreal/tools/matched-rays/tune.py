"""tune.py <view> <spread> ...: how noisy the weights should take the rays to be."""
import sys; from compare import *
v=sys.argv[1]
for name in sys.argv[2:]:
    P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P))
    for s,tag,y in ((2,'',1),(4,'-y4',.25),(8,'-y8',.125)):
        lb=scene_lib(v,opts=dict(y=y),tag=tag)
        for wn in (.3,1,3,10):
            for sig in dict.fromkeys((sg,.577)):
                m=M.G(P,s,table(s,sig,.3,wn),B if sig==sg else M.nonneg(P,M.spline())); q=M.still(m,lb,(1,4,16)); q['move']=M.moving(m,lb); print(f'{v} {name} s={s} y={y} noise {wn:<4} spot {sig:.2f} '+' '.join(f"{n}: {J(I)['rays']['rms']:5.1f}" for n,I in q.items()),flush=True)
