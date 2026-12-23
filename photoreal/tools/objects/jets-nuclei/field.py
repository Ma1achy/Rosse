"""One generator for every flow: a list of bent tubes (jets, lobes, tails, relics), marched together along each ray.

A tube is a row of nodes along a curve. Between nodes everything is interpolated and the foot of the perpendicular is
solved, so no joints show. In a tube the point is (a, b, s): two offsets in the frame that does not twist, and arc length.
Noise lives in u = F * (rotated a/R, rotated b/R, zeta(s)); its threads therefore widen with the flow and wind round it.
Field, light and polarisation come from the same flux tubes (`noise.tubes`)."""
import numpy as np
from numba import njit, prange
from noise import gnoise, warp, tubes, rnd, FM
import synch

# node columns
(PX, PY, PZ, TX, TY, TZ, NX, NY, NZ, R, DR, S, TW, DTW, ZE, DZE, AMP, AGE, BS, BE, BP, BT, SOFT, VP, IC) = range(25); NC = 25
# per-tube parameters
(F0, SEED, WARP, EDGEN, EDGEB, TANG, A1, A2, A3, STEP, LEV, SIG, SPREAD, LIFE, ALPHA, NUB, ELPOW, CLUMP, HOLLOW, SPEC, SHK, FLAT) = range(22); NP = 22
MAXSH = 48  # shocks per tube: s, strength, cone (R per R), decay up, decay down, side (0 whole width, else kept inside radius), pattern noise
LX, AT = synch.age_table(2.4); AT = np.log(AT); LX0, LXD = LX[0], 1 / (LX[1] - LX[0])


def table(p):
    a = synch.age_table(p)[1]; return np.log(a)


@njit(inline='always', **FM)
def age_cut(l, at):
    x = (l - LX0) * LXD
    if x <= 0: return 1.
    i = int(x)
    if i >= at.shape[0] - 1: return 0.
    x -= i; return np.exp(at[i] * (1 - x) + at[i + 1] * x)


@njit(**FM)
def locate(T, n, x, y, z, hint):
    """Nearest point of the curve: (node, fraction, distance)."""
    best = 1e300; b = 0
    if hint >= 0:
        lo, hi = max(0, hint - 6), min(n, hint + 7)
        for i in range(lo, hi):
            d = (x - T[i, PX])**2 + (y - T[i, PY])**2 + (z - T[i, PZ])**2
            if d < best: best = d; b = i
    else:
        for i in range(0, n, 6):
            d = (x - T[i, PX])**2 + (y - T[i, PY])**2 + (z - T[i, PZ])**2
            if d < best: best = d; b = i
        for i in range(max(0, b - 5), min(n, b + 6)):
            d = (x - T[i, PX])**2 + (y - T[i, PY])**2 + (z - T[i, PZ])**2
            if d < best: best = d; b = i
    # walk to the segment whose two node planes hold the point between them
    b = min(b, n - 2); f = 0.; last = 0
    for _ in range(24):
        g0 = (x - T[b, PX]) * T[b, TX] + (y - T[b, PY]) * T[b, TY] + (z - T[b, PZ]) * T[b, TZ]
        g1 = (x - T[b + 1, PX]) * T[b + 1, TX] + (y - T[b + 1, PY]) * T[b + 1, TY] + (z - T[b + 1, PZ]) * T[b + 1, TZ]
        if g0 < 0 and b > 0 and last <= 0: b -= 1; last = -1; continue
        if g1 > 0 and b < n - 2 and last >= 0: b += 1; last = 1; continue
        break
    f = g0 / (g0 - g1) if abs(g0 - g1) > 1e-300 else 0.
    return b, f, np.sqrt(best)


