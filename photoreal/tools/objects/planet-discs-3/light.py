"""Light through the grids of disc.py. Starlight scattered once is exact on the grid; light scattered many times is a Monte Carlo table on a coarse
copy (../discs-systems/transfer.py); warm dust in closed form. New here: the solved jet of ../jets-2 as the one source of line light, the fine
wedge, and a planet's own small disc that is lit by planet and star and throws a shadow.
Linear light; unit: surface brightness of a 5772 K black body in the same band."""
import math, os, sys, time, glob
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__))
for _f in glob.glob(os.path.join(HERE, '__pycache__', 'light.*.nb[ic]')):                # Numba does not see changes in an imported module
    try:
        if os.path.getmtime(_f) < max(os.path.getmtime(os.path.join(HERE, a)) for a in ('disc.py', 'light.py')): os.remove(_f)
    except FileNotFoundError: pass                                                         # another run removed it first
from disc import *
from disc import front as D_front
import dust
from core import AU, C, RSUN
from transfer import planck, scatter_mc
AUCM = AU * 100; HK = 4.799243e-11
EYE = (0.66, 0.55, 0.45); NIR = (2.2, 1.65, 1.22); JW = (4.44, 3.0, 2.0); MIR = (21.0, 12.8, 7.7)
CACHE = os.path.join(HERE, 'cache')


def optics(um): return np.array([dust.small(um), dust.sizes(float(um), 6.0, 0.4)])                   # rows: small, few-micron; k_abs, k_sca, g


@njit(cache=True, inline='always')
def hg(mu, g): d = 1 + g * g - 2 * g * mu; return 0.0795774715 * (1 - g * g) / (d * math.sqrt(d))


@njit(cache=True, fastmath=True)
def bnu(cst, nu3, t): x = cst / t; return 0.0 if x > 80 else nu3 / (math.exp(x) - 1)


# ---- the jet ---------------------------------------------------------------------------------------------------------------------------------
def jet(lum=3e-4, unit=10.0, name='jet', fade=True, near=80.0, throat=0.35):
    """Two solved sides of ../jets-2 joined at the star: rho(line light) [x along the axis][y][z][3] per au, for `lum` Lsun in lines inside 300 au.
    Lines: H-alpha, [S II] with [O I], [O III]. `throat`: the column is narrower near the star than the solver can hold; the picture is squeezed there, light kept."""
    out = []
    for s in (1, 0):
        z = np.load(os.path.join(CACHE, f'{name}-{s}.npz')); a, b, c = z['light'].astype(np.float32) * float(z['scale'])
        L = np.stack([.05 * a + .22 * b + .10 * c, .01 * a + .06 * b + .30 * c, .09 * a + .01 * b], -1).transpose(2, 1, 0, 3)     # shares of yso lines(): scenes.py of jets-2
        out.append(L[::-1] if s else L)
    v = np.concatenate(out); dx = float(z['dx']) * unit; nx, ny, nz = v.shape[:3]; y, w = (np.abs(np.arange(ny) + .5 - ny / 2) / (ny / 2), np.abs(np.arange(nz) + .5 - nz / 2) / (nz / 2))
    f = np.clip((1 - np.sqrt(y[:, None]**2 + w[None]**2)) / .4, 0, 1); f = f * f * (3 - 2 * f); e = np.clip((1 - np.abs(np.arange(nx) + .5 - nx / 2) / (nx / 2)) / .25, 0, 1); v = v * f[None, :, :, None] * (e * e * (3 - 2 * e))[:, None, None, None]
    ins = np.abs(np.arange(nx) + .5 - nx / 2) * dx < 300; tot = v[ins].sum() * dx**3
    return np.ascontiguousarray((v * (lum * 5.2e-4 / tot)).astype(np.float32)), np.array([dx, near, throat, 1.0])


NOJET = (np.zeros((2, 2, 2, 3), np.float32), np.array([1.0, 1.0, 1.0, 0.0]))


