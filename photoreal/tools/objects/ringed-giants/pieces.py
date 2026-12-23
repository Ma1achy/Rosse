"""Ring pieces near the eye: touching lumps of frosted ice from packing.py, in the leaning wakes of a real ring, lit by the Sun, the planet and each other.

One ray walks one grid of cells (packing.Tile, plus a finer block for the thin rings), then the skin of the piece it met. Beyond about a
kilometre a piece is under a pixel and the ray reads the sheet of scene.py instead, streaked by the very same wake field. The pieces' mean light
is measured against the sheet at this place, height and direction (`balance`) and set equal to it, so near and far agree by construction.
Light: a white matt card square to the Sun = 1; linear screen colour inside, XYZ outside.
EXACT: which pieces a ray meets, shadows, one bounce. APPROXIMATE: later bounces, light inside the ice, glints (counted, not traced)."""
import numpy as np
from numba import njit, prange
from scene import vn2, vn3, pbig, _h, planet_shadow
import packing, slab

# ---------- the wake field: crowded streaks some 60 m apart, trailing, a few times longer than wide
@njit(cache=True, fastmath=True)
def wake(x, y, foot, s):
    """Factor on depth, mean one. x outward, y along the orbit. s: 0 none .. 1 nearly empty gaps. foot: metres seen by the pixel."""
    if s <= 0: return 1.
    f = min(max(1.6 - foot / 26., 0.), 1.)
    if f <= 0: return 1.
    c, q = .927, .375; w = 5. * vn2(x / 70., y / 110., 61); a = x * c + y * q + w; b = -x * q + y * c                # crests lean 22 degrees back from the orbit
    n = .95 * vn2(a / 31., b / 150., 90) + .55 * vn2(a / 15., b / 70., 91) + .28 * vn2(a / 6.5, b / 22., 92); n += .20 * vn2(a / 2.6, b / 5., 93) if foot < 3 else 0.; t = min(max((n + .9) / 1.8, 0.), 1.); t = t * t * (3 - 2 * t)
    return 1 + f * s * (t * 2. - 1.)                                  # 2: makes the mean one (test_wake_mean)
@njit(cache=True, fastmath=True)
def depth_at(x, y, foot, R):
    """The sheet's own depth here (a small map cut from its radius table with its straw, waves and propellers), times the wakes."""
    tab, x0, y0, dx, s, top = R; u = min(max((x - x0) / dx, 0.), tab.shape[1] - 1.001); i = int(u); u -= i; v = min(max((y - y0) / dx, 0.), tab.shape[0] - 1.001); j = int(v); v -= j
    return ((tab[j, i] * (1 - u) + tab[j, i + 1] * u) * (1 - v) + (tab[j + 1, i] * (1 - u) + tab[j + 1, i + 1] * u) * v) * wake(x, y, foot, s)

# ---------- one piece: distance to its skin in units of its ball
@njit(cache=True, fastmath=True)
def _bul(x, y, z, seed):
    """Rounded lumps set side by side: 1 at the middle of a lump, falling to creases. Eight cells."""
    i, j, k = int(np.floor(x - .5)), int(np.floor(y - .5)), int(np.floor(z - .5)); m = 9.
    for q in range(8):
        a, b, c = i + (q & 1), j + (q >> 1 & 1), k + (q >> 2); n = b * 57 + c * 7919; u = x - a - .5 - .62 * (_h(a, n, seed) - .5); v = y - b - .5 - .62 * (_h(a, n, seed + 1) - .5); w = z - c - .5 - .62 * (_h(a, n, seed + 2) - .5); s = .75 + .5 * _h(a, n, seed + 3); m = min(m, (u * u + v * v + w * w) / (s * s))
    return 1 - 1.5 * min(m, .9)
