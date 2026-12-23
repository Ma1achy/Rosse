"""A place to stand: snow, forest, mountains, a lake, stars. All of it lit only by the sky it is given. A stand-in for `planet-land`, `planet-plants`, `planet-ocean`.
Local frame as in render.py (x east, y poleward, z up, km). APPROXIMATE: light on the ground is the open sky's, with no cast shadows."""
import numpy as np
from numba import njit, prange
from foot import gn, _h
@njit(cache=True, fastmath=True)
def ground(x, y, px, look, kind):
    """Height (km) and a cover code by formula. look: heading of the open side, radians. kind 0 = lake a little way off, 1 = open snow, 2 = at the water's edge."""
    c, s = np.cos(look), np.sin(look); f = x*s + y*c; g = x*c - y*s; r = (x*x + y*y)**.5; z = 0.; a = 1.; L = 13.; w = 1.; pr = 0.
    far = min(1., max(0., (r - 2.6) / 6.)); far = far*far*(3 - 2*far)
    if far > 0:
        for k in range(11):
            if L < 2.5 * px: break
            n = 1 - abs(gn(x / L + .31*k, y / L, 40 + k)) * 1.7; n = max(n, 0.); n *= n; z += a * n * w; w = min(1., max(.12, n * 1.5)); a *= .43; L *= .49
        z = far * (2.6 * z - .55) * (.75 + .6 * gn(x / 21., y / 21., 60))
    low = 0.; a = .020; L = .9
    for k in range(9):
        if L < 2 * px: break
        low += a * gn(x / L, y / L, 70 + k); a *= .42; L *= .47
    z = max(z, 0.) + low * (.35 + min(r, 3.)) + .012
    if kind != 1:
        k = min(1., r / .5); e = ((f - (1.134 if kind == 0 else 1.095)) / 1.13)**2 + ((g - (.045 if kind == 0 else 0.) - .10 * f) / ((.05 if kind == 0 else .16) + .46 * min(max(f, 0.), 1.4)))**2 + k * (.30 * gn(x / .7, y / .7, 80) + .10 * gn(x / .16, y / .16, 81)) + .05 * gn(x / .03, y / .03, 82) + .024 * gn(x / .0085, y / .0085, 85) + .010 * gn(x / .0026, y / .0026, 86) + .005 * gn(x / .0009, y / .0009, 87); t = min(1., max(0., (e - 1.) / .35)); z = z * t*t*(3 - 2*t) * min(1., .15 + r / .3) + (e - 1.) * (.03 if e < 1.03 else .03 * .03 / (e - 1.)) + ((.00045 * gn(x / .006, y / .004, 83) + .00022 * gn(x / .0017, y / .0011, 84) + .00006 * gn(x / .0004, y / .0003, 88)) * min(1., max(0., e - 1.) * 25))
    else: z = z * min(1., max(.08, (r - .03) / 1.2)) + .0006 * gn(x / .011, y / .017, 83) + .00012 * gn(x / .0021, y / .004, 84)
    return z
RMIN, NR = .0015, 1500; DL = np.log(60. / RMIN) / (NR - 1)
@njit(cache=True, parallel=True, fastmath=True)
def _polar(a0, da, na, look, kind, pix):
    """Heights on rings: heading by log distance. A ray keeps its heading, so meeting the ground becomes a walk along one row."""
    H = np.empty((na, NR), np.float32)
    for i in prange(na):
        sa, ca = np.sin(a0 + i * da), np.cos(a0 + i * da)
        for j in range(NR): r = RMIN * np.exp(j * DL); H[i, j] = ground(r * sa, r * ca, max(r * pix, 1.5e-4), look, kind) - r*r / 12742.
    return H
