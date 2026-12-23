"""Light through the grid of volume.py: starlight scattered once (exact on the grid), light scattered many times (Monte Carlo on a
coarser copy), dust glow, planets, jet and wind lines, stars behind. Everything linear; units: surface brightness over that of a
5772 K black body in the same band, as in discs-systems/pic.py."""
import math, os, sys, time
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, '../discs-systems'))
import glob
for _f in glob.glob(os.path.join(HERE, '__pycache__', '*.nb[ic]')):                  # Numba does not see changes in an imported module
    if os.path.basename(_f).split('.')[0] in ('light', 'sand') and os.path.getmtime(_f) < os.path.getmtime(os.path.join(HERE, 'volume.py')): os.remove(_f)
import dust
from core import AU, C, LSUN, RSUN, SB
from transfer import planck, scatter_mc

from volume import *
from flow import LIBRARY

AUCM = AU * 100
VIS, NIR, JW, MIR = (0.63, 0.545, 0.45), (2.2, 1.65, 1.22), (4.44, 3.0, 2.0), (21.0, 12.8, 7.7)
EAGLE = (0.66, 0.55, 0.45)


def optics(um):
    """Rows: small grains, few-micron grains; k_abs, k_sca, g. The second row is loose: g is held below 0.75 as aggregates show."""
    a = np.array([dust.small(um), dust.sizes(float(um), 6.0, 0.4)]); return a


@njit(cache=True, inline='always')
def hg(mu, g):
    d = 1 + g * g - 2 * g * mu; return 0.0795774715 * (1 - g * g) / (d * math.sqrt(d))


@njit(cache=True, fastmath=True)
def cell(G, r0, dl, r, lat, phi, out, nc):
    """Trilinear read, `nc` channels."""
    nr, nt, nf = G.shape[:3]; a = math.log(r / r0) / dl - 0.5; b = (u_fast(lat) + 1) * 0.5 * nt - 0.5; c = phi / (2 * math.pi) * nf - 0.5
    if c < 0: c += nf
    a = min(max(a, 0.0), nr - 1.001); b = min(max(b, 0.0), nt - 1.001); i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k; k %= nf; k1 = k + 1 if k + 1 < nf else 0
    w00, w01, w10, w11 = (1-a)*(1-b), (1-a)*b, a*(1-b), a*b
    for n in range(nc):
        out[n] = ((1-c) * (w00 * G[i, j, k, n] + w01 * G[i, j+1, k, n] + w10 * G[i+1, j, k, n] + w11 * G[i+1, j+1, k, n])
                  + c * (w00 * G[i, j, k1, n] + w01 * G[i, j+1, k1, n] + w10 * G[i+1, j, k1, n] + w11 * G[i+1, j+1, k1, n]))


@njit(cache=True, fastmath=True)
def bnu(cst, nu3, t):
    """Planck with cst = h nu / k, nu3 = 2 h nu^3 / c^2."""
    x = cst / t
    return 0.0 if x > 80 else nu3 / (math.exp(x) - 1)


# Glow layers: rows of E = (kind, amplitude per band x3, shape numbers x4). kind 1 jet with knots, 2 hollow cone of wind.
@njit(cache=True, fastmath=True)
def glow(E, x, y, z, r, t, sd, out):
    R = math.sqrt(x*x + y*y); az = abs(z); side = 0 if z > 0 else 1
    for e in range(E.shape[0]):
        if E[e, 0] == 1:
            wb = 0.7 * math.sin(az / 700.0 + side) * az * 0.03; w = E[e, 4] + E[e, 5] * az; d2 = ((x - wb)**2 + y * y) / (w * w)
            if d2 > 9 or az < 4: continue
            q = (az + 0.9 * w * d2) / E[e, 6] - t; kn = 0.22 + 2.3 * max(gnoise(q * 0.6, 3.7 + side * 11, 0.5, 0, sd + 700) + 0.55 * gnoise(q * 3.3, side * 5.1, d2, 0, sd + 701), 0.0)**1.3
            a = math.exp(-d2) * kn / (w * w) * math.exp(-az / E[e, 7]) * (0.45 if side else 1.0)
        else:
            if az < 3: continue
            s = R / (az + E[e, 5]) ; q = (s - E[e, 4]) / (0.07 + 0.2 * E[e, 4] * 0)
            if abs(q) > 4: continue
            n = fbm(math.atan2(y, x) * 1.4, math.log(r) * 2.4 - t * 0.2, s * 6, 0, 4, sd + 720)
            a = math.exp(-0.5 * q * q) * math.exp(2.6 * n) / (1 + (r / E[e, 6])**2.2) / (E[e, 6] * 0.1)
        for b in range(3): out[b] += a * E[e, 1 + b]


