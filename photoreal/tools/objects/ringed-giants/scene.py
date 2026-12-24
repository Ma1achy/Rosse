"""One planet, its rings, its moons, one star, any camera: every ray in closed form, no marching.
Planet frame: spin axis z, ring plane z = 0, lengths in equatorial radii. Light in XYZ, white matt surface facing the star = 1.
EXACT: oblate globe, ring-plane crossings, area averages of ring transmission over a pixel, star-disc size in every shadow.
APPROXIMATE: ring particles by a power-law phase curve plus the slab solution for repeated scattering; clumping by an azimuth law; relief as slope light."""
import numpy as np
from dataclasses import dataclass, field
from numba import njit, prange
import slab
from globe import xyz, screen, LAM, PHASES, NU, NV
RS = .004652                                                          # solar radius in au

def norm(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
@dataclass
class Moon: pos: tuple; r: float; albedo: tuple; seed: int = 1; haze: float = 0.
@dataclass
class View:
    """Camera and light. sun: direction to the star. theta: angular radius of the star."""
    eye: np.ndarray; look: np.ndarray; fov: float; sun: np.ndarray; theta: float; w: int = 2400; h: int = 1500; ss: int = 3; roll: float = 0.; up: tuple = None
    def frame(s):
        f = norm(np.asarray(s.look, float) - s.eye); u = np.array([0, 0, 1.]) if s.up is None else norm(s.up); u = u if s.up is not None or abs(f[2]) < .999 else np.array([0, 1., 0]); r = norm(np.cross(f, u)); u = np.cross(r, f); c, q = np.cos(s.roll), np.sin(s.roll); return f, c * r + q * u, -q * r + c * u
def sun_at(lat, lon): a, b = np.radians(lat), np.radians(lon); return np.array([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)])

# ------- ring tables: running sums over radius, so that any span is averaged exactly with two reads
def ring_phase(power):
    x = np.linspace(0, np.pi, 4001); P = (np.pi - x)**power; return 2 / np.trapezoid(P * np.sin(x), x)
class RingTab:
    """For one star height: transmission toward the star, and per eye cosine: transmission, first-order light of big particles and dust, later orders, on both faces."""
    def __init__(s, system, mu0, mus, crowd=.7):
        s.sys = system; s.mus = np.asarray(mus, float); s.sheets = []; ms = slab.table(mu0, s.mus); lt = np.log(slab.TAUS)
        for S in system.sheets:
            t = S.tau; m0 = np.sqrt(mu0**2 + S.thick**2); T0 = np.exp(-t / m0); n = t.size; K = len(s.mus); A = np.zeros((2, K, n, 8)); wd = xyz(np.ones(8) if S.w_dust is None else S.w_dust)
            f = np.interp(np.log(np.maximum(t, 1e-9)), lt, np.arange(len(lt))); i = np.minimum(f.astype(int), len(lt) - 2); f = f - i; thin = np.minimum(t / slab.TAUS[0], 1.)**2
            wq = np.array([np.interp(S.w[:, l], slab.WS, np.arange(len(slab.WS))) for l in range(8)]).T; wi = np.minimum(wq.astype(int), len(slab.WS) - 2); wf = wq - wi; big = xyz(S.w)
            for k, mu in enumerate(s.mus):
                m = np.sqrt(mu * mu + S.thick**2)
                for face in (0, 1):
                    g = slab.first(t, m0, m, face == 0); M = ms[face, :, :, k]; B = M[i] * (1 - f)[:, None] + M[i + 1] * f[:, None]; r = np.arange(n)[:, None]; L = (B[r, wi] * (1 - wf) + B[r, wi + 1] * wf) * thin[:, None]
                    A[face, k, :, 0] = np.exp(-t / m); A[face, k, :, 1:4] = big * (g * (1 - S.dust) / 4)[:, None]; A[face, k, :, 4] = g * S.dust / 4; X = xyz(L) * crowd; A[face, k, :, 5:8] = .6 * X + .4 * X[:, 1:2] * xyz(np.ones(8))     # shaded, rough bodies repeat their colour less than smooth grains
            c = np.zeros((2, K, n + 1, 8)); np.cumsum(A * S.dr, axis=2, out=c[:, :, 1:]); c0 = np.concatenate([[0], np.cumsum(T0) * S.dr]); wk = np.zeros(n) if S.wake is None else S.wake
            ps = np.concatenate([np.zeros((1, 3)), np.cumsum(big * (-np.expm1(-2 * t))[:, None], 0) * S.dr])
            s.sheets.append((S.r0, S.dr, n, S.thick, c, c0, wk, wd, ps))
        while len(s.sheets) < 2: s.sheets.append((1e6, 1., 1, 0., np.zeros((2, len(s.mus), 2, 8)), np.zeros(2), np.zeros(1), np.zeros(3), np.zeros((2, 3))))
        s.cn = ring_phase(system.power); Q = s.sheets; s.pack = (np.array([[q[0], q[1], q[2], q[3]] for q in Q]), Q[0][4], Q[1][4], Q[0][5], Q[1][5], Q[0][6], Q[1][6], np.stack([Q[0][7], Q[1][7]]), Q[0][8], Q[1][8])
