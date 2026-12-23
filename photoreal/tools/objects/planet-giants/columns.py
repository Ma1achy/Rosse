"""Solved columns of air: how bright each kind of cloud stack is, for every direction of star and eye.
Two axes per planet: depth of the upper cloud, and amount of dye above it. Uses the solver of planet-atmospheres."""
import os, sys
import numpy as np
from dataclasses import replace
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
import cheap, worlds
from optics import to_xyz
from worlds import Particles, World, with_gas, pslab

CACHE = os.environ.get('ROSSE_GIANT_CACHE', os.path.join(os.environ.get('TMPDIR', '/tmp'), 'rosse-giant')); os.makedirs(CACHE, exist_ok=True)
LAM = np.array([.40, .44, .48, .52, .56, .60, .64, .69])
# single-scattering loss of the dye for unit amount: OURS, fitted to belt and spot colours; steeper than PRIOR laboratory curve, as Braude 2020 asks
def dye(red, scale=1.): return [[l, 1., 1 - min(red * a * scale, .75), .70] for l, a in ((.35, .30), (.40, .26), (.44, .212), (.48, .160), (.52, .112), (.56, .070), (.60, .040), (.64, .023), (.69, .015), (1., .008))]
DYES = (0., .5, 1.3, 2.8, 5.5); DEPTHS = (1.2, 4., 12., 36.)

def jupiter(tau, red):
    w = worlds.jupiter('mean'); w.particles = [Particles('ammonia cloud', tau, with_gas(.72, .45), (.9, .2, 1.43, 0.)), Particles('dyed haze', 1.8, with_gas(.6, .12), table=dye(red + .10, .42)),
        Particles('hydrosulphide cloud', 20., with_gas(3.5, 1.4), table=[[.35, 1, .90, .75], [.44, 1, .958, .75], [.52, 1, .984, .75], [.6, 1, .994, .75], [.69, 1, .996, .75]])]; return w
def clearing(tau, red):
    """A dry down-draught: no ammonia cloud, little below; blue air over a dark deep."""
    w = jupiter(.05, 0.); w.particles[2].table = [[.35, 1, .86, .75], [.52, 1, .94, .75], [.69, 1, .966, .75]]; w.particles[0].tau = max(tau, .02); w.particles[1].tau = .35 + .5 * red; w.particles[2].tau = 1.6; w.ground = [[.4, .05], [.7, .10]]; return w
def saturn(tau, red):
    w = worlds.saturn(); w.particles = [Particles('ammonia haze', tau * 1.4, with_gas(1.5, .2), (.8, .2, 1.43, 0.)), Particles('dyed haze', 4., with_gas(.9, .05), table=dye(red + .4, .22)), Particles('deep cloud', 14., with_gas(4., 1.7), table=[[.35, 1, .93, .75], [.44, 1, .975, .75], [.52, 1, .99, .75], [.69, 1, .997, .75]])]; return w
ICE = [[.38, 1.2, .955, .62], [.44, 1.12, .980, .62], [.50, 1.05, .989, .62], [.56, 1., .990, .62], [.62, .9, .985, .60], [.70, .8, .975, .6]]
def ice(kind):
    base = worlds.uranus() if kind == 'uranus' else worlds.neptune()
    def f(tau, red):
        """tau: depth of the upper white (methane ice) cloud. red: darkness of the deep layer, 0 to 5.5."""
        w = replace(base); d = min(red / 5.5, 1.); haze, deep = (.40, 2.6) if kind == 'uranus' else (.24, 1.9)
        w.particles = [Particles('haze', haze, with_gas(1.3, .02), table=ICE), Particles('deep layer', deep * (1 - .8 * d), with_gas(2.8, 1.3), table=ICE)] + ([Particles('methane ice', tau, with_gas(.55, .15), (2.5, .2, 1.3, 0.))] if tau > 0 else []); w.ground = [[.38, .30 - .2 * d], [.5, .34 - .22 * d], [.7, .3 - .2 * d]]; return w
    return f
MAKE = dict(jupiter=(jupiter, DEPTHS, DYES), clearing=(clearing, (.02, 1.2), (0., 1.)), saturn=(saturn, DEPTHS, DYES), uranus=(ice('uranus'), (0., .15, .6, 3.), (0., 2.7, 5.5)), neptune=(ice('neptune'), (0., .15, .6, 3.), (0., 2.7, 5.5)))

def sky(kind, i, j, lam, version=3):
    f = f'{CACHE}/col{version}-{kind}-{i}-{j}-{lam:.3f}.npz'; S = cheap.Sky.__new__(cheap.Sky)
    if os.path.exists(f):
        z = np.load(f); S.__dict__.update({k: (float(z[k]) if z[k].ndim == 0 else z[k]) for k in z.files}); return S
    m, D, C = MAKE[kind]; S = cheap.Sky(m(D[i], C[j]), float(lam), n_mu=32, up=5, around=3)
    np.savez(f + '.tmp.npz', **{k: getattr(S, k) for k in 'r sca ext P Q ext2 tau2 om g3 A ax at tauT M Gd E'.split()}); os.replace(f + '.tmp.npz', f); return S

def soft(mu): return .025 * np.logaddexp(0, np.asarray(mu) / .025)          # lit share, smooth across the terminator
def disc_table(kind, sun, n=96):
    """XYZ radiance (W/m2/sr weighted) over the unit disc for every column: [depth, dye, n, n, 3], star at `sun` in eye axes, divided by soft(mu0)."""
    q = np.linspace(-1, 1, n); u, v = np.meshgrid(q, q); r = np.hypot(u, v); k = np.minimum(1, .988 / np.maximum(r, 1e-9)); u, v = u * k, v * k; _, D, C = MAKE[kind]; out = np.empty((len(D), len(C), n, n, len(LAM)))
    for i in range(len(D)):
        for j in range(len(C)):
            for l, lam in enumerate(LAM):
                s = sky(kind, i, j, lam); o = np.stack([u * s.r[0], v * s.r[0], np.full(u.shape, 3 * s.r[-1])], -1).reshape(-1, 3); out[i, j, :, :, l] = s.radiance(o, np.array([0., 0., -1.]), sun)[0].reshape(n, n)
    return np.maximum(out, 1e-12) / soft(u * sun[0] + v * sun[1] + np.sqrt(np.maximum(1 - u * u - v * v, 0)) * sun[2])[..., None]

if __name__ == '__main__':                      # solve one planet's columns: python3 columns.py jupiter part parts
    k, p, m = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); _, D, C = MAKE[k]
    for a, (i, j, l) in enumerate([(i, j, l) for i in range(len(D)) for j in range(len(C)) for l in LAM]):
        if a % m == p: sky(k, i, j, l)
