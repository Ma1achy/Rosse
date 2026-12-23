"""One unbroken dive from orbit to single pieces of the A ring: python3 iceflight.py OUTDIR WIDTH part parts [frames]. No cuts, one exposure, one seed."""
import sys, os, numpy as np, scene as S, nearby as N, ringmodel as RM, develop as DV, views as VW
FPS, PLACE, SUN = 24, 128e6, S.sun_at(24, 74); _s = [None, None]
def path(f):
    e = lambda a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((f - a) / (b - a), 0, 1)); g = np.clip((1 - (1 - f)**1.3) / .95, 0, 1); alt = 15. + 5e7 * np.exp(-g * np.log(5e7 / 2.)) * (1 - g**12); return alt, -50 + 18 * e(0, .45) + 24 * e(.5, .97), 156 - 12 * f
def travelled(i, n):
    """Metres flown, counted back from the last frame, each frame along its own heading."""
    p = [path(q / (n - 1)) for q in range(i, n)]; v = np.array([min(a * .24 + 2, 6e3) for a, _, _ in p]) * 192 / n / FPS; h = np.radians([c for _, _, c in p]); return -float((v * np.cos(h)).sum()), -float((v * np.sin(h)).sum())
def frame(i, w, n, ss=2):
    _s[0] = _s[0] or RM.saturn(); alt, pitch, head = path(i / (n - 1)); L, c, v, p = N.shot(_s[0], VW.planet('saturn'), PLACE, 'A', 150., alt, head, pitch, SUN, w=w, ss=ss, fov=58, drift=travelled(i, n), gain=VW.GAIN['saturn'], clear=0., place=_s[1]); _s[1] = p; return DV.picture(L, c, v, 9.58, 2.3, .010, sky=False, extra=DV.stars(v) * c[..., None] * 8)[0]
if __name__ == '__main__':
    o, w, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]); n = int(sys.argv[5]) if len(sys.argv) > 5 else 192; os.makedirs(o, exist_ok=True)
    for i in range(a, n, b):
        fn = f'{o}/{i:03d}.png'
        if not os.path.exists(fn): DV.save(fn, frame(i, w, n)); print(i, round(path(i / (n - 1))[0], 1), flush=True)
