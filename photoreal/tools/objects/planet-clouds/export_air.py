"""Solves the clear air of a world with planet-atmospheres' own solver and writes the tables the cloud march reads.
python3 export_air.py WORLD OUT.bin. Float32: sizes, axes, eye matrix, then per wavelength the tables, then phase functions of cloud particles."""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
import optics
if len(sys.argv) > 3 and sys.argv[3] == 'ir': optics.LAM = np.linspace(.930, .946, 10)          # the window at .94 um through which Titan's ground is seen
import worlds, cheap
from concurrent.futures import ProcessPoolExecutor
from optics import LAM, THETA, MU
MEAN = [[.4, .16], [.5, .13], [.6, .12], [.7, .12]]                    # what lies below the air on average: sea, land and cloud together
def world(name):
    if name == 'earth': return worlds.earth(aod=.06, ground=MEAN)
    if name == 'haze': return worlds.earth(aod=.28, ground=MEAN)      # a humid summer day
    if name == 'mars': return worlds.mars(.35)
    if name == 'venus': w = worlds.venus(); w.particles = [worlds.Particles('haze above the deck', .12, lambda z, p: np.where(z > 6.6e4, np.exp(-(z - 7.0e4) / 4e3), 0.), (.25, .1, 1.44, 0.))]; return w     # the deck itself is marched
    if name == 'titan': w = worlds.titan(); w.particles.append(worlds.Particles('detached haze', .035, lambda z, p: np.exp(-((z - 4.95e5) / 1.6e4)**2), table=[[.38, 2.6, .93, .35], [.55, 1., .96, .30], [.7, .5, .97, .25], [.94, .2, .98, .2]])); return w     # the thin upper layer, near 500 km
    if name == 'hot': w = worlds.hot_jupiter(False); w.particles = [worlds.Particles('thin haze', .03, lambda z, p: p**.5, (.06, .3, 1.65, 1e-4))]; return w
    if name == 'jupiter': w = worlds.jupiter('mean'); w.particles = [p for p in w.particles if 'haze' in p.name]; return w
def grain(name):
    """Droplets or crystals: phase functions at .55 um (low deck, high deck), and single-scattering albedo by wavelength."""
    W = lambda r, v, n, k=0.: optics.mie(.55, r, v, n, k)[3]
    ice = .55 * optics.hg(MU, .86) + .40 * optics.hg(MU, .55) + .05 * optics.hg(MU, -.3)       # rough crystals: no rainbow, weak halo; ours, asymmetry about .68-.78
    one = np.ones(len(LAM)); acid = np.interp(LAM, [.38, .42, .46, .5, .55, .7], [.9925, .9955, .998, .9992, .9998, 1.])
    sil = np.interp(LAM, [.38, .5, .7], [.990, .996, .998]); th = np.interp(LAM, [.38, .5, .7], [.9995, .9999, 1.])
    return {'earth': (W(10., .1, 1.333), ice, one, one), 'mars': (W(1.6, .3, 1.5, .002), ice, np.interp(LAM, [.38, .44, .5, .55, .6, .7], [.76, .83, .925, .968, .988, .995]), one)     # dust below, ice above
           , 'venus': (W(1.05, .07, 1.44), W(1.05, .07, 1.44), acid, acid),
            'titan': (W(20., .2, 1.28), ice, th, th), 'hot': (W(1.5, .3, 1.65), W(.6, .3, 1.65), sil, sil), 'haze': (W(10., .1, 1.333), ice, one, one), 'jupiter': (W(1., .2, 1.43), W(1., .2, 1.43), th, th)}[name]
def drops(name, w, n):
    """Phase functions by wavelength: cloud drops (glory, cloud bow) and rain (rainbow). Many sizes, or single sizes would leave ripples."""
    if name not in ('earth', 'haze'): return
    for r, v, k in ((9., .035, 400), (180., .05, 500)): w(np.array([n(optics.mie(l, r, v, 1.3345 - .0145 * (l - .55) + .0032 * (1 / l**2 - 1 / .55**2), 0., k)[3]) for l in LAM]))
def solve(a): name, lam = a; return cheap.Sky(world(name), lam, K=40, n_mu=40, up=6, around=4)
if __name__ == '__main__':
    name, out = sys.argv[1:3]
    with ProcessPoolExecutor(4) as ex: S = list(ex.map(solve, [(name, l) for l in LAM]))
    M = (optics._quad(LAM) @ optics.XYZ2RGB.T) if LAM[0] < .7 else np.ones((len(LAM), 3)) * 9.3                          # lam x rgb, cd/m2
    # each wavelength chose its own shells; put all on one set of heights
    r0 = S[0].r[0]; top = S[0].r[-1]; z = np.unique(np.concatenate([[0, 200, 500, 1000, 1500, 2200, 3000, 4000, 5000, 6500, 8000, 1e4, 1.2e4, 1.4e4, 1.7e4, 2e4, 2.4e4, 2.8e4, 3.3e4, 3.9e4, 4.6e4, 5.5e4, 6.6e4, 8e4], np.linspace(8e4, top - r0, 2)])) if name in ('earth', 'haze') else (top - r0) * np.linspace(0, 1, 40)**1.6
    r = r0 + z; mid = .5 * (r[1:] + r[:-1]); f = []; w = lambda *a: f.extend(np.asarray(x, np.float32).ravel() for x in a); C = S[0].sca.shape[0]
    w([len(LAM), len(r), S[0].at.size, S[0].ax.size, C, THETA.size, r0], r, S[0].at, S[0].ax, THETA, LAM, M)
    from cheap import _tau_table
    for s in S:
        c = .5 * (s.r[1:] + s.r[:-1]); m_ = np.diff(r); cum = lambda k: np.interp(r, s.r, np.concatenate([[0], np.cumsum(k * np.diff(s.r))])); av = lambda k: np.diff(cum(k)) / m_
        ext, ext2 = av(s.ext), av(s.ext2); sca = np.array([av(k) for k in s.sca]); tot = sca.sum(0); g3 = av(s.g3 * s.sca.sum(0)) / np.maximum(tot, 1e-30); T = _tau_table(r, ext, s.at); T2 = _tau_table(r, ext2, s.at)
        Mo = np.stack([np.stack([np.interp(r, s.r, s.M[:, j, q]) for j in range(s.ax.size)], -1) for q in range(3)], -1)
        P = np.array([s.P[0]] + [s.Q[i] for i in range(1, C)])          # the aerosol's forward peak stays in the beam; small loss near the star
        w([s.E, s.A], ext, tot, g3, sca, T, Mo, s.Gd, P)
    a, b, wa, wb = grain(name); n = lambda P: P / (-np.trapezoid(P, MU) / 2); w(n(a), n(b), wa, wb); drops(name, w, n); np.concatenate(f).tofile(out); print(name, np.concatenate(f).size * 4 // 1024, 'kB')
