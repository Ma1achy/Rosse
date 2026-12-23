"""Falling into a hole: the camera's path, its carried frame, and light, all regular through the horizon. G = c = M = 1. EXACT
equations, fourth-order steps.

Camera: horizon-regular Cartesian (Kerr-Schild) coordinates, g = eta + f l l. Position, velocity and three axes are carried
together (parallel transport), so the sky never jumps and never turns by itself.

Light: the separated Mino form already planned for the engine (u = 1/r and a unit direction n; cubic and quadratic forces), run
backwards from the eye. One change takes it through the horizon. With p' = dp/dMino forwards along the light, K Carter's constant,
P = r^2 + a^2 - a lam, the azimuth measured in infalling coordinates drifts by

    a (-1 + K u^2 / (1 + (a^2 - a lam) u^2 + u'))         instead of      a (P / Delta - 1),

because (P + r')(P - r') = Delta K. Nothing divides by Delta any more. The other form is used where light runs outwards.

Which light is dark (no star can have sent it): energy at infinity E <= 0; inside the horizon also 2 r+ - a lam <= 0; and any
backward ray that comes down on the horizon.
"""
import math
import numpy as np
from numba import njit, prange
J = dict(error_model='numpy', cache=True)


def rplus(a): return 1 + math.sqrt(1 - a * a)
def rminus(a): return 1 - math.sqrt(1 - a * a)


# ---- the metric and its slopes in Kerr-Schild coordinates -------------------------------------------------------------------
@njit(**J)
def ks(x, y, z, a):
    """r, f, l (4), slopes df (3), dl (3 x 4), dr (3)."""
    b = x * x + y * y + z * z - a * a; q = math.sqrt(b * b + 4 * a * a * z * z)
    r2 = .5 * (b + q) if b >= 0 else 2 * a * a * z * z / (q - b); r = math.sqrt(r2); S = q; A = r2 + a * a
    dr = np.array([x * r / S, y * r / S, z * A / (r * S)]) if S > 0 else np.zeros(3)
    D = r2 * r2 + a * a * z * z; f = 2 * r2 * r / D
    l = np.array([1., (r * x + a * y) / A, (r * y - a * x) / A, z / r]); df = np.empty(3); dl = np.zeros((3, 4)); e = np.eye(3)
    for i in range(3):
        dD = 4 * r2 * r * dr[i] + 2 * a * a * z * e[i, 2]; df[i] = (6 * r2 * dr[i] - f * dD) / D
        dl[i, 1] = (dr[i] * x + r * e[i, 0] + a * e[i, 1] - 2 * r * dr[i] * l[1]) / A
        dl[i, 2] = (dr[i] * y + r * e[i, 1] - a * e[i, 0] - 2 * r * dr[i] * l[2]) / A
        dl[i, 3] = e[i, 2] / r - z * dr[i] / r2
    return r, f, l, df, dl, dr


@njit(**J)
def dot(v, w, f, l): return -v[0] * w[0] + v[1] * w[1] + v[2] * w[2] + v[3] * w[3] + f * (l[0] * v[0] + l[1] * v[1] + l[2] * v[2] + l[3] * v[3]) * (l[0] * w[0] + l[1] * w[1] + l[2] * w[2] + l[3] * w[3])


@njit(**J)
def _carry(s, a, o):
    """s = position, velocity, three axes (5 x 4). d v = -Gamma(u, v) for the velocity and each axis."""
    r, f, l, df, dl, _ = ks(s[0, 1], s[0, 2], s[0, 3], a); u = s[1]; o[0] = u; lu = (l * u).sum(); udf = 0.; udl = np.zeros(4)
    for i in range(3):
        udf += u[i + 1] * df[i]
        for m in range(4): udl[m] += u[i + 1] * dl[i, m]
    for k in range(1, 5):
        v = s[k]; lv = (l * v).sum(); vdf = 0.; vdl = np.zeros(4); dlu = np.zeros(3); dlv = np.zeros(3)
        for i in range(3):
            vdf += v[i + 1] * df[i]
            for m in range(4): vdl[m] += v[i + 1] * dl[i, m]; dlu[i] += dl[i, m] * u[m]; dlv[i] += dl[i, m] * v[m]
        ud = (udl * v).sum(); vd = (vdl * u).sum(); G = np.empty(4)
        for m in range(4):
            G[m] = .5 * (udf * l[m] * lv + f * (udl[m] * lv + l[m] * ud) + vdf * l[m] * lu + f * (vdl[m] * lu + l[m] * vd))
            if m: i = m - 1; G[m] -= .5 * (df[i] * lu * lv + f * (dlu[i] * lv + lu * dlv[i]))
        L = np.array([-l[0], l[1], l[2], l[3]]); g = (L * G).sum(); G[0] = -G[0]   # raise with eta - f l l
        for m in range(4): o[k, m] = -(G[m] - f * L[m] * g)


