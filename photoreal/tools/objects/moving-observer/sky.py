"""The far sky as the engine would store it: bands and lines per direction, plus point stars. One call draws it through ANY
direction map: a moving ship, a spinning hole, a warp bubble. The map only has to say where each pixel looks and its g.

Stars: the renderer's own 8785 Hipparcos stars (V < 6.5) where they really are, then made-up ones to V = 11.5 with the
measured growth in number (PRIOR counts), spread like the galaxy model's own light. Each is a blackbody behind its dust."""
import base64, os, re
import numpy as np
from numba import njit, prange
import observer as O, spectra as S, galaxy as G, camera as C, units as U
from scenes import LAM, WEYE


def star_temperature(gr):
    bv = np.clip((np.asarray(gr) + .22) / 1.02, -.32, 1.9); return np.clip(4600 * (1 / (.92 * bv + 1.7) + 1 / (.92 * bv + .62)), 2500, 38000)   # Ballesteros 2012 (PRIOR)


def hipparcos():
    t = open(os.path.join(S.SRC, 'scene', 'hipparcos-data.ts')).read(); a = np.frombuffer(base64.b64decode(re.search(r"HIPPARCOS_DATA = '([^']+)'", t).group(1)), '<f4').reshape(-1, 5).astype(float); p = a[:, :3]; d = np.linalg.norm(p, axis=1)
    s = np.maximum(abs(p[:, 2]) / d, 1e-3); av = .1 / s * (1 - np.exp(-d / 1000 * s / .1)); return p / d[:, None], a[:, 3] + 5 * np.log10(d / 10), star_temperature(a[:, 4]), av, d


COUNT = lambda v: 8785 * 10**(.485 * (v - 6.5) - .006 * (v - 6.5)**2)          # stars brighter than V over the whole sky