@njit(cache=True, fastmath=True)
def skin(x, y, z, id_, sty, oc):
    """sty 0: fluffy heap; 1: broken rock; 2: clean broken ice. oc: how many finer layers (0 is enough to find the skin)."""
    sd = id_ & 1023; e = _h(id_, 1, 3); f = _h(id_, 2, 3); g = _h(id_, 3, 3); sx, sy, sz = .66 + .34 * e, .66 + .34 * f, .66 + .34 * g; q = 1 / max(sx, sy, sz); sx *= q; sy *= q; sz *= q; o = sd * .173
    r = np.sqrt((x / sx)**2 + (y / sy)**2 + (z / sz)**2); rr = np.sqrt(x * x + y * y + z * z)
    d = (r - 1.) * min(sx, sy, sz); hard = sty >= 1; k1 = .10 if hard else .30; q = 1.3 + .5 * f; b1 = _bul(x * q + o, y * q + 2 * o, z * q - o, sd); d -= k1 * (b1 - .72)
    m = (4 + int(4 * e)) if hard else (int(4.5 * f * e))                    # flat broken faces: a few on hard pieces, none to two on heaps
    for k in range(m):
        u = 2 * _h(id_, 10 + k, 7) - 1; a = 6.2831853 * _h(id_, 20 + k, 7); w = np.sqrt(1 - u * u); c = (.50 if hard else .55) + .32 * _h(id_, 30 + k, 7); q = x * w * np.cos(a) + y * w * np.sin(a) + z * u - c + .13 * vn3(x * 2.9 + o, y * 2.9, z * 2.9 - o, sd + 9, 3); h = max(.035 - abs(d - q), 0.); d = max(d, q) + h * h / .14
    if oc > 0: d -= (.018 if hard else .065) * (_bul(x * 3.7 + o, y * 3.7 - o, z * 3.7 + 3 * o, sd + 5) - .6)
    if oc > 0: d -= .030 * vn3(x * 5.3 + o, y * 5.3 - o, z * 5.3, sd + 12, 1)
    d = max(d, rr - .975)                                             # stay in the ball; finer grit goes on after, so no cut looks polished
    if oc > 1: d -= (.010 if hard else .017) * (_bul(x * 10.5 + o, y * 10.5 - o, z * 10.5 + o, sd + 7) - .3)
    if oc > 2: d -= (.012 if hard else .0075) * vn3(x * 17 + o, y * 17, z * 17 - o, sd + 8, min(oc - 1, 7))
    if oc > 3 and not hard: a = vn3(x * 5 - o, y * 5, z * 5 + o, sd + 10, 2); d -= .0052 * max(a + .7, 0.) * (_bul(x * 34 + o, y * 34 - o, z * 34 + o, sd + 11) + .2)      # crumbs of frost, in patches
    return d
@njit(cache=True, fastmath=True)
def walk(ox, oy, oz, d, t0, t1, id_, sty, oc, fine):
    """Along a ray inside the ball (unit ball) from t0 to the skin. 1e30 if it slips past."""
    t = t0
    for i in range(40):
        g = skin(ox + d[0] * t, oy + d[1] * t, oz + d[2] * t, id_, sty, oc)
        if g < fine: return t
        t += max(.72 * g, fine)
        if t > t1: return 1e30
    return t

