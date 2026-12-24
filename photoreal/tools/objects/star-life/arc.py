"""The migration arc: cells on their way out to the quarry and back, as strands with true numbers, times, speeds and driving faces.

Lengths in star radii, z the star's spin axis, the quarry's orbit in the plane z = 0. Way out: up the open field near a pole to where the field lets go (the source
surface), then a turn towards the place where the planet WILL be. Speed grows for half the way and falls for the other half, so strands thin out in the middle. Near the
star every drive points at the star, near the planet at the planet, whichever way a cell goes: leaving and braking push the same way. Way back: to the star's sunward
middle latitudes, where light is strongest from a cell's side of the planet.
"""
import numpy as np
from infected import *
import threads as TH
C0, RSUN, AU = 299792458., 6.957e8, 1.495978707e11
SIG = np.pi * 25e-12                                                          # shadow of one cell, m2
BAND, L26 = .5e-6, 26e-6                                                      # width and middle of the filter that holds the line, m
H_, K_ = 6.62607015e-34, 1.380649e-23


def planck(lam, T): return 2 * H_ * C0**2 / lam**5 / np.expm1(H_ * C0 / (lam * K_ * np.asarray(T, float)))
def lobe(c): return 3 / (16 * np.pi) * (1 + c)**2                             # cell.ts
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def wave(g, x, n, k, fall=.8):
    """n smooth random curves of about k bends read at places x [n, m] in 0..1, unit variance."""
    o = np.zeros(x.shape); s = 0
    for j in range(1, k + 1): a = j**-fall; s += a * a; o += a * (g.normal(size=(n, 1)) * np.cos(np.pi * j * x) + g.normal(size=(n, 1)) * np.sin(np.pi * j * x))
    return o / np.sqrt(s)


