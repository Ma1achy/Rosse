"""Everything that is not a far sky behind one hole. python3 cases.py surface disc charged fall images mass nested viewer"""
import json, math, os, sys
import numpy as np
from numba import njit, prange
import numeric as N, ours as O, skies as S, truth as T
import scene as C                                    # code under test: gas, spheres, colours
P = O.P; PX = S.PIX; OUT = {}
HERE = os.path.dirname(os.path.abspath(__file__))


def say(case, **k): OUT[case] = {a: (float(b) if np.ndim(b) == 0 and not isinstance(b, str) else b) for a, b in k.items()}; print('%-58s' % case, '  '.join('%s %s' % (a, b if isinstance(b, str) else '%.3g' % b) for a, b in OUT[case].items()), flush=True)
def stats(e):
    e = np.asarray(e); e = e[np.isfinite(e)]
    if not e.size: return dict(compared='none')
    return dict(median=np.median(e), p99=np.percentile(e, 99), worst=e.max())


# ---- a body with a hard surface --------------------------------------------------------------------
@njit(parallel=True, cache=True)
def _surf(x, D, L, Te, opt, sph):
    n = D.shape[0]; o = np.full((n, 3), np.nan)
    for i in prange(n):
        V = np.empty((4 * L.shape[0] + 8, 10)); KN = np.empty((3000, 13)); m, st, _, _, nk = P.trace(x, D[i], L, Te, V, KN, opt)
        for j in range(m):                                                            # as scene.radiance does it
            if V[j, 6] == 0: continue
            l = L[int(V[j, 9])]; hit = False; M, sa = P.rot_to(l[5:8])
            for k in range(int(V[j, 7]) + 1, int(V[j, 8])):
                t, w = C.sphere_on_curve(KN[k - 1], KN[k], l, M, -sa, sph, 6)
                if w >= 0: o[i] = C.curve_world(KN[k - 1], KN[k], t, l, M, -sa) / sph[0, 3]; hit = True; break
            if hit: break
    return o


def surf_ours(r0, R, d, opt=None):
    L, Te = O.one_hole().arrays(); sph = np.array([[0, 0, 0, O.rho_of(R), 1, 1, 0.]]); q = d.shape
    return _surf(np.array([O.rho_of(r0), 0, 0]), np.ascontiguousarray(d.reshape(-1, 3)), L, Te, P.DENSE if opt is None else opt, sph).reshape(q)


def surf_true(r0, R, d):
    """Point of the surface seen: angle swept from r0 down to R before the turning point."""
    ps = np.arccos(np.clip(-d[..., 0], -1, 1)); b = np.maximum(T.impact(r0, ps), 1e-9); ok = (b < R / math.sqrt(1 - 2 / R)) & (d[..., 0] < 0)
    A = np.where(ok, T._arc(np.where(ok, b, 1.), 1 / R, 1 / r0, T._roots(np.where(ok, b, 1.))), np.nan); e = d[..., 1:] / np.maximum(np.hypot(d[..., 1], d[..., 2]), 1e-300)[..., None]
    return np.concatenate([np.cos(A)[..., None], np.sin(A)[..., None] * e], -1), A