@njit(cache=True)
def unpack(a, c0, c1, b0, b1, w0, w1, d, p0, p1): return ((a[0, 0], a[0, 1], int(a[0, 2]), a[0, 3], c0, b0, w0, d[0], p0), (a[1, 0], a[1, 1], int(a[1, 2]), a[1, 3], c1, b1, w1, d[1], p1))

@njit(cache=True, fastmath=True, inline='always')
def _span(r, w, r0, dr, n):
    a = (r - .5 * w - r0) / dr + .5; b = (r + .5 * w - r0) / dr + .5; return min(max(a, 0.), float(n)), min(max(b, 0.), float(n))
@njit(cache=True, fastmath=True, inline='always')
def _at(c, x):
    i = min(int(x), c.shape[0] - 2); f = x - i; return c[i] * (1 - f) + c[i + 1] * f
@njit(cache=True, fastmath=True, inline='always')
def box(c0, r, w, r0, dr, n, outside):
    """Mean over [r - w/2, r + w/2] of a table stored as a running sum."""
    w = max(w, dr); a, b = _span(r, w, r0, dr, n); q = (b - a) * dr / w; return (_at(c0, b) - _at(c0, a)) / w + outside * (1 - q)

@njit(cache=True, fastmath=True)
def _h(i, j, s): n = (i * 374761393 + j * 668265263 + s * 1442695041) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return (n ^ (n >> 16)) / 4294967295.
@njit(cache=True, fastmath=True)
def vn2(x, y, s, wrap=0):
    """Smooth value noise, -1 to 1. wrap: period along x."""
    i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; f = f * f * f * (f * (6 * f - 15) + 10); g = g * g * g * (g * (6 * g - 15) + 10); a, b = (i % wrap, (i + 1) % wrap) if wrap else (i, i + 1)
    return ((_h(a, j, s) * (1 - f) + _h(b, j, s) * f) * (1 - g) + (_h(a, j + 1, s) * (1 - f) + _h(b, j + 1, s) * f) * g) * 2 - 1
@njit(cache=True, fastmath=True)
def vn3(x, y, z, s, oc):
    o = 0.; a = 1.
    for k in range(oc):
        i, j, l = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); f, g, h = x - i, y - j, z - l; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); h = h * h * (3 - 2 * h); v = 0.
        for q in range(8): e, m, n = q & 1, q >> 1 & 1, q >> 2; v += (f if e else 1 - f) * (g if m else 1 - g) * (h if n else 1 - h) * _h(i + e, (j + m) * 57 + (l + n) * 7919, s + k)
        o += a * (2 * v - 1); a *= .55; x *= 2.07; y *= 2.07; z *= 2.07
    return o

@njit(cache=True, fastmath=True)
def pits(x, y, z, seed, px):
    """Height of a cratered ball over its radius: bowls with raised rims, sizes falling by 1.8, down to the pixel (px, radii)."""
    h = .012 * vn3(x * 2.3, y * 2.3, z * 2.3, seed, 5); f = 1.9
    for k in range(9):
        if .30 / f < 1.5 * px: break
        a, b, c = x * f + 5.3 * k, y * f + 1.7 * k, z * f + 9.1 * k; i, j, l = int(np.floor(a)), int(np.floor(b)), int(np.floor(c))
        for q in range(27):
            u, v, w = i + q % 3 - 1, j + q // 3 % 3 - 1, l + q // 9 - 1; n = v * 57 + w * 7919; g = _h(u, n, seed + 11 * k)
            if g < .45: continue
            R = .16 + .30 * _h(u, n, seed + 11 * k + 1)**2; d = np.sqrt((a - u - _h(u, n, seed + 11 * k + 2))**2 + (b - v - _h(u, n, seed + 11 * k + 3))**2 + (c - w - _h(u, n, seed + 11 * k + 4))**2) / R
            if d < 1.9: h += R / f * (.26 * (d * d - 1) + .07 if d < 1. else .07 * np.exp(-((d - 1) / .33)**2 * 1.)) * (.35 + .65 * g)
        f *= 1.8
    return h
@njit(cache=True, fastmath=True)
def modulate(kind, r, phi, w, par):
    """Structure round the ring: (radius to read, depth factor for thin light, share of extra clump depth). w: radial width seen by the pixel."""
    if kind == 1 and r > par[0] - .02 and r < par[0] + .02:                       # F ring: kinks and strands set by its shepherds, clumps
        k = 0.; q = 0.; a = 1.; n = 7
        for o in range(5): k += a * vn2(phi / 6.2831853 * n, 3.5, 11 + o, n); q += a * vn2(phi / 6.2831853 * n * 5, 1.5, 31 + o, n * 5); a *= .62; n *= 2
        return r - .0011 * k - .0006 * np.sin(phi * 3 + 1.), np.exp(.75 * q)
    if kind == 2 and r > par[0] - .02:                                            # the outer ring of Uranus: ellipse, wide and thin far out
        c = np.cos(phi - .6); a = par[0] * (1 - par[1] * c); f = 1 - par[2] * c; return par[0] + (r - a) / f if abs(r - a) < .01 else r + .05, 1 / f
    if kind == 3 and abs(r - par[0]) < 6 * par[1]:                                # Neptune's arcs in its outer ring, with clumps
        d = np.degrees(phi) % 360.; f = 1.
        for c, h, g in ((251.9, 4.8, 24.), (261.8, 1.6, 25.), (266.2, 1.1, 22.), (276.6, 2.0, 15.), (285.5, .7, 9.)):
            x = (d - c) / h; e = np.exp(-x**6 * .7); f += g * e * np.exp(.45 * vn2(d * 1.1, .5, 5) + .4 * vn2(d * 2.9, .5, 6) + .35 * vn2(d * 7., .5, 7))
        return r - .12 * par[1] * np.sin(phi * 42), f
    return r, 1.