@njit(cache=True, fastmath=True)
def jet_at(V, q, x, y, z, out):
    """Line light at a point (axis z). Returns the smallest useful step there (large when outside)."""
    out[:] = 0.0; dx = q[0]; nx, ny, nz = V.shape[:3]; e = math.exp(-abs(z) / q[1]); s = 1 - (1 - q[2]) * e; a = z / dx + nx / 2 - 0.5; b = x / (dx * s) + ny / 2 - 0.5; c = y / (dx * s) + nz / 2 - 0.5
    if a < 0 or a >= nx - 1: return 1e9
    if b < 0 or c < 0 or b >= ny - 1 or c >= nz - 1: return max(math.sqrt(x*x + y*y) - 0.5 * ny * dx * s, dx * s)
    i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k; f = 1 / (s * s)
    if abs(z) < 3: f *= abs(z) / 3
    for n in range(3):
        out[n] = f * ((1-a) * ((1-b) * ((1-c) * V[i, j, k, n] + c * V[i, j, k+1, n]) + b * ((1-c) * V[i, j+1, k, n] + c * V[i, j+1, k+1, n]))
                      + a * ((1-b) * ((1-c) * V[i+1, j, k, n] + c * V[i+1, j, k+1, n]) + b * ((1-c) * V[i+1, j+1, k, n] + c * V[i+1, j+1, k+1, n])))
    return max(0.7 * dx * s, 0.4 * (math.sqrt(x*x + y*y) - 25.0))


# Which band sees which line: rows are the three picture channels, columns H-alpha, [S II], [O III]. The eye: line colours of jets-2/develop.py.
EYELINES = np.array([[1., 1., .10], [.035, .09, 1.], [.16, .02, .62]])
FILTERS = np.array([[.15, 1.25, 0.], [.8, 0., .25], [.22, 0., 1.3]])                  # [S II] red, H-alpha green, [O III] blue
IRLINES = np.array([[.10, .5, 0.], [.0, 1.2, 0.], [.4, .3, 0.]])                       # H2 2.12, [Fe II] 1.64, Pa-beta 1.28, from the same shocked gas (PRIOR)
MIDLINES = np.array([[0., .02, 0.], [.05, .15, 0.], [0., .02, 0.]]) * 0.02              # [Ne II] 12.8 um (PRIOR)


# ---- a planet's own disc ---------------------------------------------------------------------------------------------------------------------
@njit(cache=True, fastmath=True)
def own_disc(px, py, pz, R):
    """Small grains (g/cm2 per au) of the disc round a planet, at an offset from it. R: its outer radius. Two arms that open, a flared body."""
    rp = math.sqrt(px*px + py*py) / R
    if rp > 2.4 or abs(pz) > 0.8 * R: return 0.0
    f = math.atan2(py, px); hp = R * 0.075 * (rp + 0.04)**1.25 + 0.0015; arm = 0.5 + 0.5 * math.cos(2 * (f + 3.2 * math.log(rp + 0.08)))
    n = gnoise(rp * 9, f * 0.95493 * 2 + 4 * math.log(rp + 0.1), pz / hp * 0.4, 12, 91)
    return 1.1e-3 / R * math.exp(-(rp / 0.72)**2.5) / (rp + 0.10) * max(0.16 + 1.6 * arm**4 + 0.8 * n, 0.02) * math.exp(-0.5 * (pz / hp)**2)


