"""report.py <table.json> <film.json>: the tables of docs/noise-budget.md, in Markdown."""
import json,sys
import numpy as np
T={k:v for k,v in json.load(open(sys.argv[1])).items() if '~' not in k}; F=json.load(open(sys.argv[2])); V=[('sun','inside, near the Sun'),('disc','disc from inside'),('face','face-on'),('edge','edge-on')]
def g(x): return '0' if x==0 else f'{x:.2g}' if abs(x)<100 else f'{x:.0f}' if x<1e4 else f'{x:.1e}'.replace('e+0','e').replace('e+','e')
def frames(b): return min(16,max(1,int(np.ceil(b/.1))))
def verdict(b): return 'wins' if b<=.1 else 'partly' if b<=1.6 else 'cannot help'
names=[]; [names.append(r['name']) for r in T.values() if r['name'] not in names]; by={(t.split('_')[0],r['name']):r for t,r in T.items()}; C={}
for v,l in V:
    print(f'\n**{l}**\n\n| mode | detector pixel, render px | blur FWHM, px | electrons | camera noise, e⁻ | march noise after blur, e⁻ | camera, levels | march, levels | budget ratio | frames of 16 | verdict |\n|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|---|')
    for n in names:
        r=by.get((v,n)); 
        if not r: continue
        q=[x for x in r['rows'] if np.isfinite(x['budget']) and max(x['electrons'])>0 and max(x['flux'])>0]
        if not q: print(f"| {n} | {g(r['pitch'])} | {g(r['fwhm'][1])} | | | | | | | | galaxy unresolved |"); continue
        md=lambda k:float(np.median([np.mean(x[k]) for x in q])); b=float(np.median([x['budget'] for x in q])); C.setdefault(v,[]).append(verdict(b))
        print(f"| {n} | {g(r['pitch'])} | {g(r['fwhm'][1])} | {g(md('electrons'))} | {g(md('camera_e'))} | {g(md('march_e'))} | {np.median(r['camera_level']):.2f} | {np.median(r['march_level']):.2f} | {g(b)} | {frames(b)} | {verdict(b)} |")
print('\n**Films**, one negative and the stack tracked Auto averages; the march is one frame through today\'s tent, after the film\'s scatter; ratio of variances march / grain\n\n| film | µm per px | grain, % of exposure | Auto stack | '+' | '.join(l for _,l in V)+' |\n|---|--:|--:|--:|'+'--:|'*4)
for r in F: print(f"| {r['name'].replace(' (estimated)','')} | {r['pitch']:.0f} | {100*r['grain']:.1f} | {r['stack']} | "+' | '.join(f"{g(r['views'][v]['ratio'])} / {g(r['views'][v]['ratio']*r['stack'])}" if v in r['views'] else '' for v,_ in V)+' |')
from collections import Counter
print('\n'.join(f'<!-- {v}: {dict(Counter(c))} -->' for v,c in C.items()))