@njit(cache=True, parallel=True, fastmath=True)
def march(G, r0, dl, P, M, HT, J, jr0, jdl, opt, cst, nu3, white, star, KV, TT, PL, E, pos, fwd, right, up, fov, w, h, jit, q, tmax, detail, seed, pix, thermal):
    """One jittered ray per pixel. star[b] = L_nu / (16 pi^2 au^2) over white: light at 1 au per steradian sphere. Returns colour, clear share."""
    out = np.zeros((h, w, 3), np.float32); clear = np.ones((h, w, 3), np.float32); steps = np.zeros(h)
    nr, nt, nf = G.shape[:3]; rmax = r0 * math.exp(dl * nr) * 0.999
    for jy in prange(h):
        np.random.seed(seed * 7919 + jy); g = np.empty(4); js = np.empty(12); gl = np.empty(3); T = np.empty(3); c = np.empty(3); dt = np.empty(3)
        for ix in range(w):
            u = (ix + np.random.random() * jit + 0.5 * (1 - jit) - w / 2) / w * 2 * fov; v = -(jy + np.random.random() * jit + 0.5 * (1 - jit) - h / 2) / w * 2 * fov
            dx, dy, dz = fwd[0] + u*right[0] + v*up[0], fwd[1] + u*right[1] + v*up[1], fwd[2] + u*right[2] + v*up[2]; n = 1 / math.sqrt(dx*dx + dy*dy + dz*dz); dx *= n; dy *= n; dz *= n
            b = pos[0]*dx + pos[1]*dy + pos[2]*dz; cc = pos[0]**2 + pos[1]**2 + pos[2]**2 - rmax * rmax; d = b*b - cc
            if d <= 0: continue
            s = math.sqrt(d); t = max(-b - s, 0.0); end = -b + s
            if end <= 0: continue
            T[:] = 1.0; c[:] = 0.0; first = True; ns = 0; grow = 1.0
            while t < end and ns < 6000:
                ns += 1; x, y, z = pos[0] + t*dx, pos[1] + t*dy, pos[2] + t*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6; sl = z / r; al = abs(sl)
                far = 1.0 if al < 0.55 and r < P[RD] * 4 else 2.2
                ds = q * far * grow * dl * max(r, 0.7 * r0)
                if t < 60: ds = min(ds, 0.02 + 0.03 * t)                                             # close to the eye: finer
                if E.shape[0] and E[0, 0] == 1:
                    wj = E[0, 4] + E[0, 5] * abs(z); Rj = math.sqrt(x*x + y*y); ds = min(ds, max(0.4 * wj, 0.5 * (Rj - 3.2 * wj)))
                for k in range(PL.shape[0]):                                                               # a planet's own disc is small: step finely beside it
                    if PL[k, 7] > 0: dp = math.sqrt((x - PL[k, 0])**2 + (y - PL[k, 1])**2 + (z - PL[k, 2])**2); ds = min(ds, max(0.05 * PL[k, 7], 0.4 * (dp - 2.2 * PL[k, 7])))
                if first: ds *= np.random.random(); first = False; t += ds; continue
                tm = t + ds * (np.random.random() - 0.5) * 0.9; x, y, z = pos[0] + tm*dx, pos[1] + tm*dy, pos[2] + tm*dz; r = math.sqrt(x*x + y*y + z*z) + 1e-6; sl = z / r
                t += ds
                if r < r0: continue
                lat = math.asin(max(min(sl, 1.0), -1.0)); phi = math.atan2(y, x)
                if phi < 0: phi += 2 * math.pi
                cell(G, r0, dl, r, lat, phi, g, 4); a, m = g[0], g[1]
                for k in range(PL.shape[0]):
                    if PL[k, 7] > 0:
                        px, py, pz = x - PL[k, 0], y - PL[k, 1], z - PL[k, 2]; rp = math.sqrt(px*px + py*py) / PL[k, 7]
                        if rp < 2.2 and abs(pz) < PL[k, 7]:
                            hp = PL[k, 7] * 0.13 * (rp + 0.05)**1.2 + 0.004; f = math.atan2(py, px) + 2.2 * math.log(rp + 0.05)
                            a += 7e-4 / PL[k, 7] * math.exp(-rp * rp * 1.6) / (rp + 0.12) * (1 + 0.55 * math.cos(2 * f)) * math.exp(-0.5 * (pz / hp)**2)
                gl[:] = 0.0
                if E.shape[0]: glow(E, x, y, z, r, TT[3], int(P[SEED]), gl)
                if detail and a + m > 0 and r < P[RD] * 4 and tm * pix < 1.6 * r * dl:                    # lumps finer than the grid, near the eye
                    H = P[H100] * (r / 100)**P[FLARE] / 100; ze = z / (H * r); upz = min(max((abs(ze) - 0.8) / 2.6, 0.0), 1.0)
                    k = math.exp(P[TURB] * (0.5 + 1.6 * upz) * 2.6 * lumps(math.log(r), phi, ze, P[H100] / 100, P[TIME], 5, 5 + detail, int(P[SEED]))); a *= k; m *= k
                if a + m < 1e-30 and gl[0] + gl[1] + gl[2] == 0: continue
                if (a * (opt[2, 0, 0] + opt[2, 0, 1]) + m * (opt[2, 1, 0] + opt[2, 1, 1])) * ds < (1e-9 if thermal else 3e-8) and gl[0] + gl[1] + gl[2] == 0: grow = min(grow * 1.25, 2.6); continue
                cell(J, jr0, jdl, r, lat, phi, js, 12)
                mu = (x*dx + y*dy + z*dz) / r; R = math.sqrt(x*x + y*y) + 1e-9
                er = -mu; et = -((x*dx + y*dy) * z / (R * r) - R / r * dz); ef = -(x*dy - y*dx) / R           # direction to the eye in (r, theta, phi)
                mu = -mu
                if thermal:
                    tv = KV[0] * g[2] + KV[1] * g[3]; rt = r**-0.41
                    t4 = (TT[0] * r**-0.42)**4 * math.exp(-min(tv * 0.6, 60.0)) + (TT[1] * rt)**4 * (0.55 + 0.45 * math.exp(-min(tv * 0.02, 50.0))) + TT[2]**4; tk = t4**0.25
                for b in range(3):
                    ks, km = a * opt[b, 0, 1], m * opt[b, 1, 1]; kt = ks + km + a * opt[b, 0, 0] + m * opt[b, 1, 0]
                    em = gl[b]
                    if kt > 0:
                        l = star[b] / (r * r) * math.exp(-min(g[2] * (opt[b, 0, 0] + opt[b, 0, 1]) + g[3] * (opt[b, 1, 0] + opt[b, 1, 1]), 80.0))
                        s1 = ks * hg(mu, opt[b, 0, 2]) + km * hg(mu, opt[b, 1, 2]); em += l * s1 * 4 * math.pi
                        f = math.sqrt(js[4*b+1]**2 + js[4*b+2]**2 + js[4*b+3]**2) + 1e-30; jj = math.exp(js[4*b]); an = min(f, 0.95)
                        ca = (er * js[4*b+1] + et * js[4*b+2] + ef * js[4*b+3]) / f
                        em += star[b] * jj * 157.91367 * (ks * hg(ca, opt[b, 0, 2] * an) + km * hg(ca, opt[b, 1, 2] * an))
                        for k in range(PL.shape[0]):
                            px, py, pz = x - PL[k, 0], y - PL[k, 1], z - PL[k, 2]; d2 = px*px + py*py + pz*pz + PL[k, 3]**2
                            if d2 < (40 * PL[k, 3])**2: em += PL[k, 4 + b] / d2 * math.exp(-d2 / (14 * PL[k, 3])**2) * (ks + km)
                        if thermal: em += (a * opt[b, 0, 0] + m * opt[b, 1, 0]) * bnu(cst[b], nu3[b], tk) / white[b]
                    dt[b] = kt * ds
                    if dt[b] > 1e-6: w1 = -math.expm1(-dt[b]); c[b] += T[b] * em * (w1 / dt[b]) * ds; T[b] *= 1 - w1
                    else: c[b] += T[b] * em * ds
                grow = min(grow * 1.25, 2.6) if max(dt[0], dt[1], dt[2]) < 3e-4 else max(grow * 0.6, 1.0)       # thin air: longer steps
                if max(T[0], T[1], T[2]) < 3e-3: T[:] = 0; break
            steps[jy] += ns
            for b in range(3): out[jy, ix, b] = c[b]; clear[jy, ix, b] = T[b]
    return out, clear, steps.sum() / (w * h)