@njit(cache=True, fastmath=True)
def clumps(r, phi, w, t):
    """Young ring: log-depth of sheared debris. Patterns wound by the orbits since break-up; the finest are still knots with tails."""
    om = r**-1.5; s = 0.; a = 1.
    for k in range(9):
        L = .16 * .58**k                                                            # radial size of this generation
        if L < 1.2 * w: break
        wrap = max(6, int(6.2831853 * 2. / (L * (5.5 + 2 * k)))) ; age = t * .62**k; ps = (phi - age * (om - .35)) / 6.2831853 * wrap
        v = vn2(ps + 13.7 * k, r / L, 71 + k, wrap); v = v if k % 3 != 1 else .55 - 1.5 * abs(v); s += a * v * min(1., L / (1.2 * w) - 1.); a *= .86
    for k in range(3):                                                # fresh knots, only a little drawn out: about as long as wide times four
        L = (.021, .0095, .0042)[k]
        if L < 1.2 * w: break
        wrap = int(6.2831853 * 1.9 / (L * 4)); x, y = (phi - 2.2 * (r**-1.5 - .35)) / 6.2831853 * wrap, r / L; i, j = int(np.floor(x)), int(np.floor(y)); v = 0.
        for m in range(9):
            a_, b_ = (i + m % 3 - 1), j + m // 3 - 1; c = a_ % wrap; q = _h(c, b_, 131 + k)
            if q < .62: continue
            dx, dy = x - a_ - _h(c, b_, 141 + k), y - b_ - _h(c, b_, 151 + k); g = .10 + .28 * _h(c, b_, 161 + k)**2; v += (q - .5) * 2.4 * np.exp(-((dx + .5 * dy)**2 + dy * dy) / (g * g))
        s += 2.4 * v * min(1., L / (1.2 * w) - 1.)
    # big pieces still feeding the ring: a knot, a trailing and a leading stream drawn out by shear, and a thin swept lane beside each
    for k in range(26):
        ri = 1.5 + 1.15 * _h(k, 1, 5); d = r - ri; h = .006 + .013 * _h(k, 2, 5)**2
        if abs(d) > 7 * h: continue
        f = (phi - 6.2831853 * _h(k, 3, 5) + 9.42477796) % 6.2831853 - 3.14159265; W = max(h, .7 * w); fade = min(1., (h / W)); L = .35 + .9 * _h(k, 4, 5); q = d + .5 * h * np.tanh(f / .05) + .028 * h / .01 * f * .3; s += fade * (3.0 * np.exp(-(q / W)**2 - np.abs(f) / L) - 1.5 * np.exp(-((q - 2.4 * W * np.sign(f)) / (1.1 * W))**2 - np.abs(f) / (.6 * L)) + 1.6 * np.exp(-(d / (1.4 * W))**2 - (f * r / (2.2 * W))**2))
    return s

@njit(cache=True, fastmath=True)
def pbig(ca, cn, power, surge):
    a = np.arccos(min(max(ca, -1.), 1.)); return cn * (np.pi - a)**power * (1 + surge * np.exp(-a / .008) + .25 * np.exp(-a / .09))
@njit(cache=True, fastmath=True)
def pdust(ca):
    """Dust by phase angle: strong forward lobe (Henyey-Greenstein sum, OURS)."""
    c = -ca; o = 0.
    for g, f in ((.985, .10), (.93, .16), (.70, .36), (.15, .38)): o += f * (1 - g * g) / (1 + g * g - 2 * g * c)**1.5
    return o

@njit(cache=True, fastmath=True)
def shadow_table(n=2048, lo=-60., hi=40.):
    """Star light past the edge of an airy globe against height over scale height (Baum & Code 1953: bending spreads the light), times haze."""
    o = np.empty(n)
    for i in range(n):
        y = lo + (hi - lo) * i / (n - 1); a, b = -60., 140.                           # solve 1/f = 1 + e^-q, y = q - e^-q + 1
        for _ in range(60):
            q = .5 * (a + b)
            if q - np.exp(-q) + 1 > y: b = q
            else: a = q
        e = np.exp(-q); o[i] = 1 / (1 + e) * np.exp(-.10 * e)
    return o
SHADOW = shadow_table()