@njit(cache=True, parallel=True, fastmath=True)
def march(G, r0, dl, W, w0, P, J, jdl, opt, cst, nu3, white, star, KV, TT, PL, JV, jq, JM, wind, pos, fwd, right, up, fov, w, h, q, fine, seed, pix, thermal, bub):
    """One jittered ray per pixel -> colour, clear share. PL rows: x y z soft, light x3, own-disc radius. wind: hollow cone amplitude per band."""
    out = np.zeros((h, w, 3), np.float32); clear = np.ones((h, w, 3), np.float32); steps = np.zeros(h)
    nr = G.shape[0]; rmax = r0 * math.exp(dl * nr) * 0.999; useW = W.shape[0] > 2
    for jy in prange(h):
        np.random.seed(seed * 7919 + jy); g = np.empty(4); js = np.empty(12); gl = np.empty(3); lj = np.empty(3); T = np.empty(3); c = np.empty(3); dt = np.empty(3)
        for ix in range(w):
            u = (ix + np.random.random() - w / 2) / w * 2 * fov; v = -(jy + np.random.random() - h / 2) / w * 2 * fov
            dx, dy, dz = fwd[0] + u*right[0] + v*up[0], fwd[1] + u*right[1] + v*up[1], fwd[2] + u*right[2] + v*up[2]; n = 1 / math.sqrt(dx*dx + dy*dy + dz*dz); dx *= n; dy *= n; dz *= n
            b = pos[0]*dx + pos[1]*dy + pos[2]*dz; d = b*b - (pos[0]**2 + pos[1]**2 + pos[2]**2 - rmax * rmax)
            if d <= 0: continue
            s = math.sqrt(d); t = max(-b - s, 0.0); end = -b + s
            if end <= 0: continue
            T[:] = 1.0; c[:] = 0.0; first = True; ns = 0; grow = 1.0; nj = 1e9; wj = 0.0
            while t < end and ns < 9000:
                ns += 1; x, y, z = pos[0] + t*dx, pos[1] + t*dy, pos[2] + t*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6; al = abs(z) / r
                step = (min(dl, 2.2 * w0[1] + 0.0015) if wj > 0.5 else dl) * (1.0 if al < 0.55 and r < P[RD] * 3 else 2.2); ds = q * grow * step * max(r, 0.7 * r0)
                if t < 80: ds = min(ds, 0.02 + 0.022 * t)
                if jq[3] > 0:
                    a = jet_at(JV, jq, x, y, z, lj); ds = min(ds, max(a, 0.3 * jq[0] * jq[2]))
                for k in range(PL.shape[0]):
                    if PL[k, 7] > 0: a = math.sqrt((x - PL[k, 0])**2 + (y - PL[k, 1])**2 + (z - PL[k, 2])**2); ds = min(ds, max(0.022 * PL[k, 7], 0.4 * (a - 2.2 * PL[k, 7]), 0.0004 * t))
                if first: t += ds * np.random.random(); first = False; continue
                tm = t + ds * np.random.random(); x, y, z = pos[0] + tm*dx, pos[1] + tm*dy, pos[2] + tm*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6; R = math.sqrt(x*x + y*y) + 1e-9
                if r < r0: t += ds; continue
                lat = math.asin(max(min(z / r, 1.0), -1.0)); phi = math.atan2(y, x)
                if phi < 0: phi += 6.283185307179586
                read(G, r0, dl, r, lat, phi, g, 4); wj = read_wedge(W, w0, r, lat, phi, g) if useW else 0.0; a, m = g[0], g[1]; sh = 0.0; own = 0.0
                for k in range(PL.shape[0]):
                    if PL[k, 7] > 0:
                        px, py, pz = x - PL[k, 0], y - PL[k, 1], z - PL[k, 2]; o = own_disc(px, py, pz, PL[k, 7]); own += o
                        D = math.sqrt(PL[k, 0]**2 + PL[k, 1]**2); ux, uy = PL[k, 0] / D, PL[k, 1] / D; al = px * ux + py * uy; pe = abs(-px * uy + py * ux)       # its shadow, away from the star
                        if al > -2.2 * PL[k, 7] and al < 25 * PL[k, 7] and pe < 1.6 * PL[k, 7] and abs(pz) < 0.6 * PL[k, 7]:
                            lo = -1.6 * PL[k, 7]; hi = min(al, 1.6 * PL[k, 7]); e = (hi - lo) / 9
                            for i in range(9): bb = lo + (i + 0.5) * e - al; sh += e * own_disc(px + bb * ux, py + bb * uy, pz, PL[k, 7])
                a += own; gl[:] = 0.0
                if jq[3] > 0:
                    jet_at(JV, jq, x, y, z, lj)
                    for i in range(3): gl[i] = JM[i, 0] * lj[0] + JM[i, 1] * lj[1] + JM[i, 2] * lj[2]
                if wind[0] + wind[1] + wind[2] > 0 and abs(z) > 4 and r < 2600:                            # wide, slow, hollow, uneven
                    e = (R / (abs(z) + 22.0) - 0.62) / 0.13
                    if abs(e) < 3:
                        o = math.exp(-0.5 * e * e + 2.0 * fbm(phi * 1.4, math.log(r) * 2.6, e * 0.8, 0, 4, 720)) / (1 + (r / 170)**2.4) * math.exp(-(r / 1150)**3)
                        for i in range(3): gl[i] += wind[i] * o
                if fine and a + m > 0 and wj > 0 and tm * pix < 1.2 * r * w0[1] and R < P[RD] * 2:              # lumps finer than the wedge, near the eye
                    H = P[H100] * (r / 100)**P[FLARE] / 100; ze = abs(z) / (H * r)
                    if ze > 1 and ze < 7:
                        n = puffs(math.log(R), phi, ze + (40.0 if z > 0 else 0.0), H * P[BSIZE], P[TIME], 4, 4 + fine, int(P[SEED])); k = math.exp(min(max(1.4 * P[BILLOW] * ze * n, -1.6), 1.6)); a *= k; m *= k
                kt = (a * (opt[2, 0, 0] + opt[2, 0, 1]) + m * (opt[2, 1, 0] + opt[2, 1, 1])) * ds
                if kt > 0.35 and grow > 1.01: grow = 1.0; continue                                             # stepped into a cloud too fast: go back and walk
                t += ds
                if kt < (1e-9 if thermal else 3e-8) and gl[0] + gl[1] + gl[2] == 0: grow = min(grow * 1.3, 5.0); continue
                read(J, r0, jdl, r, lat, phi, js, 12); mu = -(x*dx + y*dy + z*dz) / r; er = mu; et = -((x*dx + y*dy) * z / (R * r) - R / r * dz); ef = -(x*dy - y*dx) / R
                if thermal:
                    tv = KV[0] * (g[2] + sh) + KV[1] * g[3]; rt = r**-0.41; tk = ((TT[0] * r**-0.42)**4 * math.exp(-min(tv * 0.6, 60.0)) + (TT[1] * rt)**4 * (0.55 + 0.45 * math.exp(-min(tv * 0.02, 50.0))) + TT[2]**4)**0.25
                for b_ in range(3):
                    ks, km = a * opt[b_, 0, 1], m * opt[b_, 1, 1]; kt = ks + km + a * opt[b_, 0, 0] + m * opt[b_, 1, 0]; em = gl[b_]
                    if kt > 0:
                        l = star[b_] / (r * r) * math.exp(-min((g[2] + sh) * (opt[b_, 0, 0] + opt[b_, 0, 1]) + g[3] * (opt[b_, 1, 0] + opt[b_, 1, 1]), 80.0)); em += l * 12.566371 * (ks * hg(mu, opt[b_, 0, 2]) + km * hg(mu, opt[b_, 1, 2]))
                        f = math.sqrt(js[4*b_+1]**2 + js[4*b_+2]**2 + js[4*b_+3]**2) + 1e-30; an = min(f, 0.95); ca = (er * js[4*b_+1] + et * js[4*b_+2] + ef * js[4*b_+3]) / f
                        em += star[b_] * math.exp(js[4*b_]) * 157.91367 * (ks * hg(ca, opt[b_, 0, 2] * an) + km * hg(ca, opt[b_, 1, 2] * an))
                        for k in range(PL.shape[0]):
                            px, py, pz = x - PL[k, 0], y - PL[k, 1], z - PL[k, 2]; d2 = px*px + py*py + pz*pz + PL[k, 3]**2
                            if d2 < 900:
                                e = 0.0
                                if PL[k, 7] > 0: rr = math.sqrt(px*px + py*py) / PL[k, 7] + 1e-6; e = 1.1e-3 * 0.5 * math.log(1 + min(rr, 1.0) / 0.10) * math.exp(-0.5 * (pz / PL[k, 7] / rr / 0.075)**2) * (opt[b_, 0, 0] + opt[b_, 0, 1])
                                em += PL[k, 4 + b_] / d2 * math.exp(-e) * hg(-(px*dx + py*dy + pz*dz) / math.sqrt(d2), 0.4) * 12.566371 * (ks + km)
                        if thermal: em += (a * opt[b_, 0, 0] + m * opt[b_, 1, 0]) * bnu(cst[b_], nu3[b_], tk) / white[b_]
                    dt[b_] = kt * ds
                    if dt[b_] > 1e-6: w1 = -math.expm1(-dt[b_]); c[b_] += T[b_] * em * (w1 / dt[b_]) * ds; T[b_] *= 1 - w1
                    else: c[b_] += T[b_] * em * ds
                grow = min(grow * 1.3, 5.0) if max(dt[0], dt[1], dt[2]) < 3e-4 else max(grow * 0.6, 1.0)
                if max(T[0], T[1], T[2]) < 3e-3: T[:] = 0; break
            steps[jy] += ns
            for b_ in range(3): out[jy, ix, b_] = c[b_]; clear[jy, ix, b_] = T[b_]
    return out, clear, steps.sum() / (w * h)


