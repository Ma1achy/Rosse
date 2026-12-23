"""shipped.py <view>: today's held view exactly as shipped (a finer dust filter, 0.03 of a step, on frames after the first) beside the study's A (0.12 throughout)."""
import sys; from compare import *
v=sys.argv[1]; P=S.load(KD+'sdss-1.f32'); T=scene_lib(v).true(P); J=Judge(T,Tone(T)); a=M.A(P,2); l0=scene_lib(v); l1=scene_lib(v,opts=dict(x=.03),tag='-x03')
for n,l in (('study A',l0),('as shipped',l1)):
    q=(a.px(l0,0,(0,0))+sum(a.px(l,j,(0,0)) for j in range(1,16)))/16; r=J(a.fin(q,16)); print(v,n,{k:round(x,1) for k,x in r['true'].items()},'bias out',round(r['rays']['rms'],1),flush=True)
