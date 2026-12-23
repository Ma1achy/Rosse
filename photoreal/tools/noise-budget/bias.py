"""bias.py <capture tag...>: brightness error of the march (not noise): the mean of 16 frames at the shipped step against a sixteenth of the step.
Uses build/march-uncapped (build.sh): the shader stops a ray after 1024 steps, which cuts fine-step references short and makes them too dark.
Same six blocks as table.py. Per block: percent error in the three bands; then coarser steps (y = 2) and the converged look's filter (x = .03)."""
import os; os.environ['MARCH']='march-uncapped'
from table import *
S=[('step 1, first frame',1,.12),('step 1, averaged frames',1,.03),('step 2',2,.12),('step 1/2',.5,.12),('step 1/4',.25,.12)]
if __name__=='__main__':
    for t in sys.argv[1:]:
        c=Cap(t); bl=[(x+16,y+16,16,16) for x,y,_,_ in pick(c,coarse(c))]; b,m=march(c,bl,['ref,y=.0625,x=.12,ph=2,j=20']+[f'a,y={y},x={x},ph=8,j=0' for _,y,x in S]); I=[x[...,1:4].astype('f8').mean((0,1)) for x in m]; tau=[x[...,0].astype('f8').mean((0,1)) for x in m]
        print(t,c.j['name'],'blocks tau_V',np.round([q[0] for q in tau],2))
        for k,(n,_,_) in enumerate(S): e=np.array([100*(q[k+1]/q[0]-1) for q in I]); print(f"  {n:24s} green % by block "+' '.join('%6.1f'%v for v in e[:,1])+f"   mean abs {np.abs(e[:,1]).mean():.1f}  colour (R/B) % "+' '.join('%5.1f'%(100*((1+a[0]/100)/(1+a[2]/100)-1)) for a in e),flush=True)
