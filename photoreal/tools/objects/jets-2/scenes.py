"""Set-ups for the flow solver: what goes in, what it runs into. Each scene is built from a seed alone."""
import numpy as np
from flow import *


def noise3(shape, seed, slope=-11 / 3, kmin=1.5, box=None):
    """Gaussian field, unit variance, power law spectrum; kmin in waves across the shortest side."""
    g = np.random.default_rng(seed); s = np.array(shape); m = s.min(); k = [np.fft.fftfreq(n) * m for n in s[:2]] + [np.fft.rfftfreq(s[2]) * m]; r = np.sqrt(k[0][:, None, None]**2 + k[1][None, :, None]**2 + k[2][None, None, :]**2).astype(np.float32)
    f = np.fft.rfftn(g.standard_normal(shape, dtype=np.float32)); f *= np.where(r >= kmin, np.maximum(r, kmin)**(slope / 2), 0); a = np.fft.irfftn(f, shape).astype(np.float32); return a / a.std()


def wander(g, n, tau, dt):
    """Smooth random walk that forgets over tau: unit variance, sampled every dt."""
    k = np.fft.rfftfreq(n, dt); f = np.fft.rfft(g.standard_normal(n)) / (1 + (k * tau * 2 * np.pi)**2); a = np.fft.irfft(f, n); return a / a.std()


class YoungStar:
    """Jet of a young star into its envelope. Units: 100 au, 100 km/s (time 4.74 yr), density 1 = n0 H per cm3."""
    Tu = 7.9e5
    def __init__(s, n=320, seed=1, length=192., n0=1000., v=3., amp=.17, period=9., fast=2.2, turn=.045, wide=.3, rj=1.05, amb=.06, clump=.75, contrast=1., bj=0., cav=1.):
        g = np.random.default_rng(seed); s.g = g; nx = n; ny = nz = int(round(n * wide / 16)) * 16; dx = length / nx; s.v, s.amp, s.turn, s.seed, s.rj = v, amp, turn, seed, max(rj, 1.9 * dx); f = s.f = Flow((nz, ny, nx), ns=2, dx=dx, bc=(1, 0, 0, 0, 0, 0), vmax=2.2 * v, rhomin=1e-4, pmin=2 / s.Tu); q = f.q
        z, y, x = np.meshgrid(*[(np.arange(m) + .5 - o) * dx for m, o in ((nz, nz / 2), (ny, ny / 2), (nx, 0))], indexing='ij', sparse=True); r = np.sqrt(y * y + z * z); R = np.sqrt(r * r + x * x) + 1.
        # envelope thins outward; an older, slower wind has cleared a bowl in it
        env = (R / 20)**-1.5 + .35; bowl = r - cav * (2.2 * np.sqrt(x + 1.5)); wob = noise3((nz, ny, nx), seed + 11, kmin=2.5); wall = 1 / (1 + np.exp(-(bowl + .7 * wob) / .8)); fade = 1 / (1 + (R / 75)**4); wall = 1 - (1 - wall) * fade
        c = np.exp(clump * noise3((nz, ny, nx), seed + 5, slope=-3.2, kmin=2.) - clump**2 / 2); q[RHO] = np.minimum(amb * env * c * (.12 + .88 * wall), 6.); p0 = amb * 1500 / s.Tu; q[P] = p0; f.quiet = p0; f.eps = 3e-2
        s.bj = bj  # no field here: the look of these flows comes from cooling, and a weak field in cold gas costs accuracy (see the document)
        f.src = Src(Tu=s.Tu, kc=n0 * 6.4e-5, Tfl=7000., tmin=.6 * dx / .15, loss0=0, reacc=0); f.local = True; f.light = np.zeros((3, nz, ny, nx), np.float32)
        # history of the source: a slow beat, a quick one and a random part, for speed; the axis wanders
        s.dt = .1; N = 4096; t = np.arange(N) * s.dt; a = wander(g, N, period * .35, s.dt) * .8; saw = lambda P, ph: 1 - 2 * ((t / P + ph + .22 * np.sin(2 * np.pi * t / P / 3.7 + ph * 9)) % 1)
        s.vt = v * np.clip(1 + amp * (.55 * saw(period * g.uniform(.8, 1.25), g.random()) + .5 * a + contrast * .32 * np.sin(2 * np.pi * t / fast + 3 * wander(g, N, fast, s.dt))), .45, 1.6); s.rt = np.exp(.45 * wander(g, N, fast * .5, s.dt)); s.ay = turn * wander(g, N, period * 1.6, s.dt); s.az = turn * wander(g, N, period * 1.6, s.dt)
        k = 64; s.nz = noise3((k * 4, k, k), seed + 3, slope=-3., kmin=2.); s.y, s.z = [np.broadcast_to(a, (nz, ny)) for a in (y[0, :, 0][None, :], z[:, 0, 0][:, None])]; s.tile = k
        f.plane[0] = np.ascontiguousarray(q[:, :, :, 0].copy()); s.amb = f.plane[0].copy(); f.keep = np.zeros_like(f.act); f.keep[(np.sqrt(z * z + y * y)[::16, ::16, 0] < s.rj * 4 + 16 * dx), 0] = 1; s.inlet()

    def inlet(s):
        f = s.f; i = min(int(f.t / s.dt), len(s.vt) - 1); v, d, ay, az = s.vt[i], s.rt[i], s.ay[i], s.az[i]; pl = f.plane[0]; pl[:] = s.amb; Y, Z = s.y, s.z; r = np.sqrt(Y * Y + Z * Z) / s.rj; w = 1 / (1 + np.exp((r - 1) * 5 * max(1, s.rj / f.dx / 3))); k = s.tile
        sl = s.nz[int(f.t * s.v / (2. * s.rj) * 8) % (4 * k)]; n = sl[((Z / s.rj * 10).astype(int)) % k, ((Y / s.rj * 10).astype(int)) % k]  # uneven across its width: clumps smaller than the jet
        pl[RHO] = pl[RHO] * (1 - w) + w * d * np.exp(.55 * n - .15); pl[U] = v * w * (1 + .05 * n); pl[V] = v * (ay + .02 * Y / s.rj) * w; pl[W] = v * (az + .02 * Z / s.rj) * w; pl[P] = np.maximum(pl[P], d * 8000 / s.Tu * w); b = s.bj * v * w * np.minimum(r, 1) * np.exp(-np.maximum(r - .6, 0)**2 * 6); R = np.maximum(r, 1e-3) * s.rj; pl[BY] = pl[BY] * (1 - w) - b * Z / R; pl[BZ] = b * Y / R; pl[TR] = w

    def step(s): s.inlet(); return s.f.step()

    def done(s, stop=None): return s.f.n % 20 == 0 and s.head() > (stop or .93)
    def keep(s): f = s.f; m = f.light.max(); return dict(light=(f.light / m * 3e4).astype(np.float32), scale=m / 3e4, rho=f.q[RHO], tr=f.q[TR], u=f.q[U], T4=f.q[P] / f.q[RHO] * s.Tu / 1e4)

    def head(s): m = np.nonzero(np.abs(s.f.q[U]).max((0, 1)) > .1)[0]; return m.max() / s.f.nx if len(m) else 0.