@njit(cache=True, parallel=True, fastmath=True)
def _walk(D, H, a0, da, z0, kind):
    out = np.full(D.shape[0], 1e9); hc = np.empty(H.shape[0]); rr = RMIN * np.exp(np.arange(NR) * DL)
    for q in prange(D.shape[0]):
        ch = max((D[q, 0]**2 + D[q, 1]**2)**.5, 1e-6); m = D[q, 2] / ch
        if m > .32: continue
        az = np.arctan2(D[q, 0], D[q, 1]) - a0; az -= 6.283185307 * np.floor(az / 6.283185307); f = min(az / da, H.shape[0] - 1.001); i = int(f); f -= i; p = -1.
        for j in range(NR):
            g = H[i, j] * (1 - f) + H[i+1, j] * f; r = rr[j]; w = -r*r / 12742.; wet = kind != 1 and g < w; g = max(g, w) if kind != 1 else g; e = g - z0 - m * r
            if e >= 0:
                r0 = rr[j-1] if j > 0 else 0.; r = r0 + (r - r0) * (-p) / (e - p + 1e-12); out[q] = (-r if wet else r) / ch; break
            p = e
    return out
def hit(D, eye, look, kind, pix, zw=0.):
    """Distance along each ray to the ground (km; 1e9 = sky, negative = water)."""
    az = np.arctan2(D[:, 0], D[:, 1]); c = np.arctan2(np.sin(az).mean(), np.cos(az).mean()); e = (az - c + np.pi) % (2*np.pi) - np.pi; lo, hi = e.min() - 2*pix, e.max() + 2*pix; na = int(np.clip((hi - lo) / pix, 64, 3000)); da = (hi - lo) / (na - 1)
    return _walk(D, _polar(c + lo, da, na, look, kind, pix), c + lo, da, max(ground(0., 0., .001, look, kind), 0.) + eye, kind)
@njit(cache=True, parallel=True, fastmath=True)
def shade(D, S, look, kind, pix, irr, haze, pano, pel, rough, t):
    """Light of the hit points. irr[8 up, 24 around, 4]: light falling on a tilted face. pano: whole surroundings for the water's mirror."""
    out = np.zeros((D.shape[0], 7)); H, W = pano.shape[:2]
    for q in prange(D.shape[0]):
        s = abs(S[q])
        if s > 1e8: continue
        x, y = s*D[q, 0], s*D[q, 1]; T = np.exp(-s * .018)
        if S[q] < 0:
            for k in range(14):
                u = _h(q, k, 1); v = _h(q, k, 2); m = rough * (.45 + .55 * min(1., s / .5)) * (-2 * np.log(u + 1e-9))**.5; nx, ny = m * np.cos(6.2832*v), m * np.sin(6.2832*v)
                w = gn(x / .0045 + t*.4, y / .0021, 90) * .4 * rough / (1 + s * pix / .002); nx += w; ny += w; il = 1 / (1 + nx*nx + ny*ny)**.5; nx *= il; ny *= il; nz = il
                d = D[q, 0]*nx + D[q, 1]*ny + D[q, 2]*nz; rx, ry, rz = D[q, 0] - 2*d*nx, D[q, 1] - 2*d*ny, abs(D[q, 2] - 2*d*nz); F = .02 + .98 * (1 - min(1., abs(d)))**5
                az = np.arctan2(rx, ry) / 6.2831853; az -= np.floor(az); el = np.arcsin(min(1., rz)); fx = az * W; fy = (el - pel) / (1.5707963 - pel); fy = (max(fy, 0.)**.5) * (H - 1.001); i = int(fx) % W; j = min(int(fy), H - 2); a = fx - int(fx); b = fy - j; i1 = (i + 1) % W
                for c in range(7): out[q, c] += F / 14 * ((pano[j, i, c]*(1-a) + pano[j, i1, c]*a)*(1-b) + (pano[j+1, i, c]*(1-a) + pano[j+1, i1, c]*a)*b)
        else:
            e = max(1.5 * s * pix, 4e-4); z = ground(x, y, e, look, kind); gx = (ground(x + e, y, e, look, kind) - z) / e; gy = (ground(x, y + e, e, look, kind) - z) / e; il = 1 / (1 + gx*gx + gy*gy)**.5; nx, ny, nz = -gx*il, -gy*il, il
            up = min(nz, .9999) * 7; j = min(int(up), 6); b = up - j; az = np.arctan2(nx, ny) / 6.2831853; az = (az - np.floor(az)) * 24; i = int(az) % 24; a = az - int(az); i1 = (i + 1) % 24
            st = 1 - nz; rock = min(1., max(0., (st - .20 + .10 * gn(x / .2, y / .2, 91)) / .10)); r = (x*x + y*y)**.5; wood = min(1., max(0., (.33 + .10 * gn(x / 1.3, y / 1.3, 92) - z) / .08)) * min(1., max(0., (r - .9) / .8)) * min(1., max(0., (z - .008) / .02)) * (gn(x / .8, y / .8, 93) > -.32)
            tr = .5 + .5 * gn(x / .012, y / .012, 94) if s * pix < .01 else .5; alb = .86 * (1 - rock) + .10 * rock; alb = alb * (1 - wood) + wood * (.035 + .10 * tr)
            for c in range(7): out[q, c] = alb / 3.14159 * ((irr[j, i, c]*(1-a) + irr[j, i1, c]*a)*(1-b) + (irr[j+1, i, c]*(1-a) + irr[j+1, i1, c]*a)*b)
        for c in range(7): out[q, c] = out[q, c] * T + haze[c] * (1 - T)
    return out

