"""show.py IN.f32 ... : tone-map with the project's hst_true_halpha recipe (weights, H-alpha layer, asinh Q) to PNG beside each."""
import sys,json,os
import numpy as np
from PIL import Image
C=json.load(open(sys.argv[1]+'/colour.json'))['stretch']
def show(p,white=None):
    a=np.fromfile(p,dtype=np.float32).reshape(-1,4);n=int(round(len(a)**.5));a=a.reshape(n,n,4)
    w=C['displayWeightsRgb'];x=C['extraRgb']
    rgb=a[...,:3]*np.array(w)+a[...,3:]*np.array(x)
    y=rgb@np.array([.2126,.7152,.0722])
    lo=np.percentile(rgb.reshape(-1,3),.3,axis=0)*.8
    rgb=np.maximum(rgb-lo,0);y=np.maximum(y-lo@np.array([.2126,.7152,.0722]),1e-30)
    hi=white or np.percentile(y,99.3)*1.3; Q=C['luptonQ']
    f=np.arcsinh(Q*y/hi)/np.arcsinh(Q)/y
    r=rgb*f[...,None]; m=r.max(-1,keepdims=True); r=np.where(m>1,r/np.maximum(m,1e-9)*1+0*(m-1),r)
    s=np.where(r<=.0031308,12.92*r,1.055*np.power(np.maximum(r,1e-9),1/2.4)-.055)
    return (np.clip(s,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    for p in sys.argv[2:]: Image.fromarray(show(p)).save(os.path.splitext(p)[0]+'.png')
