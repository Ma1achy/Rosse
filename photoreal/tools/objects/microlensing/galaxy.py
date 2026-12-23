"""Lenses and sources as the model already holds them: masses and shapes from src/photometric/milky-way.ts, everything else
from the initial mass function and age. No rate or optical depth appears here. Frame as in milky-way.ts: Galactic Centre
at the origin, Sun on +x, north up; longitude 90 is +y; the disc turns towards +y at the Sun. Lengths kpc, speeds km/s.
APPROXIMATE as a model of the Milky Way; the integrals over it are exact to sampling noise."""
import numpy as np
from units import *

SUN = np.array([8.2, 0, .0208]); VSUN = np.array([-11.1, 245., 7.25])   # velocity: PRIOR
M_STARS, M_BULGE, M_HALO = 5e10, 1.55e10, 1.4e9
THICK = .12 * np.exp(8.2 / 2.0 - 8.2 / 2.6)       # central surface density ratio from the local 12 per cent
_thin = (M_STARS - M_BULGE) / (1 + THICK * (2.0 / 2.6)**2)
BAR = np.deg2rad(27)
THIN, THICKD, BULGE, SHALO, DARK = range(5)
RS, RHO_SUN = 16., 7.9e6                             # dark halo as in black-holes.md 6.3 (Msun/kpc^3)


def _bar(x, y):                                       # near end towards +y
    c, s = np.cos(BAR), np.sin(BAR); return c * x + s * y, -s * x + c * y


def density(p):
    """Msun/kpc^3 of each component at points (..., 3). Shape (5, ...)."""
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); R = np.hypot(x, y); r = np.sqrt(R * R + z * z + .01)
    u, v = _bar(x, y); s = np.sqrt((u / .70)**2 + (v / .44)**2 + (z / .18)**2)
    thin = _thin / (4 * np.pi * 2.6**2 * .3) * np.exp(-R / 2.6 - np.abs(z) / .3)
    thick = _thin * THICK * (2.0 / 2.6)**2 / (4 * np.pi * 2.0**2 * .9) * np.exp(-R / 2.0 - np.abs(z) / .9)
    bulge = M_BULGE / (8 * np.pi * .70 * .44 * .18) * np.exp(-s)
    halo = M_HALO / (4 * np.pi * 21.4) * np.maximum(np.sqrt(R * R + (z / .7)**2), 1.)**-3 * np.exp(-r / 40)
    q = r / RS; q0 = 8.2 / RS; dark = RHO_SUN * q0 * (1 + q0)**2 / (q * (1 + q)**2)
    return np.stack([thin, thick, bulge, halo, dark])


def kinematics(p, comp):
    """Mean velocity and dispersion (vR, vphi, vz) of component comp. PRIOR values, usual in bulge models."""
    p = np.asarray(p, float); comp = np.asarray(comp); R = np.maximum(np.hypot(p[..., 0], p[..., 1]), 1e-6)
    vc = 233 * np.tanh(R / 1.0); f = np.exp(-(R - 8.2) / 9.)
    drift = np.select([comp == THIN, comp == THICKD, comp == BULGE], [vc - 12 * f, vc - 45 * f, np.minimum(45 * R, 120)], 0.)
    s = np.stack([np.select([comp == THIN, comp == THICKD, comp == BULGE, comp == SHALO], a, 156.) for a in
                  ([36 * f, 65 * f, 115, 150.], [25 * f, 50 * f, 105, 80.], [19 * f, 40 * f, 100, 80.])], -1)
    er = np.stack([p[..., 0] / R, p[..., 1] / R, 0 * R], -1); ef = np.stack([-er[..., 1], er[..., 0], 0 * R], -1)
    return drift[..., None] * ef, s, er, ef


def velocity(p, comp, g):
    """g: three unit normals per point."""
    m, s, er, ef = kinematics(p, comp); d = s * g
    return m + d[..., :1] * er + d[..., 1:2] * ef + d[..., 2:] * np.array([0, 0, 1.])


# --- what the lenses are ---------------------------------------------------------------------------
KINDS = ['planet', 'brown dwarf', 'star', 'white dwarf', 'neutron star', 'black hole', 'primordial hole']
PLANET, BD, STAR, WD, NS, BH, PBH = range(7)