def pano_dirs(W=1080, H=300, pel=-.02):
    az = (np.arange(W)) / W * 2 * np.pi; el = pel + (np.pi/2 - pel) * (np.arange(H) / (H - 1.001))**2; A, E = np.meshgrid(az, el); return np.stack([np.sin(A)*np.cos(E), np.cos(A)*np.cos(E), np.sin(E)], -1), el
def irradiance(pano, dirs, el):
    """Light on a face for 8 tilts (nz 0..1) and 24 headings, from the whole surroundings; the ground gives back what it gets."""
    dw = np.gradient(el) * np.cos(el) * 2*np.pi / pano.shape[1]; P = pano[::3, ::6]; d = dirs[::3, ::6]; w = np.repeat(dw[::3, None], P.shape[1], 1) * 18; out = np.zeros((8, 24, 7))
    for j in range(8):
        for i in range(24):
            nz = j / 7; a = i / 24 * 2*np.pi; n = np.array([np.sin(a)*(1-nz**2)**.5, np.cos(a)*(1-nz**2)**.5, nz]); out[j, i] = np.einsum('ij,ij,ijk->k', np.maximum(d @ n, 0), w, P)
    top = out[7, 0].copy(); return out + top * .75 * (.5 * (1 - np.arange(8) / 7))[:, None, None]

import light as L_
SKYBG = L_.star_colours(5200.)[0] * 1.3e-4                                        # starlight, dust light (XYZ + rods), cd/m^2
def extinct(I, dz, glow=None):
    """Air between us and the light: blue suffers most, near the horizon much. What the air takes out it hands back as the mean light around (`glow`)."""
    m = np.minimum(1 / (np.maximum(dz, 0) + .025 * np.exp(-11 * np.maximum(dz, 0))), 38)[..., None]; T = np.exp(-np.array([.13, .14, .27, .19, .12, .15, .23]) * m); return I * T if glow is None else I * T + glow * .85 * (1 - T)
def stars(shape, F, Rr, U, f, seed=7, bright=1., updown=True):
    """Point stars as light per pixel (linear, XYZ + rods): counts follow the real sky, N(<m) = 10^(3.7 + 0.51 (m - 6)) to m = 9.5; colours from temperature."""
    rng = np.random.default_rng(seed); n = int(10**(3.7 + .51 * 3.5)); m = 9.5 + np.log10(rng.random(n)) / .51; v = rng.normal(size=(n, 3)); gal = np.array([.6, .3, .74]); v -= gal * (v @ gal)[:, None] * .45 * (rng.random(n) < .55)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]
    z = v @ F; k = (z > .05) & ((v[:, 2] > 0) | (not updown)); v, m, z = v[k], m[k], z[k]; h, w = shape; x = w/2 + f * (v @ Rr) / z; y = h/2 - f * (v @ U) / z; k = (x > 1) & (x < w - 2) & (y > 1) & (y < h - 2); x, y, m, z, vz = x[k], y[k], m[k], z[k], v[k, 2]
    Y = 2.54e-6 * 10**(-.4 * m) * f**2 / z**3 * bright; T = np.exp(rng.normal(np.log(7200), .35, len(Y))); Tg = np.geomspace(2800, 20000, 24); cg = L_.star_colours(Tg); c = np.stack([np.interp(np.log(T), np.log(Tg), cg[:, k]) for k in range(7)], -1); I = np.zeros((h, w, 7)); L = extinct(Y[:, None] * c, vz) if updown else Y[:, None] * c; i, j = x.astype(int), y.astype(int); a, b = x - i, y - j
    for q, r, s in ((0, 0, (1-a)*(1-b)), (1, 0, a*(1-b)), (0, 1, (1-a)*b), (1, 1, a*b)): np.add.at(I, (j + r, i + q), L * s[:, None])
    return I