@njit(**FM)
def sample(T, n, P, SH, at, x, y, z, vx, vy, vz, t, nus, out, hint):
    """Add this tube's emissivity at x toward the viewer (v = unit vector from the point to the camera) to out.
    out: bands..., then inverse Compton, Q, U (U, Q in the frame given by the caller's screen axes in out's tail).
    Returns (scaled radius q, local radius, node). q > 1.3 means outside."""
    i, f, dist = locate(T, n, x, y, z, hint); 
    if (i == 0 and f < 0) or (i == n - 2 and f > 1): return 9., dist, i  # past an end
    f = min(max(f, 0.), 1.)
    g = 1 - f; A = T[i]; B = T[i + 1]; Rl = g * A[R] + f * B[R]
    if dist > 2.2 * Rl + (B[S] - A[S]): return 9., .7 * (dist - 1.7 * Rl), i
    tx, ty, tz = g * A[TX] + f * B[TX], g * A[TY] + f * B[TY], g * A[TZ] + f * B[TZ]; m = 1 / np.sqrt(tx * tx + ty * ty + tz * tz); tx *= m; ty *= m; tz *= m
    nx, ny, nz = g * A[NX] + f * B[NX], g * A[NY] + f * B[NY], g * A[NZ] + f * B[NZ]; k = nx * tx + ny * ty + nz * tz; nx -= k * tx; ny -= k * ty; nz -= k * tz
    m = 1 / np.sqrt(nx * nx + ny * ny + nz * nz); nx *= m; ny *= m; nz *= m; bx, by, bz = ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx
    dx, dy, dz = x - g * A[PX] - f * B[PX], y - g * A[PY] - f * B[PY], z - g * A[PZ] - f * B[PZ]
    a, b = dx * nx + dy * ny + dz * nz, dx * bx + dy * by + dz * bz; rho = np.sqrt(a * a + b * b); q = rho / Rl
    if q > 1.75: return q, max(rho - 1.5 * Rl, .1 * Rl), i
    s = g * A[S] + f * B[S]; tw = g * A[TW] + f * B[TW]; dtw = g * A[DTW] + f * B[DTW]; ze = g * A[ZE] + f * B[ZE]; dze = g * A[DZE] + f * B[DZE]; dR = g * A[DR] + f * B[DR]
    soft = g * A[SOFT] + f * B[SOFT]; seed = int(P[SEED]); F = P[F0]; vp = g * A[VP] + f * B[VP]
    ct, st = np.cos(tw), np.sin(tw); ar, br = (ct * a + st * b) / Rl, (-st * a + ct * b) / Rl
    # distorted edge: broad swells, then rolls that sharpen outward
    w0, wa, wb, wc = gnoise(1.1 * ar + 5, 1.1 * br, .9 * ze - .9 * vp * t / Rl * dze * Rl, seed + 90); w1 = gnoise(2.9 * ar, 2.9 * br + 3, 2.3 * ze + 1.2 * w0, seed + 91)[0]
    w2 = gnoise(7.3 * ar + w1, 7.3 * br, 5.1 * ze + 2 * w0, seed + 92)[0]
    en = P[EDGEN]; qe = q * (1 + en * (1.15 * w0 + .75 * (.42 - 1.6 * abs(w1)) + .14 * w2)); 
    e = (1 - qe) / max(soft, 1e-3) + .5
    if e <= 0: return max(q, 1.001), Rl, i
    e = 1. if e >= 1 else e * e * (3 - 2 * e); qe = min(qe, 1.)
    # noise coordinates and their derivatives in the (n, b, t) frame
    sum0 = 0.; sum1 = 0.; sum2 = 0.; F_ = F
    u0, u1, u2 = ar * F, br * F, ze * F
    ja0, ja1, ja2 = F * ct / Rl, F * st / Rl, F * (dtw * br - ar * dR / Rl); jb0, jb1, jb2 = -F * st / Rl, F * ct / Rl, F * (-dtw * ar - br * dR / Rl); jc2 = F * dze
    life = P[LIFE]; amps = (P[A1], P[A2], P[A3]); wmul = 1.
    for o in range(3):
        if amps[o] <= 0: break
        np_ = 2 if life > 0 else 1
        for ph in range(np_):
            if life > 0:
                tt = t / life + .5 * ph + .23 * o; fl = np.floor(tt); ageu = (tt - fl); wt = np.sin(np.pi * ageu); sd = seed + 300 * o + 7919 * (int(fl) * 2 + ph)
                sh = vp * (1 - .45 * q * q) * (ageu - .5) * life; gsh = -.9 * q * vp * (ageu - .5) * life / Rl  # carried by the flow since mid-life, slower at the edge
            else: wt = 1.; sd = seed + 300 * o; sh = vp * (1 - .45 * q * q) * .35; gsh = -.9 * q * vp * .35 / Rl
            z2 = u2 - jc2 * sh; qa, qb = (a / max(rho, 1e-30), b / max(rho, 1e-30)); jc0, jc1 = -jc2 * gsh * qa * wmul, -jc2 * gsh * qb * wmul
            m_ = 1. if o == 0 else (2.15 if o == 1 else 4.6)
            W = warp(u0 * .62 * m_, u1 * .62 * m_, z2 * .62 * m_, sd + 40, P[WARP]); iw = 1 / .62
            W2 = warp(W[0] * iw * 1.9, W[1] * iw * 1.9, W[2] * iw * 1.9, sd + 50, P[WARP] * .6); q0, q1, q2 = W2[0] / 1.9, W2[1] / 1.9, W2[2] / 1.9
            B0, B1, B2 = tubes(q0, q1, q2, sd, P[LEV], P[SIG] * (1.75 if o == 0 else (1.2 if o == 1 else 1.45)), P[SPREAD])
            if B0 != 0. or B1 != 0. or B2 != 0.:
                # cofactor transform back through the two warps: B_x = cof(du/dx)^T B_u, written as M^-1-free products
                B0, B1, B2 = pull(W2, 3, B0, B1, B2); B0, B1, B2 = pull(W, 3, B0, B1, B2)
                c0 = (B0 * (jb1 * jc2 - jb2 * jc1) + B1 * (jc1 * ja2 - jc2 * ja1) + B2 * (ja1 * jb2 - ja2 * jb1)); c1 = (B0 * (jb2 * jc0 - jb0 * jc2) + B1 * (jc2 * ja0 - jc0 * ja2) + B2 * (ja2 * jb0 - ja0 * jb2)); c2 = (B0 * (jb0 * jc1 - jb1 * jc0) + B1 * (jc0 * ja1 - jc1 * ja0) + B2 * (ja0 * jb1 - ja1 * jb0))
                k = wt * amps[o] * (Rl / F)**2; sum0 += k * c0; sum1 += k * c1; sum2 += k * c2
    # mean field: along the flow and round it; squeezed and tangential near the edge
    bp, bt = g * A[BP] + f * B[BP], g * A[BT] + f * B[BT]; sq = 1 + P[EDGEB] * np.exp(-((1 - qe) / .16)**2)
    ir = 1 / max(rho, 1e-30); fr = (sum0 * a + sum1 * b) * ir * P[TANG] * np.exp(-((1 - qe) / .16)**2)
    F0_ = sq * (sum0 - fr * a * ir) - bt * q * b * ir; F1_ = sq * (sum1 - fr * b * ir) + bt * q * a * ir; F2_ = sq * sum2 + bp
    # a tube cannot be squeezed until its own pressure beats the gas: the strength levels off at P[SPEC]. This is the one place where div B = 0 is given up.
    k = 1 / np.sqrt(1 + (F0_ * F0_ + F1_ * F1_ + F2_ * F2_) / P[SPEC]**2); F0_ *= k; F1_ *= k; F2_ *= k
    Bx, By, Bz = F0_ * nx + F1_ * bx + F2_ * tx, F0_ * ny + F1_ * by + F2_ * ty, F0_ * nz + F1_ * bz + F2_ * tz
    # motion: spine and sheath
    bs = g * A[BS] + f * B[BS]; be = g * A[BE] + f * B[BE]; bet = bs + (be - bs) * min(1., q * q); mu = vx * tx + vy * ty + vz * tz; gam = 1 / np.sqrt(1 - bet * bet); dop = 1 / (gam * (1 - bet * mu))
    k = gam * dop * (mu - bet) - dop * mu; wx, wy, wz = dop * vx + k * tx, dop * vy + k * ty, dop * vz + k * tz
    bw = Bx * wx + By * wy + Bz * wz; px, py, pz = Bx - bw * wx, By - bw * wy, Bz - bw * wz; b2 = px * px + py * py + pz * pz; btot = Bx * Bx + By * By + Bz * Bz
    # particles: pressure profile, hollow core, clumps, shocks
    amp = g * A[AMP] + f * B[AMP]; hol = P[HOLLOW]; amp *= e * (1 - hol * np.exp(-(qe / .55)**2)); cl = P[CLUMP]
    if cl > 0:
        c1_, _, _, _ = gnoise(1.3 * ar + 40 + .8 * w0, 1.3 * br, 1.5 * ze - 1.5 * vp * t * dze, seed + 70); c2_ = gnoise(3.1 * ar + 1.5 * w0, 3.1 * br + 9, 3.0 * ze - 3 * vp * t * dze + w1, seed + 71)[0]; amp *= np.exp(cl * (2.4 * c1_ + 1.5 * c2_))
    sk = 0.; fresh = 0.
    for h in range(SH.shape[0]):
        if SH[h, 1] <= 0: break
        co = SH[h, 2]; wob = SH[h, 6]
        d = (s - SH[h, 0]) / Rl + co * (np.sqrt(q * q + .02) if co < 0 else q * q) + wob * (w0 + .6 * w1)
        if d > 12 * SH[h, 4] or d < -8 * SH[h, 3]: continue
        k = np.exp(d / SH[h, 3]) if d < 0 else np.exp(-d / SH[h, 4])
        if SH[h, 5] > 0: k *= np.exp(-(q / SH[h, 5])**4)
        sk += SH[h, 1] * k; fresh = max(fresh, k)
    amp *= 1 + sk
    al = P[ALPHA]; br2 = P[FLAT]; bb = b2 + br2 * .667; j = amp * bb**(.5 * (1 + al)) * dop**(2 + al)
    age = (g * A[AGE] + f * B[AGE]) * np.exp(1.5 * w0 + .7 * w1) * (1 - fresh); nb = nus.shape[0]; lb = 1e9
    if age > 0:
        beff = btot + br2; lb = np.log10(P[NUB]) + .5 * np.log10(beff) - 2 * np.log10(age) + np.log10(dop)  # break of electrons that lived in the mean field, seen in the local one
    for c in range(nb): out[c] += j * nus[c]**(-al) * (age_cut(np.log10(nus[c]) - lb, at) if age > 0 else 1.)
    out[nb] += (g * A[IC] + f * B[IC]) * amp * dop**(3 + 2 * al)
    # polarisation: electric vector is at right angles to the sky-plane field. Returned as the field's direction, weighted by light
    if b2 > 0: 
        w = j * nus[0]**(-al) * b2 / bb / b2; k = px * vx + py * vy + pz * vz; px -= k * vx; py -= k * vy; pz -= k * vz
        e1 = px * out[nb + 3] + py * out[nb + 4] + pz * out[nb + 5]; e2 = px * out[nb + 6] + py * out[nb + 7] + pz * out[nb + 8]; m = 1 / max(e1 * e1 + e2 * e2, 1e-300) * b2 * w
        out[nb + 1] += m * (e2 * e2 - e1 * e1); out[nb + 2] -= 2 * m * e1 * e2
    return q, Rl, i


