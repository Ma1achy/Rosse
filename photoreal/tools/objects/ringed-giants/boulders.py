"""Inside the ring: single boulders near the eye, the same matter as thin fog beyond, one share handed to the other with no step.

Sizes follow n(a) ~ a^-3 from 2 cm to 4 m, so every factor of two in size blocks the same share of light. Each factor of two has its own
seeded grid. A boulder is drawn when it is wider than about a pixel; until then its share of the depth stays in the fog. A boulder enters
while still smaller than a pixel, so nothing pops. Lit bodies are scaled to the ring's own phase curve, so near and far agree in the mean.
APPROXIMATE: flat patch, Poisson places (no collisions), light between boulders as a slab average."""
import numpy as np
from numba import njit, prange
from scene import vn2, vn3, pbig, _h
AMAX, NK, SIG = 4., 8, 5.                                            # m, octaves (4 m to 1.6 cm), vertical spread m
@njit(cache=True, fastmath=True)
def wakes(x, y, w, strength):
    """Leaning streaks of crowded and empty ring, 40 to 250 m: factor on depth with mean one. x outward, y along the orbit."""
    c, s = np.cos(.40), np.sin(.40); a = x * c + y * s; b = -x * s + y * c; q = 0.; v = 0.
    for k in range(6):                                                # the two longest are the 'straw' and patchy texture of close Cassini views (sizes OURS)
        L = (190., 82., 37., 16., 900., 3100.)[k]; f = min(max(L / (1.6 * w) - .6, 0.), 1.); g = (.62, .62, .42, .3, .30, .26)[k] * strength * f
        if f > 0: q += g * vn2(a / L + 7.7 * k, b / (L * 5.5), 90 + k) * 1.7; v += g * g
    return np.exp(q - .295 * v)
@njit(cache=True, fastmath=True)
def _cdf(z):
    """Normal distribution function, good to 1e-5 or so."""
    t = 1 / (1 + .33267 * abs(z)); p = 1 - np.exp(-.5 * z * z) * .3989423 * t * (.4361836 + t * (-.1201676 + t * .9372980)); return p if z > 0 else 1 - p
@njit(cache=True, fastmath=True)
def shape(m0, m1, m2, id_, oc):
    """Radius of a boulder along a direction over that of its bounding ball: a loose heap, blunt and lopsided."""
    a, b, c = id_ * .37 % 97, id_ * .73 % 89, id_ * .11 % 83; ax = .5 + .5 * np.sin(a + 2 * m0 + 1.3 * m1) ; return .80 + .07 * ax + .20 * vn3(m0 * 1.15 + a, m1 * 1.15 + b, m2 * 1.15 + c, 5, oc) * .8
BALL = .84                                                            # mean radius of a heap over its bounding ball
@njit(cache=True, fastmath=True)
def heap(o, d, c0, c1, c2, r, h, id_, oc):
    """Walk from the bounding ball to the real surface. Returns distance or 1e30."""
    t = h; end = h + 2.05 * r
    for i in range(44):
        x, y, z = (o[0] + d[0] * t - c0) / r, (o[1] + d[1] * t - c1) / r, (o[2] + d[2] * t - c2) / r; q = np.sqrt(x * x + y * y + z * z) + 1e-9; g = q - min(shape(x / q, y / q, z / q, id_, oc), 1.)
        if g < .004: return t
        t += max(.55 * g, .004) * r
        if q > 1.02 and i > 2 and x * d[0] + y * d[1] + z * d[2] > 0 or t > end: return 1e30
    return t
