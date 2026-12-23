"""The solved table for one spacing: positions, phases, weights for every frame of the cycle."""
import numpy as np, solve as S
def solve_table(P,s,m=None,frames=16,sigma_a=.577,noise=.3,reach=None,keep=12,positive=True,sweeps=6,optimise=True,seed=1,weights=True,given=None,kept_noise=None):
    if given: s,m=given['s'],given['m']
    m=m or {1:8,2:8,3:8,4:4,6:4,8:4}[s]; reach=reach or 2
    if given: x,y,ph=given['x'],given['y'],given['ph']
    elif optimise: x,y,ph=S.pattern(P,s,m,frames,noise=noise,sweeps=sweeps,seed=seed)
    else: r=np.random.default_rng(seed); x,y=r.integers(0,2*s,(2,frames,m,m)); ph=r.integers(0,8,(frames,m,m))
    if not given: ph=8*ph+np.random.default_rng(seed+9).integers(0,8,ph.shape)      # sixty-fourths of a step: strata from the solver, places inside them at random
    if not weights: return dict(x=x,y=y,ph=ph,reach=reach,s=s,m=m)
    k,w=zip(*(S.weights(x[t],y[t],s,sigma_a,noise,reach,keep,positive) for t in range(frames)))
    kr,wr=S.reuse_weights(x,y,s,sigma_a,noise if kept_noise is None else kept_noise,reach,keep)
    return dict(kr=kr,wr=wr,x=x,y=y,ph=ph,k=np.array(k),w=np.array(w),reach=reach,s=s,m=m)
