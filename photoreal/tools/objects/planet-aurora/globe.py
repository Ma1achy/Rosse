"""Whole planets: ovals placed by following the body's own field lines, then drawn as a thin glowing shell over a dark globe.
Body frame, lengths in radii, z = spin axis. APPROXIMATE: strips of arcs laid along the oval; stretched outer fields through one number (`stretch`)."""
import sys, time, numpy as np, field as F, foot, light as L, wind as W
from numba import njit, prange
from foot import gn, _h
NZ = 120
def equirect(n):
    lat = np.pi/2 - (np.arange(n) + .5) / n * np.pi; lon = (np.arange(2*n) + .5) / (2*n) * 2*np.pi; o, a = np.meshgrid(lon, lat); return np.stack([np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)], -1)
def bil(A, lon, lat):
    n, m = A.shape[:2]; x = lon / (2*np.pi) * m - .5; y = (np.pi/2 - lat) / np.pi * n - .5; y = np.clip(y, 0, n - 1.001); i, j = np.floor(x).astype(int), y.astype(int); a, b = x - i, y - j; i0, i1 = i % m, (i + 1) % m; return (A[j, i0]*(1-a) + A[j, i1]*a)*(1-b) + (A[j+1, i0]*(1-a) + A[j+1, i1]*a)*b

def invariant(g, h, cr, h0, n=180, rmax=80.):
    """Map of asin(1/sqrt(reach)) in degrees: how far out each foot point's line goes. 0 = to infinity."""
    P = equirect(n).reshape(-1, 3) * (1 + h0); r = F.reach(P, g, h, cr, F.NOIMG, 1 + .9*h0, rmax, .05, 900) / (1 + h0); return np.degrees(np.arcsin(np.clip(r, 1, None)**-.5)).reshape(n, 2*n)

def oval_map(body, star, storm, seed, n=1500, h0=.017, colat=None, width=None, flux=20., energy=5., phase=None, t=0., noon=.12, inv=None, broad=1.):
    """Flux (mW/m^2) and log2(keV) on an equirect map. The oval lies where lines reach the given colatitude-equivalent."""
    g, h, cr, R = body['g'], body['h'], body.get('cr', F.NOCR), body['R']; P = equirect(n); lon, lat = np.arctan2(P[..., 1], P[..., 0]) % (2*np.pi), np.arcsin(P[..., 2]); V = bil(inv if inv is not None else invariant(g, h, cr, h0), lon, lat)
    d = F.dipole(g, h); ax = d / np.linalg.norm(d); off = F.offset(g, h) if g.shape[0] > 2 else np.zeros(3); Q = P - off; Q /= np.linalg.norm(Q, axis=-1, keepdims=True); m = Q @ ax; tail = -star + ax * (star @ ax); tail /= max(np.linalg.norm(tail), 1e-6); e2 = np.cross(ax, tail); mlt = np.arctan2(Q @ e2, Q @ tail)      # 0 = midnight
    y = (V - colat) * -np.pi / 180 * R / (.45 + .55 * np.cos(mlt / 2)**2); x = mlt * np.sin(np.radians(colat)) * R; o = np.sign(m)
    if phase is None: phase = storm
    out = np.zeros((*V.shape, 2)); 
    for s_ in (1, -1):
        dx = max(1.5, R * np.sin(np.radians(colat)) * 2*np.pi / 9000); nx = int(2*np.pi * np.sin(np.radians(colat)) * R / dx); H = width * R * np.pi / 180; ny = int(3.2 * H / dx); x0, y0 = -nx*dx/2, -1.3 * H; A = foot.storm_arcs(phase, seed + (s_ < 0) * 50, 0., 4); k = H / 330.; A[:, 0] *= k; A[:, 1] *= max(k, .6) * broad; A[:, 5] *= k; A[:, 4] *= k; A[:, 12] = .16 * H * np.linspace(.7, 1.3, len(A)); A[:, 13] = .15 * nx * dx / 2 * np.array([1., .8, .6, .5]); A[:, 7] *= .5; A[1:, 2] *= .7; A[:, 1] *= np.array([1.6, 1.1, 1.8, 1.2])
        M = np.zeros((ny, nx, 4), np.float32); [foot.lay(M, foot.back(nx, ny, x0, y0, dx, a, t), a, t, dx, 0) for a in A]; f = M[..., 0] + M[..., 2]
        # a wide even band under the arcs, patches toward morning
        X = np.broadcast_to(mlt, V.shape); band = np.exp(-(y / (.55 * H))**2)
        fx, fy = (x - x0) / dx, (y - y0) / dx; ok = (o == s_) & (fx > 0) & (fx < nx - 1.01) & (fy > 0) & (fy < ny - 1.01); i, j = fx[ok].astype(int), fy[ok].astype(int); a, b = fx[ok] - i, fy[ok] - j; v = (f[j, i]*(1-a) + f[j, i+1]*a)*(1-b) + (f[j+1, i]*(1-a) + f[j+1, i+1]*a)*b
        night = noon + (1 - noon) * (.5 + .5 * np.cos(X - .15))**1.3; out[..., 0][ok] += v * night[ok] * flux / 30.; out[..., 0] += (o == s_) * band * night * flux * .075 * (1 + .6 * gn_many(X * 2.2 + 7, y / (.5 * H), seed + 9))
    out[..., 1] = np.log2(energy) + .25 * np.log2(np.maximum(out[..., 0] / flux, .15)); return out, mlt, V