@njit(cache=True, fastmath=True)
def hit(o, d, t0, t1, k, share, tau, px, strength, seed, cone0):
    """First boulder of octave k along a ray inside the slab. Returns distance, centre, radius, id. share: drawn part."""
    a1 = AMAX * .5**k; L = 5. * a1; best = 1e30; cx = cy = cz = a = 0.; ident = 0; H = 2.6 * SIG * (.8 if k < 2 else 1.) + a1
    if d[2] != 0.:
        ta, tb = (-H - o[2]) / d[2], (H - o[2]) / d[2]; t0 = max(t0, min(ta, tb)); t1 = min(t1, max(ta, tb))
    elif abs(o[2]) > H: return best, cx, cy, cz, a, ident
    if t0 >= t1: return best, cx, cy, cz, a, ident
    x, y = (o[0] + d[0] * t0) / L, (o[1] + d[1] * t0) / L; i, j = int(np.floor(x)), int(np.floor(y)); sx, sy = (1 if d[0] > 0 else -1), (1 if d[1] > 0 else -1); dx, dy = L / max(abs(d[0]), 1e-12), L / max(abs(d[1]), 1e-12); nx = t0 + ((i + 1 - x) if sx > 0 else (x - i)) * dx; ny = t0 + ((j + 1 - y) if sy > 0 else (y - j)) * dy; t = t0
    for step in range(4000):
        te = min(nx, ny); f = share if px == 0. else min(max((.62 * a1 / (px * max(t, .5)) - .45) / .9, 0.), 1.)          # drawn once near a pixel wide
        if f <= 0. and px > 0.: break
        p = -1.                        # chance in each of three seats
        z0, z1 = o[2] + d[2] * t, o[2] + d[2] * min(te, t1); za, zb = min(z0, z1), max(z0, z1)
        for s in range(3):
            q = seed + 13 * k + 101 * s
            u1, u2 = max(_h(i, j, q + 3), 1e-6), _h(i, j, q + 4); g = np.sqrt(-2 * np.log(u1)) * np.cos(6.2831853 * u2)
            if abs(g) > 2.6: continue
            m2 = g * SIG * (.8 if k < 2 else 1.)
            if m2 - a1 > zb or m2 + a1 < za: continue                     # the ray does not pass at this height here
            if p < 0: p = 25 / (3 * 3.14159265 * .541 * BALL * BALL) * tau * wakes((i + .5) * L, (j + .5) * L, .5 * L, strength)
            if _h(i, j, q) > p * f: continue
            r = a1 * .5**_h(i, j, q + 2)
            m0, m1 = (i + r / L + (1 - 2 * r / L) * _h(i, j, q + 5)) * L, (j + r / L + (1 - 2 * r / L) * _h(i, j, q + 6)) * L
            e0, e1, e2 = o[0] - m0, o[1] - m1, o[2] - m2; b = e0 * d[0] + e1 * d[1] + e2 * d[2]; D = b * b - (e0 * e0 + e1 * e1 + e2 * e2 - r * r)
            if D <= 0: continue
            h = -b - np.sqrt(D); q = (i * 7 + j * 131 + s * 17 + k * 1009) & 0xffff
            if not (cone0 < h < best and h < t1): continue
            if px > 0. and r > 4 * px * h: h = heap(o, d, m0, m1, m2, r, h, q, min(3, 1 + int(r / (px * h) / 12)))
            else: D += r * r * (BALL * BALL - 1); h = -b - np.sqrt(D) if D > 0 else 1e30
            if h < best and h < t1: best = h; cx, cy, cz, a = m0, m1, m2, r; ident = q
        if best < te or te > t1: break
        t = te
        if nx < ny: nx += dx; i += sx
        else: ny += dy; j += sy
    return best, cx, cy, cz, a, ident
@njit(cache=True, fastmath=True)
def drawn(k, px, t): return min(max((.62 * AMAX * .5**k / (px * max(t, .5)) - .45) / .9, 0.), 1.)

