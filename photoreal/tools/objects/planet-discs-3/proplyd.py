"""Discs being evaporated by a hot star nearby. The far ultraviolet lifts gas off the disc; it streams out neutral until the hot star's ionizing
light stops it at a front, a few disc radii off, bright towards the hot star and drawn out into a tail behind (O'Dell; Henney & Arthur 1998 for the
law of the flow, as quoted by search extracts). Marched: line light of the ionized skin (hydrogen, oxygen, nitrogen with sulphur), dust in the
neutral flow, the opaque disc, the young star's light on both.
APPROXIMATE: shape of the front and tail (closed form), density n ~ (R/r)^2 outside it, temperature even. Brightness follows from the ionizing flux:
in balance a front turns each arriving photon into 0.46 / 4 H-alpha photons, whatever the density."""
import math, sys
import numpy as np
from look import *
from numba import njit, prange


@njit(cache=True, fastmath=True)
def front(ax, rc, a, L):
    """Signed distance-like measure to the ionization front: < 0 inside. ax: along the direction to the hot star; rc: distance from that axis."""
    if ax > 0: return math.sqrt(ax * ax + rc * rc) / a - 1
    s = -ax / L
    if s >= 1: return 1 + s
    w = a * (1 - s**1.7)**1.25 * (1 + 0.30 * s * (1 - s)); return rc / max(w, 0.02 * a) - 1