@njit(cache=True, parallel=True)
def gn_many(x, y, s):
    a, b = x.ravel(), y.ravel(); o = np.empty(a.size)
    for i in prange(a.size): o[i] = gn(a[i], b[i], s) + .5 * gn(2.3*a[i], 2.3*b[i], s + 1) + .3 * gn(6*a[i], 6*b[i], s + 2)
    return o.reshape(x.shape)
def spot_at(P, c, R, along, across, dirv=None):
    """Soft spot (km) around a foot point c."""
    d = P @ c; ang = np.arccos(np.clip(d, -1, 1)) * R; return np.exp(-(ang / along)**2)
def moon_feet(body, r_moon, lon_moon, h0, tail_deg=120, step=.5):
    """Foot points north and south of a moon's field line, and of the places it has just passed (its glowing trail). Lines traced from the moon down."""
    out = {1: [], -1: []}; g, h = body['g'], body['h']
    for a in np.arange(0, tail_deg, step):
        l = lon_moon + np.radians(a); p = r_moon * np.array([np.cos(l), np.sin(l), 0.])
        for s in (1, -1):
            k, x, y, z, _ = F.trace(*p, g, h, F.NOCR, F.NOIMG, float(s), 1 + h0, 60., .01, 4000, np.zeros((0, 3))); q = np.array([x, y, z]); out[1 if q[2] > 0 else -1].append(q / np.linalg.norm(q))
    return {k: np.array(v) for k, v in out.items()}

# --------------------------------------------------------------- receivers and air of other worlds
def giant_tables(uv=False, peak=250., scale=(55., 170.), nE=25):
    """[energy, height, 7]: hydrogen air per mW/m^2 per km. Visible: H-alpha, H-beta and the blue H2 continuum. Ultraviolet: false colour (blue 115-138, green 138-155, red 155-170 nm);
    methane above hard electrons takes the short waves, so colour tells energy. Strengths: 10 kR of H2 bands per mW/m^2; visible about a tenth (PRIOR)."""
    z = np.linspace(peak - 3*scale[0], peak + 6*scale[1], NZ); out = np.zeros((nE, NZ, 7))
    for i in range(nE):
        E = 2.**(-1 + i * .25); pk = peak - 60 * np.log2(E / 10) * .35; q = np.where(z < pk, np.exp(-((z - pk) / scale[0])**2), np.exp(-(z - pk) / scale[1] + .0) * (1 - .35 * np.exp(-(z - pk) / 40.))); q /= np.trapezoid(q, z)
        if uv: a = np.exp(-(E / 45.)**1.2); c = np.zeros(7); c[4:] = np.array([2.6, 3.6, 5.5 * a + 1.2 * a]) ; c[:4] = c[5]; c *= 1e-3
        else: c = 1.1 * L.line_colours([.6563])[0] + .16 * L.line_colours([.4861])[0] + sum(.016 * L.line_colours([l])[0] for l in (.41, .43, .45, .47, .49)) + sum(.06 * L.line_colours([l])[0] for l in (.60, .615, .63))
        out[i] = q[:, None] * c
    return z, out.astype(np.float32)
