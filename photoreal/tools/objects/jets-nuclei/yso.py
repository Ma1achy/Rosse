"""Jets of young stars in line light: the same bent curve and the same list of moving fronts as `field.py`, at 300 km/s
instead of light speed. The beam is dark and cool between fronts. Each front is a small bow shock: hydrogen light in a thin skin at
the front, sulphur light in the thicker cooling layer behind it (HH 34, HH 47, HH 111). Lengths in au. APPROXIMATE recipe with measured sizes."""
import numpy as np
from numba import njit, prange
from noise import gnoise, gnoise3, fbm, rnd, FM
from nucleus import look
from field import rowof, unit, frames, locate, PX, PY, PZ, TX, TY, TZ, NX, NY, NZ, R, S, NC
YR_AU = 63241.  # au per light year


@njit(**FM)
def glow(x, y, z, T, n, B, nb, sd, hint):
    """(H-alpha, sulphur, O III, molecular hydrogen, dust per au, node). B rows: s, half-width, length of wing, strength, skin, layer, offset a, b."""
    i, f, dist = locate(T, n, x, y, z, hint); g = 1 - f
    if (i == 0 and f < 0) or f > 1.5: return 0., 0., 0., 0., i
    f = min(max(f, 0), 1); g = 1 - f; tx, ty, tz = g * T[i, TX] + f * T[i + 1, TX], g * T[i, TY] + f * T[i + 1, TY], g * T[i, TZ] + f * T[i + 1, TZ]; nx, ny, nz = T[i, NX], T[i, NY], T[i, NZ]; bx, by, bz = ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx
    dx, dy, dz = x - g * T[i, PX] - f * T[i + 1, PX], y - g * T[i, PY] - f * T[i + 1, PY], z - g * T[i, PZ] - f * T[i + 1, PZ]; a, b = dx * nx + dy * ny + dz * nz, dx * bx + dy * by + dz * bz; s = g * T[i, S] + f * T[i + 1, S]; ha = s2 = o3 = h2 = 0.
    for k in range(nb):
        w, L = B[k, 1], B[k, 2]; h = B[k, 0] - s
        if h < -.5 * w or h > 5.5 * L: continue
        u, v = (a - B[k, 6]) / w, (b - B[k, 7]) / w; q = np.sqrt(u * u + v * v)
        if q > 3.4: continue
        # turbulent, dented front
        m = gnoise3(1.5 * u + 7 * k, 1.5 * v, 1.2 * h / w, sd + 3 * k); r2 = gnoise3(4.2 * u + k, 4.2 * v, 3.6 * h / w, sd + 3 * k + 1); qq = max(q * (1 + .34 * m[0] + .13 * r2[0]) + .05 * m[4], 0.)
        d = (h - L * (np.sqrt(1 + 1.9 * qq * qq) - 1) * (.55 + .5 * B[k, 3] / (1 + B[k, 3]))) / w - .34 * m[8] - .16 * r2[4]  # distance behind the surface
        if d < -.35: continue
        obl = 1 / (1 + (1.9 * qq)**2); cl = np.exp(3.0 * r2[8] + 2.6 * m[4] - .4); e = B[k, 3] * cl; up = 1 / (1 + np.exp(-(d - .02) / .022))
        nw = np.exp(-max(d, 0) / B[k, 4]) * up; lay = np.exp(-max(d, 0) / B[k, 5]) * up * (1 - .8 * np.exp(-max(d, 0) / (.35 * B[k, 5])))
        ha += e * nw * obl**.75; s2 += e * lay * obl**.45 * .62 * np.exp(-(qq / 1.9)**2); o3 += e * nw * obl**3 * (1. if B[k, 3] > 1.4 else .15); h2 += e * nw * obl**.12 * (1 - .75 * obl) * 1.1
    # the beam itself: a dim cool stream seen by its sulphur light, with streaks along it
    rj = g * T[i, R] + f * T[i + 1, R]; q = np.sqrt(a * a + b * b) / rj
    if q < 2: st = gnoise3(1.6 * a / rj, 1.6 * b / rj, s / rj * .22, sd + 200); st2 = gnoise(3.7 * a / rj + st[0], 3.7 * b / rj, s / rj * .5, sd + 201)[0]; e = .42 * np.exp(-(q * (1 + .4 * st[4]))**2 * 1.6) * np.exp(2.6 * st[0] + 1.8 * st2) * np.exp(-s / 9000.); s2 += e; ha += .35 * e; h2 += .3 * e
    return ha, s2, o3, h2, i