def lines(light, rho=None):
    """Energy radiated in three temperature bands -> strengths of H-alpha, [S II] with [O I], [O III]. Shares are rounded from planar shock models (PRIOR, +-50%)."""
    a, b, c = light; return np.stack([.05 * a + .22 * b + .10 * c, .01 * a + .06 * b + .30 * c, .09 * a + .01 * b])


class RadioJets:
    """Light jets into hot gas. Units: jet radius-like length 1 = `kpc` kpc, density 1 = gas at the galaxy's core, sound speed of that gas = 1.
    kind 'double': fast, light, straight; 'plume': slow, wide shear layer, growing bends; 'tail': two jets bent by a wind; 'kpc': a jet inside its galaxy.
    Newtonian flow; the beam's speed stands for its momentum, and beaming is applied afterwards."""
    PRE = dict(double=dict(shape=(.5, .5), length=60., v=24., rho=.0085, rj=.9, core=16., beta=.55, wob=.05, bj=.5),
               plume=dict(shape=(.5, .5), length=60., v=9., rho=.03, rj=1.1, core=9., beta=.42, wob=.10, bj=.35),
               kpc=dict(shape=(.3, .3), length=40., v=16., rho=.03, rj=1.5, core=30., beta=.4, wob=.05, bj=.7))
    def __init__(s, n=256, seed=1, kind='double', loss0=.0014, over=1.4, **kw):
        p = dict(s.PRE[kind]); p.update(kw); g = s.g = np.random.default_rng(seed + 100); s.p, s.kind = p, kind; nx = n; ny, nz = [int(round(n * a / 16)) * 16 for a in p['shape']]; dx = p['length'] / nx
        f = s.f = Flow((nz, ny, nx), ns=2, dx=dx, bc=(1, 0, 0, 0, 0, 0), vmax=3. * p['v'], rhomin=1e-5, pmin=1e-4, cfl=.36); q = f.q; s.rj = max(p['rj'], 2.4 * dx); s.v = p['v']
        z, y, x = np.meshgrid(*[(np.arange(m) + .5 - o) * dx for m, o in ((nz, nz / 2), (ny, ny / 2), (nx, 0))], indexing='ij', sparse=True); R2 = x * x + y * y + z * z; c = p['core']; b = p['beta']; rho = (1 + R2 / c**2)**(-1.5 * b)
        q[P] = .6 * rho; q[RHO] = rho * np.exp(.12 * noise3((nz, ny, nx), seed + 9, kmin=2.)); f.src = Src(Tu=1, Tfl=1, kc=0, gc=.6 * 3 * b, grc=c, cx=0, cy=ny * dx / 2, cz=nz * dx / 2, loss0=loss0, reacc=.35); f.local = True
        A = [noise3((nz, ny, nx), seed + 20 + i, kmin=3.) for i in range(3)]; d = lambda a, ax: np.gradient(a, dx, axis=ax); B = [d(A[2], 1) - d(A[1], 0), d(A[0], 0) - d(A[2], 2), d(A[1], 2) - d(A[0], 1)]; rm = np.sqrt(sum((a * a).mean() for a in B)); 
        for i in range(3): q[BX + i] = B[i] / rm * np.sqrt(2 * .02 * .6) * np.sqrt(rho)
        f.quiet = 0.; f.eps = .04; s.dt = .02; N = 1 << 15; tc = s.rj * 2; s.ay, s.az = [p['wob'] * (.7 * wander(g, N, tc * 2., s.dt) + .5 * wander(g, N, tc * .5, s.dt)) for _ in (0, 1)]; s.vt = np.exp(.10 * wander(g, N, tc * .35, s.dt)); s.over = over; s.n3 = noise3((256, 64, 64), seed + 3, slope=-3., kmin=2.); s.face(); s.inlet()

    def face(s):
        f = s.f; s.amb = np.ascontiguousarray(f.q[..., 0].copy()) if f.n == 0 else np.repeat(np.repeat(s.amb, 2, 1), 2, 2); f.plane[0] = s.amb.copy(); y, z = [(np.arange(m) + .5 - m / 2) * f.dx for m in (f.ny, f.nz)]; s.y, s.z = [np.broadcast_to(a, (f.nz, f.ny)) for a in (y[None, :], z[:, None])]
        f.keep = np.zeros_like(f.act); f.keep[((s.y**2 + s.z**2)[::16, ::16] < (3 * s.rj + 16 * f.dx)**2), 0] = 1

    def refine(s): s.f.refine(); s.face()

    def inlet(s):
        f = s.f; i = min(int(f.t / s.dt), len(s.ay) - 1); pl = f.plane[0]; pl[:] = s.amb; pl[U:W + 1] = np.minimum(f.q[U:W + 1, :, :, 0], 0) * np.array([1, 0, 0])[:, None, None]; r = np.sqrt(s.y**2 + s.z**2); u = r / s.rj; w = 1 / (1 + np.exp(np.clip((u - 1) * 2.5 * s.rj / f.dx, -50, 50))); v = s.v * s.vt[i]; p = s.p
        n = s.n3[int(f.t * s.v / s.rj * 6) % 256][(s.z / s.rj * 10).astype(int) % 64, (s.y / s.rj * 10).astype(int) % 64]
        pl[RHO] = pl[RHO] * (1 - w) + w * p['rho']; sh = 1 - .35 * np.minimum(u, 1)**2; pl[U] = pl[U] * (1 - w) + v * w * sh; pl[V] = v * w * (s.ay[i] + .03 * n + .05 * s.y / s.rj); pl[W] = v * w * (s.az[i] + .05 * s.z / s.rj); pj = s.over * s.amb[P]; pl[P] = pl[P] * (1 - w) + w * pj; b = p['bj'] * np.sqrt(2 * .6 * s.over) * w; k = np.minimum(u, 1) / np.maximum(r, 1e-6); pl[BY] = -b * s.z * k; pl[BZ] = b * s.y * k; pl[BX] = .7 * b; pl[TR] = w; pl[LOSS] = 0

    def step(s): s.inlet(); return s.f.step()
    def head(s): m = np.nonzero((s.f.q[TR] > .02).any((0, 1)))[0]; return m.max() / s.f.nx if len(m) else 0.
    def done(s, stop=None): return s.f.n % 20 == 0 and s.head() > (stop or .92)
    def keep(s): q = s.f.q; return dict(rho=q[RHO], p=q[P], tr=q[TR], loss=q[LOSS], bx=q[BX], by=q[BY], bz=q[BZ], u=q[U], v=q[V], w=q[W])


