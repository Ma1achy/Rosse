"""The foot of a jet round its black hole: synchrotron light and self-absorption along rays bent by a hole without spin.
Exact: null geodesics (RK4), the redshift, beaming and transfer along them (I/nu^3 carried). Approximate: the gas is a recipe
(paraboloid sheath, faint spine, wound flux tubes, a thick hot flow), and spin is left out, which moves the shadow by under 5%.
Lengths in r_g."""
import numpy as np
from numba import njit, prange
from noise import gnoise, gnoise3, warp, tubes, rnd, FM
from field import pull, rowof


@njit(**FM)
def gas(x, y, z, t, Q):
    """Emitting power (arbitrary, at 230 GHz in the gas frame), field strength proxy, velocity (3)."""
    r = np.sqrt(x * x + y * y + z * z); s = 1. if z > 0 else -1.; az = abs(z); rh = np.sqrt(x * x + y * y); phi = np.arctan2(y, x); j = 0.; vx = vy = vz = 0.
    # the field pattern turns rigidly, as field lines tied to the hole do, so it never winds up however late t is
    # jet: stream surfaces z ~ R^1.73 with a rim at Rj
    Rj = Q[0] * (az + .25)**.58 + 1.0; q = rh / Rj; ej = 0.
    if q < 1.7 and az > .5:
        lz = np.log(az + 1.); ang = phi - s * Q[1] * lz * 2.4 - Q[2] * t; c, sn = np.cos(ang), np.sin(ang); u0, u1, u2 = q * c * 1.45, q * sn * 1.45, 1.05 * lz + 9 * s
        w0 = gnoise(u0 * .7, u1 * .7, u2 * .8, 61)[0]; w1 = gnoise(u0 * 2.1, u1 * 2.1, u2 * 2.2, 62)[0]; qq = q * (1 + .30 * w0 + .16 * w1); b = 0.
        for o in range(3):
            m = 1. if o == 0 else (2. if o == 1 else 3.7); W = warp(u0 * m * .7, u1 * m * .7, u2 * m * .7, 63 + 100 * o, .55); B0, B1, B2 = tubes(W[0] / .7, W[1] / .7, W[2] / .7, 64 + 100 * o, .3, .36, 1.3); B0, B1, B2 = pull(W, 3, B0, B1, B2); b += (1.2 if o == 0 else (.8 if o == 1 else .55)) * np.sqrt(B0 * B0 + B1 * B1 + B2 * B2)
        rim = np.exp(-((qq - .86) / .12)**2) + Q[3] * np.exp(-(qq / .45)**2); ej = rim * (.18 + b)**1.8 * np.exp(1.2 * w0) * (az + 2.)**Q[4] * (1 - np.exp(-(az / 4.)**2))
        g = 1 + Q[5] * (az / 100.)**.42 * (1 - .55 * min(q, 1.)**2); bt = np.sqrt(1 - 1 / (g * g)); sl = Q[0] * .58 * (az + .25)**-.42 * q; n = 1 / np.sqrt(1 + sl * sl); vz = s * bt * n; vr = bt * n * sl
        vp = .62 * rh / (1.5 + rh) / (1 + .22 * rh); k = np.sqrt(max(1 - bt * bt, 0)); vp = min(vp, .9 * k); ir = 1 / max(rh, 1e-9); vx = (vr * x - vp * y) * ir; vy = (vr * y + vp * x) * ir
    # hot flow: thick, turbulent, orbiting; sheared patches in log-spiral coordinates
    H = .42 * rh + .3; ed = 0.
    if rh > 1.5 and az < 3 * H and rh < 60:
        om = rh**-1.5; lr = np.log(rh); per = 6.28318 / (om * .8); tt = t / (2.2 * per); 
        for ph in range(2):
            a = tt + .5 * ph; fl = np.floor(a); a -= fl; an = phi - om * (a - .5) * 2.2 * per; n0 = gnoise(1.7 * np.cos(an + 1.4 * lr) + 7 * ph, 1.7 * np.sin(an + 1.4 * lr) + fl, 2.6 * lr + z / H, 71)[0]; n1 = gnoise(4. * np.cos(an + 1.8 * lr), 4. * np.sin(an + 1.8 * lr) + 3 * ph + fl, 6 * lr + 2 * z / H, 72)[0]; ed += np.sin(np.pi * a)**2 * np.exp(2.6 * n0 + 2.0 * n1)
        ed *= np.exp(-.5 * (z / H)**2) * Q[6] * rh**Q[7] * max(1 - rh / 60, 0)**2 * (1 - np.exp(-(max(r - 2.0, 0) / 2.2)**2))
        if ed > ej: v = min(.92 / np.sqrt(max(r - 2, .8)) * np.sqrt(max(1 - .0 / r, 0)), .75) * (1 if r > 6 else (r / 6)**.5); ir = 1 / max(rh, 1e-9); inn = .35 * np.exp(-(r - 2) / 3); vx = (-v * y - inn * x) * ir; vy = (v * x - inn * y) * ir; vz = 0.
    return ej + ed, vx, vy, vz