def trees(I, F, Rr, U, f, look, kind, irr, seed=3, n=130, ss=3):
    """Spruces on the near ground, drawn far to near as dark shapes with a little snow on them; I at full size."""
    rng = np.random.default_rng(seed); h, w = I.shape[:2]; T = []
    z0 = max(ground(0., 0., .001, look, kind), 0.) + .0017
    for _ in range(40 * n):
        if len(T) >= n: break
        a = look + rng.uniform(-1., 1.); r = .03 * 30**rng.random()**1.0; x, y = r*np.sin(a), r*np.cos(a); z = ground(x, y, .001, look, kind)
        if (kind != 1 and z < .0004) or gn(x / .07, y / .07, 95) < -.25: continue
        T.append((r, x, y, z, rng.uniform(.007, .019), rng.integers(1 << 30)))
    L = irr[2, 0] * .035 / np.pi; S = irr[7, 0] * .30 / np.pi
    for r, x, y, z, H, sd in sorted(T, reverse=True):
        v = np.array([x, y, z - z0]); d = v @ F
        if d <= 0: continue
        cx, cy = w/2 + f * (v @ Rr) / d, h/2 - f * (v @ U) / d; hp = f * H / d; g = np.random.default_rng(sd); W = hp * g.uniform(.10, .165)
        x0, x1, y0, y1 = int(cx - W - 3), int(cx + W + 4), int(cy - hp - 2), int(cy + 3)
        if x1 < 0 or x0 >= w or y1 < 0 or y0 >= h or hp < 3: continue
        x0, x1, y0, y1 = max(x0, 0), min(x1, w), max(y0, 0), min(y1, h); yy, xx = np.mgrid[y0*ss:y1*ss, x0*ss:x1*ss]; X = ((xx + .5) / ss - cx) / W; q = np.clip(((yy + .5) / ss - (cy - hp)) / hp, -.1, 1.02); side = (X > 0) * 1; N = int(26 + H * 1900); w1 = g.uniform(.45, 1.2, (2, N + 8)); w1[:, ::int(g.integers(5, 9))] *= .55; ph = g.uniform(0, 1, 2)
        lev = q * N + .9 * np.abs(X) * (1 + q) * -1.3 + ph[side]; ib = np.clip(np.floor(lev).astype(int), 0, N + 7); fr = lev - np.floor(lev); shape = np.clip(q, 0, 1)**.80 * (.93 + .07 * np.sin(q * 9 + sd % 7)) * np.where(q > .93, np.clip((1.0 - q) / .07, .15, 1), 1); half = shape * w1[side, ib] * (.50 + .50 * np.sqrt(fr)); fuzz = g.uniform(.86, 1.1, X.shape); k = (np.abs(X) < half * fuzz) & (q > 0) & (q < .97) | (np.abs(X) * W < (.003 + .011 * q) * hp) & (q > 0) & (q < 1); snow = k & (fr < .22) & (np.abs(X) > .25 * half) & (w1[side, ib] > .75); A = k.reshape(y1-y0, ss, x1-x0, ss).mean((1, 3))[..., None]; B = snow.reshape(y1-y0, ss, x1-x0, ss).mean((1, 3))[..., None]
        I[y0:y1, x0:x1] = I[y0:y1, x0:x1] * (1 - A) + (A - B) * L + B * S
    return I
