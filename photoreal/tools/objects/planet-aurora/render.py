"""Light of the aurora along camera rays over a round planet, from a footprint map and height tables. Three ways to get the same integral:
`sky` marches with empty-space skipping (reference and default), `sheets` in compare.py, and `radial` (one stored line integral per direction from the
magnetic zenith). Output is the seven receiver channels of light.py, linear. APPROXIMATE: the field direction is one value over a patch."""
import numpy as np, light as L
from numba import njit, prange
from foot import gn
H0 = 110.; HLO, HHI, NH = 78., 620., 256            # reference height; table range; heights are spaced evenly in log(h - 60)
def hgrid(): return 60 + np.exp(np.linspace(np.log(HLO - 60), np.log(HHI - 60), NH))
EN = 2.**np.linspace(-1, 5, 25)                     # keV

def tables(Tinf=1000.):
    """Colour tables [energy, height, 4] per mW/m^2 per km: arcs and rays without the red line; one shape for red; diffuse at 3 keV."""
    c = L.line_colours([l[0] for l in L.LINES]); air, T = L.earth_air(Tinf=Tinf); hs = hgrid(); fast = [0, 2, 3, 4, 5]; out = {}
    for kind in ('arc', 'ray', 'diffuse'):
        base = np.stack([L.ionise(E, air, T) for E in L.spectrum(1., kind)[0]]); tab = np.zeros((len(EN), NH, L.NC)); red = np.zeros(len(EN))
        for i, E0 in enumerate(EN):
            v, _ = L.emit_earth(L.spectrum(E0, kind)[1] @ base, air, T); red[i] = L.rayleighs(v[1]) * 1e-3
            for l in fast: tab[i] += np.interp(hs, L.Z, v[l] * 1e3 / 1e10 * 1e-3)[:, None] * c[l]             # kR per km x (cd/m^2 per kR)
            if kind == 'diffuse' and i == 10: rs = v[1]
        out[kind] = tab.astype(np.float32); out['r_' + kind] = red
    r = np.interp(hs, L.Z, rs / np.trapezoid(rs, L.Z)); out['red'] = (r[:, None] * c[1]).astype(np.float32)             # per kR of red
    g = np.zeros((NH, L.NC))
    for lam, kR, z, lo, hi in ((.5577, .25, 96., 4., 6.), (.6300, .06, 265., 30., 45.), (.5893, .05, 90., 4., 4.), (.68, .15, 87., 4., 4.), (.52, .07, 97., 5., 6.)):       # airglow (heights and strengths: planet-atmospheres.md)
        q = np.where(hs < z, np.exp(-((hs - z) / lo)**2), np.exp(-((hs - z) / hi)**2)); k = L.line_colours([lam])[0]; g += q[:, None] * k * kR / (.5 * np.pi**.5 * (lo + hi))
    out['glow'] = g.astype(np.float32); return out

class Patch:
    """Footprint levels around a place, fine inside coarse, with the blurred red map and the skip grid."""
    def __init__(s, make, t, levels, tab, tilt=.21, expose=(0.,), red_ages=(0, 6, 15, 30, 55, 90), rdx=4.):
        """make(nx, ny, x0, y0, dx, t, smooth) -> map; levels: (x0, y0, nx, ny, dx) finest first; tilt: equatorward km per km of height."""
        s.tilt, s.lv, s.tab = tilt, [], tab
        for x0, y0, nx, ny, dx in levels: s.lv.append((x0, y0, dx, np.mean([make(nx, ny, x0, y0, dx, t + e, False) for e in expose], 0).astype(np.float32)))
        x0, y0, nx, ny, dx = levels[-1]; x0, y0 = x0 + nx*dx/2 - 1650, y0 + ny*dx/2 - 1500; n, m = int(3300 / rdx), int(3000 / rdx); s.sm = [x0, y0, rdx, None]; w = np.exp(-np.array(red_ages) / 32.); w /= w.sum(); R = 0
        for a, q in zip(red_ages, w):                                                        # red keeps shining for about half a minute at 250 km: add up the past
            M = make(n, m, x0, y0, rdx, t - a, True); e = np.where(M[..., 0] > 0, M[..., 1] / np.maximum(M[..., 0], 1e-9), 1.); lE = np.log2(EN)
            R = R + q * (M[..., 0] * np.interp(e, lE, tab['r_arc']) + M[..., 2] * np.interp(-.3, lE, tab['r_ray']) + M[..., 3] * np.interp(1.6, lE, tab['r_diffuse']))
            if a == 0: D = M[..., 3]
        from scipy.ndimage import gaussian_filter as gf, distance_transform_cdt as cdt
        s.sm[3] = np.stack([D, gf(R, 2.2)], -1).astype(np.float32); s.skip = []
        for x0, y0, dx, M in s.lv:
            B = 8; n, m = M.shape[0] // B, M.shape[1] // B; k = (M[:n*B, :m*B, 0] + M[:n*B, :m*B, 2]).reshape(n, B, m, B).max((1, 3)) > .02; s.skip.append(cdt(~k, 'chessboard').astype(np.float32) * B * dx if k.any() else np.full((n, m), 1e4, np.float32))

