"""Display: one asinh curve a view, fixed from its truth, then sRGB. Differences are judged after it."""
import numpy as np
LU=np.array([.2126,.7152,.0722]); BAL=np.array([.68,1.02,1.62])
class Tone:
    def __init__(s,T,lo=1.,hi=99.7,q=6.):
        y=(T*BAL)@LU; s.b=.9*np.percentile(y,lo); s.g=1/(np.percentile(y,hi)-s.b); s.q=q; s.w=BAL
    def lin(s,I):
        x=np.maximum(I*s.w,0); y=np.maximum(x@LU,1e-30); z=np.maximum((y-s.b)*s.g,0); m=np.arcsinh(s.q*z)/np.arcsinh(s.q); return np.clip(x*(m/y)[...,None],0,1)
    def codes(s,I): x=s.lin(I); return 255*np.where(x<=.0031308,12.92*x,1.055*np.maximum(x,1e-9)**(1/2.4)-.055)
    def lab(s,I):
        x=s.lin(I)@np.array([[.4124,.2126,.0193],[.3576,.7152,.1192],[.1805,.0722,.9505]])/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(np.maximum(x,1e-9)),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