class Arc:
    """rec: a record of rules.ts. planet: the quarry's angle on its orbit (rad); au its distance; Rp its radius, m; wide: half-width of the stream mid-way, star radii (OURS: 1.5 % of the way, as if thrusts differ by a few per cent)."""

    def __init__(self, L, rec, planet=0., au=.7233, Rp=6.052e6, year=224.7, n=1600, seed=1, t=0., wide=2.3):
        a = rec['arc']; self.L, self.R, self.T, self.t = L, L.star.radius * RSUN, a['flight'], t; self.d = au * AU / self.R; self.Rp, self.w, self.pl, self.wide = Rp / self.R, 2 * np.pi / (year * 86400), planet, wide; self.now = self.place(0)
        self.sets = [self.strands(np.random.default_rng([seed, k]), m, k, a[q], a[p]) for k, m, q, p in ((1, n, 'out', 'powerOut'), (0, n // 2, 'back', 'powerBack'))] if a['out'] > 0 else []

    def place(self, s): q = self.pl + self.w * s; return self.d * np.array([np.cos(q), np.sin(q), 0. * q])

    def roots(self, g, n, out):
        """Where strands begin: a few roots, each a tuft of neighbouring field lines."""
        k = max(n // 34, 3); own = g.integers(0, k, n); size = np.exp(g.normal(0, .5, k)); q = []
        if out:
            while sum(map(len, q)) < k: r = unit(g.normal(0, 1, (300, 3)) * [.34, .34, .05] + [0, 0, 1.]); P, I = TH.lines(self.L, r * 1.0005, 40); q.append(r[(I[:, 1] > .5) & (np.linalg.norm(P[:, -1], axis=1) > 2)])
            r = np.concatenate(q)[:k]
        else: la, lo = g.normal(0, .40, k), self.pl + g.normal(.1, .55, k); r = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
        f = unit(r[own] + g.normal(0, .034, (n, 3)) * size[own, None]); P, I = TH.lines(self.L, f * 1.0005, 40)
        # field lines that do not leave are not followed: such cells go straight up
        up = f[:, None] * np.linspace(1, 2.4, 40)[None, :, None]; ok = (I[:, 1] > .5) & (np.linalg.norm(P[:, 0], axis=1) < 1.05) & (np.linalg.norm(P[:, -1], axis=1) > 2); P[~ok] = up[~ok]; return P, own, k

    def strands(self, g, n, out, rate, watts):
        P, own, k = self.roots(g, n, out); sg = 1 if out else -1; goal = self.now; head = unit(goal); e = np.cross([0, 0, 1.], head); z = np.array([0, 0, 1.])
        off = g.normal(0, 1, (n, 2)) * self.Rp * .42; B = goal + off[:, :1] * e + off[:, 1:] * z; A = P[:, -1]; da = unit(P[:, -1] - P[:, -2]) * self.d * (.32 if out else .22); db = head * self.d * .85 - sg * e * self.d * .16 - z * self.d * (.10 if out else .02)
        T = np.linspace(0, 1, 260)[None, 1:, None]; q = (2 * T**3 - 3 * T**2 + 1) * A[:, None] + (T**3 - 2 * T**2 + T) * da[:, None] + (3 * T**2 - 2 * T**3) * B[:, None] + (T**3 - T**2) * db; V = np.concatenate([P, q], 1)
        s = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(V, axis=1), axis=-1), 1)], 1); M = 520; u = np.linspace(0, 1, M); f = np.where(u < .5, .5 * (2 * u)**3, 1 - .5 * (2 - 2 * u)**3)                                    # fine near both ends
        W = np.stack([[np.interp(f * s[i, -1], s[i], V[i, :, c]) for c in range(3)] for i in range(n)]).transpose(0, 2, 1); F = np.broadcast_to(f, (n, M)); S = s[:, -1:]
        # Sideways: strands stray by small differences in push, gather in braids that wind about each other, and draw together at the end.
        env = self.wide * (4 * F * (1 - F))**.85; tan = unit(np.gradient(W, axis=1)); e1 = unit(np.cross(tan, z)); e2 = np.cross(tan, e1); r = [np.random.default_rng([int(g.integers(1 << 30)), j]) for j in range(4)]
        for j, ax in enumerate((e1, e2)): W = W + (env * (.62 * wave(r[j], F[:k], k, 5)[own] + .26 * wave(r[j + 2], F, n, 9)) * (1 if j == 0 else .7))[..., None] * ax
        u_ = np.where(F < .5, .5 * np.sqrt(2 * F), 1 - .5 * np.sqrt(2 - 2 * F)); W = W + (sg * self.w * self.T * self.d * u_ * (1 - u_)**2)[..., None] * e          # each cell is bound for where the planet will be when it lands and must have the planet's speed by then; seen at one moment the stream is bowed by v T u (1-u)^2 (DERIVED)
        rr = np.linalg.norm(W, axis=-1, keepdims=True); W = W / rr * np.maximum(rr, 1.0005); tan = unit(np.gradient(W, axis=1)); h = np.linalg.norm(W, axis=-1) - 1
        # time on the way, speed, lumps that travel with the cells
        D = S * self.R; half = np.where(F < .5, F, 1 - F); v = np.sqrt((2 * D / self.T * np.sqrt(2 * half))**2 + 1.2e4**2); tt = np.where(F < .5, .5 * np.sqrt(2 * F), 1 - .5 * np.sqrt(2 - 2 * F)) * self.T; x = ((tt if out else self.T - tt) - self.t) / 86400
        lump = np.exp(.55 * np.sin(2 * np.pi * x / 1.9 + g.uniform(0, 6.28, k)[own, None]) + .45 * np.sin(2 * np.pi * x / .47 + g.uniform(0, 6.28, k)[own, None] + g.normal(0, .5, (n, 1))) + .30 * np.sin(2 * np.pi * x / .16 + g.uniform(0, 6.28, (n, 1))) - .3)
        wide = ((.0016 + .0042 * np.clip(h, 0, 4)) * (1 - .93 * F**40) + .024 * env) * np.exp(g.normal(0, .55, (n, 1))); share = np.exp(g.normal(0, 1.1, n)); share /= share.sum(); dens = rate * share[:, None] * lump / (np.pi * (wide * self.R)**2 * v)          # cells / m3 on the axis of a strand
        mid = .5 + g.normal(0, .022, (n, 1)); push = sm(.0, .035, np.abs(F - mid)); face = tan * np.where(F < mid, -1., 1.)[..., None]; return W, wide, dens, face, push * watts / max(rate, 1e-30) / self.T

    def draw(self, cam, ball=1.):
        """W/m2/sr in the line, and optical depth in visible light."""
        o = np.zeros((cam.h, cam.w, 2), np.float32)
        for W, wide, dens, face, watt in self.sets:
            to = unit(cam.eye - W); j = dens * watt * lobe(np.sum(face * to, -1)) * self.R; o += TH.draw(cam, np.concatenate([W, wide[..., None], j[..., None], (dens * SIG * self.R)[..., None]], -1), ball)
        return o


def heat(L, cam, through):
    """The star's own heat in the filter, W/m2/sr: Planck at the surface's temperature, .87 of the visible one because 26 um light leaves from higher up (PRIOR), and Planck at 370 K from the shells in front of it."""
    y, x = np.mgrid[:cam.h, :cam.w]; d = unit(cam.f + ((x + .5 - cam.w / 2) * cam.pix)[..., None] * cam.r - ((y + .5 - cam.h / 2) * cam.pix)[..., None] * cam.u); b = d @ cam.eye; c = cam.eye @ cam.eye - 1; q = b * b - c; on = (q > 0) & (b < 0); o = np.zeros((cam.h, cam.w)); n = cam.eye + d[on] * (-b[on] - np.sqrt(q[on]))[:, None]
    T = L.surface(n, cam.pix * np.linalg.norm(cam.eye) * .6)[:, 0].astype(float) * .87; edge = np.clip(q[on] / (2 * np.sqrt(np.maximum(np.linalg.norm(cam.eye)**2 - 1, 1e-9)) * cam.pix * 1.2), 0, 1) if False else 1.; o[on] = planck(L26, T) * BAND * edge; hot = planck(L26, 370.) * BAND; return o * through + (1 - through) * hot * on
HEAT, LINE = np.array([1., .47, .16]), np.array([.46, .86, 1.])                # false colours: heat amber, drive line pale blue