@njit(cache=True)
def through(G, r0, dl, opt, A, B, n):
    """Clear share per band between two points, steps growing as the cube from A."""
    g = np.empty(4); D = B - A; d = math.sqrt((D * D).sum()); t = np.zeros(3); rm = r0 * math.exp(dl * G.shape[0])
    for i in range(n):
        s = (i + 0.5) / n; p = A + D * s**3; ds = 3 * s * s / n * d; r = math.sqrt((p * p).sum())
        if r < r0 or r > rm: continue
        read(G, r0, dl, r, math.asin(max(min(p[2] / r, 1.0), -1.0)), math.atan2(p[1], p[0]) % 6.283185307179586, g, 2)
        for b in range(3): t[b] += ds * (g[0] * (opt[b, 0, 0] + opt[b, 0, 1]) + g[1] * (opt[b, 1, 0] + opt[b, 1, 1]))
    return np.exp(-t)


class Camera:
    def __init__(self, pos, look=(0, 0, 0), up=(0, 0, 1), fov=30.0, w=1600, h=1000):
        self.pos = np.array(pos, float); f = np.array(look, float) - self.pos; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r)
        self.f, self.r, self.u, self.t, self.w, self.h = f, r, np.cross(r, f), math.tan(math.radians(fov / 2)), w, h; self.pix = 2 * self.t / w

    @classmethod
    def orbit(cls, dist, incl, az=0.0, width=600.0, look=(0, 0, 0), roll=0.0, w=1600, h=1000):
        i, a = math.radians(incl), math.radians(az); d = np.array([math.sin(i) * math.cos(a), math.sin(i) * math.sin(a), math.cos(i)])
        up = np.array([-math.cos(i) * math.cos(a), -math.cos(i) * math.sin(a), math.sin(i)]); side = np.cross(up, d); q = math.radians(roll)
        return cls(np.array(look) + dist * d, look, up * math.cos(q) + side * math.sin(q), 2 * math.degrees(math.atan(width / 2 / dist)), w, h)

    def project(self, p): d = np.asarray(p, float) - self.pos; z = d @ self.f; return self.w / 2 + (d @ self.r) / z / self.pix, self.h / 2 - (d @ self.u) / z / self.pix, z