@njit(cache=True, fastmath=True)
def planet_shadow(x, y, z, s, inv, theta, H):
    """Share of the star seen from a point past the oblate globe: five slices of the star's disc through the airy edge."""
    zz = z * inv; sz = s[2] * inv; q = s[0] * s[0] + s[1] * s[1] + sz * sz; d = -(x * s[0] + y * s[1] + zz * sz) / q
    if d <= 0: return 1.
    a, b, c = x + d * s[0], y + d * s[1], zz + d * sz; e = np.sqrt(a * a + b * b + c * c) - 1; o = 0.; p = theta * d
    if e > 40 * H + p: return 1.
    if e < -60 * H - p: return 0.
    for k in range(5):
        u = -.8 + .4 * k; f = ((e + u * p) / H + 60) / 100 * (SHADOW.size - 1); w = np.sqrt(1 - u * u) / 4.1716
        if f <= 0: continue
        if f >= SHADOW.size - 1: o += w; continue
        i = int(f); f -= i; o += w * (SHADOW[i] * (1 - f) + SHADOW[i + 1] * f)
    o = min(o, 1.); return o if p <= 1 else 1 - (1 - o) / (p * p)          # far off the star is wider than the globe
@njit(cache=True, fastmath=True)
def moon_shadow(x, y, z, s, moons, theta):
    o = 1.
    for k in range(moons.shape[0]):
        a, b, c = moons[k, 0] - x, moons[k, 1] - y, moons[k, 2] - z; d = a * s[0] + b * s[1] + c * s[2]; R = moons[k, 3]
        if d <= R: continue
        m = np.sqrt(max(a * a + b * b + c * c - d * d, 0.)); p = d * theta
        if m > R + p: continue
        t = min(max((R + p - m) / (2 * min(p, R)), 0.), 1.); o *= 1 - min(1., (R / p)**2) * t * t * (3 - 2 * t)
    return o

@njit(cache=True, fastmath=True)
def eval_sheet(sh, mus, mu, r, w, face):
    """T, big xyz, dust, later xyz averaged over the span."""
    r0, dr, n, thick, c, c0, wk, wd, ps = sh; o = np.zeros(8); w = max(w, dr); a, b = _span(r, w, r0, dr, n); q = (b - a) * dr / w
    if q <= 0: o[0] = 1.; return o
    K = mus.size; k = 0
    while k < K - 2 and mus[k + 1] < mu: k += 1
    f = min(max((mu - mus[k]) / (mus[k + 1] - mus[k]), 0.), 1.) if K > 1 else 0.; ia = min(int(a), n - 1); fa = a - ia; ib = min(int(b), n - 1); fb = b - ib
    for e in range(2):
        W = (f if e else 1 - f) / w
        if W == 0.: continue
        C = c[face, min(k + e, K - 1)]
        for m in range(8): o[m] += W * (C[ib, m] * (1 - fb) + C[ib + 1, m] * fb - C[ia, m] * (1 - fa) - C[ia + 1, m] * fa)
    o[0] += 1 - q; return o

@njit(cache=True, fastmath=True)
def ring_light(sh, mus, cn, power, surge, kind, par, x, y, vx, vy, vz, s, w, t):
    """At a crossing: transmission toward the eye and light sent to it (star only, without shadows). v: unit vector to the eye."""
    r = np.sqrt(x * x + y * y); phi = np.arctan2(y, x); mu = max(abs(vz), 1e-4); face = 0 if vz * s[2] > 0 else 1; ca = vx * s[0] + vy * s[1] + vz * s[2]
    r1, g = modulate(kind, r, phi, w, par); o = eval_sheet(sh, mus, mu, r1, w, face); wd = sh[7]; B = pbig(ca, cn, power, surge); D = pdust(ca)
    T = o[0]; X = o[1] * B + o[4] * D * wd[0] + o[5]; Y = o[2] * B + o[4] * D * wd[1] + o[6]; Z = o[3] * B + o[4] * D * wd[2] + o[7]
    if g != 1.: T = max(T, 1e-9)**g; k = (1 - T) / max(1 - o[0], 1e-9) if o[0] < 1 - 1e-9 else g; X *= k; Y *= k; Z *= k
    if kind == 4:                                                       # sheared clumps act on depth: scale by how light saturates
        q = 1.25 * clumps(r, phi, w, t) - 1.0; g = np.exp(q); T1 = max(T, 1e-6)**g; k = (1 - T1) / max(1 - T, 1e-6) if face == 0 else g * T1 / max(T, 1e-6); k = min(k, 6.); X *= k; Y *= k; Z *= k; T = T1
    i = int((r - sh[0]) / sh[1])
    if 0 <= i < sh[2] and sh[6][i] > 0:                                 # leaning wakes: two-fold change round the ring, fading as the eye climbs
        along = (-y * vx + x * vy) / r; out = (x * vx + y * vy) / r; h = np.sqrt(along * along + out * out) + 1e-9; a = np.arctan2(along, out) - np.radians(68); m = sh[6][i] * np.cos(2 * a) * min(1., .45 / max(mu, .2)); k = 1 + .22 * m * (1 if face == 0 else -1); X *= k; Y *= k; Z *= k; T = max(T, 1e-9)**(1 + .3 * m)
    return T, X, Y, Z

