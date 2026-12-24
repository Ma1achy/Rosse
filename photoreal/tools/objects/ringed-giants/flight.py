"""One unbroken dive to the rings: from 90,000 km over the plane to a drift between boulders. One path, one seed, no cuts.
python3 flight.py OUTDIR WIDTH frame|clip [n | part parts]"""
import sys, os, numpy as np, scene as S, closeup as NR, ringmodel as RM, develop as DV, views as VW
N, FPS = 216, 24; PLACE = 125.37e6; SUN = S.sun_at(24, 74); _s = None
def path(f):
    """f 0..1: height falls by a steady share each second, then eases off; the eye lifts from the plane to the horizon and the planet."""
    e = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((f - a) / (b - a), 0, 1)); g = 1 - (1 - f)**1.35
    alt = 24. * (9e7 / 24.)**(1 - np.clip(g / .93, 0, 1)); alt = 21 + (alt**1.0) if alt > 60 else 21 + alt
    pitch = -48 + 20 * e(.0, .45) + 23 * e(.45, .95); return alt, pitch, 153 - 14 * f
def travelled(i, n=N):
    """Metres flown over the ring, outward and along the orbit: each frame's own step along its own heading, counted back from the last frame."""
    p = [path(q / (n - 1)) for q in range(i, n)]; v = np.array([min(a * .22, 9e3) for a, _, _ in p]) * N / n / FPS; h = np.radians([c for _, _, c in p]); return -float((v * np.cos(h)).sum()), -float((v * np.sin(h)).sum())
def frame(i, w, ss=2, n=N):
    global _s
    _s = _s or RM.saturn(); f = i / (n - 1); alt, pitch, head = path(f); go = travelled(i, n)
    M, TB = VW.planet('saturn'); d = np.radians(head); r = PLACE
    return NR.shot(_s, M, TB, r, 40., alt, head, pitch, SUN, w=w, h=w * 9 // 16, ss=ss, fov=58, drift=go, gain=VW.GAIN['saturn'], relief=.8, moons=VW.V['saturn-lit']['moons'], near=2.5e4, far=9e4)
def develop(L, cov, v): return DV.picture(L, cov, v, 9.58, 1.25, .012, sky=False, extra=DV.stars(v) * cov[..., None] * 6)[0]
if __name__ == '__main__':
    o, w, m = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    if m == 'frame':
        for i in map(int, sys.argv[4:]): L, c, v = frame(i, w, 3); np.save(f'{o}/flight-{i:03d}.npy', L.astype(np.float32)); DV.save(f'{o}/flight-{i:03d}.png', develop(L, c, v)); print(i, path(i / (N - 1)), flush=True)
    else:
        os.makedirs(f'{o}/frames', exist_ok=True)
        for i in range(int(sys.argv[4]), N, int(sys.argv[5])):
            fn = f'{o}/frames/{i:03d}.png'
            if not os.path.exists(fn): L, c, v = frame(i, w); DV.save(fn, develop(L, c, v))