@njit(**FM)
def cloud(x, y, z, sd, P):
    """Dust (optical depth at 0.55 um per au): the core the star was born in, with an outflow cavity cut in it, and a flared disc."""
    r = np.sqrt(x * x + y * y + z * z); rh = np.sqrt(x * x + y * y); m = gnoise3(x / 2600., y / 2600., z / 2600. + 5, sd); n = fbm(x / 1500. + m[0], y / 1500. + m[4], z / 1500. + m[8], sd + 5, 7, .7)
    rcv = 160 * (1 + .25 * m[4]) + 6.2 * (max(abs(z), 1.))**.70 * (1 + .30 * m[0] + .16 * n); edge = 1 / (1 + np.exp(-(rh - rcv) / (.10 * rcv + 20)))
    d = P[0] / 6000. * (1 + (r / P[1])**2)**-.85 * np.exp(2.5 * n - .5) * (edge * .985 + .015); hd = 9. * (rh / 100.)**1.25; dk = 0.
    if rh < 420: dk = P[2] / 60. * (60. / max(rh, 12.))**1.4 * np.exp(-.5 * (z / hd)**2) / (1 + np.exp((rh - 260 * (1 + .3 * n)) / 26))
    return d + dk


@njit(parallel=True, **FM)
def table(r0, r1, sd, P, nf=180, nt=360, nr=150):
    """Optical depth from the star, on a spherical grid."""
    o = np.zeros((nf, nt, nr), np.float32); lr = np.log(r1 / r0) / nr
    for i in prange(nf):
        ph = (i + .5) / nf * 2 * np.pi; c, s = np.cos(ph), np.sin(ph)
        for j in range(nt):
            mu = (j + .5) / nt * 2 - 1; st = np.sqrt(1 - mu * mu); a = 0.
            for k in range(nr): r = r0 * np.exp(lr * (k + .5)); d = cloud(r * st * c, r * st * s, r * mu, sd, P) * r * lr; o[i, j, k] = a + .5 * d; a += d
    return o


@njit(parallel=True, **FM)
def march(w, h, eye, fwd, right, up, T, N, B, NB, sd, P, box, step, seed, tab):
    """Channels 0-3 lines, 4-6 scattered starlight R G B, 7-9 transmission R G B, 10 transmission at 2.1 um, 11 scattered 2.1 um."""
    out = np.zeros((h, w, 12)); kd = np.array([.80, 1., 1.27, .13]); kl = np.array([.78, .76, 1.1, .13]); ntb = T.shape[0]; col = np.array([1.30, 1., .55, 1.6])
    for irw in prange(h):
        iy = rowof(irw, h); hint = np.zeros(ntb, np.int64)
        for ix in range(w):
            sx, sy = (ix + .5) / w * 2 - 1, 1 - (iy + .5) / h * 2; ox, oy, oz = eye[0] + sx * right[0] + sy * up[0], eye[1] + sx * right[1] + sy * up[1], eye[2] + sx * right[2] + sy * up[2]; dx, dy, dz = fwd[0], fwd[1], fwd[2]; b = -(ox * dx + oy * dy + oz * dz); l = b - box; l1 = b + box; ta = 0.; first = True; hint[:] = -1; n = 0
            while l < l1:
                x, y, z = ox + l * dx, oy + l * dy, oz + l * dz; r = np.sqrt(x * x + y * y + z * z); far = 1e9; e0 = e1 = e2 = e3 = 0.
                for k in range(ntb):
                    a0, a1, a2, a3, hh = glow(x, y, z, T[k], N[k], B[k], NB[k], sd + 1000 * k, hint[k] if n % 6 else -1); hint[k] = hh; far = min(far, np.sqrt((x - T[k, hh, PX])**2 + (y - T[k, hh, PY])**2 + (z - T[k, hh, PZ])**2)); e0 += a0; e1 += a1; e2 += a2; e3 += a3
                st = min(max(step, .12 * (far - 1500.)), 500.); st = min(st, max(5., .05 * r)) ; st = st * rnd(ix, iy, seed) if first else st; first = False; d = cloud(x, y, z, sd + 77, P); dt = d * st
                t0, t1, t2, t3 = np.exp(-ta * kl[0]), np.exp(-ta * kl[1]), np.exp(-ta * kl[2]), np.exp(-ta * kl[3]); out[iy, ix, 0] += e0 * t0 * st; out[iy, ix, 1] += e1 * t1 * st; out[iy, ix, 2] += e2 * t2 * st; out[iy, ix, 3] += e3 * t3 * st
                if dt > 1e-6:
                    tau = look(tab, 10., 2. * box, x, y, z)
                    cs = -(x * dx + y * dy + z * dz) / max(r, 1.); ph = .5 + .5 * (1 - .3) / (1.3 - 1.095 * cs)**1.5
                    for c in range(4): k = kd[c]; s = col[c] * (300. / max(r, 30.))**2 * np.exp(-tau * k) * ph * np.exp(-ta * k) * (1 - np.exp(-dt * k)); out[iy, ix, 11 if c == 3 else 4 + c] += s
                ta += dt; l += st; n += 1
            for c in range(3): out[iy, ix, 7 + c] = np.exp(-ta * kd[c])
            out[iy, ix, 10] = np.exp(-ta * .13)
    return out