@njit(cache=True)
def through(G, r0, dl, opt, ax, ay, az, bx, by, bz, n):
    """Clear share per band between two points."""
    g = np.empty(4); d = math.sqrt((bx-ax)**2 + (by-ay)**2 + (bz-az)**2); t = np.zeros(3); rm = r0 * math.exp(dl * G.shape[0])
    for i in range(n):
        s = (i + 0.5) / n; s0 = s**3; x, y, z = ax + (bx-ax)*s0, ay + (by-ay)*s0, az + (bz-az)*s0; ds = 3 * s * s / n * d; r = math.sqrt(x*x + y*y + z*z)
        if r < r0 or r > rm: continue
        cell(G, r0, dl, r, math.asin(max(min(z / r, 1.0), -1.0)), math.atan2(y, x) % (2 * math.pi), g, 2)
        for b in range(3): t[b] += ds * (g[0] * (opt[b, 0, 0] + opt[b, 0, 1]) + g[1] * (opt[b, 1, 0] + opt[b, 1, 1]))
    return np.exp(-t)


class Camera:
    def __init__(self, pos, look=(0, 0, 0), up=(0, 0, 1), fov=30.0, w=1600, h=1000):
        """fov: full width in degrees."""
        self.pos = np.array(pos, float); f = np.array(look, float) - self.pos; f /= np.linalg.norm(f); r = np.cross(f, up); r /= np.linalg.norm(r)
        self.f, self.r, self.u, self.t, self.w, self.h = f, r, np.cross(r, f), math.tan(math.radians(fov / 2)), w, h; self.pix = 2 * self.t / w

    @classmethod
    def orbit(cls, dist, incl, az=0.0, width=600.0, look=(0, 0, 0), roll=0.0, w=1600, h=1000):
        """incl from face-on, degrees; `width` au across the picture at the target."""
        i, a = math.radians(incl), math.radians(az); d = np.array([math.sin(i) * math.cos(a), math.sin(i) * math.sin(a), math.cos(i)])
        up = np.array([-math.cos(i) * math.cos(a), -math.cos(i) * math.sin(a), math.sin(i)]); side = np.cross(up, d); q = math.radians(roll)
        return cls(np.array(look) + dist * d, look, up * math.cos(q) + side * math.sin(q), 2 * math.degrees(math.atan(width / 2 / dist)), w, h)

    def project(self, p):
        d = np.asarray(p, float) - self.pos; z = d @ self.f; return self.w / 2 + (d @ self.r) / z / self.pix, self.h / 2 - (d @ self.u) / z / self.pix, z


