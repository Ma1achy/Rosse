"""ablate.py <view> <spread>: what each part of G is worth, at today's cost: one ray per 8 x 8 px, a sixteenth of the step."""
import sys; from compare import *
v,name=sys.argv[1:3]; P=S.load(KD+name+'.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); sg,B,_,_=cached(f'{D}/tab/spot-{name}.pkl',lambda:M.spot(P)); lb=scene_lib(v,opts=dict(y=.0625),tag='-y16'); s=8; R={}
def show(n,m): q=M.still(m,lb,(1,4,16)); q['move']=M.moving(m,lb); R[n]={k:J(I)['rays']['rms'] for k,I in q.items()}; print(f'{v} {name} {n:44s}',' '.join(f'{k}: {x:5.1f}' for k,x in R[n].items()),flush=True)
def variant(tag,**k): t=cached(f'{D}/tab/places-{tag}.pkl',lambda:solve_table(P,s,weights=False,**k)); t['name']=tag; w=cached(f'{D}/tab/w-{tag}-{sg:.3f}.pkl',lambda:solve_table(None,s,sigma_a=sg,noise=3.,kept_noise=1.,given=t)); w['name']=tag; return w
show("today's jitter and rebuild (A)",M.A(P,s)); show("today's jitter, split blur (F)",M.F(P,s)); show("today's jitter, spread rays (C)",M.C(P,s))
show('solved weights, places at random',M.G(P,s,variant('R',optimise=False),B)); show('G: places solved for one wide spread',M.G(P,s,table(s,sg),B)); show('G: places solved for this spread',M.G(P,s,variant('S-'+name,noise=.3),B)); show('G with its steps solved on the tile too',M.G(P,s,{**table(s,sg),'phases':'tile'},B))
json.dump(R,open(f'{D}/ablate-{v}-{name}.json','w'))