# ---------- a ray through the block of pieces
@njit(cache=True, fastmath=True)
def trace(o, d, tmax, B, R, sc, foot0, pix, eye, clear, sty, smin, skip, cnt, any_=False):
    """First piece met: (distance, centre x y z, radius, id). foot0 + pix t: pixel size at t. sc: depth factor. any_: shadow test, any hit will do."""
    L, cs, n, nz, z0, st, it, P, rank, full = B; best = 1e30; bx = by = bz = br = 0.; bi = -1; ta = 0.; tb = tmax; z1 = z0 + nz * cs
    if abs(d[2]) > 1e-9:
        q0, q1 = (z0 - o[2]) / d[2], (z1 - o[2]) / d[2]; ta = max(ta, min(q0, q1) + 1e-6); tb = min(tb, max(q0, q1) - 1e-6)
    elif o[2] <= z0 or o[2] >= z1: return best, bx, by, bz, br, bi
    if ta >= tb: return best, bx, by, bz, br, bi
    x, y, z = (o[0] + d[0] * ta) / cs, (o[1] + d[1] * ta) / cs, (o[2] + d[2] * ta - z0) / cs; i, j, k = int(np.floor(x)), int(np.floor(y)), min(max(int(np.floor(z)), 0), nz - 1)
    sx, sy, sz = (1 if d[0] > 0 else -1), (1 if d[1] > 0 else -1), (1 if d[2] > 0 else -1); dx, dy, dz = cs / max(abs(d[0]), 1e-12), cs / max(abs(d[1]), 1e-12), cs / max(abs(d[2]), 1e-12)
    nx = ta + ((i + 1 - x) if sx > 0 else (x - i)) * dx; ny = ta + ((j + 1 - y) if sy > 0 else (y - j)) * dy; nz_ = ta + ((k + 1 - z) if sz > 0 else (z - k)) * dz; m0 = m1 = m2 = -1
    for step in range(6000):
        te = min(nx, ny, nz_); q = ((i % n) * n + j % n) * nz + k; cnt[0] += 1
        for a in range(st[q], st[q + 1]):
            p = it[a]; r = P[p, 3]
            if r < smin or p == m0 or p == m1 or p == m2: continue
            cnt[1] += 1; gx, gy = np.floor((i * cs + .5 * cs - P[p, 0]) / L + .5), np.floor((j * cs + .5 * cs - P[p, 1]) / L + .5); cx, cy, cz = P[p, 0] + gx * L, P[p, 1] + gy * L, P[p, 2]
            e0, e1, e2 = o[0] - cx, o[1] - cy, o[2] - cz; b = e0 * d[0] + e1 * d[1] + e2 * d[2]; c = e0 * e0 + e1 * e1 + e2 * e2; D = b * b - c + r * r
            if D <= 0: continue
            s = np.sqrt(D); h = -b - s; h1 = -b + s
            if h1 <= 0 or h >= best: continue
            id_ = (p + int(gx) * 7919 + int(gy) * 104729) & 0xfffff
            if id_ == skip: continue
            if (rank[p] + _h(int(gx), int(gy), 881)) % 1. * full >= sc * depth_at(cx, cy, .6 * r, R): continue      # each copy of the block drops other clumps
            if R[5] > 0 and abs(cz) > R[5] * max(.62 + .5 * vn2(cx / 21., cy / 34., 63) + .25 * vn2(cx / 8., cy / 11., 64), .36): continue      # crowded rings: an uneven top
            if clear > 0 and (cx - eye[0])**2 + (cy - eye[1])**2 + (cz - eye[2])**2 < (r + clear)**2: continue
            f = foot0 + pix * max(h, 0.)
            if r > 2.2 * f:
                m2 = m1; m1 = m0; m0 = p; cnt[2] += 1; big = r / f; h = walk(e0 / r, e1 / r, e2 / r, d, max(h, 0.) / r, h1 / r, id_, sty, 0 if big < 14 or any_ else 1, max(.35 / big, .0025)) * r
                if h >= 1e29: continue
            else:                                                     # under a few pixels: the ball of the same mean cross-section
                D -= r * r * .34
                if D <= 0: continue
                h = -b - np.sqrt(D)
                if h <= 0: continue
            if h < best and h < tb:
                best = h; bx, by, bz, br, bi = cx, cy, cz, r, id_
                if any_: return best, bx, by, bz, br, bi
        if best <= te or te > tb: break
        if nx <= ny and nx <= nz_: nx += dx; i += sx
        elif ny <= nz_: ny += dy; j += sy
        else:
            nz_ += dz; k += sz
            if k < 0 or k >= nz: break
    return best, bx, by, bz, br, bi
@njit(cache=True, fastmath=True)
def meet(o, d, tmax, B, F, thin, R, sc, foot0, pix, eye, clear, sty, smin, skip, cnt, any_=False):
    """Both blocks: large pieces, and in the thin rings the small loose ones that dense rings do not have."""
    h = trace(o, d, tmax, B, R, sc, foot0, pix, eye, clear, sty, smin, skip, cnt, any_)
    if not thin or (any_ and h[5] >= 0): return h
    g = trace(o, d, min(tmax, h[0], max((.10 / pix) if pix > 0 else 25., 25.)), F, R, sc * F[9] / (B[9] + F[9]), foot0, pix, eye, clear * .3, sty, smin, skip, cnt, any_); return g if g[0] < h[0] else h

@njit(cache=True, fastmath=True)
def rough(ca, cn, power):
    """What unseen roughness does with angle: the ring's measured phase law over that of a matt ball. The share still unseen when lumps are drawn is about two thirds (OURS)."""
    al = np.arccos(min(max(ca, -1.), 1.)); lam = 8 / (3 * np.pi) * (np.sin(al) + (np.pi - al) * np.cos(al)) + .03; return min(max(pbig(ca, cn, power, .5) / lam, .02), 3.)**.66
