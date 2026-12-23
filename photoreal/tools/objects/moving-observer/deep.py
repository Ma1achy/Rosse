"""Whole views through curved space: the ship beside a hole, inside or beside a warp bubble. Both only make a map
(sky direction, g, black?) and hand it to sky.map_view, the same call that draws flat space."""
import math
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import observer as O, warp as W, sky as K

E_LOCAL = np.eye(3)


def _part(a): return O.hole_map(*a[:5], N=a[5])


def local_frame(cam_dirs, th):
    """Scene directions -> (radial out, theta, phi) for a camera at azimuth 0, polar angle th, spin axis = scene z."""
    s, c = math.sin(th), math.cos(th); B = np.array([[s, 0, c], [c, 0, -s], [0, 1, 0]]); return cam_dirs @ B.T


def hole(cam, r, th, a, kind, m=4, N=40, pool=None, turn=None):
    """Full map on pixel centres and star mesh on corners. `turn` rotates the far sky (3x3) to choose what is behind."""
    v = O.velocity(kind, r, th, a) if isinstance(kind, str) else np.asarray(kind, float); d, _ = cam.grid(); X, Y = np.meshgrid(np.arange(0, cam.w + 1, m), np.arange(0, cam.h + 1, m)); dm, _ = cam.rays(X, Y); out = []
    for q in (d, dm):
        L = local_frame(q, th); parts = [(p, r, th, a, v, N) for p in np.array_split(L, 24 if q is d else 4)]
        R = list(pool.map(_part, parts)) if pool else [_part(p) for p in parts]; out.append([np.concatenate(z) for z in zip(*R)])
    (Q, g, dark), (Qm, gm, dm2) = out
    if turn is not None: Q, Qm = Q @ turn.T, Qm @ turn.T
    return Q, g, dark, (Qm, gm, ~dm2)


def hole_view(sky, cam, r, th, a, kind, sw=O.Switches(), pool=None, turn=None, m=4, sig=.55):
    Q, g, dark, mesh = hole(cam, r, th, a, kind, m=m, pool=pool, turn=turn); return K.map_view(sky, cam, Q, g, dark, mesh, m, sw, sig), g, dark


def bubble(cam, H, R=1., s=8., t=0., x=None, m=4, beta=None, turn=None):
    """Warp map. beta: the camera's own velocity inside the bubble (it still matters: first the boost, then the bubble).
    turn: scene frame -> frame whose x axis is the flight line."""
    T = np.eye(3) if turn is None else turn; o = []; d, _ = cam.grid(); X, Y = np.meshgrid(np.arange(0, cam.w + 1, m), np.arange(0, cam.h + 1, m)); dm, _ = cam.rays(X, Y)
    if x is None: a, th, gt, _ = W.bridge_table(H, R, s, t, 4096)
    for q in (d, dm):
        q = q @ T.T; g0 = np.ones(q.shape[:-1])
        if beta is not None: q, g0 = O.to_stars(q, beta)
        if x is None:                                     # round about the axis: a table over one angle
            ang = np.arctan2(np.hypot(q[..., 1], q[..., 2]), q[..., 0]); ts = np.interp(ang, a, th); g = np.interp(ang, a, gt); n = np.hypot(q[..., 1], q[..., 2]) + 1e-300; Q = np.stack([np.cos(ts), np.sin(ts) * q[..., 1] / n, np.sin(ts) * q[..., 2] / n], -1); b = g < 1e-3
        else: Q, g, b = W.view(q, H, R, s, t, x)
        o.append((Q @ T, np.maximum(g * g0, 1e-9), b))
    (Q, g, b), (Qm, gm, bm) = o; return Q, g, b, (Qm, gm, ~bm)


def bubble_view(sky, cam, H, sw=O.Switches(), m=4, sig=.55, **k):
    Q, g, b, mesh = bubble(cam, H, m=m, **k); return K.map_view(sky, cam, Q, g, b, mesh, m, sw, sig), g, b


def axis_frame(f, up=(0, 0, 1)):
    """Rows: flight direction, two across. Scene vector v -> frame @ v has flight along x."""
    f = O.unit(f); s = O.unit(np.cross(up, f)); return np.stack([f, s, np.cross(f, s)])


def still_table(r, n=6000):
    """A hole without spin, seen from r: everything is one table over the angle from straight up (away from the hole).
    Returns angle, sky angle (unwrapped), dark. For a camera at rest there; a moving one boosts first."""
    from rays import Rays, camera_local
    s = math.sqrt(27) * math.sqrt(1 - 2 / r) / r; edge = math.pi - math.asin(min(s, 1.)) if r > 3 else math.asin(min(s, 1.)); a = np.unique(np.concatenate([np.linspace(0, edge, n // 2), edge - np.geomspace(1e-7, .5, n // 2), np.linspace(edge, np.pi, 50)])); a = a[a >= 0]
    d = np.stack([np.cos(a), 0 * a, np.sin(a)], -1); R = Rays(camera_local(d, r, np.pi / 2, 0.), 0., 60).run(); dark = R.captured | ~R.done; ph = np.unwrap(np.where(dark, 0, np.arctan2(R.direction[:, 1], R.direction[:, 0]))); ph[~dark] = np.unwrap(np.arctan2(R.direction[~dark, 1], R.direction[~dark, 0])); return a, ph, dark, edge


def still_hole(cam, r, beta_r, m=4, turn=None):
    """Map for a camera at x = r moving along the radius at beta_r (outward positive). g = (boost) / sqrt(1 - 2/r)."""
    a, ph, dark, edge = still_table(r); d, _ = cam.grid(); X, Y = np.meshgrid(np.arange(0, cam.w + 1, m), np.arange(0, cam.h + 1, m)); o = []; ok = ~dark
    for q in (d, cam.rays(X, Y)[0]):
        n, g = O.to_stars(q, np.array([beta_r, 0, 0])); h = np.hypot(n[..., 1], n[..., 2]); an = np.arctan2(h, n[..., 0]); s = np.interp(an, a[ok], ph[ok]); h = np.maximum(h, 1e-300); Q = np.stack([np.cos(s), np.sin(s) * n[..., 1] / h, np.sin(s) * n[..., 2] / h], -1); o.append((Q if turn is None else Q @ turn.T, g / math.sqrt(1 - 2 / r), an > edge))
    (Q, g, b), (Qm, gm, bm) = o; return Q, g, b, (Qm, gm, ~bm)


def drop(r0, tau_n=2000, r_end=2.02):
    """Let go at rest from r0: radius and inward speed (against observers at rest) by the falling clock."""
    E2 = 1 - 2 / r0; th = np.linspace(0, math.pi, tau_n); r = r0 / 2 * (1 + np.cos(th)); tau = np.sqrt(r0**3 / 8) * (th + np.sin(th)); k = r > r_end; r = r[k]; tau = tau[k]; return tau, r, np.sqrt(np.maximum(1 - (1 - 2 / r) / E2, 0))