class Scene:
    """One system: record -> grid -> pictures in any band."""

    def __init__(self, params, flow=None, streams=(), planets=(), lum=1.0, teff=4200.0, r0=0.7, rmax=2500.0, shape=(620, 144, 640), octaves=4, rim=0.12, jet=NOJET, wind=1.0, others=(), blur=0.0, verbose=True):
        t = time.time(); self.base = {**BASE, **params}; self.p = record(**params); base = self.base; self.lum, self.teff, self.rim, self.r0, self.jet, self.windk = lum, teff, rim, r0, jet, wind; self.dl = math.log(rmax / r0) / shape[0]
        self.planets, self.others, self.verbose, self.jc = list(planets), others, verbose, {}; self.HT = np.ones((1, 1), 'f4'); self.M = np.ones((2, 2), 'f4'); self.D = self.M
        if flow is not None:
            import flows; f = np.load(os.path.join(CACHE, f'flow-{flow}.npz')); rc = f['rc']; b = rc**-1.0 * np.exp(-(rc / flows.flow.LIBRARY[flow].get('edge', 2.2))**2) + 2e-4; b = (b / b[np.argmin(abs(rc - 1))])[:, None]
            cav = flows.flow.LIBRARY[flow].get('cavity'); q = f['S'].astype('f8') / np.maximum(b, 2e-3); sm = lambda a: a * a * (3 - 2 * a); wide = np.clip((rc[:, None] - 0.26) / 0.08, 0, 1) if not cav else 1
            q = 1 + (q - 1) * wide * sm(np.clip((3.9 - rc[:, None]) / 1.6, 0, 1)); self.M = np.where(q > 3, 3 + 3 * np.tanh((q - 3) / 3), q).astype('f4'); self.D = np.minimum(f['D'].astype('f8') / np.maximum(b, 2e-3), 40).astype('f4'); self.HT = f['T'].astype('f4')
            k = sm(np.clip((rc[:, None] - 0.24) / 0.16, 0, 1)); self.D = (1 + (self.D - 1) * k).astype('f4')                 # sand heaped at the solver's inner wall is not real
            if blur: from scipy.ndimage import gaussian_filter; self.M = gaussian_filter(self.M, (blur, blur), mode=('nearest', 'wrap'))      # thin ripples of light planets do not outlive the turbulence of a real disc (OURS)
            phm = (np.arange(self.M.shape[1]) + 0.5) / self.M.shape[1] * 2 * math.pi
            for a, m, p in f['planets']:                                                      # a planet's gas is its own small disc, drawn apart: take the peak out of the map
                hill = a * (m / 3)**(1 / 3); d = np.hypot(rc[:, None] * np.cos(phm) - a * math.cos(p), rc[:, None] * np.sin(phm) - a * math.sin(p)) / hill
                k = np.clip(1.6 - d, 0, 1) if m < 0.05 else np.clip(2.5 - 2 * d, 0, 1); self.M = (self.M * (1 - k) + np.minimum(self.M, np.median(self.M, 1)[:, None]) * k).astype('f4')
        if base.get('snowd', 0):                                                       # the same fronts move the sand: emptied gaps, narrow ridges
            lr = np.log(.2) + np.log(25) * (np.arange(320) + .5) / 320; ph = (np.arange(512) + .5) / 512 * 2 * math.pi; R = np.exp(lr) * base['rmap']
            self.D = np.array([[np.prod([D_front(r, p, base[f'snow{i + 1}'], i, .97, int(base['seed']))**2.2 for i in range(3)]) for p in ph] for r in R], 'f4')
        self.ST = np.array(streams) if len(streams) else np.zeros((0, 4, 4)); around = base.get('env', 0) + base.get('cloud', 0) > 0 or len(streams) > 0
        self.G = np.empty(shape + (4,), np.float32); self.p[CELL] = max(self.dl, 2 * math.pi / shape[2]); build(self.p, self.M, self.HT, self.ST, self.G, r0, self.dl, octaves, base['rd'] * 5, bool(around)); self.crs = coarsen(self.G, *((9, 4, 16) if shape[2] >= 512 else (6, 3, 8))); self.W, self.w0 = np.zeros((1, 1, 1, 4), 'f4'), np.zeros(5)
        if verbose: print(f'grid {time.time() - t:.0f} s', flush=True)

    def zoom(self, r1, r2, phi, half, lat=0.42, shape=(560, 260, 700), octaves=6):
        """Build the fine wedge: radii r1..r2, azimuth phi +- half."""
        t = time.time(); self.w0 = np.array([r1, math.log(r2 / r1) / shape[0], lat, phi, half]); self.W = np.empty(shape + (4,), np.float32); self.p[CELL] = max(self.w0[1], 2 * half / shape[2]); build_wedge(self.p, self.M, self.HT, self.G, self.r0, self.dl, self.W, self.w0, octaves)
        if self.verbose: print(f'wedge {time.time() - t:.0f} s, cell {100 * self.w0[1]:.2f} au at 100 au', flush=True)

    @property
    def radius(self): return math.sqrt(self.lum) * (5772.0 / self.teff)**2

    def star_spec(self, um):
        o = np.pi * (self.radius * RSUN / AU)**2 / (4 * math.pi); out = []
        for u in um:
            nu = C * 1e6 / u; b = planck(nu, self.teff)
            for T, s in ((1400.0, 0.6), (700.0, 0.25), (350.0, 0.15)): b += planck(nu, T) * self.rim * s * (self.teff / T)**4
            out.append(b / planck(nu, 5772.0) * o)
        return np.array(out)

    def many(self, um, packets=1500000):
        """Mean light and flux scattered many times, per band: ln J and flux / J. Colour ratios are smooth laws of depth, so packet noise is grey."""
        key = tuple(um)
        if key in self.jc: return self.jc[key]
        from scipy.ndimage import gaussian_filter as gf
        t = time.time(); nr, nt, nf = self.crs.shape[:3]; fr = self.G.shape[0] // nr; ft = self.G.shape[1] // nt; self.fr = fr; r = self.r0 * np.exp(self.dl * fr * np.arange(nr + 1)); th = np.zeros(nt + 1); th[-1] = math.pi
        u = 1 - 2 * np.arange(1, nt) / nt; th[1:-1] = math.pi / 2 - math.pi / 2 * (LATK * u + (1 - LATK) * u**3); ph = np.linspace(0, 2 * math.pi, nf + 1); rho = self.crs.copy() / AUCM
        rho[0, :, :, 0] += self.G[0, :nt * ft, :, 2][::-1].reshape(nt, ft, nf, -1).mean((1, 3)) / ((r[1] - r[0]) * AUCM); out = np.empty((nr, nt, nf, 12), np.float32); mean = []; md = ('nearest', 'nearest', 'wrap')
        for b, l in enumerate(um):
            tot = scatter_mc(rho, r, th, ph, optics(l), int(packets), 4, 11)[0]; tot = np.stack([gf(tot[..., k], (0.7, 0.6, 1.0), mode=md) for k in range(4)], -1)
            for q in range(4):
                k = max(0.0, 1 - q / 4)
                for a in (q, nt - 1 - q): tot[:, a] = tot[:, a] * (1 - k) + tot[:, a].mean(1, keepdims=True) * k
            n = tot[..., 0]; mean.append(n.mean(2)); wide = gf(n, (1.5, 0.8, 3), mode=md); j = np.maximum(np.maximum(n, 0.35 * np.minimum(wide, 3 * mean[-1][:, :, None])), 1e-12 * n.max()); out[..., 4*b] = np.log(j)[:, ::-1]
            for k in range(3): out[..., 4*b+1+k] = (tot[..., k+1] / j)[:, ::-1]
        m1 = np.log(np.maximum(mean[1], 1e-30)); lr = np.log(np.sqrt(r[1:] * r[:-1]))[:, None] * np.ones((1, nt)); x = (m1 + 2 * lr).ravel(); top = x.max(); x = x - top; f = lambda x, y: np.stack([np.ones_like(x), x, x * x, y, x * y, y * y], -1); ok = x > -16; X = f(x, lr.ravel())
        for b in (0, 2):
            d = np.log(np.maximum(mean[b], 1e-30)).ravel() - m1.ravel(); w = ok * 1.0
            for _ in range(6): c = np.linalg.lstsq(X * w[:, None], d * w, rcond=None)[0]; w = ok / (0.05 + np.abs(d - X @ c))**0.5
            xx = np.maximum(out[..., 4].astype(float)[:, ::-1] + 2 * lr[:, :, None] - top, -16); q = f(xx, np.broadcast_to(lr[:, :, None], xx.shape)) @ c; out[..., 4*b] = out[..., 4] + q[:, ::-1]; out[..., 4*b+1:4*b+4] = out[..., 5:8]
        self.jc[key] = out
        if self.verbose: print(f'many {um} {time.time() - t:.0f} s', flush=True)
        return out

    def planet_light(self, p, um):
        a = np.pi * (p.get('radius', 1.6) * 7.1492e7 / AU)**2; o = []
        for u in um: nu = C * 1e6 / u; s = planck(nu, p.get('t', 1500.0)) + p.get('spot', 0.0001) * planck(nu, 9000.0) + p.get('cpd', 60.0) * planck(nu, 600.0); o.append(s / planck(nu, 5772.0) + (p.get('halpha', 0.0003) if 0.6 < u < 0.68 else 0))
        return np.array(o) * a

    def image(self, cam, um=EYE, passes=2, q=0.8, fine=0, thermal=None, seed=1, bg=None, lines=None, packets=1500000):
        t = time.time(); opt = np.array([optics(u) for u in um]); nu = np.array([C * 1e6 / u for u in um]); white = np.array([planck(n, 5772.0) for n in nu]); J = self.many(um, packets); star = self.star_spec(um); thermal = max(um) > 2.5 if thermal is None else thermal
        KV = np.array([sum(dust.small(.55)[:2]), sum(optics(.55)[1, :2])]); L = (self.lum * (1 + self.rim))**0.25; TT = np.array([285 * L, 88 * L, 11.0])
        PL = np.array([(*p['pos'], p.get('soft', 0.05), *(self.planet_light(p, um) / (4 * math.pi)), p.get('disc', 0.0)) for p in self.planets]).reshape(-1, 8); JM = lines if lines is not None else EYELINES if um[0] < 1 else IRLINES if um[0] < 5 else MIDLINES
        wd = self.windk * (np.array([2.2e-16, 1.6e-17, 4e-17]) if um[0] < 1 else np.array([6e-14, 1.5e-14, 5e-15]) if um[0] < 5 else np.array([0, 2e-12, 1e-12])); wd = wd * (self.jet[1][3] > 0); acc = cl = 0
        for k in range(passes): a, c, n = march(self.G, self.r0, self.dl, self.W, self.w0, self.p, J, self.dl * self.fr, opt, HK * nu, 1.4745e-47 * nu**3, white, star, KV, TT, PL, *self.jet, JM, wd, cam.pos, cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, q, fine, seed + k, cam.pix, thermal, 0); acc = acc + a; cl = cl + c
        img, cl = (acc / passes).astype(float), cl / passes; self.steps, self.clear, self.points = n, cl, []
        if bg is not None: img += bg * cl
        for p, f, inner in [((0., 0., 0.), star * 4 * math.pi, True)] + [(p['pos'], self.planet_light(p, um), False) for p in self.planets] + [(o['pos'], o['flux'](um), False) for o in self.others]:
            x, y, z = cam.project(p)
            if z > 0: f = f / z**2 / cam.pix**2 * through(self.G, self.r0, self.dl, opt, np.array(p, float), cam.pos, 1200); self.points.append((x, y, f * np.exp(-self.inner_tau(cam, opt)) if inner else f))
        if self.verbose: print(f'image {cam.w}x{cam.h} {n:.0f} steps/px {time.time() - t:.0f} s', flush=True)
        return img

    def inner_tau(self, cam, opt): d = cam.pos / np.linalg.norm(cam.pos); return inner_column(self.p, math.asin(d[2]), math.atan2(d[1], d[0]) % (2 * math.pi)) * opt[:, 0, :2].sum(1)


def star(lum, teff):
    """Light of another star as flux x au^2 over white, per band."""
    a = np.pi * (math.sqrt(lum) * (5772.0 / teff)**2 * RSUN / AU)**2; return lambda um: np.array([planck(C * 1e6 / u, teff) / planck(C * 1e6 / u, 5772.0) for u in um]) * a