@njit(cache=True, fastmath=True)
def globe_glow(x, y, z, d, G):
    """The planet as the pieces see it: sunlit cloud, no detail. G: centre distance, radius, Sun, colour."""
    r, Rp, s0, s1, s2, c0, c1, c2 = G; b = (x + r) * d[0] + y * d[1] + z * d[2]; D = b * b - (x + r)**2 - y * y - z * z + Rp * Rp
    if b > 0 or D < 0: return 0.
    t = -b - np.sqrt(D); return max(((x + r + t * d[0]) * s0 + (y + t * d[1]) * s1 + (z + t * d[2]) * s2) / Rp, 0.)**.85 + .01
@njit(cache=True, fastmath=True)
def glint(size, cover, sun=2.43e-4):
    """Clean flat faces of one size (m) lying at random: how many per m2 of skin mirror the Sun to the eye at once, and the solid angle each sends it into (diffraction or the Sun's own disc, the wider)."""
    om = np.pi * max(.55e-6 / size, sun)**2; return cover / size**2 * om / 4 / 6.2831853, om
@njit(cache=True, fastmath=True)
def shade(o, d, H, s, foot, pix, B, F, thin, R, sc, eye, clear, M, G, u, cnt, cheap):
    """Light from the piece met by a ray. Returns direct rgb, soft light (before the piece's own colour) rgb, colour rgb, normal."""
    t, cx, cy, cz, r, id_ = H; sty = int(M[0]); x, y, z = o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t; f = foot + pix * t; big = r / f; lx, ly, lz = (x - cx) / r, (y - cy) / r, (z - cz) / r
    if big > 2.2:
        oc = 0 if big < 5 else min(2 + max(int(np.log2(big / 14.)), 0), 3 if cheap else 8) if big > 9 else 1; e = max(.7 / big, .002)
        a, b, c, q = skin(lx + e, ly - e, lz - e, id_, sty, oc), skin(lx - e, ly - e, lz + e, id_, sty, oc), skin(lx - e, ly + e, lz - e, id_, sty, oc), skin(lx + e, ly + e, lz + e, id_, sty, oc); n0, n1, n2 = a - b - c + q, -a - b + c + q, -a + b - c + q; w = 1 / (np.sqrt(n0 * n0 + n1 * n1 + n2 * n2) + 1e-12); n0 *= w; n1 *= w; n2 *= w
    else: w = 1 / (np.sqrt(lx * lx + ly * ly + lz * lz) + 1e-9); n0, n1, n2 = lx * w, ly * w, lz * w
    v = -(n0 * d[0] + n1 * d[1] + n2 * d[2])
    if v < .02: w = .02 - v; n0 -= w * d[0]; n1 -= w * d[1]; n2 -= w * d[2]; w = 1 / np.sqrt(n0 * n0 + n1 * n1 + n2 * n2); n0 *= w; n1 *= w; n2 *= w
    # colour: grey-tan dirt on ice, uneven from piece to piece and over each piece; broken faces cleaner
    dirt = 1 + M[1] * (3.6 * _h(id_, 5, 11) - 1.8 + (.7 * vn3(lx * 1.9 + id_ % 31, ly * 1.9, lz * 1.9, 77, 3) if big > 3 else 0.)); dirt = max(dirt, .10); A0, A1, A2 = M[2]**dirt, M[3]**dirt, M[4]**dirt
    m0 = n0 * s[0] + n1 * s[1] + n2 * s[2]; ca = -(d[0] * s[0] + d[1] * s[1] + d[2] * s[2]); E = 0.; ps = np.array([x + n0 * .6 * f, y + n1 * .6 * f, z + n2 * .6 * f]); cnt[3] += 1
    lit = 0.; wr = .32 * min(1., M[5] / (3 * f))                       # light creeping sideways in frost fills slopes finer than it travels
    if m0 > -wr and M[11] > 0:
        lit = 1.
        if big > 5:                                                   # own shadow: the pits
            k = 1.2 * max(.35 / big, .003); q = 0.
            for i in range(24):
                g = skin(lx + n0 * .01 + s[0] * k, ly + n1 * .01 + s[1] * k, lz + n2 * .01 + s[2] * k, id_, sty, 0 if big < 14 else 1)
                if g < -.0015: lit = 0.; break
                k += max(g * .8, .012)
                if k > 1.6: break
        if lit > 0 and meet(ps, s, 400., B, F, thin, R, sc, f, 0., eye, clear, sty, .5 * f, id_, cnt, True)[5] >= 0: lit = 0.
        E = (m0 + wr) / (1 + wr) * lit * rough(ca, M[8], M[9])
    D0, D1, D2 = A0 * E, A1 * E, A2 * E
    ell = M[5]                                                        # how far red light creeps in the frost, m; blue is eaten sooner
    if big > 6 and f < 1.5 * ell and not cheap and M[11] > 0:                       # light through edges and thin fins: way still to go to the sunlit side
        k = 0.; e = ell / r; w = .25 * e
        for i in range(10):
            k += w; w *= 1.35
            if skin(lx - n0 * .01 + s[0] * k, ly - n1 * .01 + s[1] * k, lz - n2 * .01 + s[2] * k, id_, sty, 0 if big < 14 else 1) > 0: break
            if k > 5 * e: k = 1e3; break
        g = .02; b = skin(lx + s[0] * k, ly + s[1] * k, lz + s[2] * k, id_, sty, 0); cin = min(max((skin(lx + s[0] * (k + g), ly + s[1] * (k + g), lz + s[2] * (k + g), id_, sty, 0) - b) / g, 0.), 1.); k /= e
        if k < 6 and (lit == 0.) and meet(np.array([x + s[0] * (k * ell + .02), y + s[1] * (k * ell + .02), z + s[2] * (k * ell + .02)]), s, 400., B, F, thin, R, sc, f, 0., eye, clear, sty, .5 * f, id_, cnt, True)[5] < 0: w = M[6] * cin * min(1., 1.5 * ell / f); D0 += w * A0 * np.exp(-k); D1 += w * A1 * np.exp(-(1 + 2.4 * (M[2] - M[3])) * k); D2 += w * A2 * np.exp(-(1 + 2.4 * (M[2] - M[4])) * k)
    if big > 8: w = 1 + .20 * vn3(lx * 9 + id_ % 37, ly * 9, lz * 9, 78, min(max(int(np.log2(big / 6.)), 1), 5)); A0 *= w; A1 *= w; A2 *= w; D0 *= w; D1 *= w; D2 *= w      # grain
    if lit > 0 and M[7] > 0 and big > 2:                              # glints: counted chance that a clean face in this pixel mirrors the Sun
        h0, h1, h2 = s[0] - d[0], s[1] - d[1], s[2] - d[2]; w = np.sqrt(h0 * h0 + h1 * h1 + h2 * h2); ci = min(w * .5, 1.); fr = .018 + .982 * (1 - ci)**5; g = 2.**np.floor(np.log2(f)); key = int(np.floor(x / g)) * 73 + int(np.floor(y / g)) * 9176 + int(np.floor(z / g)) * 35317; k2 = int(h0 / w * 300) * 131 + int(h1 / w * 300) * 719 + int(h2 / w * 300) * 3; q = _h(key & 0xffffff, k2 & 0xffffff, id_ & 255); area = g * g / max(v, .15)
        for c in range(3):                                            # clean faces 0.1, 0.25 and 0.6 mm wide, each on 2 % of the skin (OURS)
            dm = (1e-4, 2.5e-4, 6e-4)[c]; rate, om = glint(dm, .02); pr = min(M[7] * rate * area, .5)
            if q < pr: w = min(fr * dm * dm / om * np.pi / (g * g), 60.); D0 += w; D1 += w; D2 += w; break
            q = (q - pr) / (1 - pr)
    # soft light: one real bounce off neighbours or the planet
    S0 = S1 = S2 = 0.; amb = M[10] * min(max(.45 + z * (1. if s[2] > 0 else -1.) / 9., .04), 1.)      # later bounces fade with depth in the ring
    if cheap:
        up = .5 + .5 * n2 * (1. if s[2] > 0 else -1.); q = 2.2 * amb * M[11] * (.35 + .65 * up); S0, S1, S2 = q * A0, q * A1, q * A2; w = .10 * max(-n0, 0.); S0 += w * G[5]; S1 += w * G[6]; S2 += w * G[7]
    else:
        for rep in range(2):
            a = 6.2831853 * _h(u, 1 + 5 * rep, id_ & 4095); c = np.sqrt(_h(u, 2 + 5 * rep, id_ & 4095)); w = np.sqrt(1 - c * c); q = 1. if n2 >= 0 else -1.; g = -1 / (q + n2); b = n0 * n1 * g; e = np.array([w * np.cos(a) * (1 + q * n0 * n0 * g) + w * np.sin(a) * b + c * n0, w * np.cos(a) * q * b + w * np.sin(a) * (q + n1 * n1 * g) + c * n1, -w * np.cos(a) * q * n0 - w * np.sin(a) * n1 + c * n2]); own = 1.
            if big > 5:                                                   # its own hollows are dim
                k = .03
                for i in range(9):
                    g = skin(lx + n0 * .02 + e[0] * k, ly + n1 * .02 + e[1] * k, lz + n2 * .02 + e[2] * k, id_, sty, 0)
                    if g < -.002: own = 0.; break
                    k += max(g, .05)
                    if k > 1.4: break
            if own == 0.: w = amb * .9 * M[11]; S0 += w * A0; S1 += w * A1; S2 += w * A2
            else:
                h = meet(ps, e, 160., B, F, thin, R, sc, .12, .02, eye, clear, sty, .12, id_, cnt)
                if h[5] >= 0:
                    xx, yy, zz = ps[0] + e[0] * h[0], ps[1] + e[1] * h[0], ps[2] + e[2] * h[0]; w = 1 / h[4]; q0, q1, q2 = (xx - h[1]) * w, (yy - h[2]) * w, (zz - h[3]) * w; w = 1 / (np.sqrt(q0 * q0 + q1 * q1 + q2 * q2) + 1e-9); mm = (q0 * s[0] + q1 * s[1] + q2 * s[2]) * w; L = amb * M[11]
                    if mm > 0 and M[11] > 0 and meet(np.array([xx + s[0] * .05, yy + s[1] * .05, zz + s[2] * .05]), s, 300., B, F, thin, R, sc, .2, .02, eye, clear, sty, .15, h[5], cnt, True)[5] < 0: L += mm * rough(-(e[0] * s[0] + e[1] * s[1] + e[2] * s[2]), M[8], M[9])
                    S0 += L * M[2]; S1 += L * M[3]; S2 += L * M[4]
                else: g = globe_glow(xx_(ps), ps[1], ps[2], e, G); S0 += g * G[5]; S1 += g * G[6]; S2 += g * G[7]
        S0 *= .5; S1 *= .5; S2 *= .5
        if big > 4: w = .16; g = skin(lx + n0 * w, ly + n1 * w, lz + n2 * w, id_, sty, min(oc, 2)) / w; q = min(max(.25 + .8 * g, .15), 1.); w = .05; g = skin(lx + n0 * w, ly + n1 * w, lz + n2 * w, id_, sty, min(oc, 3)) / w; q *= min(max(.35 + .7 * g, .3), 1.); S0 *= q; S1 *= q; S2 *= q      # creases are dim
    return D0, D1, D2, S0, S1, S2, A0, A1, A2, n0, n1, n2