@njit(parallel=True, cache=True, fastmath=True)
def render(W, Hh, ss, eye, F, R, U, tanx, s, tau, col, dcol, ms, cn, power, surge, strength, amb, back, sheet, near, far, jit, seed, slope):
    """eye in metres in the local patch. back: scene without the ring; sheet: scene with it. Rays that meet the ring closer than `near` (m) are drawn here, past `far` as the sheet."""
    out = np.zeros((Hh, W, 3), np.float32); pix = 2 * tanx / W; tk = tau / NK; Hs = 2.6 * SIG + AMAX
    for py in prange(Hh):
        for px in range(W):
            ac = np.zeros(3)
            for u in range(ss * ss):
                a = ((px + ((u % ss) + jit[u, 0]) / ss) / W * 2 - 1) * tanx; b = (Hh / 2 - (py + ((u // ss) + jit[u, 1]) / ss)) * 2 / W * tanx; d = F + a * R + b * U; d /= np.sqrt(d[0]**2 + d[1]**2 + d[2]**2); tr = -eye[2] / d[2] if d[2] != 0. else 1e30
                if tr < 0: tr = 1e30
                wt = min(max(np.log(far / tr) / np.log(far / near), 0.), 1.) if tr < 1e29 else (1. if abs(eye[2]) < Hs else 0.); wt = wt * wt * (3 - 2 * wt)
                for c in range(3): ac[c] += sheet[py, px, c] * (1 - wt)
                if wt <= 0: continue
                ta = 0.; tb = 1e30
                if d[2] != 0.: q0, q1 = (-Hs - eye[2]) / d[2], (Hs - eye[2]) / d[2]; ta = max(min(q0, q1), 0.); tb = max(q0, q1)
                tb = min(tb, 6 * far); best = 1e30; cx = cy = cz = ra = 0.; ident = 0; pt = pix * 1.1
                for k in range(NK):
                    if drawn(k, pt, ta) <= 0: break
                    h = hit(eye, d, ta, min(tb, best), k, 1., tk, pt, strength, seed, .05)
                    if h[0] < best: best, cx, cy, cz, ra, ident = h
                # fog: what is too small to draw, lit through itself
                end = min(best, tb); T = 1.; ca = -(d[0] * s[0] + d[1] * s[1] + d[2] * s[2]); P = pbig(ca, cn, power, surge) / 4; L0 = L1 = L2 = 0.; n = 14; ms0 = max(abs(s[2]), .02); sg = 1. if s[2] > 0 else -1.
                for i in range(n):
                    t0, t1 = ta + (end - ta) * i / n, ta + (end - ta) * (i + 1) / n; tm = .5 * (t0 + t1); z0, z1 = eye[2] + d[2] * t0, eye[2] + d[2] * t1; x, y = eye[0] + d[0] * tm, eye[1] + d[1] * tm; g = wakes(x, y, pix * tm / max(abs(d[2]), .02), strength); fog = 0.
                    for k in range(NK): fog += tk * (1 - drawn(k, pt, tm))
                    dt = abs(_cdf(z1 / SIG) - _cdf(z0 / SIG)) / max(abs(d[2]), 1e-9) if abs(d[2]) > 1e-6 else np.exp(-.5 * (eye[2] / SIG)**2) * .39894 / SIG * (t1 - t0); dt *= fog * g; zs = sg * .5 * (z0 + z1) / SIG; Ts = np.exp(-tau * g * (1 - _cdf(zs)) / ms0); e = 1 - np.exp(-dt); I = T * e * P * Ts
                    L0 += I * col[0] + T * e * ms[0]; L1 += I * col[1] + T * e * ms[1]; L2 += I * col[2] + T * e * ms[2]; T *= 1 - e
                if best < 1e29:
                    x, y, z = eye[0] + d[0] * best, eye[1] + d[1] * best, eye[2] + d[2] * best; m = np.array([(x - cx) / ra, (y - cy) / ra, (z - cz) / ra]); m /= np.sqrt(m[0]**2 + m[1]**2 + m[2]**2); big = ra / (pt * best)
                    if big > 4: e = .04; sh = shape(m[0], m[1], m[2], ident, 3); g_ = np.array([shape(m[0] + e, m[1], m[2], ident, 3) - sh, shape(m[0], m[1] + e, m[2], ident, 3) - sh, shape(m[0], m[1], m[2] + e, ident, 3) - sh]) / e / sh; g_ -= m * (g_[0] * m[0] + g_[1] * m[1] + g_[2] * m[2]); m = m - g_ * min((big - 4) / 4, 1.); m /= np.sqrt(m[0]**2 + m[1]**2 + m[2]**2)
                    if big > 1.5:                                   # lumps, pits and grain as slopes, down to the pixel
                        oc = min(max(int(np.log2(big)) + 1, 1), 6); f = 1.6; o1, o2, o3 = ident * .37 % 97, ident * .73 % 89, ident * .11 % 83; e = .03; h0 = vn3(m[0] * f + o1, m[1] * f + o2, m[2] * f + o3, 5, oc); gx = vn3((m[0] + e) * f + o1, m[1] * f + o2, m[2] * f + o3, 5, oc) - h0; gy = vn3(m[0] * f + o1, (m[1] + e) * f + o2, m[2] * f + o3, 5, oc) - h0; gz = vn3(m[0] * f + o1, m[1] * f + o2, (m[2] + e) * f + o3, 5, oc) - h0; m = m - slope * np.array([gx, gy, gz]) / e * min(1., (big - 1.5) / 3); m /= np.sqrt(m[0]**2 + m[1]**2 + m[2]**2)
                    else: h0 = 0.
                    c0 = m[0] * s[0] + m[1] * s[1] + m[2] * s[2]; v1 = max(-(m[0] * d[0] + m[1] * d[1] + m[2] * d[2]), .05); al = np.arccos(min(max(ca, -1.), 1.)); lam = 8 / (3 * np.pi) * (np.sin(al) + (np.pi - al) * np.cos(al)) + .02; I = 0.
                    if c0 > 0:
                        o = np.array([x, y, z]) + 1e-3 * ra * m; S = 1.; g = wakes(x, y, 8., strength); lim = (Hs * 1.3 - sg * z) / ms0; fg = 0.
                        for k in range(NK):
                            if 6. * AMAX * .5**k < .35 * ra or drawn(k, pt, best) <= 0: fg += tk; continue
                            h = hit(o, s, 0., min(lim, 900.), k, drawn(k, pt, best), tk, 0., strength, seed, .02 * ra); fg += tk * (1 - drawn(k, pt, best))
                            if h[0] < 1e29: S = 0.; break
                        if S > 0: S = np.exp(-fg * g * (1 - _cdf(sg * z / SIG)) / ms0)
                        I = c0 * S * min(pbig(ca, cn, power, surge) / lam, 2.2) * 1.0
                    va = 1 + .22 * (_h(ident, 3, 9) * 2 - 1) + .10 * h0; q = .5 + .5 * sg * m[2]; occ = .35 + .65 * _cdf(sg * z / SIG)
                    L0 += T * va * (I * col[0] + (ms[0] * 1.2 * (.4 + .6 * q)) * occ + amb[0] * col[0]); L1 += T * va * (I * col[1] + (ms[1] * 1.2 * (.4 + .6 * q)) * occ + amb[1] * col[1]); L2 += T * va * (I * col[2] + (ms[2] * 1.2 * (.4 + .6 * q)) * occ + amb[2] * col[2]); T = 0.
                ac[0] += wt * (L0 + T * back[py, px, 0]); ac[1] += wt * (L1 + T * back[py, px, 1]); ac[2] += wt * (L2 + T * back[py, px, 2])
            for c in range(3): out[py, px, c] = ac[c] / (ss * ss)
    return out