@njit(inline='always', **FM)
def pull(W, o, b0, b1, b2):
    """cof(J)^T b for J = W[o:o+9] row major. For B = f grad p1 x grad p2 this is exact."""
    a, b, c, d, e, f, g, h, i = W[3], W[4], W[5], W[6], W[7], W[8], W[9], W[10], W[11]
    return b0 * (e * i - f * h) + b1 * (h * c - i * b) + b2 * (b * f - c * e), b0 * (f * g - d * i) + b1 * (i * a - g * c) + b2 * (c * d - a * f), b0 * (d * h - e * g) + b1 * (g * b - h * a) + b2 * (a * e - b * d)


@njit(**FM)
def icm(x, y, z, G):
    """Density squared (bremsstrahlung) of the gas round the source, swept and squeezed inside the bow shock.
    G: n0, core, beta, shock centre z, semi-axis along x, semi-axis across, jump, axis vector(3)."""
    r2 = x * x + y * y + z * z; n = G[0] * (1 + r2 / G[1]**2)**(-1.5 * G[2])
    if G[6] > 1:
        l = x * G[7] + y * G[8] + z * G[9]; c2 = r2 - l * l; e = np.sqrt((l / G[4])**2 + c2 / G[5]**2)
        k = 1 + .10 * gnoise(3 * x / G[5], 3 * y / G[5], 3 * z / G[5], 5)[0]; e *= k
        if e < 1: n *= G[6] * (.45 + .55 * e**6)
    return n * n


