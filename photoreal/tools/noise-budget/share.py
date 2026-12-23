"""share.py <proto march dir>: how strict the budget is. Marches and leftover error after the telescope, face-on Hubble, for shares 0.1 to 3."""
import sys
from proto import *
import metrics as M
t,o='face_d0',sys.argv[1]; c=Cap(t); S=load(t,o,'same'); S=[S[:,:,j] for j in range(16)]; T0=load(t,o,'today'); F=[S[0]]+[T0[:,:,j] for j in range(1,16)]; st=np.fromfile(c.p+'.same-step.state','f4'); T=M.opt(c,'same-step'); x,y,w,h=window(c); s0=average(S,False)
W=np.s_[2*y+8:2*y+2*h-8,2*x+8:2*x+2*w-8]; V,_,_,_=camera_variance(c,st,T); V=V*min(1,c.pitch)**2; lit=T.sum(-1)>.02*np.quantile(T.sum(-1),.9)
for sh in (.1,.3,1,3):
    f,l,n=budget(c,st,F,sh)
    for k,a in (('first',f),('still',l)):
        e=np.zeros_like(T); e[2*y:2*y+2*h,2*x:2*x+2*w]=rebuild((a-s0)[...,1:4].astype('f8'),False); z=(blur(e,c.psf)/np.sqrt(V))[W][lit[W]]; print(sh,k,'marches %.2f'%n.mean(),'error in camera sigma: median %.3f, 90%% %.3f, 99%% %.2f; share of pixels over 1 sigma %.2f%%'%(np.median(abs(z)),np.quantile(abs(z),.9),np.quantile(abs(z),.99),100*(abs(z)>1).mean()),flush=True)
