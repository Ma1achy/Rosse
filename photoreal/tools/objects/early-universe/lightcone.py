"""Every galaxy on our past light cone inside a narrow beam along +x.

The beam is cut in chunks. For each one, the patch of early matter that ends up
there is found first (the smooth displacement is undone by iteration), then its
haloes are listed at the moment their light left. Chunks are independent, so
any stretch can be asked for alone; the flight and the deep field share them.
usage: lightcone.py OUT.npz WIDTH_ARCSEC HEIGHT_ARCSEC [zmax] [part/parts]"""
import os
import sys
import numpy as np
import cosmology as co
import galaxies as ga
import web

SEED = 1
LONG = 48.0


def undo_displacement(x, z, level=7):
    """Lagrangian place of matter now at x (smooth part only)."""
    D = co.growth(z)
    h = web.spacing(level)
    lo = [int(np.floor(c / h)) - 14 for c in x]
    f = web.linear(lo, [29] * 3, level, SEED)[1:]
    q = np.array(x, float)
    from scipy.ndimage import map_coordinates
    for _ in range(12):
        c = (q / h - lo)[:, None]
        q = x - D * np.array([map_coordinates(v, c, order=1, mode="nearest")[0] for v in f])
    return q


def chunk(k, half, finest=None):
    """half: half-angles (rad) in y and z. Returns columns or None."""
    x0, x1 = k * LONG, (k + 1) * LONG
    z = float(co.z_at_comoving((x0 + x1) / 2))
    D = float(co.growth(z))
    w = np.array([0.5 * LONG, half[0] * x1, half[1] * x1])
    q = undo_displacement(np.array([(x0 + x1) / 2, 0, 0]), z)
    pad = 1.0 + 6.5 * D
    lv = finest or (11 if z < 1.6 else 12)
    H = web.halos((q - w - pad).tolist(), 2 * (w + pad), lv, SEED, coarsest=6, second=7)
    m = web.members(H, z)
    ok = (m.x[:, 0] >= x0) & (m.x[:, 0] < x1) & (abs(m.x[:, 1]) < half[0] * m.x[:, 0]) & (abs(m.x[:, 2]) < half[1] * m.x[:, 0])
    if not ok.any():
        return None
    idx = np.flatnonzero(ok)
    # exact light-crossing time of each one: drift over the chunk is tiny, but
    # the record must be the one at its own redshift
    zz = co.z_at_comoving(m.x[idx, 0])
    n = web.names(H, m.i[idx])
    return dict(id=n, x=m.x[idx], v=m.v[idx], M=m.M[idx], growth=m.growth[idx], infall=m.infall[idx], fade=m.fade[idx], z=zz)


def main():
    out, wa, ha = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    zmax = float(sys.argv[4]) if len(sys.argv) > 4 else 15.0
    a, b = map(int, sys.argv[5].split("/")) if len(sys.argv) > 5 else (0, 1)
    half = np.array([wa, ha]) / 2 * np.pi / 648000 * 1.03
    n = int(co.comoving(zmax) / LONG)
    parts = []
    for k in range(4 + a, n, b):
        c = chunk(k, half)
        if c:
            parts.append(c)
        if k % 16 == a:
            print(k, n, len(parts) and sum(len(p["z"]) for p in parts), flush=True)
    np.savez(out, **{key: np.concatenate([p[key] for p in parts]) for key in parts[0]})


if __name__ == "__main__":
    main()
