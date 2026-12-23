"""filtered.py <view> <spread>: version D, and G with it: dust and light filtered to the ray spacing instead of 2 px, at today's cost."""
import sys; from compare import *
v,name=sys.argv[1:3]; P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P)); R=[]
for s,y,tag in ((4,.25,'-y4'),(8,.0625,'-y16')):
    for fp in (2,s):
        lb=scene_lib(v,opts=dict(y=y,fp=fp),tag=tag+('' if fp==2 else f'-f{fp}'))
        for m,n in ((M.C(P,s),'D' if fp>2 else 'C'),(M.G(P,s,table(s,sg),B),'G + filter' if fp>2 else 'G')):
            r={k:J(I) for k,I in M.still(m,lb,(1,16)).items()}; R.append(dict(s=s,y=y,fp=fp,version=n,**{str(k):x for k,x in r.items()})); print(v,name,f's={s} y={y} filter {fp} px {n:10s}',' '.join(f"{k}: rms {x['rays']['rms']:5.1f}% bias {x['true']['bias']:+5.1f}%" for k,x in r.items()),flush=True)
json.dump(R,open(f'{D}/filter-{v}-{name}.json','w'))
