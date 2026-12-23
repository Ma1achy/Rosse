#!/bin/sh
# scout.sh LON LAT SPAN(deg of longitude): total cloud and towers, with a grid of places
$B map --out $W/c192 --land $W/land4k.f32 --lon $1 --lat $2 --span $3 --w 1200 2>/dev/null; python3 - $1 $2 $3 <<P
import sys,numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
lo,la,s=map(float,sys.argv[1:]); m=np.fromfile('$W/c192/map.f32','f4').reshape(600,1200,24); t=[m[...,3*k+2]*(m[...,3*k+1]-m[...,3*k]) for k in (0,1,2,4)]; T=sum(t); top=np.where(t[1]>2,m[...,4],0)
f,a=plt.subplots(2,1,figsize=(13,13)); e=[lo-s/2,lo+s/2,la-s/4,la+s/4]
a[0].imshow((T/(T+8))**.6,extent=e,cmap='gray'); a[1].imshow(top,extent=e,cmap='turbo'); [x.grid(alpha=.35) for x in a]; [x.set_xticks(np.linspace(e[0],e[1],17)) for x in a]; plt.tight_layout(); plt.savefig('$W/scout.png',dpi=65)
P