@njit(cache=True, fastmath=True)
def _bil(M, fx, fy, c, out):
    i, j = int(fx), int(fy); a, b = fx - i, fy - j
    for k in range(c): out[k] = (M[j, i, k]*(1 - a) + M[j, i+1, k]*a)*(1 - b) + (M[j+1, i, k]*(1 - a) + M[j+1, i+1, k]*a)*b

@njit(cache=True, parallel=True, fastmath=True)
def _march(O, D, R, tilt, A, Sk, geo, sm, sgeo, Ta, Tr, Td, red, Tg, fine, t, seed, count):
    """O, D: ray starts and directions in the patch frame (x east, y pole, z up; centre at height 0 is the origin)."""
    NC = 7; out = np.zeros((O.shape[0], NC)); l0 = np.log(HLO - 60); l1 = (NH - 1) / (np.log(HHI - 60) - l0); nl = geo.shape[0]
    for q in prange(O.shape[0]):
        ox, oy, oz = O[q, 0], O[q, 1], O[q, 2] + R; dx, dy, dz = D[q]; b = ox*dx + oy*dy + oz*dz; cc = ox*ox + oy*oy + oz*oz; rt = R + HHI; disc = b*b - cc + rt*rt
        if disc <= 0: continue
        s1 = -b + disc**.5; s0 = max(0., -b - disc**.5); g = b*b - cc + R*R
        if g > 0 and -b - g**.5 > 0: s1 = min(s1, -b - g**.5)
        if s1 <= s0: continue
        m = np.zeros(4); acc = np.zeros(NC); g = b*b - cc + (R + HLO)**2
        # smooth light: diffuse, red, airglow
        s = s0
        while s < s1:
            x, y, z = ox + s*dx, oy + s*dy, oz + s*dz; r = (x*x + y*y + z*z)**.5; h = r - R; st = 6. if h > 150 else 2.2
            if h < HLO:                                                                       # below the light: jump to its floor
                if b + s < 0 and g < 0: st = max(st, .7 * (HLO - h))
                else: st = max(.5, min(1e4, (HLO - h) / max(abs(x*dx + y*dy + z*dz) / r, .02) * .8)) if (x*dx + y*dy + z*dz) > 0 or g < 0 else 3.
                s += st; continue
            sm_ = s + .5 * st; x, y, z = ox + sm_*dx, oy + sm_*dy, oz + sm_*dz; r = (x*x + y*y + z*z)**.5; h = r - R
            if HLO < h < HHI:
                fh = (np.log(h - 60) - l0) * l1; ih = int(fh); a = fh - ih; X = R * np.arctan2(x, z); Y = R * np.arctan2(y, (x*x + z*z)**.5) + (h - H0) * tilt; fx, fy = (X - sgeo[0]) / sgeo[2], (Y - sgeo[1]) / sgeo[2]
                w = 1 + .16 * gn(X / 34. + .25 * gn(X / 160., Y / 160., 7), Y / 210. + t / 900., 8) + .09 * gn(X / 90. - t / 1500., Y / 12., 9) if h < 130 else 1.
                for k in range(NC): acc[k] += st * w * (Tg[ih, k]*(1 - a) + Tg[ih+1, k]*a)
                if 0 <= fx < sm.shape[1] - 1 and 0 <= fy < sm.shape[0] - 1:
                    _bil(sm, fx, fy, 2, m)
                    for k in range(NC): acc[k] += st * (m[0] * (Td[ih, k]*(1 - a) + Td[ih+1, k]*a) + m[1] * (red[ih, k]*(1 - a) + red[ih+1, k]*a))
            s += st
        # thin light: arcs and rays, with skipping
        s = s0; reads = 0
        while s < s1:
            x, y, z = ox + s*dx, oy + s*dy, oz + s*dz; r = (x*x + y*y + z*z)**.5; h = r - R; up = (x*dx + y*dy + z*dz) / r
            if h < HLO or h > HHI - 5: s += max(.3, .8 * (HLO - h) / max(abs(up), .02)) if (h < HLO and up > 0) else 2.; continue
            X = R * np.arctan2(x, z); Y = R * np.arctan2(y, (x*x + z*z)**.5) + (h - H0) * tilt; hz = max((1 - up*up)**.5 + abs(up) * tilt, .02); hit = False
            for l in range(nl):
                nx, ny, of, os = int(geo[l, 3]), int(geo[l, 4]), int(geo[l, 5]), int(geo[l, 6]); fx, fy = (X - geo[l, 0]) / geo[l, 2], (Y - geo[l, 1]) / geo[l, 2]
                if 1 <= fx < nx - 2 and 1 <= fy < ny - 2:
                    hit = True; e = Sk[os + min(int(fy) >> 3, (ny >> 3) - 1) * (nx >> 3) + min(int(fx) >> 3, (nx >> 3) - 1)]; reads += 1; tex = geo[l, 2]
                    if e > 8 * tex: st = max((e - 8 * tex) / hz, .5 * tex); break
                    px = s * fine[0]; st = min(max(max(tex, px) * fine[1] / hz, .25 * tex), 2.2 if h < 135 else 6.); q_ = s + .5 * st; x, y, z = ox + q_*dx, oy + q_*dy, oz + q_*dz; r = (x*x + y*y + z*z)**.5; h = min(max(r - R, HLO), HHI - 5)          # light is read at the step's middle
                    X = R * np.arctan2(x, z); Y = R * np.arctan2(y, (x*x + z*z)**.5) + (h - H0) * tilt; fx, fy = min(max((X - geo[l, 0]) / geo[l, 2], 0.), nx - 2.), min(max((Y - geo[l, 1]) / geo[l, 2], 0.), ny - 2.); i, j = int(fx), int(fy); ca, cb = fx - i, fy - j; p0 = of + j * nx + i
                    for k in range(3): m[k] = (A[p0, k]*(1 - ca) + A[p0+1, k]*ca)*(1 - cb) + (A[p0+nx, k]*(1 - ca) + A[p0+nx+1, k]*ca)*cb
                    if m[0] + m[2] > 1e-3:
                        fh = (np.log(h - 60) - l0) * l1; ih = int(fh); a = fh - ih; e = min(max((m[1] / max(m[0], 1e-6) + 1) * 4, 0.), 23.99); ie = int(e); c = e - ie
                        for k in range(NC): acc[k] += st * (m[0] * ((Ta[ie, ih, k]*(1 - a) + Ta[ie, ih+1, k]*a)*(1 - c) + (Ta[ie+1, ih, k]*(1 - a) + Ta[ie+1, ih+1, k]*a)*c) + m[2] * (Tr[ih, k]*(1 - a) + Tr[ih+1, k]*a))
                    break
            if not hit: st = 8.
            s += st
        for k in range(NC): out[q, k] = acc[k]
        count[q] = reads
    return out

