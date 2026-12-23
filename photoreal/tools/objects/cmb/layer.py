"""The wall of light as a place: marching the last scattering layer.

Stopped clock. The world is frozen as Home sees it: a place at comoving distance
rho from Home is shown at the age its light left, so time runs back with depth
and recombination lies in a shell near 13.9 Gpc. A camera flies through that
frozen world. Light from redshift z reaches a camera standing at redshift zc with
its temperature multiplied by (1+zc)/(1+z), so the view joins today's sky (2.7 K)
to the inside of the plasma (3000 K and more) without a break.

One number, `gain`, multiplies every linear ripple (temperature, density,
velocity). Gain 1 is the truth and looks perfectly smooth: the ripples are parts
in 100 000. Any other gain must be written on the picture.

EXACT: geometry, mean optical depth, blackbody colour, fields to linear order.
APPROXIMATE: scattering source is the local mean light (its angular part beyond
the Doppler term is dropped); electron ripple d_e = d_b + s d_T with s the slope
of x_e against temperature; with gain > 1 the ripple in opacity is lognormal.
"""
from __future__ import annotations
import numpy as np
from numba import njit, prange
import background as bg
import boltzmann as bz
import field as f

Z0, Z1 = 520.0, 2100.0
RHO0, RHO1 = float(bg.chi(Z0)), float(bg.chi(Z1))
RS = float(bg.chi(1090.6))


@njit(parallel=True, fastmath=True, cache=True)
def _bake(out, V, W, x0, du, nx, ny, rho, lo, h, frame, Rs):
    """Add one noise band to the baked fields at points on curved shells."""
    nf = W.shape[2]
    for j in prange(ny):
        w = np.zeros(V.shape[0])
        for i in range(nx):
            gx, gy = x0[0] + i * du, x0[1] + j * du
            n = np.sqrt(gx * gx + gy * gy + Rs * Rs)
            for r in range(len(rho)):
                s = rho[r] / n
                a, b, c = gx * s, gy * s, Rs * s
                p0 = (frame[0, 0] * a + frame[1, 0] * b + frame[2, 0] * c) / h - lo[0]
                p1 = (frame[0, 1] * a + frame[1, 1] * b + frame[2, 1] * c) / h - lo[1]
                p2 = (frame[0, 2] * a + frame[1, 2] * b + frame[2, 2] * c) / h - lo[2]
                if not (1 <= p0 < V.shape[1] - 3 and 1 <= p1 < V.shape[2] - 3 and 1 <= p2 < V.shape[3] - 3):
                    continue
                for q in range(nf):
                    for c_ in range(V.shape[0]):
                        w[c_] = W[r, c_, q]
                    out[j, i, r, q] += f.tap(V, w, p0, p1, p2)


def frame_for(axis):
    """Rows: right, up, forward."""
    z = np.asarray(axis, float) / np.linalg.norm(axis)
    x = np.cross([0, 0, 1.0], z)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(z, x), z])