@njit(parallel=True, **FM)
def image(w, h, eye, fwd, right, up, nus, Q, t, tau0, alpha, seed, rmax):
    nb = nus.shape[0]; out = np.zeros((h, w, nb + 4)); R0 = np.sqrt((eye**2).sum())
    for ir_ in prange(h):
        iy = rowof(ir_, h)
        for ix in range(w):
            sx, sy = (ix + .5) / w * 2 - 1, 1 - (iy + .5) / h * 2; d = fwd + sx * right + sy * up; d = d / np.sqrt((d * d).sum()); x, y, z = eye[0], eye[1], eye[2]
            f = 1 - 2 / R0; er = (d[0] * x + d[1] * y + d[2] * z) / R0; sf = np.sqrt(f)
            k = er / R0; tx, ty, tz = d[0] - k * x, d[1] - k * y, d[2] - k * z
            # with E = 1: dr/dl = n_r, r dphi/dl = n_t / sqrt(f)
            vx = k * x + tx / sf; vy = k * y + ty / sf; vz = k * z + tz / sf
            hx, hy, hz = y * vz - z * vy, z * vx - x * vz, x * vy - y * vx; h2 = hx * hx + hy * hy + hz * hz; T0 = 0.; T1 = 0.; T2 = 0.; l = 0.; jit = rnd(ix, iy, seed); fate = 0.; tim = R0
            for n in range(2600):
                r2 = x * x + y * y + z * z; r = np.sqrt(r2)
                if r < 2.02: fate = 1.; break
                if r > rmax * 1.02 and x * vx + y * vy + z * vz > 0: break
                if r > 1.2 * rmax: st = .5 * (r - rmax)
                else: st = min(.013 * (r + 1.), .05 * (r - 1.9) + .01) if r > 4 else .035
                if n == 0: st *= jit + .01
                # RK4 for x'' = -3 h2 x / r^5
                a = -3 * h2 / (r2 * r2 * r); ax, ay, az = a * x, a * y, a * z; x2, y2, z2 = x + .5 * st * vx, y + .5 * st * vy, z + .5 * st * vz; v2x, v2y, v2z = vx + .5 * st * ax, vy + .5 * st * ay, vz + .5 * st * az
                q2 = x2 * x2 + y2 * y2 + z2 * z2; a = -3 * h2 / (q2 * q2 * np.sqrt(q2)); bx, by, bz = a * x2, a * y2, a * z2; x3, y3, z3 = x + .5 * st * v2x, y + .5 * st * v2y, z + .5 * st * v2z; v3x, v3y, v3z = vx + .5 * st * bx, vy + .5 * st * by, vz + .5 * st * bz
                q2 = x3 * x3 + y3 * y3 + z3 * z3; a = -3 * h2 / (q2 * q2 * np.sqrt(q2)); cx, cy, cz = a * x3, a * y3, a * z3; x4, y4, z4 = x + st * v3x, y + st * v3y, z + st * v3z; v4x, v4y, v4z = vx + st * cx, vy + st * cy, vz + st * cz
                q2 = x4 * x4 + y4 * y4 + z4 * z4; a = -3 * h2 / (q2 * q2 * np.sqrt(q2)); ex, ey, ez = a * x4, a * y4, a * z4
                if r < rmax:
                    f = 1 - 2 / r; sf = np.sqrt(f); j, gx, gy, gz = gas(x2, y2, z2, t + tim, Q)
                    if j > 0:
                        # local photon direction (toward larger l, i.e. backward in time): n = (dr/dl, sqrt(f) r dphi/dl); light travels along -n
                        er = (vx * x + vy * y + vz * z) / r; k = er / r; ux, uy, uz = k * x + (vx - k * x) * sf, k * y + (vy - k * y) * sf, k * z + (vz - k * z) * sf; b2 = gx * gx + gy * gy + gz * gz; dop = np.sqrt(max(1 - b2, 1e-6)) / (1 + (gx * ux + gy * uy + gz * uz)); g = sf * dop; dl = st / sf
                        for c in range(nb):
                            nu = nus[c] / g; tk = tau0 * j * nu**(-alpha - 2.5) / dop * dl; e = np.exp(-tk) if tk < 60 else 0.; S = g**3 * nu**2.5 / tau0 * (1 - e) if tk > 1e-4 else g**3 * j * nu**-alpha / dop * dl
                            if c == 0: out[iy, ix, 0] += np.exp(-T0) * S; T0 += tk
                            elif c == 1: out[iy, ix, 1] += np.exp(-T1) * S; T1 += tk
                            else: out[iy, ix, 2] += np.exp(-T2) * S; T2 += tk
                tim -= st / max(1 - 2 / r, .05)
                x += st / 6 * (vx + 2 * v2x + 2 * v3x + v4x); y += st / 6 * (vy + 2 * v2y + 2 * v3y + v4y); z += st / 6 * (vz + 2 * v2z + 2 * v3z + v4z)
                vx += st / 6 * (ax + 2 * bx + 2 * cx + ex); vy += st / 6 * (ay + 2 * by + 2 * cy + ey); vz += st / 6 * (az + 2 * bz + 2 * cz + ez)
            m = 1 / np.sqrt(vx * vx + vy * vy + vz * vz); out[iy, ix, nb] = vx * m if fate == 0 else 9.; out[iy, ix, nb + 1] = vy * m; out[iy, ix, nb + 2] = vz * m; out[iy, ix, nb + 3] = np.exp(-T2)
    return out


#            R0   wind  spin  spine  fall  Gamma flow  fall
JET = np.array([1.75, .55, .12, .05, -1.25, 2.2, 9., -3.2])


def view(w, h, dist, inc, half, nus=(86., 230., 345.), t=0., Q=JET, ss=2, tau0=.005, alpha=.8, roll=0., rmax=None, aim=0., seed=1):
    """Camera at `dist` r_g and `inc` degrees from the jet; half = half-width of the picture in r_g at the hole; aim = height on the axis."""
    i = np.radians(inc); eye = dist * np.array([np.sin(i), 0, np.cos(i)]); c = np.array([0, 0, aim], float); f = c - eye; f /= np.linalg.norm(f); up = np.array([0, 0, 1.]); r = np.cross(f, up); r /= np.linalg.norm(r); u = np.cross(r, f); a = np.radians(roll); r, u = np.cos(a) * r + np.sin(a) * u, -np.sin(a) * r + np.cos(a) * u; k = half / np.linalg.norm(eye - c)
    o = image(w * ss, h * ss, eye, f, r * k, u * k * h / w, np.asarray(nus, float) / 230., np.asarray(Q, float), float(t), tau0, alpha, seed, float(rmax or 4 * half)); return o.reshape(h, ss, w, ss, -1), o
