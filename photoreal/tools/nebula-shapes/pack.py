"""pack.py SCENES: regions.json and colour.json to the text file render.cpp reads."""
import json,sys
d=sys.argv[1]; C=json.load(open(d+'/colour.json')); R=json.load(open(d+'/regions.json'))
m,h,g=C['main'],C['ha'],C['grain']
opt=[x[k] for k in('k','albedo','g') for x in g]
for i in range(4): opt+=m[4*i:4*i+3]+[h[4*i]]
opt+=[.145,.10,.055,.115]  # old disc stars, assumed
with open(d+'/regions.txt','w') as f:
    for r in R:
        o={**r,'optics':opt,'host':int(r['host'])}; o.pop('id'); o['list']=[y for x in o['list'] for y in x]
        f.write(' '.join(f"{k} {len(v) if isinstance(v,list) else 1} "+' '.join(repr(float(x)) for x in (v if isinstance(v,list) else [v])) for k,v in o.items())+'\n')
