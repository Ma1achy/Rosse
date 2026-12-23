"""verdict.py [view]: the comparison in one table: error of each version at equal cost. Cost = steps a pixel, in units of today's one frame (a ray per 2 x 2 px at today's step)."""
import sys,json,glob; from scene import D
def rows(f): R=json.load(open(f)); [r.update(cost=(4/r['s']**2)/r['y']) for r in R['rows']]; return R
def best(R,v,n,cost,key='rays',m='rms'):
    c=[r for r in R['rows'] if r['version']==v and r['n']==n and r['cost']<=cost+1e-6]; return min(c,key=lambda r:r[key][m]) if c else None
if __name__=='__main__':
    for f in sorted(glob.glob(f'{D}/cmp-{sys.argv[1] if len(sys.argv)>1 else "*"}-*.json')):
        R=rows(f); print(f"\n{R['view']} {R['spread']} (spot {R['spot']}, leftover on dust light {100*max(R['light']):.2f}%, on stars {100*max(R['star']):.1f}%)")
        for n in (1,4,16,'move'):
            print(f'  {n!s:5s}',end='')
            for v in 'ABCEFG':
                b=best(R,v,n,1)
                if b: q=[r for r in R['rows'] if r['version']==v and r['n']==n and r['s']==2 and r['y']==1][0]; print(f" {v} {q['rays']['rms']:5.1f}>{b['rays']['rms']:5.1f} ({b['s']},{b['y']:g}) {b['true']['bias']:+4.0f}%",end=' |')
            print()
