"""The seeded sky: temperature, polarisation potential and lensing potential.

Three scalars hold everything. T is dT/T. Q + iU is minus the second spin
derivative of psiE, so polarisation is local and seamless. Deflection is grad phi.
Scales of noise bands 0..top come from the shared field; the rest, when asked
for, is drawn at random from the missing part of the spectrum.
"""
from __future__ import annotations
import os
import numpy as np
import background as bg
import boltzmann as bz
import field as f
import sphere as sp

SEED = 7
RANGES = (((600, 1700), 5.0, 9), ((150, 600), 20.0, 3), ((0, 150), 40.0, 2))   # z, step cMpc, top band


def temperature(D, top, seed=SEED, obs=(0, 0, 0), say=None, bottom=0):
    ks, x, st, _ = bz.sources()
    return sum(f.project(D, ks, x, st, range(bottom, min(top, t) + 1), seed, obs, z_range=z, dr=dr, say=say)
               for z, dr, t in RANGES)


def psi_e(D, top, seed=SEED, obs=(0, 0, 0), say=None):
    """Scalar whose spin-raised second derivative is -(Q + iU), as dT/T."""
    ks, x, _, se = bz.sources()
    s = se / ks[:, None] ** 2
    g = lambda r: 1 / r**2
    return sum(f.project(D, ks, x, s, range(min(top, t) + 1), seed, obs, z_range=z, dr=dr, say=say, geometry=g)
               for z, dr, t in (((600, 1700), 5.0, 9), ((0.5, 20), 40.0, 2)))


def lens_potential(D, top=3, seed=SEED, obs=(0, 0, 0), say=None):
    ks, x, _, _ = bz.sources()
    y = bz.modes()[2]
    r = bg.ETA0 - np.interp(x, bg.X, bg.ETA)
    cs = float(bg.chi(1090.0))
    w = np.where((r < cs) & (r > 1), (cs - r) / (cs * np.maximum(r, 1)), 0) / bg.hub(x)
    s = -(y[:, :, 1] - y[:, :, 0]) * w
    return f.project(D, ks, x, s, range(top + 1), seed, obs, z_range=(0.02, 1080), dr=60.0, step=1.0, say=say)


def random_rest(top, lmax, seed):
    """a_lm of T and E for the power that bands 0..top do not hold."""
    a, b = bz.spectra(), bz.band_spectra(top)
    l = np.arange(lmax + 1)
    u = np.zeros(lmax + 1)
    u[2:] = 2 * np.pi / (l[2:] * (l[2:] + 1)) / (bg.T0 * 1e6) ** 2
    c = {n: np.zeros(lmax + 1) for n in ("TT", "EE", "TE")}
    for n in c:
        c[n][2:] = (a[n] - b[n])[: lmax - 1] * u[2:]
    c["TT"] = np.maximum(c["TT"], 0)
    c["EE"] = np.maximum(c["EE"], 0)
    r = np.where(c["TT"] > 0, c["TE"] / np.maximum(c["TT"], 1e-40), 0)
    r = np.clip(r, -np.sqrt(c["EE"] / np.maximum(c["TT"], 1e-40)), np.sqrt(c["EE"] / np.maximum(c["TT"], 1e-40)))
    t = sp.gaussian(c["TT"], seed)
    e = r[:, None] * t + sp.gaussian(np.maximum(c["EE"] - r**2 * c["TT"], 0), seed + 1)
    return t, e


if __name__ == "__main__":
    import sys
    import time
    what, top, nlat = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.makedirs(bz.CACHE, exist_ok=True)
    t0 = time.time()
    say = lambda s: print(f"{time.time() - t0:6.0f} s {s}", flush=True)
    g = sp.Grid(nlat)
    D = g.directions().reshape(-1, 3)
    fn = {"T": temperature, "E": psi_e, "L": lens_potential}[what]
    m = fn(D, top, say=say).reshape(g.nlat, g.nlon).astype(np.float32)
    np.save(os.path.join(bz.CACHE, f"full_{what}_{top}_{nlat}.npy"), m)
