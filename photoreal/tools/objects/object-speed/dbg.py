import json,numpy as np
from run import run
r=json.load(open('data/disc.json')); c=r['cam']
o=run([dict(cam=c,objects=[dict(kind='layer')],set=dict(step=1))],dict(discs=['disc'],jet=False,shells=[]))[0]
t=np.load('.cache/in/disc.npz')['truth']/r['white']
for y in range(385,402,2):
  for x in (500,530,541,560): print(y,x,'t %.2f'%t[y,x,1],'l %.2f'%o['light'][y,x,1],'tr %.3f'%o['shows'][y,x,0],'r',o['reads'][y,x],'p',o['places'][y,x],end=' | ')
  print()
