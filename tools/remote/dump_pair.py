import sys; sys.path.insert(0,'.')
from scenes3 import *
import scenes2 as S2
o=sys.argv[1]; os.makedirs(o,exist_ok=True)
names=dict(zip('dwarf-nova dwarf-nova-disc dwarf-nova-star dwarf-nova-star-near dwarf-nova-quiet polar'.split(),'nova_mid nova_near nova_star donor_near quiet_mid polar_mid'.split()))
T=500*2e7**(np.arange(2701)/2700); lt=np.clip((np.log10(np.maximum(T,502.))-LT0)*((NT-1)/(LT1-LT0)),0,NT-1.0001); i=lt.astype(int); f=(lt-i)[:,None]; row=EYE[i]*(1-f)+EYE[i+1]*f; np.concatenate([row,0*f],1).astype(np.float32).tofile(o+'/eye.light')
flow_maps(1).maps.tofile(o+'/flow.u8'); print('flow',flow_maps(1).seconds,flow_maps(1).stats,flush=True)
for n in sys.argv[2:] or names:
    s,c,wt,stops,note=VIEWS3[names[n]]; s=s(); c=c(); t0=time.time(); im=s.render(c,1,None,0.); np.save(o+'/'+n+'.npy',im.astype(np.float32)); s.heat.astype(np.float32).tofile(o+'/'+n+'.warm'); s._skin(); s.skin.astype(np.float32).tofile(o+'/'+n+'.skin'); print('heat',s.heat.mean(),s.heat.max(),'skin',s.skin.mean((0,1))); print(n,'%.0fs'%(time.time()-t0),s.steps,flush=True)
    print({k:round(float(getattr(s.P,k)),6) for k in NAMES},'lum',s.lum,flush=True)