def earth_tables():
    import render as R
    T = R.tables(); hs = R.hgrid(); z = np.linspace(80, 480, NZ); f = lambda A: np.stack([np.interp(z, hs, A[:, k]) for k in range(7)], -1); return z, np.stack([f(T['arc'][i]) + T['r_arc'][i] * f(T['red']) for i in range(25)]).astype(np.float32), f(T['glow'])
def mars_tables():
    """Carbon dioxide air: green 557.7, red 630 (weak), CO2+ and CO blue-violet; peak near 130 km. Green 0.2 kR per mW/m^2 (OURS, below Earth's: no N2 pathway)."""
    z = np.linspace(90, 300, NZ); q = np.where(z < 130, np.exp(-((z - 130) / 9)**2), np.exp(-(z - 130) / 18)); q /= np.trapezoid(q, z); c = .30 * L.line_colours([.5577])[0] + .05 * L.line_colours([.63])[0] + .10 * L.line_colours([.42])[0] + .05 * L.line_colours([.38])[0]; return z, np.repeat((q[:, None] * c)[None], 25, 0).astype(np.float32)

@njit(cache=True, parallel=True, fastmath=True)
def _shell(D, o, R, M, zt, T, G, ax, off):
    """Light of the glowing layer along rays. The map is at the foot; samples follow the dipole direction down to it."""
    n = M.shape[0]; out = np.zeros((D.shape[0], 7)); h0, h1 = zt[0] / R, zt[-1] / R; dz = zt[1] - zt[0]; hr = 110. / R if R < 7000 else zt[0] / R + .3 * (h1 - h0)
    for q in prange(D.shape[0]):
        dx, dy, dz_ = D[q]; b = o[0]*dx + o[1]*dy + o[2]*dz_; c = o[0]**2 + o[1]**2 + o[2]**2; disc = b*b - c + (1 + h1)**2
        if disc <= 0: continue
        s0, s1 = -b - disc**.5, -b + disc**.5; g = b*b - c + (1 + h0)**2; s2, s3 = 1e9, 1e9
        if g > 0: s2, s3 = -b - g**.5, -b + g**.5
        solid = b*b - c + 1 > 0 and b < 0; top = s1 if not solid else -1.
        for part in range(2):
            a, e = (max(s0, 0.), min(s2, s1)) if part == 0 else (s3, top)
            if e <= a or (part == 1 and g <= 0): continue
            N = int(min(90., max(14., (e - a) / (h1 - h0) * 22))); ds = (e - a) / N
            for k in range(N):
                s = a + (k + .5) * ds; x, y, z = o[0] + s*dx, o[1] + s*dy, o[2] + s*dz_; r = (x*x + y*y + z*z)**.5; h = r - 1; u, v, w = x - off[0], y - off[1], z - off[2]; ir = 1 / (u*u + v*v + w*w)**.5; m = 3 * (u*ax[0] + v*ax[1] + w*ax[2]) * ir * ir; bx, by, bz = m*u - ax[0], m*v - ax[1], m*w - ax[2]; br = (bx*x + by*y + bz*z) / r
                if abs(br) > .25: t = (h - hr) / br; x -= t*bx; y -= t*by; z -= t*bz
                r2 = (x*x + y*y + z*z)**.5; lo = np.arctan2(y, x) * .15915494; lo -= np.floor(lo); fx = lo * 2*n - .5; fy = (.5 - np.arcsin(z / r2) / np.pi) * n - .5; fy = min(max(fy, 0.), n - 1.001); i = int(np.floor(fx)); j = int(fy); p, f = fx - i, fy - j; i0 = i % (2*n); i1 = (i + 1) % (2*n)
                F0 = (M[j, i0, 0]*(1-p) + M[j, i1, 0]*p)*(1-f) + (M[j+1, i0, 0]*(1-p) + M[j+1, i1, 0]*p)*f; lE = (M[j, i0, 1]*(1-p) + M[j, i1, 1]*p)*(1-f) + (M[j+1, i0, 1]*(1-p) + M[j+1, i1, 1]*p)*f; H = min(max((h * R - zt[0]) / dz, 0.), NZ - 1.001); l = int(H); H -= l; e_ = min(max((lE + 1) * 4, 0.), 23.99); ie = int(e_); e_ -= ie
                for c_ in range(7): out[q, c_] += ds * R * (F0 * ((T[ie, l, c_]*(1-H) + T[ie, l+1, c_]*H)*(1-e_) + (T[ie+1, l, c_]*(1-H) + T[ie+1, l+1, c_]*H)*e_) + G[l, c_]*(1-H) + G[l+1, c_]*H)
    return out