@njit(cache=True, fastmath=True)
def globe_light(M, TB, ph, x, y, z, n, vx, vy, vz, s, relief, gain, cast=0.):
    """Colour of the globe at a surface point with unit normal n, seen along v."""
    ny = M.shape[0] - 2; dl = np.pi / ny; c = np.sqrt(n[0]**2 + n[1]**2); g = (np.arctan2(n[1], n[0]) % 6.283185307179586) / dl + .5; f = (np.arcsin(min(max(n[2], -1.), 1.)) + np.pi / 2) / dl + .5; I, J = min(int(g), 2 * ny), min(int(f), ny); g -= I; f -= J
    p = np.zeros(4)
    for m in range(4): p[m] = (1 - f) * ((1 - g) * M[J, I, m] + g * M[J, I + 1, m]) + f * ((1 - g) * M[J + 1, I, m] + g * M[J + 1, I + 1, m])
    m0 = n[0] * s[0] + n[1] * s[1] + n[2] * s[2]; m1 = n[0] * vx + n[1] * vy + n[2] * vz; ca = min(max(vx * s[0] + vy * s[1] + vz * s[2], -1.), 1.); sa = np.sqrt(max(1 - ca * ca, 1e-12)); u = (m0 - m1 * ca) / sa; vv = np.sqrt(max(1 - u * u - m1 * m1, 0.)); al = np.degrees(np.arccos(ca))
    fu = (np.arcsin(min(max(u, -1.), 1.)) / np.pi + .5) * (NU - 1); fv = np.arcsin(min(vv, 1.)) / (np.pi / 2) * (NV - 1); k = 0
    while k < ph.size - 2 and ph[k + 1] < al: k += 1
    fp = (al - ph[k]) / (ph[k + 1] - ph[k]); i, j = min(int(p[0]), TB.shape[1] - 2), min(int(p[1]), TB.shape[2] - 2); fi, fj = p[0] - i, p[1] - j; a, b = min(int(fu), NU - 2), min(int(fv), NV - 2); fa, fb = fu - a, fv - b; X = Y = Z = 0.
    for e in range(32):
        w = (fp if e & 1 else 1 - fp) * (fi if e & 2 else 1 - fi) * (fj if e & 4 else 1 - fj) * (fb if e & 8 else 1 - fb) * (fa if e & 16 else 1 - fa)
        if w == 0.: continue
        q = TB[k + (e & 1), i + (e >> 1 & 1), j + (e >> 2 & 1), b + (e >> 3 & 1), a + (e >> 4 & 1)]; X += w * q[0]; Y += w * q[1]; Z += w * q[2]
    x0 = m0 / .025; L = .025 * (np.log1p(np.exp(-abs(x0))) + max(x0, 0.))
    if c > 1e-3:                                                        # slope light, faded out before the day's edge and the limb
        se = (-n[1] * s[0] + n[0] * s[1]) / c; sn = -n[2] * (n[0] * s[0] + n[1] * s[1]) / c + c * s[2]; q = min(max((m0 - .04) / .25, 0.), 1.) * min(max((m1 - .1) / .3, 0.), 1.); L *= min(max(1 - relief * q * (p[2] * se + p[3] * sn) / max(m0, .06), .35), 1.7)
    if cast > 0 and m0 > .03:                                           # white cloud high above the deck: its shadow lies down-sun
        for e in range(3):
            q = cast * (.55 + .45 * e) / max(m0, .12); a_, b_, c_ = n[0] + (s[0] - m0 * n[0]) * q, n[1] + (s[1] - m0 * n[1]) * q, n[2] + (s[2] - m0 * n[2]) * q; g = (np.arctan2(b_, a_) % 6.283185307179586) / dl + .5; f = (np.arcsin(min(max(c_ / np.sqrt(a_ * a_ + b_ * b_ + c_ * c_), -1.), 1.)) + np.pi / 2) / dl + .5; I, J = min(int(g), 2 * ny), min(int(f), ny); g -= I; f -= J
            h = (1 - f) * ((1 - g) * M[J, I, 0] + g * M[J, I + 1, 0]) + f * ((1 - g) * M[J + 1, I, 0] + g * M[J + 1, I + 1, 0]); L *= 1 - .10 * min(max((h - p[0] - .5) / 1.6, 0.), 1.) * min(max((m1 - .08) / .25, 0.), 1.) * min(max((m0 - .1) / .3, 0.), 1.)
    return X * L * gain[0], Y * L * gain[1], Z * L * gain[2], p[0], p[1], m1

@njit(cache=True, fastmath=True)
def grid2(E, a, b):
    """Bilinear read, second axis periodic."""
    n, m = E.shape; a = min(max(a, 0.), n - 1.001); i = int(a); f = a - i; b = b % m; j = int(b) % m; g = b - int(b); k = (j + 1) % m; return (1 - f) * ((1 - g) * E[i, j] + g * E[i, k]) + f * ((1 - g) * E[i + 1, j] + g * E[i + 1, k])

