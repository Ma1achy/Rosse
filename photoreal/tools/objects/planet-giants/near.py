"""Low passes over a giant: a patch of weather painted once at a few km a texel, with cast shadows, then seen in perspective.
APPROXIMATE: cloud tops are a height field; the solved discs assume parallel sight lines, so the angle to the star is held at its mid-frame value."""
import sys, time
import numpy as np
from numba import njit, prange
from scipy.ndimage import map_coordinates
import giants as G, columns as C
from flow import unit
from light import *
from optics import sun_irradiance

@njit(parallel=True, cache=True, fastmath=True)
def shadows(h, km, sx, sy, tan):
    """Share of direct light past taller cloud: h km, star toward (sx, sy) in texels with elevation tan[j, i]. Soft over 4 km."""
    H, W = h.shape; out = np.ones((H, W), np.float32); m = h.max()
    for j in prange(H):
        for i in range(W):
            if tan[j, i] <= 0.005: continue
            d = 1.; v = 1.
            while True:
                z = h[j, i] + d * km * tan[j, i]
                if z > m: break
                x, y = i + sx[j, i] * d, j + sy[j, i] * d
                if x < 0 or y < 0 or x >= W - 1 or y >= H - 1: break
                a, b = int(x), int(y); f, g = x - a, y - b; q = (h[b, a] * (1 - f) + h[b, a + 1] * f) * (1 - g) + (h[b + 1, a] * (1 - f) + h[b + 1, a + 1] * f) * g; v = min(v, 1 - (q - z) / 4.)
                if v <= 0: v = 0.; break
                d *= 1.03; d += .6
            out[j, i] = v
    return out

def patch(kind, lon, lat, wide, tall, km, sun, W=None, t=None):
    """Azimuthal patch about (lon, lat); axes east and north in km. sun: body-frame unit vector."""
    W = W or G.weather(kind); R = W.F.R / 1e3; nx, ny = int(wide / km), int(tall / km); x = (np.arange(nx) + .5) * km - wide / 2; y = tall / 2 - (np.arange(ny) + .5) * km; X, Y = np.meshgrid(x, y); r = np.hypot(X, Y) + 1e-9; c = unit(lon, lat); e = np.array([-np.sin(np.radians(lon)), np.cos(np.radians(lon)), 0]); n = np.cross(c, e)
    P = (np.cos(r / R)[..., None] * c + (np.sin(r / R) / r)[..., None] * (X[..., None] * e + Y[..., None] * n)).reshape(-1, 3); cl, dy, h, o, rr = G.paint(kind, np.ascontiguousarray(P), W, t, km); n1, n2, n3 = o['n']
    if kind == 'jupiter' and km < 40:                                    # small heads above the bright deck, tens of km across
        from trace import _noise
        q = _noise(P.astype(np.float32), W.F.R / 1.5e5, 77, 4, .55); pop = G.smooth(q + .8 * n2 + .7 * n1, 2.0, 3.6) * G.smooth(cl, .55, .85) * (1 - .7 * G.smooth(-np.min(rr, 0), -1.05, -.9)); h = h + 12 * pop; cl = cl + .15 * pop; dy = dy * (1 - .6 * pop)
        h = h + 1.6 * n3 + 1.2 * q * G.smooth(cl, .2, .6)
    f = lambda a: np.asarray(a, np.float32).reshape(ny, nx); h = f(h); N = P.reshape(ny, nx, 3); mu0 = N @ sun; E = sun @ e; Nn = sun @ n; sx = N @ np.zeros(3) + E; ll = np.sqrt(np.maximum(1 - mu0**2, 1e-6)); sh = shadows(h, km, (E / ll).astype(np.float64), (-Nn / ll).astype(np.float64), (mu0 / ll).astype(np.float64)); gy, gx = np.gradient(h, km); sl = gx * E - gy * Nn; lit = np.where(mu0 > 0, np.clip(1 - sl / np.maximum(mu0, .04), .1, 2.2), 1) * (.16 + .84 * sh)
    return dict(c=f(cl), d=f(dy), h=h, lit=lit.astype('f4'), open=f(o['open']), n2=f(n2), axes=(c, e, n), km=km, R=R, kind=kind, sun=sun)