@njit(cache=True, parallel=True, fastmath=True)
def march(O, pos, fwd, right, up, fov, w, h, spp, seed):
    """O rows: x y z, front radius a, tail length L, disc radius, disc normal x y z, direction to the hot star x y z, rim brightness, own star's light, dust depth, key."""
    out = np.zeros((h, w, 3)); clear = np.ones((h, w, 3)); ke = np.array([.80, 1.0, 1.28]); CH = np.array([1.0, .045, .20]); CO = np.array([.10, .95, .62]); CN = np.array([1.0, .11, .02]); no = O.shape[0]
    for jy in prange(h):
        np.random.seed(seed + jy); T = np.empty(3); c = np.empty(3)
        for ix in range(w):
            for _ in range(spp):
                u = (ix + np.random.random() - w / 2) / w * 2 * fov; v = -(jy + np.random.random() - h / 2) / w * 2 * fov
                d = fwd + u * right + v * up; d /= math.sqrt((d * d).sum()); T[:] = 1; c[:] = 0
                for k in range(no):                                                              # sorted near to far by the caller
                    o = O[k]; a, L, rd = o[3], o[4], o[5]; sx, sy, sz = o[9], o[10], o[11]; mid = -0.42 * L; cx, cy, cz = o[0] + mid * sx - pos[0], o[1] + mid * sy - pos[1], o[2] + mid * sz - pos[2]; R = 0.62 * L + 1.7 * a
                    b = cx * d[0] + cy * d[1] + cz * d[2]; q = b * b - (cx*cx + cy*cy + cz*cz - R * R)
                    if q <= 0 or b < 0: continue
                    t = b - math.sqrt(q); end = b + math.sqrt(q); t += np.random.random() * 0.05 * a; key = int(o[15])
                    while t < end:
                        x, y, z = pos[0] + t * d[0] - o[0], pos[1] + t * d[1] - o[1], pos[2] + t * d[2] - o[2]; r = math.sqrt(x*x + y*y + z*z) + 1e-6; al = x * sx + y * sy + z * sz; rc = math.sqrt(max(r * r - al * al, 0.0))
                        n1 = fbm(x / a * 1.1, y / a * 1.1, z / a * 1.1, 0, 4, key); f = front(al, rc, a * (1 + (0.09 + 0.16 * min(max(-al / L, 0.0), 1.0)) * n1), L)
                        zd = x * o[6] + y * o[7] + z * o[8]; Rd = math.sqrt(max(r * r - zd * zd, 0.0)); H = 0.06 * rd * (Rd / rd)**1.25 + 0.004 * rd
                        ds = min(max(0.22 * abs(f) * a, 0.014 * a), 0.12 * a)
                        if Rd < 1.5 * rd: ds = min(ds, max(0.35 * abs(abs(zd) - 2.5 * H), 0.25 * H))
                        ds *= 0.6 + 0.8 * np.random.random(); e = 0.0; eo = 0.0; en = 0.0; kap = 0.0
                        if f > 0 and f < 2.2:                                                      # ionized flow: falls away fast outside the front
                            mu = min(max((al / r + 0.30) / 1.30, 0.0), 1.0); day = mu**1.6 + 0.055 * math.exp(2.2 * al / L if al < 0 else 0.0)     # behind, only light the nebula sends round
                            st = math.exp(0.8 * fbm(al / a * 0.7, rc / a * 3 + n1, math.atan2(y, z) * 1.3, 0, 4, key + 9)); s = day * o[12] / a * st
                            e = s * 7.0 * math.exp(-f * 7.0) ; eo = s * 6.5 * (1 - math.exp(-f * 30)) * math.exp(-f * 5.2); en = s * 14 * math.exp(-f * 38)
                        elif f <= 0:                                                               # neutral flow with its dust; it glows red just inside the front
                            kap = o[14] / a * (min(rd / r, 1.0))**1.2 * math.exp(1.3 * n1); en = 0.05 * o[12] / a * math.exp(f * 14) * (0.25 + 0.75 * math.exp(2.2 * min(al, 0.0) / L))
                        if Rd < 1.7 * rd and abs(zd) < 6 * H:
                            m = 1 + 0.5 * fbm(x / rd * 5, y / rd * 5, z / rd * 5, 0, 3, key + 30); dd = 26 / rd * (Rd / rd + 0.05)**-1.0 / (0.09 * (Rd / rd + 0.05)**0.25) * math.exp(-(Rd / rd)**5) * math.exp(-0.5 * (zd / H)**2) * m; kap += dd
                            if zd * (sx * o[6] + sy * o[7] + sz * o[8]) > 0: en += 0.35 * o[12] / rd * math.exp(-0.5 * ((abs(zd) / H - 3.2) / 0.5)**2) * (Rd < rd) * 0.4      # [O I] skin on the lit face
                            sh = math.exp(-min(26 * 0.8 * math.exp(-0.5 * (zd / H)**2) * math.log(1 + Rd / rd / 0.05) / 0.09, 60.0))
                        else: sh = 1.0
                        for b_ in range(3):
                            k_ = kap * ke[b_]; j = e * CH[b_] + eo * CO[b_] * 0.55 + en * CN[b_] * 0.6 + k_ * 0.55 * o[13] * (sh + 0.03) / (r * r + 9) * (1.25, 1.0, 0.62)[b_]
                            dt = k_ * ds; w1 = -math.expm1(-dt); c[b_] += T[b_] * j * (w1 / dt if dt > 1e-6 else 1.0) * ds; T[b_] *= 1 - w1
                        t += ds
                        if T[0] < 2e-3: break
                    if T[0] < 2e-3: T[:] = 0; break
                for b_ in range(3): out[jy, ix, b_] += c[b_] / spp; clear[jy, ix, b_] += (T[b_] - 1) / spp
    return out, clear


@njit(cache=True, parallel=True, fastmath=True)
def nebula(f, r, u, t, w, h, sd, sc, hx, hy):
    """The glowing wall of the parent cloud behind: hydrogen, oxygen nearer the hot star, dark lanes; brightness 1 = its mean."""
    out = np.zeros((h, w, 3)); CH = np.array([1.0, .045, .20]); CO = np.array([.10, .95, .62]); CN = np.array([1.0, .11, .02])
    for j in prange(h):
        for i in range(w):
            a, b = (i + .5 - w / 2) / w * sc, (j + .5 - h / 2) / w * sc; q = fbm(a * .6, b * .6, 1.7, 0, 5, sd + 3); q2 = fbm(a * .6 + 9, b * .6, 4.7, 0, 5, sd + 4); n = fbm(a * .9 + .7 * q, b * .9 + .7 * q2, .3, 0, 10, sd); n2 = fbm(a * .9 + .9 * q2 + .15 * n, b * .9 - .9 * q, 3.3, 0, 4, sd + 7)
            fil = max(1 - 6 * abs(n2), 0.0)**2; near = 1 / (1 + ((a - hx)**2 + (b - hy)**2) / 3.0); m = fbm(a * .55 - .5 * q2, b * .55 + .5 * q, 8.1, 0, 10, sd + 11); lane = math.exp(-3.2 * max(m - .05, 0.0) * 2)
            H = (.55 + .35 * math.exp(1.5 * n) + .35 * fil) * (.45 + .9 * near); O = (.8 + .7 * q + .35 * n) * (1.5 * near); N = (.30 + .8 * fil) * math.exp(.9 * n) * .5
            for k in range(3): out[j, i, k] = (H * CH[k] + O * CO[k] * .85 + N * CN[k] * .45 + .10 * (.9, .95, 1.0)[k]) * lane**(.8, 1., 1.28)[k]
    return out