@njit(cache=True)
def xx_(p): return p[0]

@njit(cache=True, fastmath=True)
def gain_at(KK, feet, foot, dz, az, up):
    """The balance for this pixel size, direction and side of the ring."""
    u = min(max(np.log(max(foot, 1e-6)), feet[0]), feet[-1]); i = 0
    while i < feet.size - 2 and feet[i + 1] < u: i += 1
    u = (u - feet[i]) / (feet[i + 1] - feet[i]); return (1 - u) * _gain(KK[i], dz, az, up) + u * _gain(KK[i + 1], dz, az, up)
@njit(cache=True, fastmath=True)
def _gain(K, dz, az, up):
    """Table [face, 7 heights, 12 azimuths, 3] read smoothly. up: 1 for an eye over the ring, 0 under it, between inside. Height axis even in sqrt(|dz|)."""
    a = np.sqrt(min(abs(dz), 1.)) * (K.shape[1] - 1); i = min(int(a), K.shape[1] - 2); a -= i; b = (az / 6.283185307 % 1.) * K.shape[2]; j = int(b) % K.shape[2]; b -= int(b); k = (j + 1) % K.shape[2]; f = 0
    g = ((1 - a) * ((1 - b) * K[f, i, j, 0] + b * K[f, i, k, 0]) + a * ((1 - b) * K[f, i + 1, j, 0] + b * K[f, i + 1, k, 0])); f = 1
    h = ((1 - a) * ((1 - b) * K[f, i, j, 0] + b * K[f, i, k, 0]) + a * ((1 - b) * K[f, i + 1, j, 0] + b * K[f, i + 1, k, 0])); return g * up + h * (1 - up)