def jet(seed=1, t=0., length=30000., v=300., period=(12., 160., 1500.), wiggle=2.2):
    """Fronts from a beam whose speed flickers on three periods (years). Each front leaves the star at a known date and moves at constant
    speed, so its place at time t (yr) needs no history. Two sides are launched together but differ in strength."""
    out = []; g0 = np.random.default_rng(seed); launch = g0.random(400); amps = g0.lognormal(0, .8, 400)
    for sg in (1, -1):
        g = np.random.default_rng(seed + (5 if sg > 0 else 6)); L = length * (1 if sg > 0 else .86); z = np.linspace(8, L, 500); ph = z / (L / 2.3); a = np.radians(wiggle); p = np.stack([z * a * np.sin(ph + .4) * .8, z * a * np.cos(ph) * .5, sg * z], 1); s, tn, nn = frames(p); T = np.zeros((500, NC)); T[:, :3] = p; T[:, TX:TZ + 1] = tn; T[:, NX:NZ + 1] = nn; T[:, S] = s; T[:, R] = 22 + .012 * z; vau = v / 4.74; B = []
        for P_, wid, st in ((period[0] * 1.9, 1.25, 3.0), (period[1], 1.9, 1.7)):
            k0 = int(np.floor(t / P_)); 
            for k in range(40):
                born = (k0 - k + .8 * (launch[(k0 - k) % 400] - .5)) * P_; pos = (t - born) * vau
                if not 60 < pos < .97 * L: continue
                if P_ < 100 and pos > 12000: continue
                i = (k0 - k) % 400; r = 26 + .020 * pos; w = wid * r * (.8 + .5 * launch[(i * 7) % 400]); B.append((pos, w, w * (1.1 + launch[(i * 3) % 400]), st * amps[i] * (1 if sg > 0 else .7) * np.exp(-pos / 26000.) * (1 if P_ > 100 else np.exp(-pos / 6500.)), .09, .5, g.normal(0, .3) * r, g.normal(0, .3) * r))
        w = .072 * L; B.append((.985 * L, w, w * 1.25, 1.9, .045, .17, 0, 0)); B.append((.915 * L, .55 * w, w * .7, 1.8, .05, .22, .22 * w, -.1 * w)); B.append((.84 * L, .38 * w, w * .5, 1.2, .06, .3, -.25 * w, .1 * w)); out.append((T, np.array(B[-60:])))
    return out


def view(w, h, half, inc=82., roll=62., center=0., seed=1, t=0., ss=2, step=26., box=9000., P=(3.4, 4200., 60.), kw={}):
    sides = jet(seed, t, **kw); T = np.stack([s[0] for s in sides]); N = np.array([len(s[0]) for s in sides]); NB = np.array([len(s[1]) for s in sides]); B = np.zeros((2, NB.max(), 8))
    for i, s in enumerate(sides): B[i, :NB[i]] = s[1]
    i, a = np.radians(inc), np.radians(roll); e = np.array([np.sin(i), 0, np.cos(i)]); f = -e; ax = np.array([0, 0, 1.]) - e * np.cos(i); ax /= np.linalg.norm(ax); q = np.cross(f, ax); up = np.cos(a) * ax + np.sin(a) * q; r = np.cross(f, up); c = ax * center
    m = march(w * ss, h * ss, c + 0 * e, f, r * half, up * half * h / w, T, N, B, NB, seed * 31, np.asarray(P, float), box + 0., step, 1, table(10., 2. * box, seed * 31 + 77, np.asarray(P, float))); return m.reshape(h, ss, w, ss, 12).mean((1, 3))