def make(cam, hot, n=9, seed=4, spread=2600.0, hero=dict(a=210.0, L=1500.0, rd=88.0, normal=(.35, .75, .55))):
    """The hero at the origin and its neighbours, sizes following the law of the flow: a front stands further off where the hot star is further."""
    g = np.random.default_rng(seed); O = []; hot = np.array(hot, float)
    def add(p, a, L, rd, nrm, own, tau, key):
        s = hot - p; D = np.linalg.norm(s); nrm = np.array(nrm, float); nrm /= np.linalg.norm(nrm); D0 = np.linalg.norm(hot); O.append([*p, a, L, rd, *nrm, *(s / D), (D0 / D)**2, own, tau, key])
    add(np.zeros(3), hero['a'], hero['L'], hero['rd'], hero['normal'], 1.6e3, .7, 5)
    for i in range(n):
        p = g.normal(size=3) * np.array([spread, spread * 2.2, spread * .7]) - cam.f * -g.uniform(.3, 2.6) * spread * 2; D = np.linalg.norm(hot - p) / np.linalg.norm(hot); a = 120 * g.lognormal(0, .4) * D**.66; add(p, a, a * g.uniform(4, 9), a * g.uniform(.2, .42), g.normal(size=3), 1e3 * g.lognormal(0, .8), .5, 20 + i)
    O = np.array(O); d = (O[:, :3] - cam.pos) @ cam.f; O = O[d > 0]; return O[np.argsort((O[:, :3] - cam.pos) @ cam.f)]


def picture(name, cam, hot, w=1600, spp=6, seed=4, contrast=6.0, text='', **k):
    """contrast: how much brighter the rim facing the hot star is than the nebula behind."""
    O = make(cam, hot, seed=seed, **k); hx, hy, hz = cam.project(hot); sc = 5.0; a, cl = march(O, cam.pos, cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, spp, 3); bg = nebula(cam.f, cam.r, cam.u, cam.t, cam.w, cam.h, seed, sc, (hx / cam.w - .5) * sc, (hy - cam.h / 2) / cam.w * sc) / contrast * .5
    st = sky(cam, EYE, seed=seed + 2, dark=.5, glow=0); bg = bg + st / np.percentile(st.max(-1), 99.9) * .25; img = a + bg * cl
    s = type("S", (), {})(); s.points = []
    for o in O:
        x, y, z = cam.project(o[:3]); i, j = int(x), int(y)
        if 0 < i < cam.w and 0 < j < cam.h: s.points.append((x, y, np.array([1.2, 1., .7]) * o[13] * 5e-2 * (cl[max(j-2,0):j+3, max(i-2,0):i+3].mean((0, 1)))))
    if hz > 0: s.points.append((hx, hy, np.array([.8, 1., 1.35]) * 9e4))
    return finish(name, img, s, cam, wb=(1, 1, 1), mid=.16, local=.8, share=.05, sat=1.05, occult=1.0, text=text, dist=np.linalg.norm(cam.pos))


if __name__ == '__main__':
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 1600; c = Camera((-600, -9000, 2300), (-420, 0, -60), fov=15.5, w=w, h=w * 5 // 8); picture('proplyd', c, (9000., 1800., 3000.), w, spp=4 if w < 1000 else 8, text='a disc boiled away by a hot star outside the frame, upper right')