@njit(cache=True, parallel=True, fastmath=True)
def tone(P, px, kind, seed):
    """Reflectance by kind: 0 cloudy ocean world, 1 banded giant, 2 dusty desert, 3 smooth ice giant."""
    out = np.empty(P.shape[0])
    for q in prange(P.shape[0]):
        x, y, z = P[q]; n3 = lambda f, s: (gn(x*f + 9.1, y*f + z*f*.6, s) + gn(y*f + 3.7, z*f - x*f*.6, s + 1) + gn(z*f - 5.3, x*f + y*f*.6, s + 2)) * .75
        if kind == 1:
            la = np.arcsin(z) + .02 * n3(5., seed) + .006 * n3(22., seed + 3); v = .45 + .13 * np.sin(la * 17) + .08 * np.sin(la * 41 + 1) + .05 * n3(9., seed + 5); out[q] = v; continue
        if kind == 3: out[q] = .5 + .03 * np.sin(np.arcsin(z) * 9); continue
        wx, wy, wz = .22 * n3(2.3, seed + 7), .22 * n3(2.9, seed + 10), .12 * n3(2.1, seed + 13); x += wx; y += wy; z += wz; v = 0.; a = 1.; f = 2.6
        for k in range(10):
            if 1 / f < 2 * px: break
            v += a * n3(f, seed + 20 + 3*k); a *= .58; f *= 2.13
        out[q] = min(1., max(0., .45 + .85 * v))**1.5 * .65 + .05 if kind == 0 else .16 + .07 * v
    return out