@njit(parallel=True, cache=True, fastmath=True)
def ringshine(a_, c0_, c1_, b0_, b1_, w0_, w1_, d_, p0_, p1_, mus, cn, power, surge, kind, par, s, inv, theta, H, nl, nh, nr, na, rin, rout, t):
    """Ring light falling on the globe: XYZ irradiance / pi on [latitude, longitude] of the normal."""
    E = np.zeros((nl, nh, 3)); dr = (rout - rin) / nr; da = 2 * np.pi / na
    for q in prange(nl):
        la = -np.pi / 2 + np.pi * q / (nl - 1); sh = unpack(a_, c0_, c1_, b0_, b1_, w0_, w1_, d_, p0_, p1_)[0]
        for h in range(nh):
            lo = 2 * np.pi * h / nh; nx, ny, nz = np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la); k = 1 / np.sqrt(nx * nx + ny * ny + nz * nz / inv**2); X, Y, Z = nx * k, ny * k, nz * k / inv**2
            for i in range(nr):
                r = rin + (i + .5) * dr
                for j in range(na):
                    x, y = r * np.cos(j * da), r * np.sin(j * da); a, b, c = x - X, y - Y, -Z; d2 = a * a + b * b + c * c; d = np.sqrt(d2); m = (a * nx + b * ny + c * nz) / d
                    if m <= 0 or abs(c) < 1e-6: continue
                    S = planet_shadow(x, y, 0., s, inv, theta, H)
                    if S < 1e-4: continue
                    T, p0, p1, p2 = ring_light(sh, mus, cn, power, surge, kind, par, x, y, -a / d, -b / d, -c / d, s, dr, t); w = S * m * abs(c) / d / d2 * r * dr * da / np.pi; E[q, h, 0] += w * p0; E[q, h, 1] += w * p1; E[q, h, 2] += w * p2
    return E
@njit(parallel=True, cache=True, fastmath=True)
def planetshine(M, TB, ph, s, inv, gain, warm, nr, na, rin, rout, nl, nh):
    """Globe light falling on each face of the ring: [face, radius, longitude, 3] / pi."""
    E = np.zeros((2, nr, na, 3))
    for q in prange(nr * na):
        i, j = q // na, q % na; r = rin + (rout - rin) * i / (nr - 1); f = 2 * np.pi * j / na; x, y = r * np.cos(f), r * np.sin(f)
        for e in range(nl):
            la = -np.pi / 2 + np.pi * (e + .5) / nl; cl = np.cos(la)
            for h in range(nh):
                lo = 2 * np.pi * (h + .5) / nh; n = np.array([cl * np.cos(lo), cl * np.sin(lo), np.sin(la)]); m0 = n[0] * s[0] + n[1] * s[1] + n[2] * s[2]
                if m0 < -.05 and warm[1] == 0.: continue
                a, b, c = x - n[0], y - n[1], -n[2] / inv; d2 = a * a + b * b + c * c; d = np.sqrt(d2); m = (a * n[0] + b * n[1] + c * n[2]) / d
                if m <= 0: continue
                X, Y, Z, _, _, _ = globe_light(M, TB, ph, 0., 0., 0., n, a / d, b / d, c / d, s, 0., gain); X += .8 * warm[0]; Y += .8 * warm[1]; Z += .8 * warm[2]; w = m * abs(c) / d / d2 * cl * (np.pi / nl) * (2 * np.pi / nh) / np.pi; k = 0 if n[2] > 0 else 1; E[k, i, j, 0] += w * X; E[k, i, j, 1] += w * Y; E[k, i, j, 2] += w * Z
    return E