def multiplicity(m): return np.interp(np.log10(m), [-1.1, -.7, 0, .3, 1.2], [.15, .23, .46, .68, .96])


def census(old, n=4000, planets=21., ns_min=8., bh_min=25.):
    """Objects per solar mass of stars now present: (mass, number, kind). old: one burst 10 Gyr ago, else steady for 10 Gyr.
    Kroupa mass function; planets 0.33-6660 Earth masses per star with dN/dlogM ~ M^-0.96 (its two published totals fix it)."""
    m = np.geomspace(.01, 100, n); f = np.where(m < .08, (m / .08)**-.3, np.where(m < .5, (m / .08)**-1.3, (.5 / .08)**-1.3 * (m / .5)**-2.3))
    f = f * m * np.log(m[1] / m[0]); life = 10 * m**-2.5; alive = (life > 10) * 1. if old else np.minimum(life / 10, 1)
    M, N, K = [m[m < .08], m[m >= .08]], [f[m < .08], (f * alive)[m >= .08]], [BD, STAR]
    for lo, hi, k in ((.8, ns_min, WD), (ns_min, bh_min, NS), (bh_min, 100., BH)):
        s = (m >= lo) & (m < hi) & (alive < 1); x = m[s]
        fm = .109 * x + .394 if k == WD else np.full(len(x), 1.35) if k == NS else 5 + 11 * ((x - bh_min) / (100 - bh_min))**.6
        M.append(fm); N.append((f * (1 - alive))[s]); K.append(k)
    nstar = N[1].sum(); p = np.geomspace(.33, 6660, 400) * MEARTH; w = p**-.96; M.append(p); N.append(planets * nstar * w / w.sum()); K.append(PLANET)
    k = np.concatenate([np.full(len(a), b) for a, b in zip(M, K)]); M = np.concatenate(M); N = np.concatenate(N)
    fb = np.where(k == STAR, multiplicity(np.maximum(M, .08)), 0); tot = np.sum(N * M * (1 + .55 * fb))   # companions, mean mass ratio 0.55
    return M, N / tot, k


CENSUS = {False: census(False), True: census(True)}
OLD = [False, True, True, True, True]


def mean_table(): return {o: float((CENSUS[o][1] * CENSUS[o][0]).sum() / CENSUS[o][1].sum()) for o in CENSUS}


def direction(l, b):
    l, b = np.deg2rad(l), np.deg2rad(b); return np.stack([-np.cos(b) * np.cos(l), np.cos(b) * np.sin(l), np.sin(b)], -1)


def draw_sources(l, b, n, rng, beta=1., dmax=16., mw=True):
    """Distances and velocities of source stars on a sight line; weight rho D^(2-2 beta) (flux-limited main sequence: beta 1)."""
    d = np.linspace(.1, dmax, 800); rho = density(SUN + d[:, None] * direction(l, b))[:4] * d**(2 - 2 * beta)
    w = rho.ravel() / rho.sum(); i = rng.choice(w.size, n, p=w); c, j = np.divmod(i, 800); D = d[j] + (rng.random(n) - .5) * (d[1] - d[0])
    p = SUN + D[:, None] * direction(l, b); return D, velocity(p, c, rng.normal(size=(n, 3)))