class BentTail(RadioJets):
    """Two opposite jets from a galaxy that moves through hot gas: in its own frame a wind blows along +x. Source at (cx, middle)."""
    def __init__(s, n=256, seed=1, wind=1.5, v=16., rho=.02, rj=.55, length=60., wide=(.5, .5), cx=5., loss0=.0014, over=1.6, wob=.10, bj=.4, tilt=.25, gust=.45):
        g = s.g = np.random.default_rng(seed + 100); nx = n; ny, nz = [int(round(n * a / 16)) * 16 for a in wide]; dx = length / nx; f = s.f = Flow((nz, ny, nx), ns=2, dx=dx, bc=(1, 0, 0, 0, 0, 0), vmax=3 * v, rhomin=1e-5, pmin=1e-4, cfl=.36); q = f.q; s.p = dict(rho=rho, bj=bj); s.v, s.rj, s.over, s.wind, s.cx, s.tilt = v, rj, over, wind, cx, tilt
        a = [noise3((nz, ny, nx), seed + 30 + i, kmin=1.6, slope=-4.2) for i in range(3)]; q[RHO] = np.exp(.15 * noise3((nz, ny, nx), seed + 9, kmin=2.)); q[P] = .6; q[U] = wind + .5 * gust * a[0]; q[V] = gust * a[1]; q[W] = gust * a[2]; B = [np.gradient(a[2], axis=1) - np.gradient(a[1], axis=0), np.gradient(a[0], axis=0) - np.gradient(a[2], axis=2), np.gradient(a[1], axis=2) - np.gradient(a[0], axis=1)]; rm = np.sqrt(sum((b * b).mean() for b in B))
        for i in range(3): q[BX + i] = B[i] / rm * np.sqrt(2 * .02 * .6)
        f.src = Src(Tu=1, Tfl=1, kc=0, gc=0, grc=1, loss0=loss0, reacc=.35); f.local = True; s.dt = .02; N = 1 << 15; s.ay, s.az = [wob * wander(g, N, 1.5, s.dt) for _ in (0, 1)]; s.vt = np.exp(.10 * wander(g, N, .4, s.dt)); s.far = q[:, :, :, :64 if n >= 64 else n].copy(); s.turb = q[:, :, :, ::1].mean(-1); s.face()

    def face(s):
        f = s.f; f.plane[0] = np.ascontiguousarray(f.q[..., 0].copy()) if f.n == 0 else np.repeat(np.repeat(s.pl0, 2, 1), 2, 2); s.pl0 = f.plane[0].copy(); m = max(3., s.rj / f.dx * 1.6); lx = int(np.ceil(m)) + 2; ix, iy, iz = int(s.cx / f.dx), f.ny // 2, f.nz // 2; s.win = (slice(iz - lx, iz + lx), slice(iy - lx, iy + lx), slice(ix - lx, ix + lx)); z, y, x = np.meshgrid(*[(np.arange(-lx, lx) + .5) * f.dx for _ in range(3)], indexing='ij'); d = np.array([np.sin(s.tilt) * .6, np.cos(s.tilt), np.sin(s.tilt)]); d /= np.linalg.norm(d); h = x * d[0] + y * d[1] + z * d[2]; px, py, pz = x - h * d[0], y - h * d[1], z - h * d[2]; r = np.sqrt(px**2 + py**2 + pz**2); rj = max(s.rj, 1.9 * f.dx)
        s.n = (d, h, r, px, py, pz, (r < rj * 1.05) & (np.abs(h) < rj * 1.5), rj)

    def refine(s): s.f.refine(); s.face()

    def step(s):
        f = s.f; i = min(int(f.t / s.dt), len(s.ay) - 1); d, h, r, px, py, pz, m, rj = s.n; q = f.q[(slice(None),) + s.win]; sg = np.where(h > 0, 1., -1.); v = s.v * s.vt[i] * np.where(h > 0, 1., s.vt[(i + 999) % len(s.vt)]) * (1 - .3 * (r / rj)**2) * np.clip(np.abs(h) / (.4 * rj), 0, 1); w = s.ay[i], s.az[i]; b = s.p['bj'] * np.sqrt(2 * .6 * s.over) * np.minimum(r / rj, 1) / np.maximum(r, 1e-6)
        S = {RHO: s.p['rho'], P: .6 * s.over, U: v * (sg * d[0] + w[0] * .5), V: v * sg * d[1], W: v * (sg * d[2] + w[1]), BX: b * (d[1] * pz - d[2] * py), BY: b * (d[2] * px - d[0] * pz), BZ: b * (d[0] * py - d[1] * px), PSI: 0., TR: 1., LOSS: 0.}
        for k, a in S.items(): q[k][m] = np.broadcast_to(a, m.shape)[m]
        return f.step(cmin=s.v * 1.3)
