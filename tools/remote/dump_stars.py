import sys; sys.path.insert(0,'.')
import star3 as S, numpy as np, ctypes as ct
from star3 import *
o=sys.argv[1]; names=dict(zip('pulsar-caps pulsar-crescent pulsar-eye pulsar-young neutron-star-fast magnetar-flare magnetar-flare-near'.split(),'caps_mid caps_near caps_eye young spinning flare flare_near'.split()))
os.makedirs(o,exist_ok=True); keep={}
_r=Star3.render
def render(self,cam,tab,gain,spp=None,stars=True):
    im=_r(self,cam,tab,0.,spp,False); T=500*2e7**(np.arange(2701)/2700); lt=np.clip((np.log10(np.maximum(T,502.))-LT0)*((NT-1)/(LT1-LT0)),0,NT-1.0001); i=lt.astype(int); f=(lt-i)[:,None]
    row=np.asarray(tab)[i]*(1-f)+np.asarray(tab)[i+1]*f; k=row.max(); keep.update(im=im,light=np.concatenate([row,0*f],1).astype(np.float32),pts=self.pts.astype(np.float32),steps=self.steps); return im
Star3.render=render
for n in sys.argv[2:] or names:
    r=globals()[names[n]](); np.save(o+'/'+n+'.npy',keep['im'].astype(np.float32)); keep['light'].tofile(o+'/'+n+'.light'); (keep['pts'] if len(keep['pts'])>1 else np.zeros((0,3),np.float32)).tofile(o+'/'+n+'.points'); print(n,keep['steps'][0],keep['im'].max(),r[3],r[4],flush=True)