@njit(**J)
def tidy(s, a):
    """Length 1 and right angles, to rounding."""
    _, f, l, _, _, _ = ks(s[0, 1], s[0, 2], s[0, 3], a); s[1] /= math.sqrt(-dot(s[1], s[1], f, l))
    for k in range(2, 5):
        s[k] += dot(s[k], s[1], f, l) * s[1]
        for j in range(2, k): s[k] -= dot(s[k], s[j], f, l) * s[j]
        s[k] /= math.sqrt(dot(s[k], s[k], f, l))


@njit(**J)
def fall(s, a, rend, tmax, eps, fix):
    """Carry the state until r = rend or proper time tmax. Returns proper times and states."""
    T = [0.]; O = [s.copy()]; t = 0.; k = np.empty((4, 5, 4))
    for n in range(400000):
        r, _, _, _, _, dr = ks(s[0, 1], s[0, 2], s[0, 3], a); rd = (dr * s[1, 1:]).sum(); w = r * r + a * a * (s[0, 3] / r)**2
        h = eps * min(w**.75, w**.5 / (np.abs(s[1]).max() + 1e-9)); last = False
        if r <= rend * (1 + 1e-9) or t >= tmax * (1 - 1e-12): break
        if t + h > tmax: h = tmax - t
        if rd < 0 and r + rd * h < rend: h = (rend - r) / rd
        _carry(s, a, k[0]); _carry(s + h / 2 * k[0], a, k[1]); _carry(s + h / 2 * k[1], a, k[2]); _carry(s + h * k[2], a, k[3])
        s = s + h / 6 * (k[0] + 2 * k[1] + 2 * k[2] + k[3]); t += h
        if fix: tidy(s, a)
        T.append(t); O.append(s.copy())
    return T, O


def start(r, th, a, E=1., L=0., ph=0., inward=True, thdot=0.):
    """A free camera at (r, theta) with energy E and axial angular momentum L per mass. Axes: 0 out along r, 1 theta (south),
    2 round with the spin, as near as the motion allows. Returns the 5 x 4 state."""
    c, s = math.cos(th), math.sin(th); Sg = r * r + a * a * c * c; D = r * r - 2 * r + a * a; P = E * (r * r + a * a) - a * L; K = (thdot)**2 + (a * E * s - L / s)**2 + a * a * c * c
    R = P * P - D * (K + r * r); rr = -math.sqrt(max(R, 0.)) * (1 if inward else -1); vd = a * (L - a * E * s * s) + (r * r + a * a) * (K + r * r) / (P - rr); pd = L / s**2 - a * E + a * (K + r * r) / (P - rr)
    e = np.exp(1j * ph); z = (r + 1j * a) * e * s
    def push(rd, td, pd, tk): w = (rd * s + (r + 1j * a) * (c * td + 1j * s * pd)) * e; return np.array([tk, w.real, w.imag, rd * c - r * s * td])
    u = push(rr / Sg, thdot / Sg, pd / Sg, (vd - rr) / Sg); S = np.array([[0, z.real, z.imag, r * c], u, push(1, 0, 0, 0), push(0, 1 / r, 0, 0), push(0, 0, 1 / (r * s), 0)]); tidy(S, a); return S


def orbit(r, a):
    """Energy and angular momentum of the circular orbit in the spin plane."""
    q = math.sqrt(1 - 3 / r + 2 * a / r**1.5); return (1 - 2 / r + a / r**1.5) / q, math.sqrt(r) * (1 - 2 * a / r**1.5 + a * a / r**2) / q


class Path:
    """A whole fall, to be read at any proper time or radius."""
    def __init__(self, s, a, rend, tmax=1e9, eps=.02, fix=True):
        T, O = fall(np.array(s, float), a, rend, tmax, eps, fix); self.a = a; self.t = np.array(T); self.s = np.array(O); self.r = np.array([ks(*q[0, 1:], a)[0] for q in O])
    def at(self, t):
        """State at proper time t: cubic through the carried slopes, then set square."""
        i = int(np.clip(np.searchsorted(self.t, t) - 1, 0, len(self.t) - 2)); h = self.t[i + 1] - self.t[i]; x = np.clip((t - self.t[i]) / h, 0, 1); p, q = self.s[i], self.s[i + 1]; d0, d1 = np.empty((5, 4)), np.empty((5, 4)); _carry(p, self.a, d0); _carry(q, self.a, d1)
        s = p + x * (h * d0 + x * (3 * (q - p) - h * (2 * d0 + d1) + x * (2 * (p - q) + h * (d0 + d1)))); tidy(s, self.a); return s
    def time_of(self, r):
        """First proper time at radius r (falling part)."""
        k = np.argmax(self.r); return float(np.interp(-r, -self.r[k:], self.t[k:]))


