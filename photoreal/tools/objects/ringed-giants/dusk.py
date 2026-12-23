"""Standing on a warm rocky world after sunset, its ring overhead still in full sunlight. THEORETICAL world.
Sky from planet-atmospheres (cheap.Sky: twilight, and the ring's own light scattered by the air); ring from scene.py; ground a marched height field
lit by the ring as a wide lamp. Ground is a stand-in: finished land belongs to cloud/planet-land."""
import sys, numpy as np, scene as S, ringmodel as RM, develop as DV
import globe as GL, cheap, worlds
from dataclasses import replace
from numba import njit, prange
from scene import _h, norm, View
from globe import LAM, xyz
R = 6.9e6
@njit(cache=True, fastmath=True)
def nd(x, y, s):
    """Value noise and its slope."""
    i, j = int(np.floor(x)), int(np.floor(y)); f, g = x - i, y - j; u = f * f * f * (f * (6 * f - 15) + 10); v = g * g * g * (g * (6 * g - 15) + 10); du = 30 * f * f * (f * (f - 2) + 1); dv = 30 * g * g * (g * (g - 2) + 1); a, b, c, d = _h(i, j, s), _h(i + 1, j, s), _h(i, j + 1, s), _h(i + 1, j + 1, s); k = a - b - c + d
    return a + (b - a) * u + (c - a) * v + k * u * v, du * (b - a + k * v), dv * (c - a + k * u)
@njit(cache=True, fastmath=True)
def land(x, y, oc):
    """Height in metres: ranges with worn slopes (noise damped by the slope already built), a basin with a lake at 0."""
    d = np.sqrt(x * x + y * y); X, Y = x / 9000. + 3.1, y / 9000. + 5.7; h = 0.; a = 1.; gx = gy = 0.
    for k in range(oc):
        n, p, q = nd(X, Y, 40 + k); n = 1 - abs(2 * n - 1); sgn = -1.; gx += a * p; gy += a * q; h += a * n * n / (1 + .55 * (gx * gx + gy * gy)); a *= .49; X, Y = 1.62 * X + 1.21 * Y + 7.3, -1.21 * X + 1.62 * Y + 2.9
    far = min(max((d - 5200) / 21000., 0.), 1.); far = far * far * (3 - 2 * far); n, _, _ = nd(x / 2600. + 9, y / 2600. + 4, 77); shore, _, _ = nd(x / 420. + 9, y / 420. + 4, 78); near = np.exp(-(d / 420.)**2)
    return -26 + 3300 * far * h + 62 * (h - .55) + 48 * (n - .55) + 12 * (shore - .5) + 36 * near * (.75 + .5 * h)
@njit(cache=True, fastmath=True)
def seen(A, F, Rt, U, tanx, d):
    """Read the sky picture along a direction, held at its edges."""
    H, W = A.shape[0], A.shape[1]; z = max(d[0] * F[0] + d[1] * F[1] + d[2] * F[2], .05); x = (d[0] * Rt[0] + d[1] * Rt[1] + d[2] * Rt[2]) / z / tanx; y = (d[0] * U[0] + d[1] * U[1] + d[2] * U[2]) / z / tanx; f = min(max((x + 1) / 2 * W - .5, 0.), W - 1.01); g = min(max(H / 2 - y * W / 2 - .5, 0.), H - 1.01); i, j = int(g), int(f); g -= i; f -= j; return (1 - g) * ((1 - f) * A[i, j] + f * A[i, j + 1]) + g * ((1 - f) * A[i + 1, j] + f * A[i + 1, j + 1])