def bake(axis, half, du, dr, bands, seed=7, tol=0.02, say=None):
    """Three fields on a curved slab around `axis`: dT/T of the local light, electron
    ripple, and velocity potential (its gradient is v_b/c). half: (x, y) in cMpc."""
    ks, x, y = bz.modes()
    fr = frame_for(axis)
    z = np.expm1(-x)
    m = (z > Z0 * 0.96) & (z < Z1 * 1.04)
    xs, zs = x[m], z[m]
    sl = np.gradient(np.log(bg.x_relic(zs)), np.log1p(zs))
    th = (y[:, :, 2] + y[:, :, 1])[:, m]
    fields = [th, y[:, m, 7] + sl * y[:, m, 2], y[:, m, 6] / ks[:, None]]
    scale = [1.0, 0.1, 0.03]
    nx, ny = int(2 * half[0] / du) + 1, int(2 * half[1] / du) + 1
    rho = np.arange(RHO0, RHO1 + dr, dr)
    out = np.zeros((ny, nx, len(rho), 3), np.float32)
    xr = np.interp(rho, (bg.ETA0 - np.interp(xs, bg.X, bg.ETA))[::-1], xs[::-1])
    cg = np.array([[sx * half[0], sy * half[1], RS] for sx in (-1, 0, 1) for sy in (-1, 0, 1)], float)
    cg = cg / np.linalg.norm(cg, axis=1)[:, None]
    pts = np.concatenate([cg * rho[0], cg * rho[-1]]) @ fr
    for band in bands:
        h = f.spacing(band)
        S = np.concatenate([a * s for a, s in zip(fields, scale)], 1)
        U, V = f.split_time(ks, np.arange(S.shape[1]) * 0.003, S, band, tol, top=9)
        V = V.reshape(len(U), 3, -1)
        W = np.stack([[np.interp(xr, xs, V[c, q]) / scale[q] for q in range(3)] for c in range(len(U))])
        W = np.ascontiguousarray(W.transpose(2, 0, 1))
        lo = np.floor(pts.min(0) / h).astype(np.int64) - 3
        n = np.ceil(pts.max(0) / h).astype(np.int64) + 4 - lo
        # split long boxes so the FFTs stay small
        step = [max(int(np.ceil(a / 200)), 1) for a in n]
        cut = [np.linspace(0, a, s + 1).astype(int) for a, s in zip(n, step)]
        vol = np.empty((len(U), *n), np.float32)
        tabs = [(ks, u) for u in U]
        for a in range(step[0]):
            for b in range(step[1]):
                for c in range(step[2]):
                    l = [cut[0][a], cut[1][b], cut[2][c]]
                    s = [cut[0][a + 1] - l[0], cut[1][b + 1] - l[1], cut[2][c + 1] - l[2]]
                    vol[:, l[0]:l[0] + s[0], l[1]:l[1] + s[1], l[2]:l[2] + s[2]] = f.volumes(lo + l, s, band, seed, tabs)
        _bake(out, vol, W, np.array([-half[0], -half[1]], float), du, nx, ny, rho, lo, h, fr, RS)
        if say:
            say(f"baked band {band}: comps {len(U)}, cells {n}")
    return dict(v=out, x0=(-half[0], -half[1]), du=du, r0=RHO0, dr=dr)


@njit(inline="always", fastmath=True)
def _sample(B, u, v, w, o):
    """Smooth (quadratic B-spline) lookup of the three baked fields."""
    i, j, k = int(np.floor(u + 0.5)), int(np.floor(v + 0.5)), int(np.floor(w + 0.5))
    i = min(max(i, 1), B.shape[1] - 2)
    j = min(max(j, 1), B.shape[0] - 2)
    k = min(max(k, 1), B.shape[2] - 2)
    a, b, c = min(max(u - i, -0.5), 0.5), min(max(v - j, -0.5), 0.5), min(max(w - k, -0.5), 0.5)
    X = (0.5 * (0.5 - a) ** 2, 0.75 - a * a, 0.5 * (0.5 + a) ** 2)
    Y = (0.5 * (0.5 - b) ** 2, 0.75 - b * b, 0.5 * (0.5 + b) ** 2)
    Z = (0.5 * (0.5 - c) ** 2, 0.75 - c * c, 0.5 * (0.5 + c) ** 2)
    o[0] = o[1] = o[2] = 0
    # fade out at the rim of the pages rather than smear the last cell
    m = min(min(u, B.shape[1] - 1 - u) / (0.06 * B.shape[1]), min(v, B.shape[0] - 1 - v) / (0.06 * B.shape[0]))
    if m <= 0:
        return
    m = min(m, 1.0)
    m = m * m * (3 - 2 * m)
    for q in range(3):
        for p in range(3):
            g = Y[q] * X[p] * m
            for s in range(3):
                t = g * Z[s]
                for e in range(3):
                    o[e] += t * B[j - 1 + q, i - 1 + p, k - 1 + s, e]


