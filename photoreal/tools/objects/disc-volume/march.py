"""The disc as a body: density, motion, source and the front-to-back march along the bent ray.

Radiative transfer. In the gas's own frame d tau = kappa rho nu d(affine), and I/nu^3 is carried:
    I_seen = sum T_k (1 - exp(-d tau_k)) S_k.
A surface that sends out w B(fT) (1-u+u mu)/(1-u/2) at angle mu is exactly a body whose source is
    S(tau) = w B(fT) ((1-u) + u tau)/(1-u/2),      tau = vertical optical depth above the point.
So a smooth disc gives back the tested flat-surface answer, and lumps, plumes and gaps show the light their own depth
allows: skin dark, body bright.

Light of the hot centre landing on the disc is a source W B(T_c), shadowed by the gas on the way, with the two-stream
answer for a scattering body lit at a slant (derived in the design note)."""
import math
import numpy as np
from numba import njit, prange
import link, gas as G, swirl as SW, path as P
from model import NR, NT, NC, LT0, LT1

FM = dict(cache=True, fastmath={'contract', 'arcp', 'nsz', 'reassoc'})


@njit(**FM)
def lnprof(p, skin):
    """Gas held up by radiation is nearly even in height and ends sharply at Z (Shakura & Sunyaev 1973). Its skin, held by gas and
    magnetic pressure, falls off over `skin` Z: thin near the hole, deep in the cooler outer disc."""
    return -p * p if p < 1 else -1.0 - (p - 1) / skin


@njit(**FM)
def row(R, lr, lr0, dlr, k):
    x = (lr - lr0) / dlr; x = 0.0 if x < 0 else (NR - 1.001 if x > NR - 1.001 else x); i = int(x); x -= i
    return R[i, k] * (1 - x) + R[i + 1, k] * x


@njit(**FM)
def density(lr, phi, z, t, R, lr0, dlr, F, foot, W, o):
    """(ln(kappa rho) per r_g, z/H); o keeps the fields used by the light."""
    H = math.exp(row(R, lr, lr0, dlr, 1)); q = z / H; o[0] = o[1] = o[2] = o[3] = 0.0; a = abs(q)
    if a > 3.2: return -50.0, q
    top = row(R, lr, lr0, dlr, 3); sk = row(R, lr, lr0, dlr, 5); base = row(R, lr, lr0, dlr, 2) - math.log(H * (.7468 + .3679 * sk)); h = 1.0; e = 0.0; k = 1.0; w = 0.0
    if top > 0:
        SW.fields(lr, phi, z * math.exp(-lr), t, F, foot, W, o)
        x = (F[18] - lr) / F[19] + F[20] * (o[2] + .6 * o[0]) - .25 * max(a - .8, 0.0)      # the rim is torn, not cut: gas thins, sinks and ends in lumps
        if x < -.25: return -50.0, q
        if x < 1: k = math.exp(-9 * (1 - x)**2)
        h = math.exp(F[16] * o[2]) * (.55 + .45 * k); s = F[10] + (top * (1.6 - .6 * k) - F[10]) * min(max(a / h / .9 - .2 + (1 - k), 0.0), 1.0)
        w = s * (o[0] * math.sqrt(1 - F[8]) - o[1] * math.sqrt(F[8])) - 0.5 * s * s * (1 - o[3])
    p = a / h; body = math.exp(lnprof(p, sk) + w) / h; above = body * h * (sk if p > 1 else sk + 1.5 * (1 - p))
    if F[17] > 0 and p > .8:                                               # over it a thin magnetised gas, hung in folded sheets
        m = 1.0
        if top > 0: w2 = F[13] * F[13]; m = (1 - F[12]) + F[12] * math.exp(-o[0] * o[0] / w2) * math.sqrt(1 + 2 / w2)
        e = F[17] * math.exp(-3.0 * (p - 1) - (1.5 * (p - 2)**2 if p > 2 else 0.0)) * m * min((p - .8) * 5, 1.0); above += e / 3.0
    base += math.log(k + 1e-30); o[3] = math.exp(base) * above * H         # depth of gas above this place, from the density met here
    return base + math.log(body + e + 1e-30), q


