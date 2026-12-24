"""laws.py: what the bodies elsewhere can bear, how fast they go, what they eat, and how many a valley feeds. Read from the grown records, so a changed body changes the numbers.
Laws and constants (PRIOR unless said): peak force on a leg pi m g /(2 n duty); bone breaks at 180 MPa in bending, kept to a third in walking and to 100 MPa at full run;
heart: 13.3 kPa over the head's own blood column, 40 kPa the most a heart is given (giraffe: about 30); speed from the Froude number, stride 2.3 h Fr^.3 (Alexander 1976, S29), share of time a foot is down .52 Fr^-.14;
heat at rest 3.4 m^.75 W, through a day 2.5 times that, a slow grazer in the heat 1.6 times (OURS); skin .11 m^.65 m2; still air 3 W/m2/K times density^.5, wind Nu = .024 Re^.805, radiation 4 e s T^3. Share of green food within reach that is eaten: .12 (OURS). Bone's share of a shank's half width: .60 (OURS).
usage: python3 elsewhere/laws.py [test]"""
import math, re, subprocess, sys
from pathlib import Path
H = Path(__file__).parent
W34 = dict(name='w34', g=5.6, rho=1.37, T=17, wind=4, grow=1665); W30 = dict(name='w30', g=7.0, rho=2.49, T=34, wind=1.2, grow=798)
EARTH = dict(name='Earth', g=9.81, rho=1.2, T=15, wind=4, grow=1200)
#        world, legs, lean of the bone against the force, meat, share of the valley's plants open to it, fins (number, length, width)
KIND = {'spanneck': (W34, 6, 14, 0, .5, 0), 'twintail': (W34, 2, 24, 1, 0, 0), 'kilnback': (W30, 4, 18, 0, .7, 1), 'reedhorn': (W34, 4, 24, 0, .4, 0), 'tallwalker': (W34, 4, 14, 0, .5, 0), 'ossar': (W34, 2, 24, .3, .25, 0)}
def read(n):
    t = subprocess.run([H / '../../body/target/release/body', H / f'{n}.body', 'fine=2.5', 'list=1'], capture_output=True, text=True).stdout; b = {m[0]: [float(x) for x in m[1:]] for m in re.findall(r'bone (\S+)\s+at (\S+) (\S+) (\S+) to (\S+) (\S+) (\S+)', t)}
    air = float(re.search(r'^air (\S+)', (H / f'{n}.coat').read_text(), re.M)[1]); s = (H / f'{n}.body').read_text(); legs = re.findall(r'^bone (\w+)b~ \w+~? len=(\S+) .*? r=(\S+?),(\S+?),', s, re.M); ln = {q[0]: float(q[1]) for q in legs}; r = {q[0]: float(q[3]) for q in legs}
    legs = [k for k in ln if f'mark foot-{k}~' in s]; k = min(legs, key=lambda q: r[q]); hip = b['root'][2]; heart = b['trunk3'][2] - .1 * hip; fins = [tuple(map(float, q)) for q in re.findall(r'^plate fin\S* .*?len=(\S+) wide=(\S+)', s, re.M)]
    return dict(m=float(re.search(r'whole\s+(\S+) kg', t)[1]) * air, hip=hip, head=b['head'][2], heart=heart, bone=.60 * r[k], shank=ln[k], fins=2 * sum(2 * .7 * a * c for a, c in fins))
def stress(m, g, legs, bone, L, lean, duty): F = math.pi * m * g / (2 * legs * duty); a = math.radians(lean); return F * math.sin(a) * L * .5 / (math.pi / 4 * bone**3 * (1 - .5**4)) + F * math.cos(a) / (math.pi * bone**2 * .75)
def most(g, legs, d, lean):  # grown in its own shape, stress goes as m^(1/3)
    return d['m'] * (60e6 / stress(d['m'], g, legs, d['bone'], d['shank'], lean, .65))**3
def fastest(g, legs, d, lean):
    duty = .65 * stress(d['m'], g, legs, d['bone'], d['shank'], lean, .65) / 100e6; Fr = min(17., (.52 / max(duty, .2))**(1 / .14)); return min(math.sqrt(max(.25, Fr) * g * d['hip']), 25.5 / 3.6 * d['m']**.26 * (1 - math.exp(-22 * d['m']**-.6)))  # the second: large bodies run out of fuel before they reach speed (Hirt and others 2017, PRIOR)