@njit(parallel=True, fastmath=True, cache=True)
def _march(D, cam, B, x0, du, r0, dr, Rs, kap, kr0, kdr, gain, rough, sig2, ds_max, lut, l0, dl, tcam, tau_step, tmin):
    """Front to back. Returns light (3), and per pixel tau-weighted ripple and depth."""
    n = len(D)
    out = np.zeros((n, 5))
    rlo, rhi = r0, r0 + dr * (B.shape[2] - 1)
    for b in prange((n + 255) // 256):
        o = np.zeros(3)
        for p in range(b * 256, min(n, b * 256 + 256)):
            d = D[p]
            bb = cam[0] * d[0] + cam[1] * d[1] + cam[2] * d[2]
            c2 = cam[0] ** 2 + cam[1] ** 2 + cam[2] ** 2
            disc = bb * bb - c2 + rlo * rlo
            s = 0.0
            if c2 < rlo * rlo:
                s = -bb + np.sqrt(disc)
            T, ulast = 1.0, 0.0
            have = False
            r = g = bl = dt = dep = 0.0
            smid, k = s, 0.0
            for it in range(6000):
                x, y, z = cam[0] + s * d[0], cam[1] + s * d[1], cam[2] + s * d[2]
                rho = np.sqrt(x * x + y * y + z * z)
                q = x * d[0] + y * d[1] + z * d[2]
                if rho < rlo - 1 and q <= 0:
                    # looking home: cross the empty inside in one stride
                    s += -q + np.sqrt(max(q * q - rho * rho + rlo * rlo, 0.0)) + 1e-3
                    have = False
                    continue
                # step from the mean opacity here, then sample in the middle of the step
                e = min(max((rho - kr0) / kdr, 0.0), len(kap) - 1.001)
                i = int(e)
                k0 = np.exp(kap[i] * (1 - (e - i)) + kap[i + 1] * (e - i))
                step = min(ds_max, tau_step / k0 + 0.02)
                m = s + 0.5 * step
                x, y, z = cam[0] + m * d[0], cam[1] + m * d[1], cam[2] + m * d[2]
                rho = np.sqrt(x * x + y * y + z * z)
                e = min(max((rho - kr0) / kdr, 0.0), len(kap) - 1.001)
                i = int(e)
                k0 = np.exp(kap[i] * (1 - (e - i)) + kap[i + 1] * (e - i))
                if z > 0:
                    f_ = Rs / z
                    _sample(B, (x * f_ - x0[0]) / du, (y * f_ - x0[1]) / du, (min(rho, rhi) - r0) / dr, o)
                else:
                    o[0] = o[1] = o[2] = 0
                k = k0 * np.exp(min(gain * rough * o[1], 8.0) - 0.5 * (gain * rough) ** 2 * sig2)
                # Doppler: gradient of the velocity potential along the ray
                dop = (o[2] - ulast) / (m - smid) if have else 0.0
                ulast, smid, have = o[2], m, True
                th = gain * (o[0] - dop)     # gas moving away along the ray looks cooler
                th = th / np.sqrt(1 + (th / 0.38) ** 2)       # keeps a gained temperature positive
                a = 1 - np.exp(-k * step)
                q = min(max((np.log(tcam * (1 + th)) - l0) / dl, 0.0), lut.shape[0] - 1.001)
                i = int(q)
                w = T * a
                fr = q - i
                r += w * np.exp(lut[i, 0] * (1 - fr) + lut[i + 1, 0] * fr)
                g += w * np.exp(lut[i, 1] * (1 - fr) + lut[i + 1, 1] * fr)
                bl += w * np.exp(lut[i, 2] * (1 - fr) + lut[i + 1, 2] * fr)
                dt += w * o[0]
                dep += w * m
                T *= 1 - a
                s += step
                if T < tmin or rho > rhi + 400:
                    break
            q = max(1 - T, 1e-6)
            out[p, 0], out[p, 1], out[p, 2], out[p, 3], out[p, 4] = r / q, g / q, bl / q, dt / q, dep / q
    return out


def opacity_table():
    """ln of mean extinction per comoving Mpc against distance from Home."""
    r = np.linspace(RHO0 - 400, RHO1 + 40, 2400)
    z = bg.z_at_chi(r)
    k = bg.NH0 * bg.x_relic(z) * bg.SIGT * bg.MPC * (1 + z) ** 2
    return np.log(k), r[0], r[1] - r[0]


def rays(w, h, fov, yaw=0.0, pitch=0.0, skim=None):
    t = np.tan(np.radians(fov) / 2)
    x = (np.arange(w) + 0.5 - w / 2) / (w / 2) * t
    y = -(np.arange(h) + 0.5 - h / 2) / (w / 2) * t
    d = np.stack([np.broadcast_to(x, (h, w)), np.broadcast_to(y[:, None], (h, w)), np.ones((h, w))], -1)
    d /= np.linalg.norm(d, axis=-1, keepdims=True)
    if skim is not None:
        # fly along the layer with the wall below: skim is the angle from straight out
        c, s = np.cos(skim), np.sin(skim)
        return (d @ np.array([[0, 1.0, 0], [c, 0, -s], [s, 0, c]])).reshape(-1, 3)
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(pitch), np.sin(pitch)
    R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    return (d @ R.T).reshape(-1, 3)


def view(baked, depth, w, h, fov, gain=1.0, contrast=None, matched=None, yaw=0.0, pitch=0.0, step=3.0, xy=(0.0, 0.0), rough=1.0, skim=None, quality="reference"):
    """Look outward from `depth` cMpc short of the layer's middle (negative: past it).

    matched: None shows visible light at the camera's own epoch; a temperature T
    shows the light with wavelengths scaled so that the mean sky looks like T.
    contrast: rms ripple wanted; the gain that gives it is returned and must be shown.
    Returns linear light (h, w, 3) in cd/m^2, (dT/T, distance), camera redshift, gain."""
    import eye
    tau_step, tmin, m_ = dict(reference=(0.12, 1e-3, 1.0), default=(0.3, 0.01, 1.6), cheap=(0.6, 0.03, 3.0))[quality]
    step = step * m_
    cam = np.array([xy[0], xy[1], RS - depth])
    zc = float(bg.z_at_chi(np.linalg.norm(cam)))
    t = bg.T0 * (1 + zc) if matched is None else matched
    kap, kr0, kdr = opacity_table()
    B = baked["v"]
    i = int((RS - baked["r0"]) / baked["dr"])
    sig2 = float(B[:, :, i, 1].var())
    if contrast is not None:            # pick the gain that gives this rms ripple in brightness temperature
        small = rays(96, 54, fov, yaw, pitch, skim)
        a = _march(small, cam, B, np.array(baked["x0"], float), baked["du"], baked["r0"], baked["dr"], RS, kap, kr0, kdr,
                   1.0, 0.0, 0.0, float(step), eye._LUT, eye._LT[0], eye._LT[1] - eye._LT[0], 3000.0, 0.3, 0.01)
        Y = np.log(a[:, 1])             # green light is a thermometer near 3000 K
        slope = (np.log(eye.rgb(3003.0)[0, 1]) - np.log(eye.rgb(2997.0)[0, 1])) / 0.002
        gain = min(contrast / max((Y / slope).std(), 1e-9), 12000.0)
    rough = rough * min(1.0, 1.0 / (gain * np.sqrt(sig2)))     # opacity ripple held to rms 1 in ln
    o = _march(rays(w, h, fov, yaw, pitch, skim), cam, B, np.array(baked["x0"], float), baked["du"], baked["r0"], baked["dr"],
               RS, kap, kr0, kdr, float(gain), float(rough), sig2, float(step), eye._LUT, eye._LT[0], eye._LT[1] - eye._LT[0], t, tau_step, tmin)
    return o[:, :3].reshape(h, w, 3), o[:, 3:].reshape(h, w, 2), zc, gain
