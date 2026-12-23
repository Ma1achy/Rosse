"""Pictures close to the ring plane: the scene of scene.py far off, boulders.py near by, blended by distance."""
import numpy as np, scene as S, boulders as B, slab
from globe import xyz, LAM
from scene import norm, View
def local(system, r_m, mu0, mu=.35):
    """Depth and light terms of the sheet at one radius: tau, big-particle colour, later-order light per unit opacity."""
    s = system.sheets[0]; r = r_m / (system.R_km * 1e3); i = int((r - s.r0) / s.dr); q = slice(max(i - 3, 0), i + 4); tau = float(s.tau[q].mean()); w = s.w[q].mean(0); ms = slab.table(mu0, np.array([mu]))[0, :, :, 0]; m = np.array([np.interp(x, slab.WS, [np.interp(np.log(tau), np.log(slab.TAUS), ms[:, j]) for j in range(len(slab.WS))]) for x in w]); return tau, xyz(w), xyz(m) * .7 / max(1 - np.exp(-tau / mu), .05)
def shot(system, M, TB, r_m, lon, alt, heading, pitch, sun, w=2400, h=1350, ss=3, fov=60., theta=S.RS / 9.58, flat=.098, H=1e-3, moons=(), roll=0., drift=(0., 0.), t=11., near=5e3, far=1.6e4, seed=1, tau=None, relief=1., gain=(1., 1., 1.), strength=None):
    """alt: metres over the ring plane; heading: degrees from outward toward the orbit's way; drift: patch offset in metres."""
    R = system.R_km * 1e3; c, q = np.cos(np.radians(lon)), np.sin(np.radians(lon)); er, ep = np.array([c, q, 0]), np.array([-q, c, 0]); e = (r_m * er + np.array([0, 0, alt])) / R; a, b = np.radians(heading), np.radians(pitch); d = np.cos(b) * (np.cos(a) * er + np.sin(a) * ep) + np.array([0, 0, np.sin(b)])
    v = View(eye=e, look=e + d, fov=fov, sun=sun, theta=theta, w=w, h=h, ss=ss, roll=roll); kw = dict(moons=moons, t=t, relief=relief, gain=gain); sheet, cov = S.render(v, M, TB, system, flat, H, **kw)
    if abs(alt) > far: return sheet, cov, v
    back, c2 = S.render(v, M, TB, system, flat, H, hide=True, **kw); F, Rt, U = v.frame(); L = lambda x: np.array([x @ er, x @ ep, x[2]]); s = norm(sun); T, col, ms = local(system, r_m, abs(s[2])); T = tau or T; st = strength if strength is not None else .75
    img = B.render(w, h, ss, np.array([drift[0], drift[1], float(alt)]), L(F), L(Rt), L(U), np.tan(np.radians(fov) / 2), L(s), T, col, col, ms, S.ring_phase(system.power), system.power, 0., st, np.full(3, .02), back, sheet, near, far, S.jitter(ss), seed, .16); return img, cov, v