@njit(inline='always', **FM)
def rowof(i, n):
    """Rows dealt out in a stride of 32, so that every thread gets a fair share of the busy ones."""
    k = 32; full = n // k; rem = n % k; c = 0; r = 0
    r = i // (full + 1) if i < rem * (full + 1) else rem + (i - rem * (full + 1)) // max(full, 1); c = i - (r * (full + 1) if r <= rem else rem * (full + 1) + (r - rem) * full)
    return c * k + r


@njit(parallel=True, **FM)
def march(cam, fwd, right, up, persp, w, h, T, N, P, SH, at, nus, G, t0, cspeed, y0, y1, seed, maxstep):
    """Image of all tubes. persp = 0: parallel rays, `right` and `up` then scale a half-width. Channels: bands, inverse
    Compton, Q, U, thermal X-ray, steps taken. Light travel: a point nearer the camera is seen later."""
    nb = nus.shape[0]; out = np.zeros((y1 - y0, w, nb + 5), np.float64); nt = T.shape[0]
    rl = np.sqrt((right**2).sum()); ul = np.sqrt((up**2).sum())
    ny = y1 - y0; ch = 16
    for ir in prange(ny):
        iy = rowof(ir, ny)
        buf = np.zeros(nb + 9); hint = np.zeros(nt, np.int64); lo = np.zeros(nt); hi = np.zeros(nt)
        for ix in range(w):
            sx = (ix + .5) / w * 2 - 1; sy = (1 - (iy + y0 + .5) / h * 2)
            if persp: dx, dy, dz = fwd[0] + sx * right[0] + sy * up[0], fwd[1] + sx * right[1] + sy * up[1], fwd[2] + sx * right[2] + sy * up[2]; ox, oy, oz = cam[0], cam[1], cam[2]
            else: dx, dy, dz = fwd[0], fwd[1], fwd[2]; ox, oy, oz = cam[0] + sx * right[0] + sy * up[0], cam[1] + sx * right[1] + sy * up[1], cam[2] + sx * right[2] + sy * up[2]
            m = 1 / np.sqrt(dx * dx + dy * dy + dz * dz); dx *= m; dy *= m; dz *= m
            tmin = 1e300; tmax = -1e300
            for k in range(nt):
                lo[k] = 1e300; hi[k] = -1e300; hint[k] = -1; n = N[k]; st = 3
                for i in range(0, n, st):
                    j = min(i + st, n - 1); rr = 1.45 * max(T[k, i, R], T[k, j, R]) + (T[k, j, S] - T[k, i, S]); cx, cy, cz = T[k, i, PX] - ox, T[k, i, PY] - oy, T[k, i, PZ] - oz; b = cx * dx + cy * dy + cz * dz; c = cx * cx + cy * cy + cz * cz - b * b
                    if c < rr * rr:
                        c = np.sqrt(rr * rr - c); lo[k] = min(lo[k], b - c); hi[k] = max(hi[k], b + c)
                if persp: lo[k] = max(lo[k], 0.)
                if hi[k] > lo[k]: tmin = min(tmin, lo[k]); tmax = max(tmax, hi[k])
            gas = G[0] > 0
            if gas: b = -(ox * dx + oy * dy + oz * dz); tg0 = max(b - 9 * G[1], 0. if persp else -1e300); tg1 = b + 9 * G[1]; tmin = min(tmin, tg0); tmax = max(tmax, tg1)
            if tmax <= tmin: continue
            buf[nb + 3] = right[0] / rl; buf[nb + 4] = right[1] / rl; buf[nb + 5] = right[2] / rl; buf[nb + 6] = up[0] / ul; buf[nb + 7] = up[1] / ul; buf[nb + 8] = up[2] / ul
            l = tmin; ns = 0; jit = rnd(ix, iy + y0, seed); first = True
            while l < tmax and ns < maxstep:
                stp = 1e300; 
                for c in range(nb + 3): buf[c] = 0.
                x, y, z = ox + l * dx, oy + l * dy, oz + l * dz; inside = False
                for k in range(nt):
                    if l < lo[k]: stp = min(stp, max(lo[k] - l, 1e-9)); continue
                    if l > hi[k]: continue
                    q, rr, hh = sample(T[k], N[k], P[k], SH[k], at, x, y, z, -dx, -dy, -dz, t0 - l / cspeed, nus, buf, -1 if (ns % 8 == 0 or hint[k] < 0) else hint[k])
                    hint[k] = hh
                    if q < 1.: inside = True
                    # steps grow with distance and shrink inside; wide steps outside never jump a tube
                    stp = min(stp, P[k, STEP] * rr if q < 1.45 else max(.55 * rr, .3 * P[k, STEP] * T[k, hh, R]))
                th = 0.
                if gas:
                    r = np.sqrt(x * x + y * y + z * z); stp = min(stp, .04 * (r + .4 * G[1]) if G[6] <= 1 else min(.04 * (r + .4 * G[1]), .06 * G[5] if r < 1.1 * G[4] else 1e300))
                    if not inside: th = icm(x, y, z, G)
                stp = min(stp, tmax - l + 1e-9)
                if first: stp *= jit; first = False
                for c in range(nb + 3): out[iy, ix, c] += buf[c] * stp
                out[iy, ix, nb + 3] += th * stp; l += stp; ns += 1
            out[iy, ix, nb + 4] = ns
    return out