@njit(parallel=True, cache=True, fastmath=True)
def probe(dirs, npos, alt, foot, s, B, F, thin, R, sc, M, G, span, seed, cheap):
    """Mean light and open share of the pieces for each direction, from random places at this pixel size."""
    out = np.zeros((dirs.shape[0], 5)); far = np.array([1e9, 0, 0])
    for q in prange(dirs.shape[0]):
        d = dirs[q]; acc = np.zeros(5); cnt = np.zeros(4)
        for i in range(npos):
            x, y = (_h(i, q, seed) - .5) * span, (_h(i, q, seed + 1) - .5) * span; z = -np.sign(d[2]) * 20.; w = z / d[2]; o = np.array([x + d[0] * w, y + d[1] * w, z]); H = meet(o, d, 1e5, B, F, thin, R, sc, foot, 0., far, 0., int(M[0]), 0., -1, cnt)
            if H[5] < 0: acc[3] += 1; continue
            c = shade(o, d, H, s, foot, 0., B, F, thin, R, sc, far, 0., M, G, i * 4 + 1, cnt, cheap); acc[0] += c[0] + c[3] * c[6]; acc[1] += c[1] + c[4] * c[7]; acc[2] += c[2] + c[5] * c[8]
        out[q] = acc / npos
    return out