LUX = np.array([[-90, 6e-4], [-18, 6e-4], [-15, 1.5e-3], [-12, 8e-3], [-9, .12], [-6, 3.4], [-3, 60], [0, 500], [5, 5000], [15, 2.3e4], [30, 5.5e4], [90, 1.2e5]])
def view(body, star, M, tabs, cam, look, fov, w, h, up=(0, 0, 1.), kind=0, air=True, sunscale=1., tint=(1, 1, 1), seed=5, dayside=None, startemp=5772.):
    """Linear seven-channel picture. cam: position in radii. star: unit vector to the star. dayside: replaces the sunlit table with a given radiance (for ultraviolet)."""
    import scene as G
    cam = np.array(cam, float); f = .5 * w / np.tan(np.radians(fov) / 2); fw = np.array(look, float) - cam; fw /= np.linalg.norm(fw); rt = np.cross(fw, up); rt /= np.linalg.norm(rt); U = np.cross(rt, fw); SS = 2; wd, hh = w*SS, h*SS; x, y = np.meshgrid((np.arange(wd) + .5) / SS - w/2, h/2 - (np.arange(hh) + .5) / SS); D = (x[..., None]*rt + y[..., None]*U + f*fw).reshape(-1, 3); D /= np.linalg.norm(D, axis=1)[:, None]
    zt, T, Gl = tabs if len(tabs) == 3 else (*tabs, np.zeros((NZ, 7), np.float32)); g, hg = body['g'], body['h']; d = F.dipole(g, hg); nd = np.linalg.norm(d); ax = d / nd if nd else np.zeros(3); off = F.offset(g, hg) if g.shape[0] > 2 and nd else np.zeros(3)
    I = _shell(D, cam, body['R'], M.astype(np.float32), zt, T, Gl.astype(np.float32), ax, off); b = D @ cam; q = b*b - cam @ cam + 1; k = np.flatnonzero((q > 0) & (b < 0)); s = -b[k] - np.sqrt(q[k]); P = cam + s[:, None] * D[k]; mu = np.maximum(-(P * D[k]).sum(1), .02)
    sw = L.star_colours(min(startemp, 6200.))[0] * np.array([*tint, tint[1], *tint]); el = np.degrees(np.arcsin(np.clip(P @ star, -1, 1))); refl = tone(P, float(np.median(s)) / f, kind, seed)
    from scipy.ndimage import gaussian_filter as gf
    down = 0
    if dayside is None:
        lat = np.arcsin(P[:, 2]); lon = np.arctan2(P[:, 1], P[:, 0]) % (2*np.pi); m = M[::6, ::6, 0]; m = gf(m, (250 / body['R'] * m.shape[0] / np.pi / 1.4, 250 / body['R'] * m.shape[0] / np.pi / 1.0), mode=('nearest', 'wrap')); down = bil(m, lon, lat)[:, None] * T[12].sum(0) * (zt[1] - zt[0]) * np.pi * (1. if air else .5)
        E = np.exp(np.interp(el, LUX[:, 0], np.log(LUX[:, 1]))) if air else np.maximum(np.sin(np.radians(el)), 0) * 1.3e5 + 3e-4; tw = np.clip((el + 14) / 14, 0, 1)[:, None]; col = sw * np.array([.85, .9, 1.6, 1.6, .65, .9, 1.7])**(1 - np.clip(tw, .25, 1)) ; E = E[:, None] * sunscale * col + 3e-4
        T_ = np.exp(-(.14 if air else 0) / mu)[:, None]; J = (E + down) / np.pi; I[k] += J * refl[:, None] * T_ + J * .45 * (1 - T_)
    else: I[k] += dayside * (np.maximum(np.sin(np.radians(el)), 0)**.8 * (.25 + .75 * mu**.5) * (.5 + refl))[:, None]
    n = np.flatnonzero(~((q > 0) & (b < 0))); S = D[n] * (-b[n])[:, None] + cam; per = np.linalg.norm(S, axis=1) - 1; hs = 8. / body['R'] if air is True else (air or 1e-9); near = (per < 10*hs) & (b[n] < 0)
    if air and dayside is None: e = np.degrees(np.arcsin(np.clip((S / (per + 1)[:, None]) @ star, -1, 1))); E = np.exp(np.interp(e + 2, LUX[:, 0], np.log(LUX[:, 1]))) * sunscale; I[n[near]] += (E[:, None] / np.pi * .4 * (1 - np.exp(-6 * np.exp(-per / hs)))[:, None] * sw * np.array([.6, .8, 1.9, 1.9, .5, .85, 2.0]))[near]
    I = I.reshape(h, SS, w, SS, 7).mean((1, 3)); c = np.ones(len(D)); c[k] = 0; c[n[near]] *= np.exp(-6 * np.exp(-per / hs))[near] if air else 1; c = c.reshape(h, SS, w, SS).mean((1, 3))[..., None]; return I + (G.stars((h, w), fw, rt, U, f, 11, updown=False) + G.SKYBG * .8) * c