def sightline(l, b, n=400000, seed=1, beta=1., pbh=0., mpbh=10., source=None, extra=None, vobs=VSUN, tmax=1e9):
    """Optical depth, event rate (per star per year, u0 < 1) and weighted events by direct integration."""
    rng = np.random.default_rng(seed); u = direction(l, b); D, vs = draw_sources(l, b, n, rng, beta) if source is None else source(n, rng, u)
    x = rng.random(n); dl = D * x; p = SUN + dl[:, None] * u; rho = density(p); rho[DARK] *= pbh
    if extra is not None: rho = np.concatenate([rho, extra[0](p)[None]])
    nc = len(rho); q = np.maximum(rho.sum(0), 1e-30); c = (np.cumsum(rho / q, 0) < rng.random(n)).sum(0).clip(0, nc - 1)
    vl = velocity(p, np.minimum(c, 4), rng.normal(size=(n, 3)))
    if extra is not None: e = c == 5; vl[e] = extra[1](p[e], rng)
    M = np.empty(n); num = np.empty(n); k = np.empty(n, int)
    for comp in range(nc):
        s = c == comp
        if comp == DARK: M[s] = mpbh; num[s] = 1 / mpbh; k[s] = PBH; continue
        m, w, kk = CENSUS[OLD[comp] if comp < 5 else False]
        # half the draws in proportion to number, half to mass, so both short and long events are sampled
        pr = .3 * w / w.sum() + .4 * w * np.sqrt(m) / (w * np.sqrt(m)).sum() + .3 * w * m / (w * m).sum(); j = rng.choice(len(m), s.sum(), p=pr); M[s] = m[j]; num[s] = w[j] / pr[j]; k[s] = kk[j]
    kick = np.where(k == NS, 190., np.where(k == BH, 50., 0)); vl = vl + kick[:, None] * rng.normal(size=(n, 3))      # PRIOR
    st = k == STAR; two = st & (rng.random(n) < multiplicity(np.maximum(M, .08))); q2 = np.where(two, rng.uniform(.1, 1, n), 0.)
    # pairs wider than two rings are two lenses (as in finder.py); projection takes pi/4 off the separation on average
    a = 10**(np.where(M > .5, np.log10(40.), np.log10(25.)) + np.where(M > .5, 1.5, 1.3) * rng.normal(size=n)) * np.sqrt(1 - rng.uniform(-1, 1, n)**2 * rng.random(n))
    wide = two & (a > 2 * einstein(M * (1 + q2), np.maximum(dl, 1e-6), D)[1]); M = np.where(wide, np.where(rng.random(n) < .5, M, M * q2), M * (1 + q2)); num = np.where(wide, 2 * num, num)
    v = vl - (vs * x[:, None] + vobs * (1 - x[:, None])); v = v - (v @ u)[:, None] * u; v = np.linalg.norm(v, axis=1)
    _, re = einstein(M, np.maximum(dl, 1e-6), D)
    dens = q * num / KPC_AU**3; L = D * KPC_AU; tau = dens * np.pi * re**2 * L; gam = dens * 2 * re * v * KMS * YR * L; te = re / (v * KMS)
    ok = te < tmax; return dict(tau=(tau * ok).mean(), gamma=(gam * ok).mean(), te=te, w=gam * ok / n, kind=k, m=M, dl=dl, ds=D, two=two, wide=wide, te_mean=np.sum((gam * te * ok)) / np.sum(gam * ok),
                                tau_err=(tau * ok).std() / n**.5, gamma_err=(gam * ok).std() / n**.5)


# --- the Clouds ------------------------------------------------------------------------------------
def cloud(which):
    """Self-lensing of the LMC or SMC: (source drawer, (density, velocity)). Shapes and masses PRIOR."""
    l, b, d0, m, hz, sv, mu = dict(LMC=(280.5, -32.9, 50., 2.7e9, .35, 25., (1.9, .3)), SMC=(302.8, -44.3, 62., 4.6e8, 4.5, 27., (.77, -1.12)))[which]
    u = direction(l, b); e1 = np.cross([0, 0, 1.], u); e1 /= np.linalg.norm(e1); e2 = np.cross(u, e1)
    bulk = VSUN + d0 * 4.74 * (mu[0] * e1 + mu[1] * e2) + 250 * u
    if which == 'LMC': s0 = m / (2 * np.pi * 1.5**2) * .5; f = lambda s: s0 / (2 * hz) / np.cosh(s / hz)**2       # field-averaged column, half the centre
    else: s0 = m / (2 * np.pi * 1.2**2) * .5; f = lambda s: s0 / (hz * np.sqrt(2 * np.pi)) * np.exp(-s * s / 2 / hz**2)
    def dens(p): return f((p - SUN) @ u - d0)
    def vel(p, rng): return bulk + rng.normal(0, sv, (len(p), 3))
    def src(n, rng, u_):
        s = np.linspace(-15, 15, 4001); w = f(s); s = rng.choice(s, n, p=w / w.sum()); return d0 + s, bulk + rng.normal(0, sv, (n, 3))
    return l, b, src, (dens, vel)
