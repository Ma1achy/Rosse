"""report.py: the comparison as Markdown, from out/cmp-*.json. Cost unit: today's frame, one ray per 2 x 2 px at today's step. cost of a frame = (4 / s^2) / step scale."""
import sys,json,glob; from scene import D
V=('sun','disc','face','edge','star'); N={'sun':'near the Sun','disc':'disc from inside','face':'face-on','edge':'edge-on','star':'bright star near dust'}
P=('hst-4','hst-1','hst-0.25','jwst-1','jwst-0.25','sdss-4','sdss-1','sdss-0.25','rubin-0.25','eye-4','eye-1','film-1')
FW={r['name']+'-'+f"{r['z']:g}":r['fwhm'] for r in json.load(open(D+'/kernels/kernels.json'))['rows']}
def load(v,p):
    try: R=json.load(open(f'{D}/cmp-{v}-{p}.json'))
    except FileNotFoundError: return None
    for r in R['rows']: r['cost']=4/r['s']**2/r['y']
    return R
def pick(R,vs,n,cost=1,key=lambda r:r['rays']['rms']):
    c=[r for r in R['rows'] if r['version'] in vs and r['n']==n and r['cost']<=cost+1e-9]; return min(c,key=key) if c else None
def today(R,n): return next(r for r in R['rows'] if r['version']=='A' and r['s']==2 and r['y']==1 and r['n']==n)
mix=lambda r:f"{r['s']}, 1/{round(1/r['y'])}" if r['y']<1 else f"{r['s']}, 1"
def main():
    for n,t in ((1,'One frame alone (moving, nothing reused)'),('move','Moving, older rays reused'),(16,'Held, sixteen frames')):
        print(f'\n**{t}.** Each cell: today → best of B–F → G, rms error in % of the mean with slow brightness error taken out; in brackets the spacing and step G chose.\n\n| view | '+' | '.join(P)+' |\n|---|'+'--:|'*len(P))
        for v in V:
            c=[]
            for p in P:
                R=load(v,p)
                if not R: c.append('–'); continue
                a,o,g=today(R,'move' if n=='move' else n) if n!='move' else today(R,1),pick(R,'BCDEF',n),pick(R,'G',n); c.append(f"{a['rays']['rms']:.1f} → {o['rays']['rms']:.1f}{o['version']} → **{g['rays']['rms']:.1f}** ({mix(g)})")
            print(f'| {N[v]} | '+' | '.join(c)+' |')
    print('\n**Who wins, at equal cost** (within 3% is a tie).\n\n| view | '+' | '.join(P)+' |\n|---|'+'---|'*len(P))
    for v in V:
        c=[]
        for p in P:
            R=load(v,p)
            if not R: c.append('–'); continue
            t=[]
            for n in (1,'move',16):
                b={x:pick(R,x,n)['rays']['rms'] for x in 'ABCFG' if pick(R,x,n)}; w=min(b,key=b.get); t.append(w if b[w]<.97*min(x for k,x in b.items() if k!=w) else '='.join(k for k in b if b[k]<=b[w]/.97))
            c.append(' / '.join(t))
        print(f'| {N[v]} | '+' | '.join(c)+' |')
    print('\n**Brightness error and pixels a person can see** (CIELAB difference over 2.3), against truth, held.\n\n| view | spread | today: bias, seen | G: bias, seen | G, bias out: seen |\n|---|---|--:|--:|--:|')
    for v in V:
        for p in P:
            R=load(v,p)
            if R: a,g=today(R,16),pick(R,'G',16); print(f"| {N[v]} | {p} | {a['true']['bias']:+.0f}%, {a['true']['seen']:.0f}% | {g['true']['bias']:+.1f}%, {g['true']['seen']:.0f}% | {g['rays']['seen']:.0f}% |")
    print('\n**Work until a person cannot tell** (at most 1% of pixels over 2.3, brightness error aside), in units of today\'s frame; "–" = not reached within 16 frames of any mix.\n\n| view | '+' | '.join(P)+' |\n|---|'+'---|'*len(P))
    for v in V:
        c=[]
        for p in P:
            R=load(v,p)
            if not R: c.append('–'); continue
            t=[]
            for x in 'ACFG': q=[r['cost']*r['n'] for r in R['rows'] if r['version']==x and r['n']!='move' and r['rays']['seen']<=1]; t.append(f"{x} {min(q):g}" if q else f'{x} –')
            c.append(', '.join(t))
        print(f'| {N[v]} | '+' | '.join(c)+' |')
if __name__=='__main__': main()