@njit(parallel=True, cache=True, fastmath=True)
def _render(W, Hh, ss, eye, F, R, U, tanx, s, theta, inv, H, M, TB, ph, relief, gain, a_, c0_, c1_, b0_, b1_, w0_, w1_, d_, p0_, p1_, mus, cn, power, surge, kind, par, moons, malb, Er, Ep, prin, prout, pxr, t, warm, jit, hide, cast):
    out = np.zeros((Hh, W, 3), np.float32); cov = np.zeros((Hh, W), np.float32); A = np.zeros((Hh, W, 2), np.float32); q2 = inv * inv - 1
    e2 = eye[0]**2 + eye[1]**2 + (eye[2] * inv)**2 - 1
    for py in prange(Hh):
        sheets = unpack(a_, c0_, c1_, b0_, b1_, w0_, w1_, d_, p0_, p1_)
        for px in range(W):
            ac = np.zeros(3); at = 0.
            for u in range(ss * ss):
                a = ((px + ((u % ss) + jit[u, 0]) / ss) / W * 2 - 1) * tanx; b = (Hh / 2 - (py + ((u // ss) + jit[u, 1]) / ss)) * 2 / W * tanx; d = F + a * R + b * U; d /= np.sqrt(d[0]**2 + d[1]**2 + d[2]**2); v = -d
                # nearest solid: globe, then moons
                dz = d[2] * inv; aa = d[0]**2 + d[1]**2 + dz * dz; bb = eye[0] * d[0] + eye[1] * d[1] + eye[2] * inv * dz; D = bb * bb - aa * e2; tp = 1e30; who = -2
                if D > 0:
                    k = (-bb - np.sqrt(D)) / aa
                    if k > 0: tp = k; who = -1
                for m in range(moons.shape[0]):
                    o0, o1, o2 = eye[0] - moons[m, 0], eye[1] - moons[m, 1], eye[2] - moons[m, 2]; B = o0 * d[0] + o1 * d[1] + o2 * d[2]; D = B * B - (o0 * o0 + o1 * o1 + o2 * o2 - moons[m, 3]**2)
                    if D > 0:
                        k = -B - np.sqrt(D)
                        if 0 < k < tp: tp = k; who = m
                T = 1.; L0 = L1 = L2 = 0.; tr = -eye[2] / d[2] if d[2] != 0 else -1.
                if 0 < tr < tp and not hide:
                    x, y = eye[0] + tr * d[0], eye[1] + tr * d[1]; r = np.sqrt(x * x + y * y); mu = max(abs(d[2]), 1e-4); ra = (x * d[0] + y * d[1]) / r / max(np.sqrt(d[0]**2 + d[1]**2), 1e-9); w = pxr * tr * np.sqrt((ra / mu)**2 + 1 - ra * ra); S = -1.
                    for m in range(len(sheets)):
                        sh = sheets[m]
                        if r + w < sh[0] - .02 or r - w > sh[0] + sh[1] * sh[2] + .02: continue
                        Tm, X, Y, Z = ring_light(sh, mus, cn, power, surge, kind, par, x, y, v[0], v[1], v[2], s, w, t)
                        if S < 0: S = planet_shadow(x, y, 0., s, inv, theta, H) * moon_shadow(x, y, 0., s, moons, theta)
                        if m == 0:                                      # light from the globe on this face
                            pa, pb = (r - prin) / (prout - prin) * (Ep.shape[1] - 1), np.arctan2(y, x) / 6.283185307 * Ep.shape[2]; fc = 0 if v[2] > 0 else 1; p = sh[8]; i0, i1 = _span(r, max(w, sh[1]), sh[0], sh[1], sh[2])
                            if i1 > i0:
                                ww = .45 / max(w, sh[1])
                                for c in range(3): g = ww * (_at(p[:, c], i1) - _at(p[:, c], i0)) * grid2(Ep[fc, :, :, c], pa, pb); X += g / max(S, 1e-9) if c == 0 else 0.; Y += g / max(S, 1e-9) if c == 1 else 0.; Z += g / max(S, 1e-9) if c == 2 else 0.
                                S = max(S, 1e-9)
                        L0 += T * X * S; L1 += T * Y * S; L2 += T * Z * S; T *= Tm
                if who == -1:
                    x, y, z = eye[0] + tp * d[0], eye[1] + tp * d[1], eye[2] + tp * d[2]; n = np.array([x, y, z * inv * inv]); n /= np.sqrt(n[0]**2 + n[1]**2 + n[2]**2)
                    X, Y, Z, p0, p1, m1 = globe_light(M, TB, ph, x, y, z, n, v[0], v[1], v[2], s, relief, gain, cast); S = moon_shadow(x, y, z, s, moons, theta); m0 = n[0] * s[0] + n[1] * s[1] + n[2] * s[2]
                    ts = -z / s[2] if s[2] != 0 else -1.
                    if ts > 0 and m0 > -.12:                              # the rings' shadow: averaged over the pixel and the star's disc
                        a0, a1 = x + ts * s[0], y + ts * s[1]; r = np.sqrt(a0 * a0 + a1 * a1); ra = abs(a0 * s[0] + a1 * s[1]) / r; ms = max(abs(s[2]), 1e-4); w = np.sqrt((pxr * tp / max(m1, .15) * ra / ms)**2 * .5 + (1.6 * theta * ts * np.sqrt((ra / ms)**2 + 1))**2); r1, g = modulate(kind, r, np.arctan2(a1, a0), w, par)
                        for m in range(len(sheets)): sh = sheets[m]; Ts = box(sh[5], r1, w, sh[0], sh[1], sh[2], 1.); Ts = max(Ts, 1e-9)**(g * (np.exp(1.25 * clumps(r, np.arctan2(a1, a0), w, t) - 1.) if kind == 4 and m == 0 else 1.)); S *= Ts
                    X *= S; Y *= S; Z *= S
                    # ringshine, sent back by the local cloud colour at a middling angle
                    la = (np.arcsin(min(max(n[2], -1.), 1.)) / np.pi + .5) * (Er.shape[0] - 1); lo = np.arctan2(n[1], n[0]) / 6.283185307 * Er.shape[1]; i, j = min(int(p0), TB.shape[1] - 2), min(int(p1), TB.shape[2] - 2); fi, fj = p0 - i, p1 - j; K = .75 + .25 * m1
                    for c in range(3):
                        e = grid2(Er[:, :, c], la, lo); al = 0.
                        for g in range(4): al += (fi if g & 1 else 1 - fi) * (fj if g & 2 else 1 - fj) * TB[4, i + (g & 1), j + (g >> 1), 12, NU // 2, c]
                        e *= al * K * gain[c] * (1 - np.exp(-4 * m1)); X += e if c == 0 else 0.; Y += e if c == 1 else 0.; Z += e if c == 2 else 0.
                    hot = (.35 + .65 * m1) * np.exp(1.1 * (1 - p0)); L0 += T * (X + warm[0] * hot); L1 += T * (Y + warm[1] * hot); L2 += T * (Z + warm[2] * hot); T = 0.   # own heat, brighter where cloud is thin
                elif who >= 0:
                    x, y, z = eye[0] + tp * d[0], eye[1] + tp * d[1], eye[2] + tp * d[2]; mr = moons[who, 3]; n = np.array([(x - moons[who, 0]) / mr, (y - moons[who, 1]) / mr, (z - moons[who, 2]) / mr]); sd = int(moons[who, 4]); hz = moons[who, 5]; g0 = n[0]; g1 = n[1]; g2 = n[2]; alb = 1.
                    if hz == 0.:                                          # bumps and pits
                        e = max(.004, 1.2 * pxr * tp / mr); h0 = pits(g0, g1, g2, sd, e); n = n - np.array([pits(g0 + e, g1, g2, sd, e) - h0, pits(g0, g1 + e, g2, sd, e) - h0, pits(g0, g1, g2 + e, sd, e) - h0]) / e * 1.1; n /= np.sqrt(n[0]**2 + n[1]**2 + n[2]**2); alb = 1 + .16 * vn3(g0 * 2, g1 * 2, g2 * 2, sd + 50, 4)
                    m0 = n[0] * s[0] + n[1] * s[1] + n[2] * s[2]; m1 = max(n[0] * v[0] + n[1] * v[1] + n[2] * v[2], .02); g = max(m0, 0.); g = (g / (g + m1) * 1.25 if hz == 0. else (.02 * np.log1p(np.exp(-abs(m0) / .02)) + g) * .9) * alb * planet_shadow(moons[who, 0], moons[who, 1], moons[who, 2], s, inv, theta, H)
                    L0 += T * g * malb[who, 0]; L1 += T * g * malb[who, 1]; L2 += T * g * malb[who, 2]; T = 0.
                ac[0] += L0; ac[1] += L1; ac[2] += L2; at += T
            k = 1. / (ss * ss); out[py, px, 0] = ac[0] * k; out[py, px, 1] = ac[1] * k; out[py, px, 2] = ac[2] * k; cov[py, px] = at * k
    return out, cov

_TAB, _SHINE = {}, {}                                                            # the last ringshine and planetshine: they do not change with the eye
def jitter(ss):
    """Fixed offsets inside each sub-cell, shuffled so rows and columns are all different."""
    g = np.random.default_rng(4); a = (np.argsort(g.random((ss, ss)), 1) + .5) / ss; b = (np.argsort(g.random((ss, ss)), 1) + .5) / ss; return np.stack([a.ravel(), b.T.ravel()], 1)
def render(v, M, TB, system, flat, H, moons=(), relief=1., gain=(1., 1., 1.), warm=(0., 0., 0.), t=11., shine=True, hide=False, cast=0.):
    """Linear XYZ picture [h, w, 3] and the share of background still seen. H: scale height of the edge air in radii."""
    from globe import half
    eye = np.asarray(v.eye, float); F, R, U = v.frame(); tx = np.tan(np.radians(v.fov) / 2); s = norm(v.sun); inv = 1 / (1 - flat); pxr = 2 * tx / v.w / v.ss * 1.15; dist = max(np.linalg.norm(eye) - 1, .02)
    while M.shape[0] > 300 and np.pi / (M.shape[0] / 2) < 2 * tx / v.w * dist * .8: M = half(M)
    c = np.array([F + a * tx * R + b * tx * v.h / v.w * U for a in np.linspace(-1, 1, 9) for b in np.linspace(-1, 1, 9)]); z = np.abs(c[:, 2]) / np.linalg.norm(c, axis=1); lo = max(z.min() * .9, .004) if np.sign(c[:, 2]).min() == np.sign(c[:, 2]).max() else .004; mus = np.geomspace(lo, max(min(z.max() * 1.05, 1.), lo * 1.2), 14)
    k2 = (system.name, s[2], tuple(mus)); tab = _TAB[k2] if k2 in _TAB else RingTab(system, max(abs(s[2]), 1e-4), mus); _TAB.clear(); _TAB[k2] = tab; ma = np.array([[*m.pos, m.r, m.seed, m.haze] for m in moons], float).reshape(-1, 6); mal = np.array([xyz(np.interp(LAM, [.4, .5, .6, .7], m.albedo)) for m in moons]).reshape(-1, 3); g = np.asarray(gain, float)
    S0 = system.sheets[0]; on = np.where(S0.tau > 1e-3)[0]; rin, rout = S0.r0 + on[0] * S0.dr, S0.r0 + on[-1] * S0.dr; full = np.geomspace(.01, 1, 14)
    key = (system.name, tuple(np.round(s, 9)), TB.shape, float(TB[4].sum()), tuple(g), rin, t, tuple(warm), M.shape)
    if shine and key in _SHINE: Er, Ep = _SHINE[key]
    elif shine: tf = RingTab(system, max(abs(s[2]), 1e-4), full); Er = ringshine(*tf.pack, full, tab.cn, system.power, system.surge, system.kind if system.kind in (1,) else 0, system.par, s, inv, v.theta, H, 49, 96, 40, 120, rin, rout, t)
    else: Er = np.zeros((2, 2, 3))
    C = M
    while C.shape[0] > 300: C = half(C)
    if not shine: Ep = np.zeros((2, 2, 2, 3))
    elif key not in _SHINE: Ep = planetshine(C, TB, PHASES, s, inv, g, np.asarray(warm, float), 28, 72, rin, rout, 24, 48); _SHINE.clear(); _SHINE[key] = (Er, Ep)
    return _render(v.w, v.h, v.ss, eye, F, R, U, tx, s, v.theta, inv, H, M, TB, PHASES, relief, g, *tab.pack, mus, tab.cn, system.power, system.surge, system.kind, system.par, ma, mal, Er, Ep, rin, rout, pxr, t, np.asarray(warm, float), jitter(v.ss), hide, cast)