def view(p, eye, look, fov, W, H, ss=2, roll=0., up=None, far=None):
    """eye and look: (east km, north km, height km) in patch axes; curved ground is handled exactly."""
    c, e, n = p['axes']; R = p['R']; M = np.stack([e, n, c]); at = lambda q: np.array(q, float) + [0, 0, R]; o = at(eye); f = at(look) - o; f /= np.linalg.norm(f); u = np.array([0, 0, 1.]) if up is None else np.array(up, float); r = np.cross(f, u); r /= np.linalg.norm(r); u = np.cross(r, f); co, si = np.cos(np.radians(roll)), np.sin(np.radians(roll)); r, u = co * r + si * u, -si * r + co * u
    k = np.tan(np.radians(fov / 2)); X, Y = np.meshgrid(((np.arange(W * ss) + .5) / (W * ss) * 2 - 1) * k, (1 - (np.arange(H * ss) + .5) / (H * ss) * 2) * k * H / W); d = f + X[..., None] * r + Y[..., None] * u; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.reshape(-1, 3); s = M @ p['sun']; b = d @ o; ny, nx = p['h'].shape; hh = np.zeros(len(d))
    for it in range(4):                                                  # meet the raised cloud top, not the sphere
        D = b * b - (o @ o - (R + hh)**2); on = D > 0; t = -b - np.sqrt(np.maximum(D, 0)); on &= t > 0; Q = o + d * t[:, None]; N = Q / np.linalg.norm(Q, axis=1, keepdims=True); a = np.arccos(np.clip(N[:, 2], -1, 1)); l = np.maximum(np.hypot(N[:, 0], N[:, 1]), 1e-12); px = [(p['h'].shape[0] / 2 - .5) - N[:, 1] / l * a * R / p['km'], nx / 2 - .5 + N[:, 0] / l * a * R / p['km']]; hh = map_coordinates(p['h'], px, order=1, mode='nearest')
    if far is not None:
        fx = [far['h'].shape[0] / 2 - .5 - N[:, 1] / l * a * R / far['km'], far['h'].shape[1] / 2 - .5 + N[:, 0] / l * a * R / far['km']]; m_ = np.minimum(np.minimum(px[0], ny - px[0]) / ny, np.minimum(px[1], nx - px[1]) / nx); w = G.smooth(m_, .01, .06)[on]
    def g(m):
        v = map_coordinates(p[m], px, order=1, mode='nearest')[on]; return v if far is None else v * w + (1 - w) * map_coordinates(far[m], fx, order=1, mode='nearest')[on]
    F = np.stack([r, u, -f]); zc = -d[on]; Nn = N[on]
    # turn each sight line onto the mid-frame axis
    ax = np.cross(zc, -f); ca = zc @ -f; Ne = Nn + np.cross(ax, Nn) + np.cross(ax, np.cross(ax, Nn)) / (1 + ca)[:, None]; Ne = Ne @ F.T; se = F @ s; L = G.shade(p['kind'], Ne, se, g('c'), g('d'))
    if p['kind'] == 'jupiter': q = np.clip(g('open'), 0, 1)[:, None]; L = L * (1 - q) + G.shade('clearing', Ne, se, 0 * q[:, 0], np.clip(.8 + .2 * g('n2'), 0, 1)) * q
    mu0 = Nn @ s; L = L * (C.soft(mu0) / np.maximum(C.soft(Ne @ se), 1e-4)).clip(0, 4)[:, None] * g('lit')[:, None]; out = np.zeros((len(d), 3)); out[on] = G.rgb(L)
    # thin air above the edge
    au = G.GIANTS[p['kind']].au; m = np.sqrt(np.maximum(o @ o - b * b, 0)); off = ~on & (b < 0); Es = sun_irradiance(C.LAM) / au**2; y = (m[off] - R - 20) / 27.; Pm = (o + d * -b[:, None])[off]; Pm /= np.linalg.norm(Pm, axis=1, keepdims=True); tau = np.exp(-np.clip(y, 0, 60)) * 1.2; out[off] += G.rgb((1 - np.exp(-tau[:, None] * (.55 / C.LAM)**2.5)) * Es / (4 * np.pi) * 1.3 * G.smooth(Pm @ s, -.03, .05)[:, None])
    img = out.reshape(H, ss, W, ss, 3).mean((1, 3)); cv = on.reshape(H, ss, W, ss).mean((1, 3)); return img + stars(H, W, 2 * k / W, 9) * (1 - cv)[..., None]

def sun_at(lon, lat): return unit(lon, lat)
SHOTS = dict(   # kind, patch centre, size km, texel km, star (lon, lat), eye, look, fov
    spot=('jupiter', 'spot', (46000, 32000), 13., (38., -2.), (-9000, -23000, 13500), (1200, -700, 0), 62.),
    festoon=('jupiter', (-60., 7.), (52000, 34000), 15., (-32., 0.), (-6000, -21000, 11000), (1000, 1500, 0), 62.),
    southpole=('jupiter', (15., -89.99), (64000, 64000), 28., (60., -24.), (0, 0, 52000), (0, 1., 0), 58.),
    northpole=('jupiter', (15., 89.99), (64000, 64000), 28., (60., 26.), (0, 0, 52000), (0, 1., 0), 58.),
    hexagon=('saturn', (15., 89.99), (76000, 76000), 32., (60., 26.), (0, 0, 62000), (0, 1., 0), 58.))
def shot(name, W, H, ss=2, coarse=1.):
    from flow import drift
    kind, at, size, km, sun, eye, look, fov = SHOTS[name]; wx = G.weather(kind)
    if at == 'spot': v = wx.F.vortices[0]; at = (v[0] + drift(wx.F, [0], wx.t1)[0], v[1]); sun = (at[0] + sun[0], sun[1])
    p = patch(kind, *at, *size, km * coarse, unit(*sun), wx); far = patch(kind, *at, 150000, 150000, 90. * coarse, unit(*sun), wx); return view(p, eye, look, fov, W, H, ss, far=far, up=(0, 1, 0) if 'pole' in name or name == 'hexagon' else None), p
if __name__ == '__main__':
    t = time.time(); name, W, H, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; co = float(sys.argv[5]) if len(sys.argv) > 5 else 1.; X, p = shot(name, W, H, 1 if co > 1.5 else 2, co); print('done', time.time() - t); np.save(out + '.npy', X.astype('f4')); save(out, film(glare(X), G.exposure(p['kind']) * (1.5 if 'pole' in name or name == 'hexagon' else 1.1)))
