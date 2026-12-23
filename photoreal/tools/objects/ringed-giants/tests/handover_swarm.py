"""Pieces to sheet: mean light and share of open sky at each height, against the sheet alone. python3 tests/handover_swarm.py [ring ...]
The pieces' own traced light is used as it is near by; one factor g (printed) fades in between 250 m and 2.5 km. So the ratio is 1/g close up and must reach 1 far away."""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import swarm as W, swarmviews as V, ringmodel as RM, scene as S
Y = np.array([.2126, .7152, .0722]); PIX = 2 * np.tan(np.radians(30)) / 1600
def run(kind, heights=((150., 14), (600., 6), (2000., 4), (6000., 3)), pitch=-40., heading=150., sun=(24, 74), lon=150.):
    p = V.Place(RM.saturn(), V.AT[kind], kind, S.sun_at(*sun), lon); d = W.look((0, 0, 1), heading, pitch, 60)['F']; lamps = [dict(dir=p.sun, rad=V.SUN, rgb=(1., 1., 1.))]; g, _ = p.match(d, lamps, 1., planet=(0, 0, 0)); L = p.sheet(d[None])[0]; n = 96; o = []; rng = np.random.default_rng(5)
    ring = np.zeros((n, n, 4), np.float32); ring[..., :3] = L; ring[..., 3] = p.f * p.tau
    for h, m in heights:
        s, q = 0., 0.
        for i in range(m): c = W.look((*rng.uniform(-3e4, 3e4, 2), h), heading, pitch, np.degrees(2 * np.arctan(n * PIX / 2))); a, op, _ = W.render(p.K, c, lamps, p.stuff(planet=(0, 0, 0), gain=g), n, n, 2, ring=ring, smooth=0, steps=8); s += (a.mean((0, 1)) @ Y) / m; q += op.mean() / m
        o.append((h, s / (L @ Y), q))
    return g, o, np.exp(-p.tau / abs(d[2]))
if __name__ == '__main__':
    for k in sys.argv[1:] or ('A', 'B', 'C', 'CD'):
        g, o, T = run(k); print(f'{k:3s} g {g:.2f}  ' + '  '.join(f'{h:.0f} m: light {a:.3f}, open {b:.3f}' for h, a, b in o) + f'   sheet open {T:.3f}', flush=True)