class Scene:
    """One system: parameters -> grid -> pictures. `lum` Lsun, `teff` K. rim: share of the star's light sent out again by the hot inner rim."""

    def __init__(self, params, flow=None, streams=(), planets=(), lum=1.0, teff=4200.0, r0=0.7, rmax=9000.0, shape=(NR, NT, NF), octaves=5, rim=0.12, glow=(), jets_t=0.0, verbose=True):
        t = time.time(); self.p = np.zeros(len(NAMES)); base = dict(sig_s=1.5e-3, sig_m=4e-3, rs=50, gam=1.0, rd=130, rin=0.1, h100=9.5, flare=0.18, rmap=50, contrast=1, turb=0.32, corr=0.28, wind=5e-4,
                    cavw=0.9, cavp=0.62, edgew=0.35, seed=1, time=0, hm_ratio=0.7, tau_in=3e-3, hin=0.10, inner_rag=0.35, env_rag=0.8, halo=0.006, gapmin=0.03, tail=3.3, fallr=250)
        base.update(params)
        for k, v in base.items(): self.p[ID[k]] = v
        self.base = base; self.lum, self.teff, self.rim = lum, teff, rim; self.r0 = r0; self.dl = math.log(rmax / r0) / shape[0]; self.jets_t = jets_t
        if flow is not None:
            f = np.load(os.path.join(HERE, 'cache', f'flow-{flow}.npz')); rc = f['rc']; b = rc**-1.0 * np.exp(-(rc / LIBRARY[flow].get('edge', 2.2))**2) + 2e-4    # the smooth disc, before any cavity
            b = (b / b[np.argmin(abs(rc - 1))])[:, None]; q = f['S'] / np.maximum(b, 2e-3); wide = np.clip((rc[:, None] - 0.26) / 0.08, 0, 1) if not LIBRARY[flow].get('cavity') else 1
            q = 1 + (q - 1) * wide * (lambda a: a * a * (3 - 2 * a))(np.clip((3.9 - rc[:, None]) / 1.6, 0, 1)); self.M = np.where(q > 3, 3 + 3 * np.tanh((q - 3) / 3), q).astype('f4'); self.D = np.minimum(f['D'] / np.maximum(b, 2e-3), 40).astype('f4'); self.HT = f['T']; self.flow = f
            # A planet's own gas is a flat little disc inside its Hill sphere, not a tower through the whole layer: take the peak out of the map.
            phm = (np.arange(self.M.shape[1]) + 0.5) / self.M.shape[1] * 2 * math.pi
            for a, m, p in f['planets']:
                hill = a * (m / 3)**(1 / 3); d = np.hypot(rc[:, None] * np.cos(phm) - a * math.cos(p), rc[:, None] * np.sin(phm) - a * math.sin(p)) / hill
                w = np.clip(1.6 - d, 0, 1); self.M = (self.M * (1 - w) + np.minimum(self.M, np.median(self.M, 1)[:, None]) * w).astype('f4')
        else: self.M = np.ones((2, 2), 'f4'); self.D = self.M; self.HT = np.ones((1, 1), 'f4')
        self.ST = np.array(streams) if len(streams) else np.zeros((0, 4, 4))
        self.G = np.empty(shape + (4,), np.float32)
        build(self.p, self.M, self.HT, self.ST, self.G, r0, self.dl, octaves, base['rd'] * 7)
        self.planets, self.glow, self.jc, self.verbose = planets, glow, {}, verbose
        self.crs = coarsen(self.G, 9, 4, 16)
        if verbose: print(f'grid {time.time() - t:.0f} s', flush=True)

    def star_spec(self, um):
        """Light at 1 au over white: star plus the rim and the warm inch behind it, as one point."""
        o = np.pi * (self.radius * RSUN / AU)**2 / (4 * math.pi); out = []
        for u in um:
            nu = C * 1e6 / u; b = planck(nu, self.teff)
            for T, s in ((1400.0, 0.6), (700.0, 0.25), (350.0, 0.15)): b += planck(nu, T) * self.rim * s * (self.teff / T)**4
            out.append(b / planck(nu, 5772.0) * o)
        return np.array(out)

    @property
    def radius(self): return math.sqrt(self.lum) * (5772.0 / self.teff)**2

    def many(self, um, packets=1200000):
        """J table for three bands on the coarse grid: ln J, and flux over J (3 parts), four numbers a band."""
        key = tuple(um)
        if key in self.jc: return self.jc[key]
        t = time.time(); nr, nt, nf = self.crs.shape[:3]; r = self.r0 * np.exp(self.dl * 9 * np.arange(nr + 1)); th = np.zeros(nt + 1); th[-1] = math.pi
        u = 1 - 2 * np.arange(1, nt) / nt; th[1:-1] = math.pi / 2 - math.pi / 2 * (LATK * u + (1 - LATK) * u**3); ph = np.linspace(0, 2 * math.pi, nf + 1)
        rho = self.crs.copy() / AUCM; ci = np.array([[self.G[0, :, :, 2]]])[0, 0]                      # the inner disc shades as a first shell
        n0 = ci[::-1].reshape(nt, 4, nf, -1).mean((1, 3)); rho[0, :, :, 0] += n0 / ((r[1] - r[0]) * AUCM)
        out = np.empty((nr, nt, nf, 12), np.float32)
        from scipy.ndimage import gaussian_filter
        mean = []
        for b, l in enumerate(um):
            tot = scatter_mc(rho, r, th, ph, optics(l), int(packets), 4, 11)[0]
            tot = np.stack([gaussian_filter(tot[..., k], (0.6, 0.5, 0.8), mode=('nearest', 'nearest', 'wrap')) for k in range(4)], -1)   # J in units of L / (4 pi au^2) / (4 pi) sterad
            for q in range(4):                                                         # polar cells are slivers: share light around the pole
                k = max(0.0, 1 - q / 4)
                for a in (q, nt - 1 - q): tot[:, a] = tot[:, a] * (1 - k) + tot[:, a].mean(1, keepdims=True) * k
            mean.append(tot[..., 0].mean(2)); wide = gaussian_filter(tot[..., 0], (1.5, 0.7, 3), mode=('nearest', 'nearest', 'wrap')); n = tot[..., 0]
            j = np.maximum(np.maximum(n, 0.35 * np.minimum(wide, 3 * mean[-1][:, :, None])), 1e-12 * n.max());        # few-packet cells borrow from their neighbours
            out[..., 4*b] = np.log(j / (4 * math.pi) * 4 * math.pi)[:, ::-1]
            for k in range(3): out[..., 4*b+1+k] = (tot[..., k+1] / j)[:, ::-1]
        # Packet noise must not become colour. Each band's ratio to the middle one is a smooth law of depth (ln J r^2) and distance,
        # fitted over all cells; the direction of the flow is shared by the bands.
        m1 = np.log(np.maximum(mean[1], 1e-30)); lr = np.log(np.sqrt(r[1:] * r[:-1]))[:, None] * np.ones((1, nt)); x = (m1 + 2 * lr).ravel(); x = x - x.max(); y = lr.ravel()
        f = lambda x, y: np.stack([np.ones_like(x), x, x * x, y, x * y, y * y], -1); ok = x > -16; X = f(x, y)
        for b in (0, 2):
            d = np.log(np.maximum(mean[b], 1e-30)).ravel() - m1.ravel(); w = ok * 1.0
            for _ in range(6): c = np.linalg.lstsq(X * w[:, None], d * w, rcond=None)[0]; w = ok / (0.05 + np.abs(d - X @ c))**0.5
            xx = np.maximum(out[..., 4].astype(float)[:, ::-1] + 2 * lr[:, :, None] - (m1 + 2 * lr).max(), -16); q = f(xx, np.broadcast_to(lr[:, :, None], xx.shape)) @ c
            out[..., 4*b] = out[..., 4] + q[:, ::-1]; out[..., 4*b+1:4*b+4] = out[..., 5:8]
        self.jc[key] = out
        if self.verbose: print(f'many {um} {time.time() - t:.0f} s', flush=True)
        return out

    def image(self, cam, um, passes=2, q=1.0, detail=0, thermal=None, seed=1, packets=1200000, stars=True, starlight=1.0, bg=None):
        t = time.time(); opt = np.array([optics(u) for u in um]); nu = np.array([C * 1e6 / u for u in um]); HK = 4.799243e-11
        white = np.array([planck(n, 5772.0) for n in nu]); cst = HK * nu; nu3 = 1.4745e-47 * nu**3; J = self.many(um, packets); star = self.star_spec(um)
        if thermal is None: thermal = max(um) > 2.5
        KV = np.array([sum(dust.small(.55)[:2]), sum(optics(.55)[1, :2])]); L = (self.lum * (1 + self.rim))**0.25; TT = np.array([285 * L, 88 * L, 11.0, self.jets_t])
        PL = np.array([(*p['pos'], p.get('soft', 0.2), *(self.planet_light(p, um) / (4 * math.pi) * p.get('halo', 0.15)), p.get('disc', 0.0)) for p in self.planets]).reshape(-1, 8)
        E = np.array([(g[0], *[g[1].get(round(u, 2), g[1].get('*', 0)) for u in um], *g[2]) for g in self.glow], float).reshape(-1, 8); E = E[(E[:, 1:4] != 0).any(1)]
        acc = 0; cl = 0
        for k in range(passes):
            a, c, n = march(self.G, self.r0, self.dl, self.p, self.M, self.HT, J, self.r0, self.dl * 9, opt, cst, nu3, white, star, KV, TT, PL, E, cam.pos, cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, 1.0, q, 1e9, detail, seed + k, cam.pix, thermal); acc = acc + a; cl = cl + c
        img, cl = (acc / passes).astype(float), cl / passes; self.steps = n
        if stars: img += backdrop(cam, um, cl, seed=int(self.base['seed']) + 5) if bg is None else bg * cl
        self.points = []; end = cam.pos
        x, y, z = cam.project((0, 0, 0))
        if z > 0 and starlight:
            c = through(self.G, self.r0, self.dl, opt, 0, 0, 0, *end, 900) * np.exp(-self.inner_tau(cam, opt)); f = star * math.pi * 4 / z**2 / cam.pix**2 * c * starlight; self.points.append((x, y, f))
        for p in self.planets:
            x, y, z = cam.project(p['pos'])
            if z > 0: self.points.append((x, y, self.planet_light(p, um) / z**2 / cam.pix**2 * through(self.G, self.r0, self.dl, opt, *p['pos'], *end, 1500)))
        if self.verbose: print(f'image {cam.w}x{cam.h} {n:.0f} steps/px {time.time() - t:.0f} s', flush=True)
        return img

    def inner_tau(self, cam, opt):
        d = cam.pos / np.linalg.norm(cam.pos); n = inner_column(self.p, math.asin(d[2]), math.atan2(d[1], d[0]) % (2 * math.pi)); return n * opt[:, 0, :2].sum(1)

    def planet_light(self, p, um):
        """Young planet: its own warm face plus a hot accretion spot and hydrogen light in the red, as flux x au^2 over white."""
        a = np.pi * (p.get('radius', 1.6) * 7.1492e7 / AU)**2; o = []
        for u in um:
            nu = C * 1e6 / u; s = planck(nu, p.get('t', 1400.0)) + p.get('spot', 0.002) * planck(nu, 9000.0) + p.get('cpd', 60.0) * planck(nu, p.get('tcpd', 600.0))
            s /= planck(nu, 5772.0); o.append(s + (p.get('halpha', 0.006) if 0.6 < u < 0.68 else 0))
        return np.array(o) * a