# --- building tubes ---------------------------------------------------------------------------------
def frames(p):
    """Arc length, tangents and a frame that does not twist (double reflection) along points p."""
    d = np.gradient(p, axis=0); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = d / np.linalg.norm(d, axis=1)[:, None]; n = np.zeros_like(t); a = np.eye(3)[np.argmin(np.abs(t[0]))]; n[0] = np.cross(t[0], a); n[0] /= np.linalg.norm(n[0])
    for i in range(len(p) - 1):
        v = p[i + 1] - p[i]; c = v @ v; rl = n[i] - 2 / c * (v @ n[i]) * v; tl = t[i] - 2 / c * (v @ t[i]) * v; v = t[i + 1] - tl; c = v @ v; n[i + 1] = rl - (2 / c * (v @ rl) * v if c > 1e-30 else 0)
    return s, t, n


DEFAULT = dict(F=2.4, seed=1, warp=.55, edge_noise=.12, edge_b=.8, tang=.8, a=(1., .62, .38), step=.022, level=.30, sig=.17, spread=1., life=0., alpha=.7, nub=1., clump=.5, hollow=0., flat=.05, spec=6., shk=0., el=0.)


def tube(p, r, amp, *, twist=0., stretch=2.5, age=0., spine=0., sheath=0., bp=.0, bt=.0, soft=.25, vp=0., ic=1., shocks=(), k_floor=0., **kw):
    """Arrays for one tube. p (n, 3); everything else a number or one value per node. stretch: length of a noise cell along
    the flow in local radii; twist: turns per unit length times 2 pi. Shocks: (s, strength, cone, up, down, inside, wobble)."""
    p = np.asarray(p, float); n = len(p); T = np.zeros((n, NC)); s, t, nn = frames(p); o = lambda v: np.broadcast_to(np.asarray(v, float), (n,)).copy()
    T[:, PX:PZ + 1] = p; T[:, TX:TZ + 1] = t; T[:, NX:NZ + 1] = nn; T[:, S] = s; r = o(r); T[:, R] = r; T[:, DR] = np.clip(np.gradient(r, s), -.7, .7); dtw = o(twist); T[:, DTW] = dtw; dz = 1 / (o(stretch) * np.maximum(r, k_floor * r.max())); T[:, DZE] = dz
    cum = lambda v: np.concatenate([[0], np.cumsum(.5 * (v[1:] + v[:-1]) * np.diff(s))]); T[:, TW] = cum(dtw); T[:, ZE] = cum(dz)
    for c, v in ((AMP, amp), (AGE, age), (BS, spine), (BE, sheath), (BP, bp), (BT, bt), (SOFT, soft), (VP, vp), (IC, ic)): T[:, c] = o(v)
    k = {**DEFAULT, **kw}; P = np.array([k['F'], k['seed'], k['warp'], k['edge_noise'], k['edge_b'], k['tang'], *k['a'], k['step'], k['level'], k['sig'], k['spread'], k['life'], k['alpha'], k['nub'], k['el'], k['clump'], k['hollow'], k['spec'], k['shk'], k['flat']], float)
    H = np.zeros((MAXSH, 7)); H[:, 3:5] = 1
    for i, h in enumerate(sorted(shocks, key=lambda h: h[0])[:MAXSH]): H[i] = h
    return T, P, H