@njit(parallel=True, cache=True, fastmath=True)
def ground(A, haze, F, Rt, U, tanx, eyez, lamps, Ls, amb, alb, jit, ss, rad):
    """lamps: directions; Ls: their light on a facing square / pi. haze: colour of the air along the horizon by column."""
    H, W = A.shape[0], A.shape[1]; out = np.zeros((H, W, 3), np.float32); pix = 2 * tanx / W / ss
    for py in prange(H):
        for px in range(W):
            for u in range(ss * ss):
                a = ((px + ((u % ss) + jit[u, 0]) / ss) / W * 2 - 1) * tanx; b = (H / 2 - (py + ((u // ss) + jit[u, 1]) / ss)) * 2 / W * tanx; d = F + a * Rt + b * U; d /= np.sqrt(d[0]**2 + d[1]**2 + d[2]**2); t = 3.; hit = 0; p0 = 0.
                if d[2] < .16:
                    for i in range(420):
                        z = eyez + d[2] * t - 0. + t * t / (2 * rad); h = max(land(d[0] * t, d[1] * t, 9 if t < 6e3 else 7), 0.); g = z - h
                        if g < .0006 * t: hit = 1; break
                        p0 = t; t += max(.32 * g, .0012 * t)
                        if t > 9e4: break
                c = np.zeros(3)
                if hit:
                    lo, hi = p0, t
                    for i in range(7):
                        m = .5 * (lo + hi)
                        if eyez + d[2] * m + m * m / (2 * rad) < max(land(d[0] * m, d[1] * m, 9), 0.): hi = m
                        else: lo = m
                    t = hi; x, y = d[0] * t, d[1] * t; oc = min(max(int(np.log2(9000 / (2.5 * pix * t + .15)) / 1.02) + 1, 5), 15); h = land(x, y, oc)
                    if h <= 0:                                          # lake: ripples by slope noise, light by Fresnel
                        e = np.zeros(2); fade = 0.
                        for k in range(6):
                            q = 2.2 * .55**k; f = min(1., q / (3 * pix * t / max(-d[2], .02))); _, gx, gy = nd(x / q + 5 * k, y / (q * 1.7) + 3 * k, 200 + k); e[0] += .0065 * f * gx; e[1] += .0065 * f * gy
                        n = np.array([e[0], e[1], 1.]); n /= np.sqrt(n[0]**2 + n[1]**2 + 1); q = d[0] * n[0] + d[1] * n[1] + d[2] * n[2]; r = d - 2 * q * n; r[2] = abs(r[2]) + .002; fr = .02 + .98 * (1 - min(abs(q), 1.))**5
                        tt = 20.; bl = 0
                        for i in range(110):                            # does the mirrored ray meet the hills?
                            g = r[2] * tt + ((t + tt)**2) / (2 * rad) - land(x + r[0] * tt, y + r[1] * tt, 7)
                            if g < 0: bl = 1; break
                            tt += max(.4 * g, .01 * tt)
                            if tt > 6e4: break
                        if bl: ex = np.exp(-(t + tt) / 5.2e4); L = np.empty(3); L[0] = alb[0] * amb[0] * .9 * ex; L[1] = alb[1] * amb[1] * .9 * ex; L[2] = alb[2] * amb[2] * .9 * ex; L += (1 - ex) * haze[px]
                        else: L = seen(A, F, Rt, U, tanx, r)
                        for k in range(3): c[k] = L[k] * fr + .006 * amb[k]
                    else:
                        e = max(.6 * pix * t, .04); hx = land(x + e, y, oc) - h; hy = land(x, y + e, oc) - h; n = np.array([-hx / e, -hy / e, 1.]); n /= np.sqrt(n[0]**2 + n[1]**2 + n[2]**2); s0, _, _ = nd(x / 37., y / 37., 300); s1, _, _ = nd(h / 90. + s0 * .6, 1.5, 301); v = (.62 + .5 * s1 + .22 * s0) * (1.25 if n[2] > .86 else .85) * (.45 if h < 1.2 else 1.); o0 = .55 + .45 * n[2]
                        for k in range(3): c[k] = amb[k] * o0 * .5
                        for l in range(lamps.shape[0]):
                            m0 = n[0] * lamps[l, 0] + n[1] * lamps[l, 1] + n[2] * lamps[l, 2]
                            if m0 <= 0: continue
                            tt = max(3 * e, .3); sh = 1.
                            for i in range(60):
                                g = h + lamps[l, 2] * tt - land(x + lamps[l, 0] * tt, y + lamps[l, 1] * tt, min(oc, 9)); sh = min(sh, 14 * g / tt + .3)
                                if sh <= 0: sh = 0.; break
                                tt += max(.45 * g, .02 * tt + .3)
                                if tt > 2.5e4 or h + lamps[l, 2] * tt > 5200: break
                            sh = max(min(sh, 1.), 0.)
                            for k in range(3): c[k] += Ls[l, k] * m0 * sh
                        for k in range(3): c[k] *= alb[k] * v
                    ex = np.exp(-t / 5.2e4)
                    for k in range(3): c[k] = c[k] * ex + haze[px, k] * (1 - ex)
                else: c[:] = A[py, px]
                for k in range(3): out[py, px, k] += c[k] / (ss * ss)
    return out
def world(): return replace(worlds.earth(aod=.10, ground=[[.4, .10], [.55, .2], [.7, .30]]), name='Warm world', radius=R, g=11.)
def draw(w=2400, h=1350, ss=2, fov=92., lat=27., sun_lat=11., depth=5.2, pitch=17., yaw=8., eyez=34., seed=11):
    """depth: degrees of the star under the western horizon. Observer on longitude 0, facing the equator side; yaw: degrees toward the sunset."""
    up = S.sun_at(lat, 0.); north = np.array([-up[2], 0, up[0]]); east = np.array([0, 1., 0]); a = np.radians(sun_lat); la = np.radians(lat); ha = np.arccos((np.sin(-np.radians(depth)) - np.sin(la) * np.sin(a)) / (np.cos(la) * np.cos(a))); sun = np.array([np.cos(a) * np.cos(ha), -np.cos(a) * np.sin(ha), np.sin(a)])
    g, p = np.radians(yaw), np.radians(pitch); f = np.cos(p) * (-np.cos(g) * north - np.sin(g) * east) + np.sin(p) * up; v = View(eye=up * (1 + 2e-6), look=up * (1 + 2e-6) + f, fov=fov, sun=sun, theta=S.RS / .8, w=w, h=h, ss=ss, up=tuple(up)); M = np.zeros((258, 514, 4), np.float32); TB = np.ones((15, 2, 2, GL.NV, GL.NU, 3), np.float32) * .15; sysm = RM.rock(seed)
    ring, cov = S.render(v, M, TB, sysm, 0., 8.5e3 / R, shine=False); F, Rt, U = v.frame(); loc = lambda q: np.stack([-(q @ east), -(q @ north), q @ up], -1)              # local axes: x west, y toward the equator, z up
    def rays(W, H): x, y = np.meshgrid(((np.arange(W) + .5) / W * 2 - 1), (H / 2 - np.arange(H) - .5) * 2 / W); t = np.tan(np.radians(fov) / 2); d = F + t * (x[..., None] * Rt + y[..., None] * U); return d / np.linalg.norm(d, axis=-1, keepdims=True)
    # the ring as lamps: read it over the whole upper sky
    q = View(eye=v.eye, look=v.eye + up, fov=172., sun=sun, theta=v.theta, w=160, h=160, ss=2, up=tuple(north)); dome, _ = S.render(q, M, TB, sysm, 0., 8.5e3 / R, shine=False); t = np.tan(np.radians(86)); g = ((np.arange(160) + .5) / 80 - 1) * t; f2, r2, u2 = q.frame(); X, Y = np.meshgrid(g, -g); D = f2 + X[..., None] * r2 + Y[..., None] * u2; l = np.linalg.norm(D, axis=-1); om = (2 * t / 160)**2 / l**3; D /= l[..., None]
    W = world(); air = []; warm = {}
    small = rays(w // 8, h // 8); Z = loc(small)[..., 2]; org = np.array([0, 0, 1.]); sl = loc(sun); dl = loc(small); lum = dome[..., 1] * om; dloc = loc(D).reshape(-1, 3); lw = lum.ravel(); az = np.arctan2(dloc[:, 0], dloc[:, 1]); cut = np.quantile(np.repeat(az, np.maximum((lw / lw.sum() * 20000).astype(int), 0)), np.linspace(0, 1, 7)); lamps, Ls = [], []; dm = dome.reshape(-1, 3) * om.ravel()[:, None] / np.pi
    for i in range(6):
        k = (az >= cut[i]) & (az < cut[i + 1]); P = dm[k].sum(0); lamps.append(norm((dloc[k] * lw[k][:, None]).sum(0))); Ls.append(P)
    lamps, Ls = np.array(lamps), np.array(Ls); sky = np.zeros(small.shape[:2] + (8,)); Tr = np.zeros(small.shape[:2] + (8,)); mu = np.maximum(Z, .002)
    for i, lam in enumerate(LAM):
        K = cheap.Sky(W, float(lam), n_mu=48, up=6, around=5); o = np.broadcast_to(org * (R + 40.), dl.shape).reshape(-1, 3); d = dl.copy(); d[..., 2] = mu; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.reshape(-1, 3); a, T = K.radiance(o, d, sl, ground=False); a = a / K.E * np.pi
        for j in range(6): b, _ = K.radiance(o, d, lamps[j], ground=False); a = a + b / K.E * np.pi * Ls[j, 1]
        sky[..., i] = a.reshape(Z.shape); Tr[..., i] = T.reshape(Z.shape)
    from scipy.ndimage import zoom
    big = lambda A: np.stack([np.asarray(zoom(A[..., c], (h / A.shape[0], w / A.shape[1]), order=1, grid_mode=True, mode='nearest')) for c in range(A.shape[-1])], -1)[:h, :w]
    Lsky = big(xyz(sky)); T3 = big(xyz(Tr) / xyz(np.ones(8))); stars = DV.stars(v) / (DV.SUNLUX / .8**2 / np.pi); full = rays(w, h); el = np.arcsin(np.clip(full @ up, -1, 1)); from optics import xyz_to_rgb
    A = (ring + 0.) * T3 + Lsky; j0 = np.argmin(np.abs(el - .012), 0); haze = np.stack([Lsky[j0[i], i] for i in range(w)]); amb = Lsky[el > .1].mean(0) * 1.2 + Ls.sum(0) * .10; print('ring light', Ls.sum(0), 'sky', amb, 'haze', haze[::w // 5], flush=True)
    alb = xyz(np.interp(LAM, [.4, .5, .6, .7], [.15, .25, .41, .50])); L = ground(A.astype(np.float32), haze, loc(F), loc(Rt), loc(U), np.tan(np.radians(fov) / 2), eyez, lamps, Ls, amb, alb, S.jitter(ss), ss, R)
    return L, cov * (el > .02), v
VIEWS = dict(dusk=(dict(depth=2.4, yaw=36., pitch=11., fov=98.), 11.), night=(dict(depth=21., yaw=-20., pitch=13., fov=98., eyez=30.), 13.))
if __name__ == '__main__':
    o, w, k = sys.argv[1], int(sys.argv[2]), sys.argv[3]; a, ev = VIEWS[k]; L, cov, v = draw(w=w, h=w * 9 // 16, **a); np.save(f'{o}/{k}.npy', L.astype(np.float32)); DV.save(f'{o}/{k}.png', DV.picture(L, cov, v, .8, ev, scatter=.02)[0])