def splat(out, pts):
    for x, y, f in pts:
        i, j = int(math.floor(x - 0.5)), int(math.floor(y - 0.5)); a, b = x - 0.5 - i, y - 0.5 - j
        for di, wa in ((0, 1 - a), (1, a)):
            for dj, wb in ((0, 1 - b), (1, b)):
                if 0 <= i + di < out.shape[1] and 0 <= j + dj < out.shape[0]: out[j + dj, i + di] += f * wa * wb
    return out


def backdrop(cam, um, clear, seed=5, limit=17.5, density=1.0):
    """Invented stars with real counts and colours, fixed on the sky, dimmed by whatever dust lies in front, and a thin sky glow."""
    rng = np.random.default_rng(seed); n = int(9000 * 10**(0.45 * (limit - 6.5)) * density); th = 2 * cam.t; n = min(n, 9000000)
    # Draw only near the frame: a fixed sky in patches is the engine's job (camera-starfield.ts); here one draw per scene direction.
    area = 4 * cam.t**2 * cam.h / cam.w; m = int(min(n / (4 * math.pi) * area, 14000)); m = max(m, int(1.1e-3 * cam.w * cam.h))
    V = limit + np.log10(rng.uniform(1e-5, 1, m)) / 0.38; T = np.clip(10**rng.normal(3.72, 0.13, m), 2700, 22000); x, y = rng.uniform(1, cam.w - 2, m), rng.uniform(1, cam.h - 2, m)
    f = 6.8e-5 * 10**(-0.4 * (V + 26.74)); nu = [C * 1e6 / u for u in um]; ref = np.array([planck(k, 5772.0) for k in nu])
    col = np.array([[planck(k, t) for k in nu] for t in T]) / ref; col /= (np.array([planck(C * 1e6 / .55, t) for t in T]) / planck(C * 1e6 / .55, 5772.0))[:, None]
    out = np.zeros((cam.h, cam.w, 3)); f = f[:, None] * col / (cam.pix**2)
    i, j = x.astype(int), y.astype(int); f = f * clear[j, i]
    return splat(out, [(a, b, c) for a, b, c in zip(x, y, f)])