# ---- light grid. Axes: ln r (nr), azimuth (np), q = z/H from -Q to Q (nq) ---------------------------------------------------
@njit(parallel=True, cache=True)
def bake(R, lr0, dlr, F, t, r0, r1, nr, npn, nq, Q):
    """ln(kappa rho) and ln(vertical optical depth to the nearer face)."""
    A = np.empty((nr, npn, nq), np.float32); foot = 2 * math.pi / npn * 0.6
    for i in prange(nr):
        W = np.empty((4, 4)); o = np.empty(4); lr = r0 + (r1 - r0) * (i + .5) / nr; H = math.exp(row(R, lr, lr0, dlr, 1))
        for j in range(npn):
            for k in range(nq): A[i, j, k] = density(lr, (j + .5) * 2 * math.pi / npn, H * Q * (2 * (k + .5) / nq - 1), t, R, lr0, dlr, F, foot, W, o)[0]
    U = np.empty_like(A)
    for i in prange(nr):
        lr = r0 + (r1 - r0) * (i + .5) / nr; dz = math.exp(row(R, lr, lr0, dlr, 1)) * 2 * Q / nq
        for j in range(npn):
            s = 1e-6
            for k in range(nq - 1, nq // 2 - 1, -1): d = math.exp(A[i, j, k]) * dz; U[i, j, k] = math.log(s + .5 * d); s += d
            s = 1e-6
            for k in range(nq // 2): d = math.exp(A[i, j, k]) * dz; U[i, j, k] = math.log(s + .5 * d); s += d
    return A, U


@njit(**FM)
def tri(A, x, y, z):
    """Trilinear read, cell centres at .5; x and z clamped, y wraps."""
    nx, ny, nz = A.shape; x = min(max(x - .5, 0.0), nx - 1.001); z = min(max(z - .5, 0.0), nz - 1.001); y -= .5; y -= math.floor(y / ny) * ny
    i, j, k = int(x), int(y), int(z); x -= i; y -= j; z -= k; j = j % ny; J = (j + 1) % ny
    a = (A[i, j, k] * (1 - z) + A[i, j, k + 1] * z) * (1 - y) + (A[i, J, k] * (1 - z) + A[i, J, k + 1] * z) * y
    i += 1; b = (A[i, j, k] * (1 - z) + A[i, j, k + 1] * z) * (1 - y) + (A[i, J, k] * (1 - z) + A[i, J, k + 1] * z) * y
    return a * (1 - x) + b * x


@njit(parallel=True, cache=True)
def shadow(A, R, lr0, dlr, r0, r1, Q, zs, rs):
    """Optical depth from each cell to a bright region at height zs above the centre; straight line, stopped at radius rs."""
    nr, npn, nq = A.shape; O = np.zeros(A.shape, np.float32)
    for i in prange(nr):
        lr = r0 + (r1 - r0) * (i + .5) / nr; r = math.exp(lr); H = math.exp(row(R, lr, lr0, dlr, 1))
        for j in range(npn):
            for k in range(nq):
                z = H * Q * (2 * (k + .5) / nq - 1); zt = zs if z >= 0 else -zs; s = 0.0; L = math.sqrt(r * r + (z - zt)**2); q = r
                while q > rs and s < 30:
                    h = 0.05 * H if q > r - .8 * H else 0.03 * q
                    q2 = q - 0.5 * h; l2 = math.log(max(q2, 1e-3)); zz = zt + (z - zt) * q2 / r; u = zz / math.exp(row(R, l2, lr0, dlr, 1))
                    if abs(u) < Q: s += math.exp(tri(A, (l2 - r0) / (r1 - r0) * nr, j + .5, (u / Q + 1) * .5 * nq)) * h * L / r
                    q -= h
                O[i, j, k] = min(s, 30.0)
    return O


@njit(**FM)
def lut(C, lt, o):
    x = (lt - LT0) / (LT1 - LT0) * (C.shape[0] - 1); x = 0.0 if x < 0 else min(x, C.shape[0] - 1.001); i = int(x); x -= i
    for b in range(3): o[b] = math.exp(C[i, b] * (1 - x) + C[i + 1, b] * x)


@njit(**FM)
def law(S, lr, lr0, lr1, lt, o):
    x = min(max((lr - lr0) / (lr1 - lr0) * (NC - 1), 0.0), NC - 1.001); y = min(max((lt - LT0) / (LT1 - LT0) * (NT - 1), 0.0), NT - 1.001)
    i, j = int(x), int(y); x -= i; y -= j
    for k in range(3): o[k] = (S[i, j, k] * (1 - y) + S[i, j + 1, k] * y) * (1 - x) + (S[i + 1, j, k] * (1 - y) + S[i + 1, j + 1, k] * y) * x


@njit(**FM)
def herm(k0, k1, h, x, s):
    """Cubic through two knots: s = u, n0, n1, n2, psi, u', n2'."""
    m = 1 - x; a = (1 + 2 * x) * m * m; b = x * m * m * h; c = x * x * (3 - 2 * x); d = -x * x * m * h
    s[0] = max(a * k0[1] + b * k0[2] + c * k1[1] + d * k1[2], 1e-9)
    for j in range(3): s[1 + j] = a * k0[3 + j] + b * k0[6 + j] + c * k1[3 + j] + d * k1[6 + j]
    s[4] = a * k0[9] + b * k0[10] + c * k1[9] + d * k1[10]
    e = -6 * x * m / h; f = m * (1 - 3 * x); g = x * (3 * x - 2)
    s[5] = e * (k0[1] - k1[1]) + f * k0[2] + g * k1[2]; s[6] = e * (k0[5] - k1[5]) + f * k0[8] + g * k1[8]


# K row: 0 lr0, 1 dlr, 2 lr1, 3 innermost radius, 4 outermost, 5 spin, 6 last stable orbit, 7 Q, 8 r0 grid, 9 r1 grid, 10 step (of H),
#        11 optical-depth step, 12 shift mode, 13 time, 14 light delay on, 15 stop at optical depth, 16, 17 radii of the self-light table, 18 highest |cos theta| with gas
@njit(**FM)
def disc_march(KN, i0, i1, K, R, S, C, F, A, U, O, JT, Efac, pix, jit, I, Tr, W, o, cnt, dbg):
    a = K[5]; lr0, dlr, lr1 = K[0], K[1], K[2]; c = np.empty(3); c2 = np.empty(3); s = np.empty(7); q3 = np.empty(3); tdel = 0.0; Q = K[7]; nr, npn, nq = A.shape; ts_ = 0.0; first = True; run = 0.0; seed_ = int(jit * 1e9); u_ = .5
    for i in range(i0, i1 - 1):
        k0, k1 = KN[i], KN[i + 1]; h = k1[0] - k0[0]; run0 = run; seg = max(h, 0.0) / max(k0[1] * k1[1], 1e-9); run += seg   # flat path length so far
        if h <= 0: continue
        ub = max(k0[1], k1[1]); ua = max(min(k0[1], k1[1]), 1e-9); dtm = G.dt_dtau(2 / max(k0[1] + k1[1], 2e-9), .5 * (k0[5] + k1[5]), k0[11], a) * h
        if 1 / ub > K[4]: tdel += dtm; continue
        hm = K[18]                                             # highest |cos theta| that holds gas anywhere
        if (k0[5] > hm and k1[5] > hm) or (k0[5] < -hm and k1[5] < -hm): tdel += dtm; continue
        x = 0.0
        for guard in range(6000):
            if x >= 1 - 1e-9: break
            herm(k0, k1, h, x, s); r = 1 / s[0]; H = math.exp(row(R, math.log(r), lr0, dlr, 1)); q = abs(r * s[3]) / H; per = 1 / (r * r * h)     # x per r_g of path
            st = K[10] * H * (.25 if q < 1.7 else .4) * per; lim = max(0.06 * r * per, 1e-3)
            if q > Q: st = max((q - Q) * H * .7, .1 * H) * per
            st = min(st, lim, 1 - x)
            if first: st *= jit; first = False
            if r > K[4] or r < K[3]: x += min(lim, 1 - x); continue
            d = 0.0; seed_ = (seed_ * 1664525 + 1013904223) & 0xffffffff; u_ = ((seed_ >> 8) & 0xffff) / 65536.0
            for tries in range(7):
                y = x + st * (.1 + .8 * u_); herm(k0, k1, h, y, s); r = 1 / s[0]; nz = s[3]
                if r < K[3]: d = 0.0; break
                R2 = r * math.sqrt(max(1 - nz * nz, 1e-9)); lR = math.log(max(R2, K[3])); phi = math.atan2(s[2], s[1]) + s[4]
                lk, q = density(lR, phi, r * nz, K[13] - (tdel + dtm * y) * K[14], R, lr0, dlr, F, max(pix * (run0 + seg * y), .28 * st / per) / r, W, o); cnt[0] += 1
                if lk < -25: d = 0.0; break
                kr, kh = G.photon(s[0], s[5], nz, s[6], a); V = G.velocity(r, nz, a, K[6], 0.0, 0.0, 0.0); nu = max(G.rate(V, k0[11], kr, kh), 1e-3)
                d = math.exp(lk) * nu * (r * r + a * a * nz * nz) * h * st
                if d <= K[11] or ts_ > 4: break
                st *= max(.7 * K[11] / d, .3)
            x += st
            if d <= 1e-7: continue
            gx, gy, gz = (lR - K[8]) / (K[9] - K[8]) * nr, phi / (2 * math.pi) * npn, (q / Q + 1) * .5 * nq
            tmid = math.exp(row(R, lR, lr0, dlr, 2)); tu = min(o[3], tmid)
            sT = row(R, lR, lr0, dlr, 4); n = .55 * o[2] - .45 * o[0] + .70 * o[1]     # heat is let go in thin current sheets, and light leaks out where the column is thin
            lT = row(R, lR, lr0, dlr, 0) + sT * n - 2 * sT * sT                       # mean of T^4 kept
            wi = 0.0; tc = 0.0
            if F[11] > 0 and lR > K[16]:                                              # light of the centre: F[11] of it scattered, the rest absorbed and given out again as heat
                lj = min((lR - K[16]) / (K[17] - K[16]) * (JT.shape[0] - 1), JT.shape[0] - 1.001); ij = int(lj); lj -= ij; an = min(abs(nz) / .8 * (JT.shape[1] - 1), JT.shape[1] - 1.001); ia = int(an); an -= ia
                for b in range(2): q3[b] = (JT[ij, ia, b] * (1 - lj) + JT[ij + 1, ia, b] * lj) * (1 - an) + (JT[ij, ia + 1, b] * (1 - lj) + JT[ij + 1, ia + 1, b] * lj) * an
                sh = tri(O, gx, gy, gz); m0 = min(max(tu / max(sh, 1e-4), .02), 1.0); ex = math.exp(-sh); wi = math.exp(q3[0]); tc = q3[1]
                lT = .25 * math.log(math.exp(4 * lT) + (1 - F[11]) * 4 * wi * m0 * math.exp(4 * tc) * (ex + .5 * m0)); wi *= F[11] * (ex + 2 * m0 + 3 * m0 * m0 * (1 - ex))
            law(S, lR, lr0, lr1, lT, q3); w, f, ul = q3[0], q3[1], q3[2]
            if K[12] == 0: gg = Efac
            elif K[12] == 1: gg = Efac * V[0] / nu
            elif K[12] == 2: gg = Efac / V[0]
            else: gg = Efac / nu
            lut(C, lT + f + math.log(gg), c); e = math.exp(w) * ((1 - ul) + ul * min(tu, 6.0)) / (1 - .5 * ul) * (1 - math.exp(-1.5 * tmid))
            for b in range(3): c[b] *= e
            if wi > 0:
                lut(C, tc + math.log(gg), c2)
                for b in range(3): c[b] += wi * c2[b]
            ex = math.exp(-d)
            for b in range(3): I[b] += Tr[b] * (1 - ex) * c[b]; Tr[b] *= ex
            if ts_ <= 1 < ts_ + d: dbg[0] = r; dbg[1] = gg; dbg[2] = q; dbg[3] = tdel + dtm * y
            ts_ += d
            if ts_ > K[15]: return ts_
        tdel += dtm
    return ts_


@njit(parallel=True, cache=True)
def render(eye, B, p, w, h, y0, y1, ss, L, T, opt, K, R, S, C, F, A, U, O, JT, beta):
    """Linear three-channel image, share of sky seen, final direction (for the sky), and per pixel (r, g, z/H, delay) where tau = 1."""
    H = y1 - y0; img = np.zeros((H, w, 3), np.float32); tr = np.zeros((H, w), np.float32); D = np.zeros((H, w, 3)); rec = np.zeros((H, w, 4), np.float32); cn = np.zeros((H, 3)); n2 = ss * ss
    b2 = beta[0]**2 + beta[1]**2 + beta[2]**2; gb = 1 / math.sqrt(1 - b2)
    for j in prange(H):
        V = np.empty((4 * L.shape[0] + 8, 10)); KN = np.empty((6000, 13)); I = np.empty(3); Tr = np.empty(3); W = np.empty((4, 4)); o = np.empty(4); cnt = np.zeros(3); dbg = np.empty(4)
        for i in range(w):
            for k in range(n2):
                fx = (k % ss + ((k // ss) + .5) / ss) / ss; fy = (k // ss + ((k % ss) + .5) / ss) / ss        # rotated grid
                d = P.nrm(B[2] + B[0] * ((i + fx - .5 * w) * p) - B[1] * ((j + y0 + fy - .5 * h) * p)); dop = 1.0
                if b2 > 0:                            # moving camera: aberration, and its own shift
                    c = beta[0] * d[0] + beta[1] * d[1] + beta[2] * d[2]; dop = gb * (1 - c); d = P.nrm(d + beta * ((gb - 1) * c / b2 - gb))
                n, st, ns, E, nk = P.trace(eye, d, L, T, V, KN, opt); cnt[2] += ns; cnt[1] += nk
                for b in range(3): I[b] = 0.0; Tr[b] = 1.0
                for b in range(4): dbg[b] = 0
                jt = (SW._hash(i * ss + k % ss, (j + y0) * ss + k // ss, 1, 9) & 0xffff) / 65536.0
                for v in range(n):
                    if V[v, 6] == 1: disc_march(KN, int(V[v, 7]), int(V[v, 8]), K, R, S, C, F, A, U, O, JT, 1 / E / dop, p / ss, .2 + .8 * jt, I, Tr, W, o, cnt, dbg)
                for b in range(3): img[j, i, b] += I[b] / n2
                if st == 0: tr[j, i] += Tr[0] / n2
                if k == n2 // 2:
                    rec[j, i] = dbg
                    if st == 0: D[j, i] = V[n - 1, 3:6]
        cn[j] = cnt
    return img, tr, D, rec, cn


OPT = P.DENSE.copy(); OPT[6] = .003


class Scene:
    """Disc + hole + baked light, ready to photograph."""
    def __init__(s, d, t=1e5, band='eye', nr=224, npn=640, nq=56, Q=2.8, light=True, only=None):
        from model import channel, self_light
        s.d, s.t, s.Q = d, t, Q; s.C = channel(band); s.dlr = d.lr[1] - d.lr[0]; s.r0, s.r1 = math.log(max(d.rh * 1.05, d.ri * .6)), math.log(d.rout * 1.5)
        F = d.F.copy(); s.F = F
        s.A, s.U = bake(d.R, d.lr0, s.dlr, F, t, s.r0, s.r1, nr, npn, nq, Q); s.JT = np.full((2, 2, 2), -60.); s.O = np.zeros_like(s.A[:2]); s.j = (99., 100.)
        if F[11] > 0 and light:
            s.O = shadow(s.A, d.R, d.lr0, s.dlr, s.r0, s.r1, Q, 4., 5.); s.JT, a, b = self_light(d, s.C); s.j = (a, b)
        else: F[11] = 0; s.O = s.A

    def shoot(s, eye, look=None, fov=50., w=480, h=270, ss=1, step=.17, dtau=.3, mode=3, delay=True, stop=8., beta=(0, 0, 0), up=(0, 0, 1), rows=None):
        import scene as SC
        d = s.d; eye = np.asarray(eye, float); look = -eye if look is None else np.asarray(look, float); cam = SC.camera(eye, look, up, fov, w, h); L, T = P.Lenses().add(P.hole((0, 0, 0), 1., (0, 0, d.a))).arrays()
        K = np.array([d.lr0, s.dlr, d.lr1, d.rh * 1.02, d.rout * 1.5, d.a, d.ri, s.Q, s.r0, s.r1, step, dtau, mode, s.t + np.linalg.norm(eye), 1. if delay else 0., stop, *s.j, s.Q * float((d.H / np.exp(d.lr)).max())], float)
        y0, y1 = rows or (0, h)
        return cam, render(cam[0], cam[1], cam[2], w, h, y0, y1, ss, L, T, OPT, K, d.R, d.S, s.C, s.F, s.A, s.U, s.O, s.JT, np.asarray(beta, float))


def orbit_eye(dist, inc, az=0.):
    """inc in degrees from the spin axis."""
    i, z = math.radians(inc), math.radians(az); return dist * np.array([math.sin(i) * math.cos(z), math.sin(i) * math.sin(z), math.cos(i)])