@njit(cache=True, fastmath=True)
def thinlaw(t, mu, m0, same):
    if same: return mu and m0 / (mu + m0) * (1 - np.exp(-t * (1 / mu + 1 / m0)))
    d = 1 / m0 - 1 / mu; x = t * d; return t / mu * np.exp(-min(t / mu, 600.)) * (1 - x / 2 if abs(x) < 1e-6 else (1 - np.exp(-max(x, -600.))) / x)
@njit(parallel=True, cache=True, fastmath=True)
def render(W, Hh, ss, eye, Fw, Ri, U, tanx, s, B, F, thin, R, sc, M, G, K, feet, gq, sheet, back, near, far, clear, jit, seed, cheap):
    """sheet, back: XYZ-free linear rgb of the scene with and without the ring. Returns direct light, soft light, colour, normal and distance, all pixel means, and the share of sky left."""
    out = np.zeros((Hh, W, 3), np.float32); soft = np.zeros((Hh, W, 3), np.float32); col = np.zeros((Hh, W, 3), np.float32); gd = np.zeros((Hh, W, 4), np.float32); op = np.zeros((Hh, W), np.float32); ctr = np.zeros((Hh, W, 4), np.float32); pix = 2 * tanx / W; m0 = max(abs(s[2]), .01); n2_ = ss * ss
    for py in prange(Hh):
        cnt = np.zeros(4)
        for px in range(W):
            a = np.zeros(3); b = np.zeros(3); c = np.zeros(3); g = np.zeros(4); po = 0.; hits = 0; cnt[:] = 0
            for u in range(n2_):
                X = ((px + ((u % ss) + jit[u, 0]) / ss) / W * 2 - 1) * tanx; Y = (Hh / 2 - (py + ((u // ss) + jit[u, 1]) / ss)) * 2 / W * tanx; d = Fw + X * Ri + Y * U; d /= np.sqrt(d[0]**2 + d[1]**2 + d[2]**2)
                tr = -eye[2] / d[2] if d[2] != 0. else 1e30; tr = 1e30 if tr < 0 else tr; inside = abs(eye[2]) < -B[4]
                te = tr; H = (1e30, 0., 0., 0., 0., -1)
                if (tr < 1e29 and tr < 60 * far) or inside or abs(d[2]) < .02:
                    H = meet(eye, d, far, B, F, thin, R, sc, 0., pix, eye, clear, int(M[0]), 0., -1, cnt); te = min(tr, H[0])
                w = 1 - min(max(np.log(max(te, 1.) / near) / np.log(far / near), 0.), 1.); w = w * w * (3 - 2 * w)
                if te >= 1e29: w = 1.
                if w < 1:                                             # the sheet, streaked by the same wakes, mean kept
                    k = 1.
                    if tr < 1e29:
                        x, y = eye[0] + d[0] * tr, eye[1] + d[1] * tr; f = pix * tr; mu = max(abs(d[2]), .01); hv = np.sqrt(d[0]**2 + d[1]**2) + 1e-9; q = np.sqrt((f * (1 + (1 / mu - 1) * min(1., abs(d[0] * .927 + d[1] * .375) / hv)))**2 + 0.); g0 = wake(x, y, q, R[4]); t0 = depth_at(x, y, 1e9, R)
                        if g0 != 1.:
                            same = d[2] * s[2] < 0; fade = min(max(1.6 - q / 26., 0.), 1.); mean = 0.
                            for i in range(gq.size): mean += thinlaw(t0 * sc * max(1 + (gq[i] - 1) * fade, 0.), mu, m0, same)
                            k = thinlaw(t0 * sc * g0, mu, m0, same) / max(mean / gq.size, 1e-9); i = 1. if s[2] > 0 else -1.; k *= 1 + (.16 if same else 0.) * min(max(g0 - wake(x + 9 * s[0] / np.sqrt(1.0001 - s[2]**2), y + 9 * s[1] / np.sqrt(1.0001 - s[2]**2), q, R[4]), -1.5), 1.5)      # the side of a wake that faces the Sun
                    for i in range(3): a[i] += (1 - w) * (back[py, px, i] + (sheet[py, px, i] - back[py, px, i]) * k)
                if w <= 0: continue
                if H[5] < 0:
                    po += w
                    for i in range(3): a[i] += w * back[py, px, i]
                    continue
                q = shade(eye, d, H, s, 0., pix, B, F, thin, R, sc, eye, clear, M, G, (py * 5407 + px * 91 + u * 17 + seed) & 0xffffff, cnt, cheap); k = w * gain_at(K, feet, pix * H[0], d[2], np.arctan2(d[1], d[0]), min(max(.5 - eye[2] / (2 * B[4]), 0.), 1.)); hits += 1
                for i in range(3): a[i] += k * q[i]; b[i] += q[3 + i]; c[i] += k * q[6 + i]; g[i] += q[9 + i]
                g[3] += np.log(H[0])
            for i in range(3):
                out[py, px, i] = a[i] / n2_; col[py, px, i] = c[i] / n2_; soft[py, px, i] = b[i] / max(hits, 1); gd[py, px, i] = g[i] / max(hits, 1)
            gd[py, px, 3] = g[3] / max(hits, 1) if hits else 1e3; op[py, px] = po / n2_
            for i in range(4): ctr[py, px, i] = cnt[i] / n2_
    return out, soft, col, gd, op, ctr
@njit(parallel=True, cache=True, fastmath=True)
def smooth(S, g, rad, gap):
    """Soft light shared between neighbours that lie on the same surface (normal, distance)."""
    H, W = S.shape[:2]; o = np.zeros_like(S)
    for y in prange(H):
        for x in range(W):
            if g[y, x, 3] > 900: continue
            k = 0.; a = b = c = 0.
            for j in range(-rad, rad + 1):
                for i in range(-rad, rad + 1):
                    v, u = y + j * gap, x + i * gap
                    if v < 0 or v >= H or u < 0 or u >= W or g[v, u, 3] > 900: continue
                    n = (g[y, x, 0] - g[v, u, 0])**2 + (g[y, x, 1] - g[v, u, 1])**2 + (g[y, x, 2] - g[v, u, 2])**2; e = (g[y, x, 3] - g[v, u, 3]) / .02; w = np.exp(-n * 25 - e * e - (i * i + j * j) / (rad * rad * .7)); k += w; a += w * S[v, u, 0]; b += w * S[v, u, 1]; c += w * S[v, u, 2]
            o[y, x, 0] = a / k; o[y, x, 1] = b / k; o[y, x, 2] = c / k
    return o