def surface():
    for R in (6., 4.):
        for r0 in (100., 20., 8.):
            hw = math.asin(min(R / math.sqrt(1 - 2 / R) * math.sqrt(1 - 2 / r0) / r0, 1)); y = np.linspace(-1.02, 1.02, 301) * math.tan(hw); X, Y = np.meshgrid(y, y); d = np.stack([-np.ones_like(X), X, Y], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
            t, A = surf_true(r0, R, d); k = np.isfinite(A); h = 1e-6; ps = np.arccos(-d[..., 0]); dA = (T._arc(T.impact(r0, ps[k] * (1 - h)), 1 / R, 1 / r0, T._roots(T.impact(r0, ps[k] * (1 - h)))) - A[k]) / (-h * ps[k])
            for nm, opt in (('dense knots', P.DENSE), ('steps only', P.FAST)):
                o = surf_ours(r0, R, d, opt); e = np.full(k.shape, np.nan); e[k] = S.angle(o[k], t[k]) / np.maximum(np.abs(dA), 1) / PX
                lim = np.isfinite(o[..., 0]) != k; cell = (y[1] - y[0]) ; q = stats(e); say('surface R=%g seen from %g, %s (screen px)' % (R, r0, nm), **q, edge_area_px2=lim.sum() * (cell / PX) ** 2, limb_px=hw / PX)


# ---- disc -------------------------------------------------------------------------------------------
@njit(parallel=True, cache=True)
def _disc(x, D, L, Te, opt, nmax):
    n = D.shape[0]; H = np.full((n, nmax, 4), np.nan)
    for i in prange(n):
        V = np.empty((4 * L.shape[0] + 8, 10)); KN = np.empty((3000, 13)); m, st, _, _, nk = P.trace(x, D[i], L, Te, V, KN, opt); c = 0; o = np.empty(5); M, sa = P.rot_to(L[0, 5:8]); w = 0.0 if sa == 0 else -math.pi / 2
        for j in range(m):
            if V[j, 6] != 1: continue
            for k in range(int(V[j, 7]), int(V[j, 8]) - 1):
                A, B = KN[k], KN[k + 1]
                if A[5] * B[5] > 0 or c >= nmax: continue
                lo, hi = 0.0, 1.0
                for _ in range(50):
                    t = .5 * (lo + hi); C.curve_knot(A, B, t, -sa, o)
                    if o[3] * A[5] > 0: lo = t
                    else: hi = t
                H[i, c, 0] = 1 / o[0]; H[i, c, 1] = math.atan2(o[2], o[1]) + o[4] + w; H[i, c, 2] = A[11]; c += 1
    return H


def disc_ours(r0, inc, a, d, opt=None, nmax=3):
    L, Te = O.one_hole(a).arrays(); x = O.rho_of(r0, a) * np.array([math.sin(inc), 0, math.cos(inc)]); return _disc(x, np.ascontiguousarray(d.reshape(-1, 3)), L, Te, P.FAST if opt is None else opt, nmax).reshape(d.shape[:-1] + (nmax, 4))


def g_disc(r, a, lam, w):
    """nu seen / nu in the gas for circular orbits (Cunningham 1975): lam is the photon's own L/E, w = local/infinity."""
    s = r * np.sqrt(r); return np.sqrt(np.maximum(1 - 3 / r + 2 * a / s, 0)) / (1 + a / s) / (1 - lam / (s + a)) * w


def disc():
    for a, inc, r0 in ((0., 75, 50.), (.9, 75, 50.), (.9, 85, 15.), (.998, 60, 30.)):
        t = math.radians(inc); n = np.array([math.sin(t), 0, math.cos(t)]); F = S.basis(-n); d = S.view(F, math.degrees(2 * math.atan(22 / r0)), 360, 240)
        c, H, lam, w = T.planes(r0, t, d, a); ri = 1 + math.sqrt(1 - a * a) + .3
        for nm, opt in (('RK4 N=10 + curve', P.RKN), ('Taylor + curve', P.FAST), ('dense + curve', P.DENSE)):
            G = disc_ours(r0, t, a, d, opt)
            for k in range(2):
                p = H[..., k, 0] * np.exp(1j * H[..., k, 1]); q = G[..., k, 0] * np.exp(1j * G[..., k, 1]); m = (H[..., k, 0] > max(ri, 2.4)) & (H[..., k, 0] < 40)
                st = np.maximum(np.abs(np.gradient(p, axis=1)), np.abs(np.gradient(p, axis=0))) / (2 * math.tan(math.radians(math.degrees(2 * math.atan(22 / r0))) / 2) / 360)
                e = (np.abs(p - q) / st / PX)[m]; say('disc spin %g, %g deg, from %g, crossing %d, %s (screen px)' % (a, inc, r0, k + 1, nm), **stats(e), missed=(m & ~np.isfinite(G[..., k, 0])).sum())
        # brightness: frequency ratio used by the disc shader against the exact one
        r = H[..., 0, 0]; m = np.isfinite(r) & (r > ri) & (r < 20); lo = G[..., 0, 2]; s = r * np.sqrt(r); eye = O.rho_of(r0, a) * n; Ec = C.cam_energy(eye, O.one_hole(a).arrays()[0]); nu = (1 + a / s) / np.sqrt(np.maximum(1 - 3 / r + 2 * a / s, 1e-9)) * (1 + lo / (s + a)) / w
        m &= (1 - 3 / r + 2 * a / s) > .01; gz = g_disc(r, a, lam, w); say('disc colour spin %g from %g: g ours / exact - 1' % (a, r0), **stats(np.abs(1 / nu / gz - 1)[m]), g_min=gz[m].min(), g_max=gz[m].max())


# ---- sibling code -----------------------------------------------------------------------------------
def _metrics():
    sys.path.insert(0, os.path.join(HERE, 'other', 'metrics')); import spacetimes as Z, trace as R; return Z, R


def charged():
    Z, R = _metrics(); rng = np.random.default_rng(3)
    for a, Q in ((0., .9), (.6, .7), (.9, 0.), (.998, 0.)):
        for r, th in ((30., 1.3), (6., .7), (3.01, 1.5)):
            s = rng.normal(size=(1500, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; m = Z.pd_record(1., a, Q); st, D, w = T._sky(r, th, a, Q, s); x = R.place(m, r, th); y = R.trace(m, R.launch(m, x, s, frame='zamo'), 1e-10, sky=1e7)
            k = (st == 0) & (y.status == 0); e = S.angle(D, y.dir) / PX; say('cloud/metrics spin %g charge %g from %g (sky px)' % (a, Q, r), **stats(e[k]), wrong_fate=((st == 0) != (y.status == 0)).sum())


def fall():
    Z, R = _metrics(); rng = np.random.default_rng(3); s = rng.normal(size=(3000, 3)); s /= np.linalg.norm(s, axis=1)[:, None]; m = Z.schwarzschild()
    for r in (30., 6., 3.01, 2.1, 1.99, 1., .3):
        if r < 2: m = m.with_chart(-1.)
        st, D, g = T.fall_sky(r, s); q = R.trace(m, R.launch(m, np.array([r, 0, 0.]), np.c_[s[:, 0], -s[:, 2], s[:, 1]], frame='fall'), 1e-10, sky=1e7, capture=1e-3 if r < 2 else None); k = (st == 0) & (q.status == 0)
        say('cloud/metrics falling viewer at %g (sky px)' % r, **stats(S.angle(D, q.dir)[k] / PX), wrong_fate=((st == 0) != (q.status == 0)).sum(), dark_share=(st != 0).mean())


# ---- points at a finite distance: place, brightness, handedness ----------------------------------------
def point_images(r0, rs, be, orders=1):
    """All images of a point at areal rs, swept angle pi - be from the camera (be = 0 dead behind the hole).
    Rows: signed angle from the hole (+ on the star's side), solid angle per area facing the ray, parity."""
    from scipy.optimize import brentq
    lo = T.shadow_static(r0); o = []
    def A(e):                                                                         # swept angle to rs, the far crossing
        return float(T.sweep(T.impact(r0, lo + math.exp(e)), r0, True, rs))
    top = math.log((1.2 if r0 > 20 else math.pi / 2 - 1e-4) - lo)
    if rs < r0: top = math.log(math.asin(rs / math.sqrt(1 - 2 / rs) * math.sqrt(1 - 2 / r0) / r0) * .9999 - lo)
    for k in range(orders):
        for sg, tg in ((1, math.pi - be + 2 * math.pi * k), (-1, math.pi + be + 2 * math.pi * k)):
            lo_e, hi_e = -30., top
            while not np.isfinite(A(hi_e)) and hi_e > -5: hi_e -= .05                    # rays too wide never reach rs
            if (A(lo_e) - tg) * (A(hi_e) - tg) > 0: continue
            e = brentq(lambda e: A(e) - tg, lo_e, hi_e, xtol=1e-14); ps = lo + math.exp(e); h = 1e-5; dA = (A(e + h) - A(e - h)) / (2 * h * math.exp(e))
            sg_r = T.impact(r0, ps) * math.sqrt(1 - 2 / rs) / rs; g = math.sin(ps) / (abs(math.sin(be)) * rs * abs(dA) * rs * math.sqrt(1 - sg_r ** 2)); o.append((sg * ps, g, sg if dA < 0 else -sg))
    return o


def images():
    import points as Q
    for r0 in (10000., 1000., 100., 30.):
        for nm, rs, be in (('far behind, 1 deg off', 1e6, math.radians(1)), ('far behind, 20 deg off', 1e6, math.radians(20)), ('close behind (r = 2000), 5 deg off', 2000., math.radians(5)), ('inside the sphere (r = 40), 5 deg off', 40., math.radians(5))):
            tr = point_images(r0, rs, be, 2 if r0 < 100 else 1); rho = O.rho_of(rs); X = rho * np.array([-math.cos(be), math.sin(be), 0]); eye = np.array([O.rho_of(r0), 0, 0]); w = 1600
            amax = max(abs(t[0]) for t in tr); fov = math.degrees(2 * math.atan(math.tan(min(amax * 1.2, 1.2)))); cam = (eye, np.stack([[0, 1., 0], [0, 0, 1.], [-1., 0, 0]]), 2 * math.tan(math.radians(fov) / 2) / w, w, w); L, Te = O.one_hole().arrays()
            M = Q.mesh(*cam, 8, L, Te, P.FAST, 24.); im, c = Q.solve(*cam, M, L, Te, P.FAST, np.array([[*X, 1., 5800., 0.]]), 8); im = im[0, :c[0]]
            for (ps, g, par), lab in zip(tr, ('1st', '2nd', '3rd', '4th')):
                if not len(im): say('point %s from %g, %s image' % (nm, r0, lab), found='none'); continue
                a = np.arctan((im[:, 0] - w / 2) * cam[2]); j = np.argmin(np.abs(a - ps)); say('point %s from %g, %s image' % (nm, r0, lab), at_deg=math.degrees(ps), off_px=abs(a[j] - ps) / PX, light_ratio_minus_1=im[j, 2] / g - 1, parity=('ok' if im[j, 3] == par else 'WRONG'), extra_images=len(im) - len(tr))
        # in front of the hole and beside it: the exact ray to the point, then how far ours passes from it
        from scipy.optimize import brentq
        for nm, X in (('in front', np.array([.5 * r0, .05 * r0, 0])), ('beside', np.array([0, r0, 0.]))):
            eye = np.array([O.rho_of(r0), 0, 0]); rx, be = np.linalg.norm(X), math.atan2(X[1], X[0]); rs = O.r_of(rx); u = (X - eye) / np.linalg.norm(X - eye); d0 = math.atan2(u[1], -u[0])
            if nm == 'in front': f = lambda q: float(T._arc(T.impact(r0, q), 1 / rs, 1 / r0, T._roots(T.impact(r0, q)))) - be; q = brentq(f, d0 * .3, d0 * 1.7)
            else: f = lambda q: float(T.sweep(T.impact(r0, q), r0, True, rs)) - be; q = brentq(f, T.shadow_static(r0) * 1.05, 1.3)
            L, Te = O.one_hole().arrays(); V = np.empty((12, 10)); KN = np.empty((3000, 13)); m, st, _, _, nk = P.trace(eye, np.array([-math.cos(q), math.sin(q), 0]), L, Te, V, KN, P.FAST); M, sa = P.rot_to(L[0, 5:8]); pts = []
            for j in range(m):
                if V[j, 6] == 0: pts += [V[j, :3].copy(), V[j, :3] + V[j, 3:6] * (np.linalg.norm(V[j + 1, :3] - V[j, :3]) if j + 1 < m else 5 * r0)]
                else: pts += [C.curve_world(KN[k - 1], KN[k], t, L[0], M, 0.0) for k in range(int(V[j, 7]) + 1, int(V[j, 8])) for t in np.linspace(0, 1, 200)]
            pts = np.array(pts); seg = pts[1:] - pts[:-1]; tt = np.clip(((X - pts[:-1]) * seg).sum(1) / np.maximum((seg ** 2).sum(1), 1e-300), 0, 1); m = np.linalg.norm(pts[:-1] + seg * tt[:, None] - X, axis=1).min()
            cv = [P.curve_to(1.0, np.zeros(3), eye, np.array([-math.cos(q), math.sin(q), 0]), s)[0] for s in np.linspace(.8, 1.2, 4001) * np.linalg.norm(X - eye)]; say('point %s, camera %g, placed by the first-order curve' % (nm, r0), misses_px=np.linalg.norm(np.array(cv) - X, axis=1).min() / np.linalg.norm(X - eye) / PX)
            say('point %s, camera %g' % (nm, r0), ours_misses_px=m / np.linalg.norm(X - eye) / PX, true_shift_px=(q - d0) / PX)


# ---- galaxies and clusters -----------------------------------------------------------------------------
def nfw_bend(k, rs, R):
    """Deflection of an NFW halo with k = M200/(ln(1+c) - c/(1+c)) in GM/c^2 (Bartelmann 1996; Wright & Brainerd 2000)."""
    x = R / rs; g = np.where(x < 1, np.arctanh(np.sqrt(np.maximum((1 - x) / (1 + x), 1e-300)) * (x < 1)) * 2 / np.sqrt(np.maximum(1 - x * x, 1e-300)), 2 / np.sqrt(np.maximum(x * x - 1, 1e-300)) * np.arctan(np.sqrt(np.maximum((x - 1) / (1 + x), 0)))); return 4 * k * (np.log(x / 2) + g) / R


def pj_bend(m, a, s, R):
    """Truncated isothermal (Kassiola & Kovner 1993; Eliasdottir 2007), total mass m, core a, cut s."""
    return 4 * m / (s - a) * (np.sqrt(a * a + R * R) - a - np.sqrt(s * s + R * R) + s) / R


def mass():
    import masses as M
    asec = math.pi / 648000; D1, D2 = 1400., 5200.                                      # comoving Mpc: lens, source
    for nm, terms, f, th in (('NFW halo 1e15, c 5', None, None, np.geomspace(.5, 120, 60)), ('isothermal 250 km/s', None, None, np.geomspace(.05, 20, 60))):
        if nm[0] == 'N': c = 5.; m = 1e15 * M.MSUN_MPC; r2 = M.nfw_r200_kpc(1e15) / 1e3; rs = r2 / c; k = m / (math.log(1 + c) - c / (1 + c)); terms = M.nfw(m, c, r2, 12, (2e-3, 25)); f = lambda R: nfw_bend(k, rs, R)
        else: core, cut = 1e-4, .1; m = 2 * math.pi * (250 / 299792.458) ** 2 * (cut - core) * (cut + core) / cut / 1.; terms = M.dpie(m, core, cut, 9); f = lambda R: pj_bend(m, core, cut, R)
        L = P.Lenses().extended((0, 0, D1), terms); d = np.stack([np.sin(th * asec), 0 * th, np.cos(th * asec)], 1); st, X, E, _ = O.final(np.zeros(3), d, L); got = th - (X[:, 0] + E[:, 0] / E[:, 2] * (D2 - X[:, 2])) / D2 / asec; want = f(np.sin(th * asec) * D1) * (D2 - D1) / D2 / asec
        # images of a source 0.4 ring radii off axis: roots of theta - alpha = +-beta, on fine tables of both maps
        x = np.geomspace(th[0], th[-1], 20001); i = np.argmin(np.abs(np.log(want / th))); ring = np.interp(0, (want - th)[::-1], th[::-1]); b = .4 * ring; o = O.final(np.zeros(3), np.stack([np.sin(x * asec), 0 * x, np.cos(x * asec)], 1), L); by = (o[1][:, 0] + o[2][:, 0] / o[2][:, 2] * (D2 - o[1][:, 2])) / D2 / asec; bt = x - f(np.sin(x * asec) * D1) * (D2 - D1) / D2 / asec; R = []
        for sgn in (1, -1):
            for y in (bt, by):
                z = y - sgn * b; j = np.nonzero(z[1:] * z[:-1] < 0)[0]
                if len(j): j = j[-1]; r = x[j] - z[j] * (x[j + 1] - x[j]) / (z[j + 1] - z[j]); s = (y[j + 1] - y[j]) / (x[j + 1] - x[j]); R.append((r, r / (sgn * b) / s))
        say('mass: %s, bend' % nm, worst_relative=np.abs(got / want - 1).max(), worst_arcsec=np.abs(got - want).max(), ring_arcsec=ring)
        if len(R) == 4: say('mass: %s, two images' % nm, theta1=R[0][0], ours1=R[1][0], mag1=R[0][1], ours_mag1=R[1][1], theta2=-R[2][0], ours2=-R[3][0], mag2=R[2][1], ours_mag2=R[3][1])
    # part of the bend still ahead, camera inside or beside the halo: the whole mass field along the line, by quadrature
    k = 1.0; gx, gw = np.polynomial.legendre.leggauss(400); e = []
    for S0 in (-3., -.5, 0., .3, 1., 5.):
        for b in (.05, .5, 2.):
            z = lambda t: b * np.sinh(t); t0, t1 = math.asinh(-S0 / b), math.asinh(1e6 / b); t = t0 + (t1 - t0) * (gx + 1) / 2; s = z(t); r = np.hypot(s, b); mr = np.log1p(r) - r / (1 + r); want = 2 * (gw * (t1 - t0) / 2 * b * np.cosh(t) * mr / r ** 3 * b).sum()
            tr = M.fit(lambda R: (lambda x: k / 2 / math.pi * (1 - M._F(x)) / (x * x - 1))(np.where(np.abs(R - 1) < 1e-4, 1.0001, R)), lambda R: k * (np.log(R / 2) + M._F(R)), 2e-3, 1e3, 16); g = 1e-6; Lz = P.Lenses().extended((0, 0, S0), np.c_[tr[:, 0] * g, tr[:, 1]]); st, X, E, _ = O.final(np.array([b, 0, 0]), np.array([[0, 0, 1.]]), Lz); e.append(abs(-E[0, 0] / E[0, 2] / g / want - 1))
    say('mass: part of an NFW halo still ahead, camera in or beside it', worst_relative=max(e))


def nested():
    """Hole in a galaxy in a cluster: paraxial light ray through the sum of the three fields, integrated here."""
    import masses as M
    from scipy.integrate import solve_ivp
    asec = math.pi / 648000; D1, D2 = 1400., 5200.; c = 5.; mh = 1e15 * M.MSUN_MPC; r2 = M.nfw_r200_kpc(1e15) / 1e3; rs = r2 / c; k = mh / (math.log(1 + c) - c / (1 + c)); core, cut = 1e-4, .05; mg = 2 * math.pi * (220 / 299792.458) ** 2 * cut; mb = 1e10 * M.MSUN_MPC
    g = np.array([18 * asec * D1, 0.0])
    for off, nm in ((0., 'same distance'), (.3, 'galaxy 300 kpc nearer than the cluster centre')):
        zg = D1 - off
        def rhs(z, y):
            def pull(m, x0, z0):
                q = np.array([y[0] - x0[0], y[1] - x0[1]]); r = math.sqrt(q @ q + (z - z0) ** 2); return -2 * m(r) / r ** 3 * q
            nf = lambda r: k * (math.log1p(r / rs) - r / (rs + r)); pj = lambda r: mg * 2 / math.pi / (cut - core) * (cut * math.atan(r / cut) - core * math.atan(r / core)) ; a = pull(nf, (0, 0), D1) + pull(pj, g, zg) + pull(lambda r: mb, g, zg); return [y[2], y[3], *a]
        L = P.Lenses().extended((0, 0, D1), M.nfw(mh, c, r2, 14, (2e-3, 60)), plane=1).extended((*g, zg), M.dpie(mg, core, cut, 9), plane=1 if off == 0 else 2).add(P.hole((*g, zg), mb)); E = []; Bd = []
        for x, y in ((18.3, 0.), (17.5, .4), (18., 1.2), (22., 3.), (10., -4.), (17.9, -.25)):
            u = np.array([x, y]) * asec; f = lambda z0, z1, s: solve_ivp(rhs, (z0, z1), s, rtol=1e-11, atol=1e-16, method='DOP853').y[:, -1]
            s = np.array([0, 0, u[0], u[1]])
            for z0, z1 in ((0, D1 - 60), (D1 - 60, zg - .05), (zg - .05, zg), (zg, zg + .05), (zg + .05, D1 + 60), (D1 + 60, D2)): s = f(z0, z1, s)
            d = np.array([u[0], u[1], 1]); st, X, e, _ = O.final(np.zeros(3), d / np.linalg.norm(d), L); p = X + e * (D2 - X[2]) / e[2]; E.append(np.linalg.norm(p[:2] - s[:2]) / D2 / asec); Bd.append(np.linalg.norm(s[:2] / D2 - u) / asec)
        say('nested: hole in galaxy in cluster, %s (arcsec)' % nm, worst_error=max(E), median_error=np.median(E), largest_shift=max(Bd))


def viewer():
    """Colour of the far sky for a viewer who does not turn: a constant factor without spin. With spin the
    zero-angular-momentum viewer sees different shifts in different directions; the code uses one number."""
    rng = np.random.default_rng(1); d = rng.normal(size=(4000, 3)); d /= np.linalg.norm(d, axis=1)[:, None]
    for a, r in ((0., 6.), (.9, 100.), (.9, 10.), (.9, 6.), (.998, 3.01)):
        st, D, w = T.sky(r, 1.5, d, a); k = st == 0; eye = O.rho_of(r, a) * np.array([math.sin(1.5), 0, math.cos(1.5)]); Ec = C.cam_energy(eye, O.one_hole(a).arrays()[0]); say('sky blueshift, spin %g at %g: ours one value, exact range' % (a, r), ours=1 / Ec, least=w[k].min(), most=w[k].max())
    # constants of motion: the polynomial forms are not normalised, so drift shows
    for a in (0., .9, .998):
        L, Te = O.one_hole(a).arrays(); e = []
        for q in d[:600]:
            V = np.empty((12, 10)); KN = np.empty((3000, 13)); m, st, _, _, nk = P.trace(np.array([20., 0, 5.]), q, L, Te, V, KN, P.FAST)
            K = KN[nk - 2 if st else nk - 1]; u, v, lam, eta = K[1], K[2], K[11], K[12]; k = eta + (lam + a) ** 2 if False else None
            for A in (a, -a):
                k = eta + (lam - A) ** 2; R = 1 + (a * a - eta - lam * lam) * u * u + 2 * k * u ** 3 - a * a * eta * u ** 4; z, zd = K[5], K[8]; Th = eta + (a * a - eta - lam * lam) * z * z - a * a * z ** 4; res = max(abs(v * v - R) / (1 + v * v), abs(zd * zd - Th) / (1 + abs(eta) + lam * lam), abs(K[3] ** 2 + K[4] ** 2 + K[5] ** 2 - 1)); e.append((res, A))
        for A in {a, -a}: say('constants kept, spin %g (sense %g): worst relative drift' % (a, A), **stats([x[0] for x in e if x[1] == A]))


if __name__ == '__main__':
    for n in sys.argv[1:]: OUT = {}; globals()[n](); json.dump(OUT, open(os.path.join(HERE, 'results', n + '.json'), 'w'), indent=1, default=str)