class Sky:
    def __init__(self, w=3072, faint=11.5, seed=4):
        self.B, b, l = G.panorama(w); n, r, T, av, _ = hipparcos(); g = np.random.default_rng(seed); k = int(COUNT(faint) - COUNT(6.5)); v = np.linspace(6.5, faint, 400)
        m = np.interp(g.random(k), (COUNT(v) - COUNT(6.5)) / k, v); h = b.shape[0]; lat = np.pi / 2 - (np.arange(h) + .5) / h * np.pi; i55 = int(np.argmin(abs(self.B.um - .55))); p = (b[..., i55].astype(float)**.62 * np.cos(lat)[:, None])[::4, ::4]
        q = np.searchsorted(np.cumsum(p) / p.sum(), g.random(k)); a = (q // p.shape[1] + g.random(k)) / p.shape[0]; o = (q % p.shape[1] + g.random(k)) / p.shape[1]
        nf = G.direction(o * 2 * np.pi - np.pi, np.pi / 2 - a * np.pi); hot = g.random(k); Tf = np.where(hot < .35, 10**g.normal(3.93, .07, k), np.where(hot < .72, 10**g.normal(3.67, .035, k), 10**g.normal(3.79, .03, k))); afv = np.clip(g.gamma(2., .35, k) * np.exp(-abs(nf[:, 2]) * 4), 0, 3)
        self.n = np.concatenate([n, nf]); self.T = np.concatenate([T, Tf]); self.av = np.concatenate([av, afv]); rm = np.concatenate([r + av * .85, m - .1])   # as seen, r band
        F = 3.631e-20 * 10**(-.4 * rm) * np.exp(self.av / 1.086 * .85); self.disc = F / U.planck_nu(S.nu(.62), self.T)      # solid angle of each star's face
        # the diffuse map holds every star's light; take out what is now drawn as points
        w8 = np.cos(lat)[:, None] * (np.pi / h) * (2 * np.pi / b.shape[1]); tot = float((b[..., i55] * w8).sum()); pts = float((self.disc * U.planck_nu(S.nu(.55), self.T) * np.exp(-self.av / 1.086)).sum()); self.share = pts / tot
        # stars nearer than the map's start are extra, so at most the drawn share is removed
        keep = np.clip(1 - min(self.share, .75) * np.exp(-(np.log(self.B.um / .55) / 1.6)**2), .25, 1); self.b = [np.maximum(b * keep.astype(np.float32), 0)]; self.l = [l]
        for _ in range(7): self.b.append(half(self.b[-1])); self.l.append(half(self.l[-1]))
        self.lb = [np.log(np.maximum(x, 1e-38)).astype(np.float32) for x in self.b]; self.res = self.b[0].shape[0]; self.b = None; self._bins()

    def _bins(self, nl=256):
        n = self.n; la = np.minimum(((np.pi / 2 - np.arcsin(np.clip(n[:, 2], -1, 1))) / np.pi * nl).astype(int), nl - 1); lo = np.minimum(((np.arctan2(n[:, 1], n[:, 0]) + np.pi) / (2 * np.pi) * 2 * nl).astype(int), 2 * nl - 1); key = la * 2 * nl + lo; o = np.argsort(key, kind='stable')
        self.n, self.T, self.av, self.disc = self.n[o], self.T[o], self.av[o], self.disc[o]; self.start = np.searchsorted(key[o], np.arange(2 * nl * nl + 1)); self.nl = nl; self.tau3 = None

    # ---- diffuse light -------------------------------------------------------------------------------------------------------
    def diffuse(self, q, gc, gain, foot):
        """XYZ for sky directions q. foot: angle on the sky covered by a pixel, for the choice of map level. The three numbers
        (gc, gain, foot) are everything a pixel needs to know about motion, gravity or a bubble."""
        s = q.shape[:-1]; q = q.reshape(-1, 3); gc, gain, foot = (np.broadcast_to(a, s).ravel().astype(float) for a in (gc, gain, foot)); h = self.res; lev = np.clip(np.log2(np.maximum(foot, 1e-9) / (np.pi / h)), 0, len(self.lb) - 1.001)
        I, L = _read(q, lev, gc, tuple(self.lb), tuple(self.l), np.log2(self.B.um[0]), float(self.B.per), LAM); o = (I * gain[:, None]) @ WEYE.T
        for k, um in enumerate(G.LINES[:, 0]): o += (L[:, k] * gain * gc)[:, None] * U.cie(um / gc) * 683e-3
        o += (gain / np.maximum(gc, 1e-9)**3)[:, None] * S.blackbody(S.T_CMB * gc); return o.reshape(s + (3,))

    # ---- stars ---------------------------------------------------------------------------------------------------------------
    def star_light(self, i, gc):
        """lux of stars i as blackbodies slid by gc (contains gc^3), behind their own dust."""
        return self.disc[i, None] * S.blackbody(self.T[i] * gc) * np.exp(-(self.av[i] / 1.086)[:, None] * S.extinction(np.maximum(np.array([.60, .55, .45])[None] * gc[:, None], .0912)))

    def stars_flat(self, img, cam, beta, sw=O.Switches(), sig=.55, cap=1e9):
        """Flat space: exact places, no mesh."""
        d, ga = O.to_ship(self.n, np.asarray(beta, float) * sw.aberration); x, y = cam.project(d); i = np.nonzero((x > -4) & (x < cam.w + 4) & (y > -4) & (y < cam.h + 4))[0]; g = O.to_ship(self.n[i], beta)[1]; gc = g**sw.colour; gain = g**(4 * sw.beaming) / gc
        c = self.star_light(i, gc) * (gain / gc**3 / ga[i]**2)[:, None]; C.splat(img, x[i], y[i], np.minimum(c, cap) / cam.omega(x[i], y[i])[:, None], sig); return len(i)

    def stars_mesh(self, img, cam, Q, g, ok, m, sig=.55, sw=O.Switches(), mu_max=300.):
        """Any map: Q, g on the corners of m-pixel cells. Every star inside a mapped triangle gets an image there with
        mu = triangle on the screen / triangle on the sky. Several images of one star come out by themselves."""
        h, w = Q.shape[:2]; X, Y = np.meshgrid(np.arange(w) * m * 1., np.arange(h) * m * 1.); V, _ = cam.rays(X, Y); idx, x, y, gg, mu = _find(Q, g, ok, V, X, Y, self.n, self.start, self.nl)
        gc = gg**sw.colour; gain = gg**(4 * sw.beaming) / gc; c = self.star_light(idx, gc) * (gain / gc**3 * np.minimum(mu, mu_max))[:, None]; C.splat(img, x, y, c / cam.omega(x, y)[:, None], sig); return len(idx)


def half(a): h, w = a.shape[0] // 2, a.shape[1] // 2; a = a[:2 * h, :2 * w]; return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


@njit(cache=True)
def _tap(M, u, v, k):
    h, w = M.shape[:2]; x = u * w - .5; y = min(max(v * h - .5, 0.), h - 1.001); i = int(np.floor(x)); j = int(y); f = x - i; t = y - j; a = i % w; b = (i + 1) % w
    return (M[j, a, k] * (1 - f) + M[j, b, k] * f) * (1 - t) + (M[j + 1, a, k] * (1 - f) + M[j + 1, b, k] * f) * t


def _read(q, lev, gc, lb, ll, l0, per, lam):
    I = np.zeros((len(q), len(lam))); L = np.zeros((len(q), ll[0].shape[-1])); k = lev.astype(int)
    for a in range(len(lb)):
        for up in (0, 1):
            j = np.nonzero(k + up == a)[0]
            if len(j): f = lev[j] - k[j]; _level(q[j], f if up else 1 - f, gc[j], lb[a], ll[a], l0, per, lam, j, I, L)
    return I, L


@njit(parallel=True, cache=True)
def _level(q, wt, gc, lb, ll, l0, per, lam, j, I, L):
    nb = lb.shape[2]
    for a in prange(len(q)):
        u = (np.arctan2(q[a, 1], q[a, 0]) + np.pi) / (2 * np.pi); v = (np.pi / 2 - np.arcsin(min(max(q[a, 2], -1.), 1.))) / np.pi
        for c in range(len(lam)):
            x = (np.log2(max(lam[c] * gc[a], 1e-9)) - l0) * per
            if x < 0 or x >= nb - 1: continue
            i = int(x); f = x - i; I[j[a], c] += wt[a] * np.exp(_tap(lb, u, v, i) * (1 - f) + _tap(lb, u, v, i + 1) * f)
        for c in range(ll.shape[2]): L[j[a], c] += wt[a] * _tap(ll, u, v, c)


@njit(cache=True)
def _det(a, b, c): return a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])