def still(s, a, keep=0.):
    """The camera with its own motion taken away: the axes of the observer who hovers outside. Inside no such observer exists, so the
    share of the push goes smoothly to nothing on the way to the horizon and the falling axes are left. keep = 1 returns s."""
    r, f, l, _, _, dr = ks(*s[0, 1:], a); rp = rplus(a); x = np.clip((r / rp - 1.02) / .9, 0, 1); w = x * x * (3 - 2 * x) * (1 - keep)
    if w <= 0: return s
    x_, y_ = s[0, 1], s[0, 2]; lo = lambda v: np.array([-v[0], *v[1:]]) + f * l * (l @ v)
    n = np.zeros(4); g_inv = np.diag([-1., 1, 1, 1]) - f * np.outer(l * [-1, 1, 1, 1], l * [-1, 1, 1, 1])
    # hovering against the carried-round observer: normal to Boyer-Lindquist time, t_BL = t_KS - integral 2 r / Delta dr
    D = r * r - 2 * r + a * a; cov = np.array([-1., *(2 * r / D * dr)]); n = g_inv @ cov; n /= math.sqrt(-(n @ lo(n)))
    b = np.array([-(s[2 + i] @ lo(n)) for i in range(3)]) * -1; g = -(s[1] @ lo(n)); v = b / g; sp = np.linalg.norm(v)
    if sp < 1e-14: return s
    z = np.arctanh(min(sp, 1 - 1e-15)) * w; ax = v / sp; o = s.copy(); e = np.einsum('i,ij->j', ax, s[2:]); o[1] = math.cosh(z) * s[1] + math.sinh(z) * e
    for i in range(3): o[2 + i] = s[2 + i] + ax[i] * ((math.cosh(z) - 1) * e + math.sinh(z) * s[1])
    return o


# ---- light --------------------------------------------------------------------------------------------------------------------
@njit(inline='always', **J)
def begin(s, d, a, f, l, dr, r):
    """Light seen along d (camera axes): E (energy at infinity when the eye measures 1), lam, K, u, u', n, n' (forwards), all / E."""
    p0 = s[1, 0] - d[0] * s[2, 0] - d[1] * s[3, 0] - d[2] * s[4, 0]; px = s[1, 1] - d[0] * s[2, 1] - d[1] * s[3, 1] - d[2] * s[4, 1]
    py = s[1, 2] - d[0] * s[2, 2] - d[1] * s[3, 2] - d[2] * s[4, 2]; pz = s[1, 3] - d[0] * s[2, 3] - d[1] * s[3, 3] - d[2] * s[4, 3]
    lp = f * (p0 + l[1] * px + l[2] * py + l[3] * pz); E = p0 - lp; x, y, z = s[0, 1], s[0, 2], s[0, 3]
    L = x * (py + lp * l[2]) - y * (px + lp * l[1]); c = z / r; sn = math.sqrt(max(1 - c * c, 1e-18)); Sg = r * r + a * a * c * c; rr = Sg * (dr[0] * px + dr[1] * py + dr[2] * pz)
    td = -(Sg * pz / r - c * rr / r) / sn; w = math.sqrt(x * x + y * y) * math.sqrt(r * r + a * a) + 1e-300; cp = (x * r + y * a) / w; sp = (y * r - x * a) / w
    return E, L, td, rr, c, sn, cp, sp


