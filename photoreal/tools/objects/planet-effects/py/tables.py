"""Tables of light by direction, asked of the code that owns them: ice crystals and drops from ../planet-air/phases.py, aurora from ../planet-aurora. python3 tables.py ice EL [EL ...] | drops | aurora
ice:    out/ice-EL.map   720 x 1440 x 3, 4 pi p by look direction (rows of elevation from -90, columns of azimuth from the light), a mix of plates lying flat, plates that wobble, and crystals turned every way
drops:  out/drops.map    sizes x 1024 angles (pi (i/1023)^2) x 3, each node averaged over 50 nm
aurora: out/sky/aurora.sky  a dome as sky/ writes them"""
import os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(H, '..', '..'); OUT = os.path.join(H, '..', 'out')
NODES = np.array([.610, .550, .465]); SIZES = np.array([3., 4., 5., 6.5, 8., 10., 13., 17.])
def ph(lam):
    sys.path[:0] = [os.path.join(T, 'planet-air'), os.path.join(T, 'planet-atmospheres')]; import phases as P; P.LAM = np.asarray(lam); P.NL = len(P.LAM); return P
def _one(a):
    """One band. The shared tracer, compiled without threads (its threaded form fails in some numba versions)."""
    el, i, nel, naz = a; P = ph(NODES); from numba import njit; I = njit(P._ice.py_func); ed = np.linspace(-np.pi / 2, np.pi / 2, nel + 1); om = (np.sin(ed[1:]) - np.sin(ed[:-1])) * 2 * np.pi / naz; l = NODES[i]; m = 1.3031 + .00257 / l**2; S = np.zeros((nel, naz))
    for tilt, share, N in ((1.2, .30, 9_000_000), (4.0, .15, 5_000_000)): _, s, h = I(N, m, .18, True, np.radians(el), np.radians(tilt), 8, nel, naz); s = .5 * (s + s[:, ::-1]); S += share * s / h * 4 * np.pi / om[:, None]
    nb = 700; e = np.pi * (np.arange(nb + 1) / nb)**2; R = 0
    for ratio in (.5, 1.6): a, _, h = I(5_000_000, m, ratio, False, 0., 0., nb, 2, 2); R = R + a / h
    R = R / 2 * 4 * np.pi / (2 * np.pi * (np.cos(e[:-1]) - np.cos(e[1:]))); return S, .5 * (e[1:] + e[:-1]), R
def ice(el):
    from multiprocessing import Pool; nel, naz = 720, 1440; S = np.zeros((nel, naz, 3)); ed = np.linspace(-np.pi / 2, np.pi / 2, nel + 1); e = .5 * (ed[1:] + ed[:-1]); a = (np.arange(naz) + .5) / naz * 2 * np.pi - np.pi; c = np.sin(e)[:, None] * np.sin(np.radians(el)) + np.cos(e)[:, None] * np.cos(np.radians(el)) * np.cos(a)[None]; th = np.arccos(np.clip(c, -1, 1))
    with Pool(3) as p:
        for i, (s, m, r) in enumerate(p.map(_one, [(el, i, nel, naz) for i in range(3)])): S[..., i] = s + .55 * np.interp(th, m, r)
    near = th < np.radians(1.0); S[near] = S[(th > np.radians(1.0)) & (th < np.radians(1.6))].mean(0); (.5 * S).astype('<f4').tofile(f'{OUT}/ice-{el:g}.map') # half the light goes through the crystal, half bends round it into a lobe narrower than the disc's glare
    q = lambda d: np.round(S[int((d[1] / 180 + .5) * nel), int((d[0] / 360 + .5) * naz) - 2:int((d[0] / 360 + .5) * naz) + 3].mean(0), 1); print('ice', el, 'side sun', q((23.2, el)), 'over the sun at 22 degrees', q((0, el + 22)), 'at 12', q((0, el + 12)), flush=True)
def drops():
    off = np.array([-.025, -.0125, 0, .0125, .025]); P = ph((NODES[:, None] + off).ravel()); o = []
    for r in SIZES: o.append(P.drops(r, .006, 60).reshape(-1, 3, 5).mean(-1)); print('drops', r, flush=True)
    np.array(o).astype('<f4').tofile(f'{OUT}/drops.map')
def aurora(m=5., ex=.5):
    sys.path[:0] = [os.path.join(T, 'planet-aurora')]; import scenes as C, render as R, scene as G
    P = C.world(2, m, near=.35, size=1000, tab=R.tables(), expose=.2, ages=(0, 15, 45), far=(-900, -500, 1200, 860, 1.5)); at = (0, -70); w, h = 1536, 512; el = np.radians(90 * ((np.arange(h) + .5) / h)**2); az = (np.arange(w) + .5) / w * 2 * np.pi; E, A = np.meshgrid(el, az, indexing='ij')
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3); o = np.array([at[0], at[1], -(at[0]**2 + at[1]**2) / 12742. + .01]); I = G.extinct(R.sky(P, o, d, t=m * 60, pixel=3e-3) + G.SKYBG, d[:, 2])[:, 4:7] # linear sRGB, cd/m2
    L = np.maximum(I, 0) / 1.33e5; b1 = L[:, 2]; b2 = (L[:, 1] - .125 * b1) / .875; b3 = (L[:, 0] - .258 * b2) / .742; B = np.stack([b1, b1, b2, b3], -1); head = np.array([w, h, 1, .05, .035, .018, .014, 8., 1, 1, 1, 1, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0], '<f4')
    np.concatenate([head, B.astype('<f4').ravel()]).tofile(f'{OUT}/sky/aurora.sky'); print('aurora, brightest', I.max(0), 'cd/m2')
if __name__ == '__main__':
    k = sys.argv[1]; [ice(float(e)) for e in sys.argv[2:]] if k == 'ice' else drops() if k == 'drops' else aurora()