@njit(cache=True)
def _find(Q, g, ok, V, X, Y, n, start, nl):
    I = []; PX = []; PY = []; GG = []; MU = []; nw = 2 * nl; h, w = Q.shape[:2]
    for j in range(h - 1):
        for i in range(w - 1):
            for t in range(2):
                a = (j, i); b = (j + 1, i) if t else (j, i + 1); c = (j + 1, i + 1)
                if not (ok[a] and ok[b] and ok[c]): continue
                A, B, D = Q[a], Q[b], Q[c]; m = A + B + D; r = np.sqrt((m * m).sum())
                if r < 1e-6: continue
                m /= r; co = min((A * m).sum(), (B * m).sum(), (D * m).sum())
                if co < .2: continue                       # a cell that spans most of the sky: its stars are beyond resolving
                dt = _det(A, B, D)
                if dt == 0: continue
                rad = np.arccos(min(co, 1.)) + 1e-7; lat = np.arcsin(min(max(m[2], -1.), 1.)); lon = np.arctan2(m[1], m[0]); mu = abs(_det(V[a], V[b], V[c]) / dt)
                r0 = max(int((np.pi / 2 - lat - rad) / np.pi * nl), 0); r1 = min(int((np.pi / 2 - lat + rad) / np.pi * nl), nl - 1); full = abs(lat) + rad >= np.pi / 2 - .01
                dl = np.pi if full else np.arcsin(min(np.sin(rad) / np.cos(lat), 1.)); c0 = int(np.floor((lon - dl + np.pi) / (2 * np.pi) * nw)); c1 = int(np.floor((lon + dl + np.pi) / (2 * np.pi) * nw))
                if full or c1 - c0 >= nw - 1: c0 = 0; c1 = nw - 1
                for y in range(r0, r1 + 1):
                    for x in range(c0, c1 + 1):
                        z = y * nw + x % nw
                        for s in range(start[z], start[z + 1]):
                            p = n[s]
                            if (p * m).sum() < co - 1e-7: continue
                            u = _det(p, B, D) / dt; v = _det(A, p, D) / dt; q = _det(A, B, p) / dt
                            if u < 0 or v < 0 or q < 0: continue
                            k = u + v + q; I.append(s); PX.append((u * X[a] + v * X[b] + q * X[c]) / k); PY.append((u * Y[a] + v * Y[b] + q * Y[c]) / k); GG.append((u * g[a] + v * g[b] + q * g[c]) / k); MU.append(mu)
    return np.array(I, np.int64), np.array(PX), np.array(PY), np.array(GG), np.array(MU)


def footprint(Q, px):
    """Smaller side of a pixel's patch on the sky from neighbour differences: sharp along an arc, calm across it."""
    a = np.linalg.norm(np.diff(Q, axis=1, append=Q[:, -2:-1]), axis=-1); b = np.linalg.norm(np.diff(Q, axis=0, append=Q[-2:-1]), axis=-1); return np.sqrt(np.maximum(a * b, 1e-18))


def flat_view(sky, cam, beta, sw=O.Switches(), stars=True, sig=.55, ss=2):
    """The sky from a ship at velocity beta."""
    img = np.zeros((cam.h, cam.w, 3))
    for k in range(ss):
        d, ok = cam.grid(1, ((k + .5) / ss, ((k * .618) % 1 + .5 / ss) % 1)); n, gc, gain, g = O.see(d, beta, sw); ga = O.to_stars(d, np.asarray(beta, float) * sw.aberration)[1]; x = sky.diffuse(n, gc, gain, cam.pix * ga); img += np.where(ok[..., None], x, 0) / ss
    if stars: sky.stars_flat(img, cam, beta, sw, sig)
    return img


def map_view(sky, cam, Q, g, dark, mesh=None, m=4, sw=O.Switches(), sig=.55, stars=True):
    """The sky through a full map (Q, g, dark) at pixel centres; mesh = (Q, g, ok) on corners every m pixels, for the stars."""
    gc = np.maximum(g, 1e-9)**sw.colour; gain = np.maximum(g, 1e-9)**(4 * sw.beaming) / gc; img = sky.diffuse(Q, gc, gain, footprint(Q, cam.pix)); img[dark] = 0
    if stars and mesh is not None: sky.stars_mesh(img, cam, *mesh, m, sig, sw)
    return img