def pack(tb):
    m = max(len(t[0]) for t in tb); T = np.zeros((len(tb), m, NC)); N = np.array([len(t[0]) for t in tb])
    for i, t in enumerate(tb): T[i, :N[i]] = t[0]
    return T, N, np.array([t[1] for t in tb]), np.array([t[2] for t in tb])


def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)


def render(tb, w, h, eye, look, *, fov=None, half=None, up=(0, 0, 1), nus=(1., 10., 60.), ss=2, t=0., c=1e30, gas=None, p=2.4, maxstep=6000, seed=1):
    """Supersampled image, float32 (h, w, bands + 5). half: parallel view with that half-width; fov: perspective, degrees across."""
    T, N, P, H = pack(tb); eye = np.asarray(eye, float); f = unit(np.asarray(look, float) - eye); r = unit(np.cross(f, up)); u = np.cross(r, f); k = half if half else np.tan(np.radians(fov) / 2); G = np.zeros(10)
    if gas: G[:len(gas)] = gas
    im = march(eye, f, r * k, u * k * h / w, 0 if half else 1, w * ss, h * ss, T, N, P, H, table(p), np.asarray(nus, float), G, float(t), float(c), 0, h * ss, seed, maxstep)
    return im.reshape(h, ss, w, ss, -1).mean((1, 3)).astype(np.float32)
