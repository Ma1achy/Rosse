"""phases.py <view> <spread>: step phases solved on the repeating tile against the renderer's blue-noise mask, held and single, G's places and weights."""
import sys; from compare import *
v,name=sys.argv[1:3]; P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P))
for s,y,tag in ((2,1,''),(4,.25,'-y4'),(8,.0625,'-y16')):
    lb=scene_lib(v,opts=dict(y=y),tag=tag)
    for n,ph in (('tile','tile'),('mask','')): q=M.still(M.G(P,s,{**table(s,sg),'phases':ph},B),lb,(1,4,16)); print(v,name,s,y,n,' '.join(f"{k}: {J(I)['rays']['rms']:5.2f} seen {J(I)['rays']['seen']:4.1f}" for k,I in q.items()),flush=True)
