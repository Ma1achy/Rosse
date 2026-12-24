"""relatives.py: the reedhorn as designed, eight of its seeds, and a mix with the tallwalker, on one sheet: finished/relatives.png. One list of sizes makes them all; bones follow the weight they bear.
usage: python3 elsewhere/relatives.py (from the crate's folder)"""
import os, random, re, subprocess, sys
src = open('elsewhere/draft.py').read(); exec(src[:src.index('# 1. spanneck')].replace('os.path.abspath(__file__)', "'elsewhere/draft.py'"))
SHOWN = 1.6
BASE = dict(trunk=1.55, up=.27, deep=.60, wide=.37, neck=1.10, thick=1, head=.72, tail=2.3, leg=1, fore=1, shank=1, pipe=1, fan=1, taper=1, mel=1.8, yel=.16, red=.72, belly=.14, spots=.13, band=.42)
TALL = dict(BASE, trunk=1.50, up=.24, deep=.52, wide=.33, neck=2.0, thick=.80, head=.56, tail=1.5, leg=1.75, fore=1.38, shank=1.18, pipe=.35, fan=.5, mel=1.4, yel=.06, red=.35, belly=.4, spots=.3, band=.9)
def kin(seed):
    r = random.Random(seed * 7919); o = dict(BASE); sd = dict(trunk=.07, up=.08, deep=.10, wide=.09, neck=.20, thick=.12, head=.10, tail=.18, leg=.12, fore=.05, shank=.10, pipe=.45, fan=.45, taper=.15, mel=.35, yel=.7, red=.45, belly=.6, spots=.5, band=.35)
    for k, s in sd.items(): o[k] *= math.exp(max(-1.8, min(1.8, r.gauss(0, 1))) * s)
    return o
def between(a, b, t): return {k: math.exp((1 - t) * math.log(a[k]) + t * math.log(b[k])) for k in a}
def body(name, p, why):
    kg = p['trunk'] * (p['up'] + p['deep']) * p['wide'] / (1.55 * .87 * .37); g = .057 * kg**.42 * (1 + .25 * (p['leg'] - 1)); z = 1.98 * (.12 + .88 * p['leg'] * (.62 + .38 * p['shank'])) * 1.0
    t, q = tail('tail', 12, p['tail'], '176,172,172,176', (.17 * p['thick'], .20 * p['thick'], .15 * p['thick'])); pipes = ''
    for i, (L, o, s) in enumerate([(1.62, 0, 0), (1.18, .050, 6), (1.02, .092, 13), (.60, .130, 21)]):
        L *= p['pipe'] * (1 if i == 0 else p['taper']**i); s *= p['fan']; n = f'pipe{i}' + ('~' if o else ''); h = p['head'] / .72; w = min(1.2, p['pipe']**.3) * h; c = 6 * i * p['fan']
        pipes += f'chain {n} head n=4 len={f(L)} from={f(.22-.075*i)},{f((.105-.20*o)*h)},{f(o*h)} dir={118+c:.0f},{134+c*.7:.0f},{150+c*.3:.0f},162 splay={f(s)} range=-3,3\nloft {n.replace("pipe","pf")} kind=bone k=.022\n' + cuts([(f'pipe{i}1', -.2, .085 * h, .085 * h, .070 * h), (f'pipe{i}1', .12, .066 * w, .066 * w, .058 * w)] + [(f'pipe{i}{k+1}', .5, r * w, r * w, r * w) for k, r in enumerate((.050 - .004 * i, .038 - .003 * i, .031 - .003 * i, .028 - .003 * i))] + [(f'pipe{i}4', .97, *[(.031 - .003 * i) * w] * 3)])
    l, s, a, k = p['leg'], p['leg'] * p['shank'], p['fore'] * p['leg'], p['thick']; S = f'# {why}\nbody {name} cell=.0095\n' + spine(z, 6, p['trunk'], '2,8,12,10', .40, 180) + t + barrel(6, p['up'], p['deep'], p['wide'], (.95, .64, .68), q, .08) + neck(6, p['neck'], '38,58,60,44,24,8', (.22 * k, .30 * k, .20 * k), (.125 * k, .16 * k, .12 * k), [('trunk6', .55, .19, .36, .22)], 'trunk6', .06) + head(p['head'], -20, *BEAK[:2], (.26, .055, .152, .040, 78), 'neck6', BEAK[2]) + pipes + leg('hind', 'root', '0,-.10,.22', (.82 * l, .92 * s, .50 * s), (-62, -112, -72), g, 2, 1, 4, 1.15) + leg('fore', 'trunk6', '.2,-.36,.24', (.66 * a, .74 * a * p['shank'], .42 * a * p['shank']), (-112, -80, -84), g * .88, 2, 1, 4, .8) + hide(.036)
    os.makedirs('out/kin', exist_ok=True); open(f'out/kin/{name}.body', 'w').write(S); c = open('elsewhere/reedhorn.coat').read()
    c = c.replace('mel=1.8 yel=.16 red=.72 belly=.14', f"mel={f(p['mel'])} yel={f(p['yel'])} red={f(p['red'])} belly={f(min(1, p['belly']))}").replace('step=.13', f"step={f(p['spots'])}").replace('step=.42', f"step={f(p['band'])}"); open(f'out/kin/{name}.coat', 'w').write(c)
ALL = [('designed', BASE)] + [(f'seed{i}', kin(i)) for i in range(1, 9)] + [('mix', between(BASE, TALL, .5))]
def one(n):
    here = os.getcwd(); subprocess.run(['python3', 'level.py', f'out/kin/{n}.body'], stdout=subprocess.DEVNULL, check=True); open(f'out/kin/{n}.cast', 'w').write(f'camera eye=1.2,-15.5,1.7 look=.75,0,2.15 fov=25 size=640,560\nview sun 300 26\nview spp 8\nview cloud .15\nview shaded 1\nanimal a kind={here}/out/kin/{n} go=1.0,{1.2 + .37 * (hash(n) % 1 if 0 else sum(map(ord, n)) % 5)} seed=3\n'); subprocess.run(['./shot.sh', f'out/kin/{n}.cast', f'kin-{n}', 'fine=1.5', 'g=5.6'], stdout=subprocess.DEVNULL, check=True)
if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    for n, p in ALL: body(n, p, f'{n}: made by relatives.py. INVENTED')
    with ThreadPoolExecutor(3) as x: list(x.map(one, [n for n, _ in ALL]))
    subprocess.run(['python3', 'tile.py', 'out/kin.png', '640', '5'] + [f'out/kin-{n}.png' for n, _ in ALL], check=True); subprocess.run(['python3', 'label.py', 'out/kin.png', 'finished/relatives.png', 'Reedhorn: as designed (first), eight of its seeds, and a mix half way to a tallwalker (last)', 'INVENTED. Nineteen sizes and pigments move together; leg bones follow the weight. Same seed, same animal.'], check=True)