def sky(P, O, D, R=6371., t=0., pixel=6e-4, step=.7, counts=False):
    """Radiance along rays (km). step: march step in map texels (or pixels, if larger)."""
    D = np.ascontiguousarray(np.asarray(D, float).reshape(-1, 3)); O = np.ascontiguousarray(np.broadcast_to(np.asarray(O, float), D.shape)); T = P.tab; n = np.zeros(len(D)); g = []; o1 = o2 = 0
    for l, k in zip(P.lv, P.skip): g.append([l[0], l[1], l[2], l[3].shape[1], l[3].shape[0], o1, o2]); o1 += l[3].shape[0] * l[3].shape[1]; o2 += k.size
    A = np.concatenate([l[3].reshape(-1, 4) for l in P.lv]); Sk = np.concatenate([k.ravel() for k in P.skip])
    o = _march(O, D, float(R), P.tilt, A, Sk, np.array(g, float), P.sm[3], np.array(P.sm[:3], float), T['arc'], T['ray'][5], T['diffuse'][10], T['red'], T['glow'], np.array([pixel, step]), float(t), 1, n); return (o, n) if counts else o

def camera(w, h, fov, az, el, roll=0., ss=1):
    """Unit rays [h ss, w ss, 3], x east, y poleward, z up; az from poleward, clockwise."""
    f = .5 * w / np.tan(np.radians(fov) / 2); a, e = np.radians(az), np.radians(el); F = np.array([np.sin(a)*np.cos(e), np.cos(a)*np.cos(e), np.sin(e)]); Rr = np.array([np.cos(a), -np.sin(a), 0.]); U = np.cross(Rr, F)
    c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll)); Rr, U = c*Rr + s*U, c*U - s*Rr
    x = (np.arange(w * ss) + .5) / ss - w / 2; y = h / 2 - (np.arange(h * ss) + .5) / ss; X, Y = np.meshgrid(x, y); d = X[..., None]*Rr + Y[..., None]*U + f*F; return d / np.linalg.norm(d, axis=-1, keepdims=True), (F, Rr, U, f)