def cool(w, m, fins, dT, still=False):  # W given off with the skin dT warmer than the air
    A = .11 * m**.65 + fins; L = .3 * m**(1 / 3) * .5; nu = 1.6e-5 * 1.2 / w['rho']; h = max(3 * w['rho']**.5, 0 if still else .024 * (w['wind'] * L / nu)**.805 * .026 / L) + 4 * .96 * 5.67e-8 * (273 + w['T'])**3; return A * h * dT
def row(n):
    w, legs, lean, meat, share, _ = KIND[n]; d = read(n); g = w['g']; m = d['m']; hp = 1060 * g * max(0, d['head'] - d['heart']) / 1e3 + 13.3; v = math.sqrt(.25 * g * d['hip']); run = fastest(g, legs, d, lean); st = 2.3 * d['hip'] * .25**.3
    Q = (1.6 if n == 'kilnback' else 2.5) * 3.4 * m**.75; dT = Q / cool(w, m, d['fins'], 1); bare = Q / cool(w, m, 0, 1); eat = Q * 86400 / (.55 * (.5 if meat < 1 else .8) / .5 * 18e6) if meat < 1 else Q * 86400 / (.8 * 22e6)
    green = w['grow'] / 1e3 * 1e8 * .12 * share; many = green / (eat * 365) if meat < 1 else None
    return dict(name=n, world=w['name'], m=m, most=most(g, legs, d, lean), heart=hp, tall=(40 - 13.3) / 1.06 / g, head=d['head'] - d['heart'], walk=v, stride=st, run=run, heat=Q, dT=dT, bare=bare, eat=eat, many=many, fins=d['fins'], earth=1060 * 9.81 * max(0, d['head'] - d['heart']) / 1e3 + 13.3)
def table():
    R = [row(n) for n in KIND]; prey = sum(r['many'] * r['m'] for r in R if r['world'] == 'w34' and r['many'] and r['name'] != 'ossar')
    for r in R:
        if r['many'] is None: r['many'] = prey * .06 * .5 / (r['eat'] * 365)  # flesh made each year: .06 of what stands; half of it found
    print('| Who | Mass, kg | Greatest its legs bear, kg | Blood pressure it needs, kPa (on Earth) | Head above heart, m (most at 40 kPa) | Walk, m/s; stride, m | Fastest, m/s | Heat made, W | Skin over air, K (without fins) | Dry food a day, kg | In 100 km2 |\n|---|---|---|---|---|---|---|---|---|---|---|')
    for r in R: print(f"| {r['name']} | {r['m']:.0f} | {float('%.2g' % r['most']):.0f} | {r['heart']:.0f} ({r['earth']:.0f}) | {r['head']:.1f} ({r['tall']:.1f}) | {r['walk']:.1f}; {r['stride']:.1f} | {r['run']:.0f} | {r['heat']:.0f} | {r['dT']:.1f}" + (f" ({r['bare']:.1f})" if r['fins'] else '') + f" | {r['eat']:.1f} | {r['many']:.0f} |")
def test():
    e = dict(m=6000, bone=.062, shank=.62, hip=2.3, head=4, heart=2)  # an elephant: its bones carry it with room to spare, it does not gallop
    assert 3e4 < most(9.81, 4, e, 14) < 1e6, most(9.81, 4, e, 14); assert abs(math.sqrt(.25 * 9.81 * .9) - 1.49) < .02  # a person walks at 1.5
    assert most(5, 4, e, 14) / most(10, 4, e, 14) - 8 < .01; assert 1060 * 9.81 * 2.0 / 1e3 + 13.3 < 40 < 1060 * 9.81 * 3 / 1e3 + 13.3  # a giraffe's neck just fits
    for n in KIND: r = row(n); assert r['m'] < r['most'], (n, r['most']); assert r['heart'] < 46, (n, r['heart']); assert r['dT'] < 14, (n, r['dT'])
    print('ok')
if __name__ == '__main__': test() if sys.argv[1:] == ['test'] else table()