@njit(**J)
def trace(s, d, a, geo, N, o):
    """o: sky direction (3), E, steps. E <= 0 marks dark."""
    r, f, l, dr, uh = geo; E, L, td, rr, c, sn, cp, sp = begin(s, d, a, f, l, dr, r); o[:4] = 0.; o[4] = 0.
    if E <= 0: return
    L /= E; td /= E; rr /= E; K = td * td + (a * sn - L / sn)**2; q = K + 2 * a * L - a * a; al = a * a - a * L; eta = K - (L - a)**2; A2 = a * a; c1 = A2 - q
    if r < 1 / uh and 1 + al * uh * uh <= 0: return
    u = 1 / r; v = rr / (r * r); x, y, z = sn * cp, sn * sp, c; f1 = L / sn            # v and m are backwards slopes
    mx, my, mz = -(td * c * cp - f1 * sp), -(td * c * sp + f1 * cp), td * sn; ph = 0.
    for n in range(4000):
        h = 2 / N / math.sqrt(1 / (1 + u * u) + q / 4 + 4.5 * K * u)   # straight-out light deep inside: steps in proportion to u
        a1 = u * (c1 + 3 * K * u - 2 * A2 * eta * u * u); w = q + 2 * A2 * z * z; bx, by, bz = -w * x, -w * y, -w * z + A2 * z
        ua = u + h / 2 * v + h * h / 8 * a1; xa, ya, za = x + h / 2 * mx + h * h / 8 * bx, y + h / 2 * my + h * h / 8 * by, z + h / 2 * mz + h * h / 8 * bz
        a2 = ua * (c1 + 3 * K * ua - 2 * A2 * eta * ua * ua); w = q + 2 * A2 * za * za; cx, cy, cz = -w * xa, -w * ya, -w * za + A2 * za
        ub = u + h * v + h * h / 2 * a2; xb, yb, zb = x + h * mx + h * h / 2 * cx, y + h * my + h * h / 2 * cy, z + h * mz + h * h / 2 * cz
        a3 = ub * (c1 + 3 * K * ub - 2 * A2 * eta * ub * ub); w = q + 2 * A2 * zb * zb; ex, ey, ez = -w * xb, -w * yb, -w * zb + A2 * zb
        u1 = u + h * v + h * h / 6 * (a1 + 2 * a2); v1 = v + h / 6 * (a1 + 4 * a2 + a3); end = u1 <= 0; g = h
        if end:                                               # land on infinity: root of the quartic-smooth step
            t = u / (u - u1)
            for _ in range(5):
                H0 = u + t * (h * v + t * (3 * (u1 - u) - h * (2 * v + v1) + t * (2 * (u - u1) + h * (v + v1)))); H1 = h * v + t * (2 * (3 * (u1 - u) - h * (2 * v + v1)) + 3 * t * (2 * (u - u1) + h * (v + v1))); t -= H0 / H1
            g = h * t; um = u + g / 2 * v + g * g / 8 * a1; u1 = 0.; v1 = -math.sqrt(1.)
        nx, ny, nz = x + h * mx + h * h / 6 * (bx + 2 * cx), y + h * my + h * h / 6 * (by + 2 * cy), z + h * mz + h * h / 6 * (bz + 2 * cz)
        px, py, pz = mx + h / 6 * (bx + 4 * cx + ex), my + h / 6 * (by + 4 * cy + ey), mz + h / 6 * (bz + 4 * cz + ez)
        if a != 0:
            um = .5 * (u + u1) + g / 8 * (v - v1); vm = 1.5 * (u1 - u) / g - .25 * (v + v1); ph -= g / 6 * a * (drift(u, -v, al, K, A2) + 4 * drift(um, -vm, al, K, A2) + drift(u1, -v1, al, K, A2))
        if end:
            t = g / h; x, y, z = her(x, mx, nx, px, h, t), her(y, my, ny, py, h, t), her(z, mz, nz, pz, h, t); w = 1 / math.sqrt(x * x + y * y + z * z); cp, sp = math.cos(ph), math.sin(ph)
            o[0] = (cp * x - sp * y) * w; o[1] = (sp * x + cp * y) * w; o[2] = z * w; o[3] = E; o[4] = n + 1; return
        u, v, x, y, z, mx, my, mz = u1, v1, nx, ny, nz, px, py, pz
        if v > 0 and u >= uh: o[4] = n + 1; return


@njit(inline='always', **J)
def drift(u, v, al, K, A2):
    """Azimuth drift / a - in infalling coordinates; v is u' forwards. No division by Delta where light falls in."""
    p = 1 + al * u * u; return K * u * u / (p + v) - 1 if v > 0 else (p - v) / (1 - 2 * u + A2 * u * u) - 1


@njit(inline='always', **J)
def her(y0, d0, y1, d1, h, t): return y0 + t * (h * d0 + t * (3 * (y1 - y0) - h * (2 * d0 + d1) + t * (2 * (y0 - y1) + h * (d0 + d1))))


@njit(parallel=True, **J)
def _many(s, D, a, N, uh):
    o = np.empty((D.shape[0], 5)); r, f, l, _, _, dr = ks(s[0, 1], s[0, 2], s[0, 3], a)
    for i in prange(D.shape[0]): trace(s, D[i], a, (r, f, l, dr, uh), N, o[i])
    return o


def look(s, d, a, N=40):
    """Camera directions (axis components) -> sky directions, g = 1/E for light from rest far away, dark?"""
    d = np.asarray(d, float); o = _many(s, d.reshape(-1, 3), a, N, 1 / rplus(a)); sh = d.shape[:-1]; E = o[:, 3].reshape(sh); k = E <= 0
    return o[:, :3].reshape(d.shape), np.where(k, 0, 1 / np.where(k, 1, E)), k, o[:, 4].reshape(sh)
