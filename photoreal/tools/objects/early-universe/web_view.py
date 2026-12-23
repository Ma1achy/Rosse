"""The web of matter seen from inside: gas as a labelled view, galaxies in light.

Matter is carried by the displacement field, sampled finer than its lattice and
splatted with a width matched to the local stretching (thin in filaments, wide
in voids). Matter that belongs to a collapsed patch falls onto its halo, so
knots are haloes with the right mass. Galaxies come from `web.members` and the
record: position, colour and brightness are those of the deep field.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import cosmology as co
import film
import galaxies as ga
import light
import web


@njit(fastmath=True)
def _own(q0, h, n, hq, hR, hx, hrv, hw, order_big):
    """For each lattice point: the largest live patch over it, if any."""
    own = np.full((n[0], n[1], n[2]), -1, np.int32)
    for t in range(len(order_big)):                # small first, large overwrite
        j = order_big[t]
        a = [0, 0, 0]
        b = [0, 0, 0]
        for c in range(3):
            a[c] = max(0, int(np.ceil((hq[j, c] - hR[j] - q0[c]) / h)))
            b[c] = min(n[c] - 1, int(np.floor((hq[j, c] + hR[j] - q0[c]) / h)))
        for x in range(a[0], b[0] + 1):
            for y in range(a[1], b[1] + 1):
                for z in range(a[2], b[2] + 1):
                    d2 = (q0[0] + x * h - hq[j, 0]) ** 2 + (q0[1] + y * h - hq[j, 1]) ** 2 + (q0[2] + z * h - hq[j, 2]) ** 2
                    if d2 < hR[j] ** 2:
                        own[x, y, z] = j
    return own


@njit(parallel=True, fastmath=True)
def _splat(psi, D, D2, psi2, own, q0, h, sub, hq, hR, hx, hrv, hT, W, H, eye, R, tanx, near, far, fade, chunks, soft, knots):
    """Accumulates column (relative to the mean, per cMpc) and column * heat."""
    n = psi.shape[1:]
    buf = np.zeros((chunks, H, W, 2), np.float32)
    k = 1.0 / sub
    foc = W / 2 / tanx
    for ch in prange(chunks):
        for i in range(max(1, (n[0] - 2) * ch // chunks), (n[0] - 2) * (ch + 1) // chunks):
            for j in range(1, n[1] - 2):
                for l in range(1, n[2] - 2):
                    # cull by cell centre
                    cx = q0[0] + i * h + D * psi[0, i, j, l] - eye[0]
                    cy = q0[1] + j * h + D * psi[1, i, j, l] - eye[1]
                    cz = q0[2] + l * h + D * psi[2, i, j, l] - eye[2]
                    zc = R[2, 0] * cx + R[2, 1] * cy + R[2, 2] * cz
                    if zc < near - 2 * h or zc > far + 2 * h:
                        continue
                    xc = R[0, 0] * cx + R[0, 1] * cy + R[0, 2] * cz
                    yc = R[1, 0] * cx + R[1, 1] * cy + R[1, 2] * cz
                    if abs(xc) > (zc + 3 * h) * tanx * 1.15 + 3 * h or abs(yc) > (zc + 3 * h) * tanx * H / W * 1.15 + 3 * h:
                        continue
                    det = 1.0
                    wide = 0.3
                    for a in range(3):
                        g = 1 + D * 0.5 * (psi[a, i + (a == 0), j + (a == 1), l + (a == 2)] - psi[a, i - (a == 0), j - (a == 1), l - (a == 2)]) / h
                        det *= max(abs(g), 0.18)
                        wide = max(wide, abs(g))
                    # as wide as the widest gap between neighbours: no stripes
                    rad = soft * h * k * wide
                    for s in range(sub**3):
                        u, v, w = ((s % sub) + 0.5) * k, ((s // sub % sub) + 0.5) * k, ((s // (sub * sub)) + 0.5) * k
                        p = np.empty(3)
                        for a in range(3):
                            c00 = psi[a, i, j, l] * (1 - u) + psi[a, i + 1, j, l] * u
                            c10 = psi[a, i, j + 1, l] * (1 - u) + psi[a, i + 1, j + 1, l] * u
                            c01 = psi[a, i, j, l + 1] * (1 - u) + psi[a, i + 1, j, l + 1] * u
                            c11 = psi[a, i, j + 1, l + 1] * (1 - u) + psi[a, i + 1, j + 1, l + 1] * u
                            p[a] = D * ((c00 * (1 - v) + c10 * v) * (1 - w) + (c01 * (1 - v) + c11 * v) * w)
                        qx, qy, qz = q0[0] + (i + u) * h, q0[1] + (j + v) * h, q0[2] + (l + w) * h
                        x = qx + p[0] + D2 * psi2[0, i, j, l]
                        y = qy + p[1] + D2 * psi2[1, i, j, l]
                        z = qz + p[2] + D2 * psi2[2, i, j, l]
                        heat = 0.02 / max(det, 0.05)
                        r = rad
                        o = own[i, j, l]
                        if o >= 0 and not knots:
                            continue
                        if o >= 0:
                            # shell order is kept: inner matter of the patch lands inside
                            dx, dy, dz = qx - hq[o, 0], qy - hq[o, 1], qz - hq[o, 2]
                            f = np.sqrt(dx * dx + dy * dy + dz * dz) / hR[o]
                            m = min(f, 1.0) ** 3
                            y_ = m**0.66 * (0.6 + 0.4 * m)             # NFW, c ~ 6
                            # matter remembers the side it fell in from, so a halo
                            # is drawn out along its threads and never a ball
                            ex, ey, ez = x - hx[o, 0], y - hx[o, 1], z - hx[o, 2]
                            en = 1.0 / (np.sqrt(ex * ex + ey * ey + ez * ez) + 0.15 * hrv[o])
                            fn = 1.0 / (max(f, 0.05) * hR[o])
                            ux, uy, uz = 0.45 * dx * fn + 0.8 * ex * en, 0.45 * dy * fn + 0.8 * ey * en, 0.45 * dz * fn + 0.8 * ez * en
                            sc = hrv[o] * y_ * 1.15
                            x, y, z = hx[o, 0] + ux * sc, hx[o, 1] + uy * sc, hx[o, 2] + uz * sc
                            r = max(0.20 * hrv[o] * max(y_ * 1.6, 0.10), 0.03 * h)
                            heat = hT[o] * (1.25 - 1.0 * min(y_, 1.0))
                        x -= eye[0]
                        y -= eye[1]
                        z -= eye[2]
                        zc = R[2, 0] * x + R[2, 1] * y + R[2, 2] * z
                        if zc < near or zc > far:
                            continue
                        sx = W / 2 + foc * (R[0, 0] * x + R[0, 1] * y + R[0, 2] * z) / zc - 0.5
                        sy = H / 2 - foc * (R[1, 0] * x + R[1, 1] * y + R[1, 2] * z) / zc - 0.5
                        rp = max(foc * r / zc, 0.75)
                        if sx < -rp or sy < -rp or sx > W + rp or sy > H + rp or rp > W / 5:
                            continue
                        wt = (h * k) ** 3 * (foc / zc) ** 2 * min(1.0, (zc - near) / (0.35 * near + 1e-9)) * np.exp(-((zc / fade) ** 2))
                        x0, x1 = max(0, int(np.ceil(sx - 2 * rp))), min(W - 1, int(np.floor(sx + 2 * rp)))
                        y0, y1 = max(0, int(np.ceil(sy - 2 * rp))), min(H - 1, int(np.floor(sy + 2 * rp)))
                        nrm = wt * 3 / (np.pi * 4 * rp * rp)
                        for yy in range(y0, y1 + 1):
                            for xx in range(x0, x1 + 1):
                                e = 1 - ((xx - sx) ** 2 + (yy - sy) ** 2) / (4 * rp * rp)
                                if e > 0:
                                    g = nrm * e * e
                                    buf[ch, yy, xx, 0] += g
                                    buf[ch, yy, xx, 1] += g * heat
    out = np.zeros((H, W, 2), np.float32)
    for y in prange(H):
        for x in range(W):
            for c in range(chunks):
                out[y, x, 0] += buf[c, y, x, 0]
                out[y, x, 1] += buf[c, y, x, 1]
    return out


def look(eye, at, up=(0, 0, 1.0)):
    f = np.array(at, float) - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    r /= np.linalg.norm(r)
    return np.stack([r, np.cross(r, f), f])


class Region:
    """A box of the universe, ready to be drawn at any time."""

    def __init__(self, lo, size, level, seed=1, coarsest=6, halo_level=None, refine=2):
        self.h = web.spacing(level)
        self.level = level
        self.lo = np.floor(np.array(lo, float) / self.h).astype(int)
        self.n = np.ceil(np.array(size, float) / self.h).astype(int)
        f = web.linear(self.lo.tolist(), self.n.tolist(), level, seed)
        self.delta, self.psi = f[0], f[1:]
        l2 = min(level, 7)
        h2 = web.spacing(l2)
        a = np.floor(self.lo * self.h / h2).astype(int) - 1
        b = np.ceil((self.lo + self.n) * self.h / h2).astype(int) + 2
        p2 = web.second_order(a.tolist(), (b - a).tolist(), l2, seed)
        from scipy.ndimage import map_coordinates
        if l2 == level:
            s = tuple(slice(*(self.lo[c] - a[c] + np.array([0, self.n[c]]))) for c in range(3))
            self.psi2 = p2[(slice(None), *s)].astype(np.float32)
        else:
            g = [(self.lo[c] + np.arange(self.n[c])) * self.h / h2 - a[c] for c in range(3)]
            g = np.meshgrid(*g, indexing="ij")
            self.psi2 = np.stack([map_coordinates(v, g, order=1) for v in p2]).astype(np.float32)
        if refine > 1:                           # smooth sheet between lattice points
            m = [int(v) for v in (self.n - 6) * refine]
            W = [web._lagrange((int(self.lo[c]) + 3) * refine, m[c], refine, int(self.lo[c]), int(self.n[c])) for c in range(3)]
            up = lambda v: np.einsum("ai,ijk,bj,ck->abc", W[0], v, W[1], W[2], optimize=True).astype(np.float32)
            self.psi = np.stack([up(v) for v in self.psi])
            self.psi2 = np.stack([up(v) for v in self.psi2])
            self.lo, self.n, self.h = (self.lo + 3) * refine, np.array(m), self.h / refine
        self.H = web.halos((self.lo * self.h).tolist(), self.n * self.h, halo_level or level, seed, coarsest=coarsest)
        self.q0 = (self.lo * self.h).astype(float)

    def matter(self, z, eye, R, W, H, tanx, near=2.0, far=200.0, fade=90.0, sub=2, chunks=2, soft=0.52, knots=True):
        D, D2 = float(co.growth(z)), float(co.growth2(z))
        Hh = self.H
        a = web.alive(Hh, z)
        order = a[np.argsort(Hh.R[a])].astype(np.int64)
        hx = np.zeros((len(Hh), 3))
        hx[a] = Hh.position(a, z)
        rv = np.zeros(len(Hh))
        T = np.zeros(len(Hh))
        M = web.mass_now(Hh, a, z)
        rv[a] = co.r200(M, z) * (1 + z)
        T[a] = co.t_virial(M, z) / 1e6
        own = _own(self.q0, self.h, self.n, Hh.q, Hh.R, hx, rv, T, order)
        return _splat(self.psi, D, D2, self.psi2, own, self.q0, self.h, sub, Hh.q, Hh.R, hx, rv, T, W, H,
                      np.array(eye, float), R, tanx, near, far, fade, chunks, soft, knots)

    def galaxies(self, z):
        m = web.members(self.H, z)
        r = ga.record(web.names(self.H, m.i), m.M, m.growth, z, m.infall)
        return m, r


def gas_colour(col, heat):
    """Labelled view: brightness = column, hue = temperature (cool blue-violet
    threads, amber warm-hot gas, pale clusters)."""
    T = heat / np.maximum(col, 1e-12)
    t = np.clip((np.log10(np.maximum(T, 1e-4)) + 2.2) / 3.4, 0, 1)[..., None]
    a, b, c, d = (np.array(v) for v in ((0.10, 0.17, 0.50), (0.36, 0.20, 0.62), (1.0, 0.42, 0.16), (1.0, 0.86, 0.70)))
    s = np.where(t < 0.4, a + (b - a) * t / 0.4, np.where(t < 0.75, b + (c - b) * (t - 0.4) / 0.35, c + (d - c) * (t - 0.75) / 0.25))
    return col[..., None] * s


_POP = {}


def galaxy_rgb(r, z, shift=0.0, dusty=True):
    """Total light of each galaxy as linear RGB (erg/s/Hz scale), fast: colours
    from a small table in specific star formation rate and dust."""
    key = round(float(z), 1)
    if key not in _POP:
        ss = np.linspace(-13, -7, 13)
        av = np.linspace(0, 6, 7)
        tab = np.empty((13, 7, 3))
        for i, q in enumerate(ss):
            for j, a in enumerate(av):
                o, y, _ = light.spectrum(1e9, 1e9 * 10**q, max(z, 0.0), a, 0.0)
                tab[i, j] = film.to_rgb(light.WAVE, o + y, shift)
        _POP[key] = (ss, av, tab)
    ss, av, tab = _POP[key]
    from scipy.ndimage import map_coordinates
    q = np.clip((np.log10(np.maximum(r["sfr"], 1e-9) / r["Ms"]) + 13) / 0.5, 0, 12)
    a = np.clip(r["auv"], 0, 6)
    c = np.stack([map_coordinates(tab[..., k], [q, a], order=1) for k in range(3)], 1) * (r["Ms"] / 1e9)[:, None]
    nuc = film.to_rgb(light.WAVE, light.quasar(), shift)
    return c + np.minimum(r["lagn"], 1e48)[:, None] * nuc * np.where(r["red"], 0, 1)[:, None]


def draw_galaxies(img, m, r, z, eye, R, tanx, unit, near=2.0, far=200.0, fade=90.0, grow=1.0):
    """Adds galaxies as soft discs of true size (never below the pixel), flux
    over area. `unit` turns erg/s/Hz per cMpc^2-of-sky into picture units."""
    H, W = img.shape[:2]
    foc = W / 2 / tanx
    d = (m.x - eye) @ R.T
    ok = (d[:, 2] > near) & (d[:, 2] < far) & (abs(d[:, 0]) < d[:, 2] * tanx * 1.02) & (abs(d[:, 1]) < d[:, 2] * tanx * H / W * 1.02)
    idx = np.flatnonzero(ok)
    c = galaxy_rgb({k: (v[idx] if isinstance(v, np.ndarray) else v) for k, v in r.items()}, z) * m.fade[idx, None]
    x = W / 2 + foc * d[idx, 0] / d[idx, 2] - 0.5
    y = H / 2 - foc * d[idx, 1] / d[idx, 2] - 0.5
    f = c / (d[idx, 2] ** 2)[:, None] * unit * np.exp(-((d[idx, 2] / fade) ** 2))[:, None]
    size = np.maximum(foc * r["re"][idx] * 1e-3 * (1 + z) / d[idx, 2] * grow, 0.55)
    q = np.maximum(abs(r["face"][idx]), 0.25)
    _stamps(img, x, y, f, size, q, r["roll"][idx])
    return len(idx)


@njit(fastmath=True)
def _stamps(img, x, y, f, s, q, a):
    H, W = img.shape[:2]
    for i in range(len(x)):
        r = min(int(5 * s[i]) + 2, 400)
        ca, sa = np.cos(a[i]), np.sin(a[i])
        x0, y0 = int(np.floor(x[i])), int(np.floor(y[i]))
        tot = 0.0
        qq = max(q[i], min(0.5 / s[i], 1.0))
        for t in range(2):
            for yy in range(y0 - r, y0 + r + 1):
                for xx in range(x0 - r, x0 + r + 1):
                    dx, dy = xx - x[i], yy - y[i]
                    u, v = dx * ca + dy * sa, (-dx * sa + dy * ca) / qq
                    e = np.exp(-1.68 * np.sqrt((u * u + v * v) / (s[i] * s[i]) + 0.12))
                    if t == 0:
                        tot += e
                    elif 0 <= yy < H and 0 <= xx < W:
                        for c in range(3):
                            img[yy, xx, c] += f[i, c] * e / tot


def draw_streaks(img, m, r, z, eye0, eye1, R, tanx, unit, near=1.2, far=55.0, fade=34.0):
    """Galaxies during a fast frame: each a continuous line of its own light,
    from where it stood when the shutter opened to where it closed."""
    H, W = img.shape[:2]
    foc = W / 2 / tanx
    a, b = (m.x - eye0) @ R.T, (m.x - eye1) @ R.T
    ok = np.flatnonzero((a[:, 2] > near) & (b[:, 2] < far))
    c = galaxy_rgb({k: (v[ok] if isinstance(v, np.ndarray) else v) for k, v in r.items()}, z) * m.fade[ok, None] * unit
    _lines(img, a[ok], b[ok], c, foc, near, fade)
    return len(ok)


@njit(fastmath=True)
def _at(a, b, t, foc, W, H):
    z = a[2] + t * (b[2] - a[2])
    return W / 2 + foc * (a[0] + t * (b[0] - a[0])) / z - 0.5, H / 2 - foc * (a[1] + t * (b[1] - a[1])) / z - 0.5


@njit(fastmath=True)
def _lines(img, a, b, c, foc, near, fade):
    H, W = img.shape[:2]
    for i in range(len(a)):
        t1 = 1.0 if b[i, 2] > near else (a[i, 2] - near) / (a[i, 2] - b[i, 2])
        # steps even on the picture, light even in time
        s0, s1 = _at(a[i], b[i], 0.0, foc, W, H), _at(a[i], b[i], t1, foc, W, H)
        n = min(int(np.hypot(s1[0] - s0[0], s1[1] - s0[1]) * 1.3) + 2, 3000)
        z0, z1 = a[i, 2], a[i, 2] + t1 * (b[i, 2] - a[i, 2])
        last = 0.0
        for k in range(n):
            f = (k + 1.0) / n
            zz = 1 / ((1 - f) / z0 + f / z1)
            t = (zz - z0) / (b[i, 2] - z0) if b[i, 2] != z0 else f
            dt, last = t - last, t
            x, y = _at(a[i], b[i], t, foc, W, H)
            x0, y0 = int(np.floor(x)), int(np.floor(y))
            if x0 < 0 or y0 < 0 or x0 >= W - 1 or y0 >= H - 1:
                continue
            fx, fy = x - x0, y - y0
            w = dt / zz**2 * np.exp(-((zz / fade) ** 2))
            for q in range(3):
                v = c[i, q] * w
                img[y0, x0, q] += v * (1 - fx) * (1 - fy)
                img[y0, x0 + 1, q] += v * fx * (1 - fy)
                img[y0 + 1, x0, q] += v * (1 - fx) * fy
                img[y0 + 1, x0 + 1, q] += v * fx * fy
