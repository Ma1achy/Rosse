"""longer.py <view> <spread>: the opposite trade, for views from outside: more rays with longer steps, at no more than today's cost."""
import sys; from compare import *
v,name=sys.argv[1:3]; WIDE[1]='rubin-1'; P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P)); R=[]
for s,y,fp in ((2,1,2),(2,2,2),(1,4,2),(1,4,1)):
    lb=scene_lib(v,opts=dict(y=y,fp=fp),tag='' if y==1 else f'-long{y}-f{fp}')
    for m in (M.A(P,s),M.C(P,s),M.G(P,s,table(s,sg),B)):
        r={str(k):J(I) for k,I in M.still(m,lb,(1,4,16)).items()}; R.append(dict(s=s,y=y,fp=fp,version=m.name[0],**r)); print(v,name,f"{m.name[0]} s={s} step x{y} filter {fp} px, cost {4/s**2/y:g} ",' '.join(f"{k}: rms {x['rays']['rms']:5.1f}% seen {x['rays']['seen']:4.1f}% bias {x['true']['bias']:+5.1f}% |" for k,x in r.items()),flush=True)
json.dump(R,open(f'{D}/longer-{v}-{name}.json','w'))
