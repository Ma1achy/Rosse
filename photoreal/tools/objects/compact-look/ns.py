"""A neutron star and everything that glows round it, along bent rays. Length unit: the stellar radius R. Spin axis +z.

EXACT: photon paths outside a non-spinning mass (x'' = -3 M h^2 x / r^5 gives the exact orbit), surface emission angle,
redshift, rotation Doppler factor and aberration. APPROXIMATE: every pattern (field, caps, flame, discs, plasma), the
round shape, one common light-travel time for the surface (each ray's own delay is used for spin phase).
"""
import numpy as np
from common import *

R_KM, MASS = 12.0, 1.4
NAMES = ('M t spin tilt Tp Tq kq small nseed '            # mass (GM/c2/R), time s, spin Hz, magnetic tilt, pole T, floor ratio, quadrupole, small field
         'sky  j_open Rlc strands j_closed '              # sky gain, open-line light, light cylinder, strand contrast, closed-zone light
         'fl_on fl_ang fl_lon fl_lat fl_T fl_cool fl_T0 fl_vort '   # flame: front angle, ignition point, peak T, decay
         'd_on rin rout hr Td dseed tex '                  # disc
         'fun_on fun_w fun_a fun_e '                       # funnel streams from the disc edge
         'env_on env_r env_T env_n '                       # swollen photosphere
         'fb_on fb_L fb_phi fb_w fb_T '                    # trapped fireball
         'crack crack_T orbr light_c ld xr_scat').split()
IX = {n: i for i, n in enumerate(NAMES)}


def params(**k):
    p = np.zeros(len(NAMES)); d = dict(M=1.4766 * MASS / R_KM, spin=0., tilt=.6, Tp=1.1e6, Tq=.45, kq=.5, small=.8, nseed=3, sky=1., strands=1., Rlc=130.,
                                       hr=.04, tex=.55, env_n=2., fb_w=.7, light_c=2.99792458e5 / R_KM, ld=1., rin=1e3, rout=1e3, dseed=11)
    d.update(k)
    for n, v in d.items(): p[IX[n]] = v
    return p


for _n in NAMES: globals()['I_' + _n] = IX[_n]


# ---- crust temperature ------------------------------------------------------------------------------------------------
@jit
def small_field(x, y, z, s, octaves):
    """Many buried poles as octaves of noise: radial field and the size of its along-surface partner. For a potential
    field of degree l the two are psi (l+1) and the surface gradient of psi, so each octave gives both (APPROXIMATE)."""
    f = 2.6; a = 1.; br = 0.; tx = 0.; ty = 0.; tz = 0.; e = .12
    for o in range(octaves):
        n0 = noise(x * f, y * f, z * f, s + 31 * o); gx = (noise(x * f + e, y * f, z * f, s + 31 * o) - n0) / e; gy = (noise(x * f, y * f + e, z * f, s + 31 * o) - n0) / e; gz = (noise(x * f, y * f, z * f + e, s + 31 * o) - n0) / e
        br += a * n0; tx -= a * .55 * gx; ty -= a * .55 * gy; tz -= a * .55 * gz; f *= 2.05; a *= .52
    d = tx * x + ty * y + tz * z
    return br, tx - d * x, ty - d * y, tz - d * z


@jit
def crust(x, y, z, P, caps, octv):
    """Local temperature at a unit vector in the body frame."""
    st = np.sin(P[I_tilt]); ct = np.cos(P[I_tilt]); s = int(P[I_nseed]); m = st * x + ct * z
    bx = 1.5 * m * x - .5 * st; by = 1.5 * m * y; bz = 1.5 * m * z - .5 * ct          # dipole, 1 at the pole
    q = .6 * x - .64 * y + .48 * z; k = P[I_kq]; br = k * (1.5 * q * q - .5); bt = -k * q  # one quadrupole on its own axis
    bx += br * x + bt * (.6 - q * x); by += br * y + bt * (-.64 - q * y); bz += br * z + bt * (.48 - q * z)
    n, tx, ty, tz = small_field(x, y, z, 700 + s, octv); a = P[I_small]
    bx += a * (n * x + tx); by += a * (n * y + ty); bz += a * (n * z + tz)
    r = bx * x + by * y + bz * z; b2 = bx * bx + by * by + bz * bz; c2 = r * r / max(b2, 1e-9); fl = P[I_Tq]**4
    t4 = P[I_Tp]**4 * (fl + (1 - fl) * c2) * min(b2 + .12, 2.2)**.35
    for i in range(caps.shape[0]):
        c = caps[i]; cs = x * c[0] + y * c[1] + z * c[2]
        if cs < .2: continue
        u = x * c[3] + y * c[4] + z * c[5]; ex = c[1] * c[5] - c[2] * c[4]; ey = c[2] * c[3] - c[0] * c[5]; ez = c[0] * c[4] - c[1] * c[3]; v = x * ex + y * ey + z * ez
        w = np.arccos(min(cs, 1.)) / max(np.sqrt(u * u + v * v), 1e-9); u *= w; v *= w      # angles from the cap centre
        rag = c[10] * (.35 * n + .25 * fbm(x * 9, y * 9, z * 9, 900 + s + i, 4, .5)); d = np.sqrt((u * c[11])**2 + v * v) - c[6] * (1 + rag)
        inn = np.sqrt((u - c[7])**2 + v * v) - c[8] * (1 + rag) if c[8] > 0 else 1.
        e = .16 * c[6]; g = (1 - smooth(-e, .7 * e, d)) * (smooth(-.6 * e, .9 * e, inn) if c[8] > 0 else 1.)
        if g > 0:                                                                            # heat arrives along bundles of field lines
            thr = np.exp(c[12] * fbm(u * 26 / c[6] * .16, v * 26 / c[6] * .16, 3. + i, 950 + s, 5, .62)); t4 += g * c[9]**4 * thr * (1 - .45 * min(max(-d / c[6], 0.), 1.))
    if P[I_crack] > 0:
        w = ridge(x * 5 + .3 * n, y * 5, z * 5, 970 + s, 4, .5); reg = smooth(.05, 1.3, noise(x * 1.7, y * 1.7, z * 1.7, 961 + s) + .5); t4 += P[I_crack] * P[I_crack_T]**4 * w**5 * reg
    return t4**.25


@jit
def flame(x, y, z, P, t0):
    """Burst surface: a deflagration front spreading from an ignition point over a spinning ocean of fuel.
    Width and eddies of about one Rossby radius (0.1 R at 300 Hz); ash behind the front cools and is combed into zonal bands."""
    a = P[I_fl_lon]; b = P[I_fl_lat]; ix = np.cos(b) * np.cos(a); iy = np.cos(b) * np.sin(a); iz = np.sin(b); c = x * ix + y * iy + z * iz; d = np.arccos(min(max(c, -1.), 1.))
    v = P[I_fl_vort]
    # eddies: position displaced twice, stronger away from the equator where the Coriolis force acts
    cor = .25 + .75 * abs(z); wx = noise(x * 5, y * 5, z * 5 + .1 * P[I_t], 41) * .10 * v * cor; wy = noise(x * 5 + 7, y * 5, z * 5 + .1 * P[I_t], 42) * .10 * v * cor; wz = noise(x * 5, y * 5 + 7, z * 5, 43) * .05 * v
    X = x + wx; Y = y + wy; Z = z + wz; X += .035 * v * noise(X * 14, Y * 14, Z * 14, 44); Y += .035 * v * noise(X * 14 + 5, Y * 14, Z * 14, 45); Z += .025 * v * noise(X * 14, Y * 14 + 5, Z * 14, 46)
    edge = .11 * fbm(X * 3.2, Y * 3.2, Z * 3.2, 47, 5, .6) + .05 * fbm(X * 13, Y * 13, Z * 13, 48, 4, .6); s = P[I_fl_ang] - d + edge          # > 0 where burnt
    if s < -.25: return t0
    tex = fbm(X * 9, Y * 9, Z * 22, 49, 6, .62); fil = ridge(X * 7, Y * 7, Z * 13, 50, 4, .6)
    head = np.exp(-max(s, 0.) / .10) * (.75 + .9 * fil); cool = (1 + max(s, 0.) * P[I_fl_cool])**-.32
    t = P[I_fl_T] * (cool * (1 + .11 * tex) + .22 * head); w = smooth(-.035, .02, s + .03 * tex); pre = np.exp(min(s, 0.) / .05) * .25
    return (t0**4 * (1 - w) + (t * (w + pre * (1 - w)))**4)**.25


# ---- turbulence that shears but never winds up ------------------------------------------------------------------------
@jit
def shear(x, y, z, r, om, t, f, octv, gain, seed, life):
    """Noise carried by a differentially turning flow, unit variance, at any t with no history. Rings of 0.35 in ln r and
    two overlapping lifetimes each; weights sin and cos keep the variance constant. `om` is the angular speed at r = 1."""
    w = .35; q = np.log(r) / w; i = np.floor(q); fr = q - i; out = 0.
    for a in range(2):
        ring = i + a; wr = np.cos(fr * np.pi / 2) if a == 0 else np.sin(fr * np.pi / 2)
        if wr < .02: continue
        rc = np.exp(ring * w); T = life * 2 * np.pi / (om * rc**-1.5); ph0 = rnd(int(ring), 5, 7, seed)
        for m in range(2):
            u = t / T + ph0 + .5 * m; k = np.floor(u); u -= k; wt = np.sin(np.pi * u)
            if wt < .02: continue
            sd = seed + int(hash3(int(ring), int(k), m, seed) & np.uint32(0xffff)); an = -om * (r**-1.5) * (u + .35) * T + 6.283 * rnd(int(ring), int(k), m + 9, seed)
            c = np.cos(an); s = np.sin(an); X = (c * x - s * y) / rc; Y = (s * x + c * y) / rc; out += wr * wt * fbm(X * f, Y * f, z, sd, octv, gain)
    return out


# ---- media ------------------------------------------------------------------------------------------------------------
@inl
def dop(M, r, px, py, pz, kx, ky, kz, vx, vy, vz):
    """Frequency ratio seen far away for matter with local velocity v (units of c); k is the unit direction toward us."""
    b2 = min(vx * vx + vy * vy + vz * vz, .98); return np.sqrt(max(1 - 2 * M / r, 1e-4)) * np.sqrt(1 - b2) / (1 - (vx * kx + vy * ky + vz * kz))


@jit
def media(x, y, z, r, kx, ky, kz, ds, P, tab, out):
    """Adds to out[0:3] light, returns opacity-weighted source: (alpha, S0, S1, S2, j0, j1, j2)."""
    al = 0.; s0 = 0.; s1 = 0.; s2 = 0.; j0 = 0.; j1 = 0.; j2 = 0.; M = P[I_M]; t = P[I_t]; rc = np.sqrt(x * x + y * y)
    a = 2 * np.pi * ((P[I_spin] * t) % 1.0); ca = np.cos(a); sa = np.sin(a); bx = ca * x + sa * y; by = -sa * x + ca * y   # body frame
    st = np.sin(P[I_tilt]); ct = np.cos(P[I_tilt]); mz = st * bx + ct * z; mx = ct * bx - st * z; my = by                      # magnetic frame
    mu = mz / r; s2m = max(1 - mu * mu, 1e-6); L = r / s2m; phm = np.arctan2(my, mx)
    if P[I_d_on] > 0 and rc > .8 * P[I_rin] and rc < 1.3 * P[I_rout]:
        ro = P[I_rout]; ri = P[I_rin]; om = np.sqrt(M) * P[I_light_c]; H = P[I_hr] * rc * (rc / ro)**.125
        if abs(z) < 4.5 * H:
            f = 2.3; tx = shear(x, y, z / H * .55, rc, om, t, f, 6, .62, int(P[I_dseed]), .45); edge = smooth(ri * (.93 + .05 * tx), ri * (1.10 + .05 * tx), rc) * (1 - smooth(.72 * ro, 1.1 * ro, rc * (1 - .06 * tx)))
            zz = z / (H * (1 + .16 * tx)); rho = np.exp(-.5 * zz * zz) * np.exp(P[I_tex] * 1.2 * tx) * edge
            if rho > 1e-5:
                a_ = 30. / H * rho; v = np.sqrt(M / rc) / np.sqrt(max(1 - 2 * M / rc, .05)); g = dop(M, r, x, y, z, kx, ky, kz, -v * y / rc, v * x / rc, 0.)
                T = P[I_Td] * (rc / ri)**-.75 * max(1 - .97 * np.sqrt(ri / max(rc, ri * 1.0001)), .02)**.25 * 1.55 * (1 + P[I_tex] * .22 * tx) * (.72 + .28 * np.exp(-.5 * zz * zz * .3))
                q0, q1, q2 = light(tab, g * T); al += a_; s0 += a_ * q0; s1 += a_ * q1; s2 += a_ * q2
    if P[I_fun_on] > 0 and r < P[I_rin] * 1.15:
        ri = P[I_rin]; side = 1. if mu > 0 else -1.; c = np.cos(phm) * side       # each pole is fed from the side where its field leans to the disc
        lane = .5 + .5 * c; n = fbm(np.cos(phm) * 2.6, np.sin(phm) * 2.6, 1.1 * np.log(r) + 14 * t * P[I_light_c] * 0., 61 + int(side), 5, .62)
        n2 = fbm(np.cos(phm) * 11, np.sin(phm) * 11, L * 3 / ri * 2, 67 + int(side), 4, .65)
        wd = P[I_fun_w] * (1 + .25 * n); d = (L / ri - 1.0 - .05 * n) / wd; g_ = np.exp(-d * d) * smooth(.30, .95, lane + .16 * n)
        if g_ > 1e-3 and rc > .1:
            v = min(np.sqrt(2 * M * max(1 / r - 1 / ri, .002)), .8); rho = (ri / r)**3 / (v / .1 + .15) * .06 * g_ * np.exp(.75 * n + .75 * n2)
            # direction of fall along the line, in the magnetic frame, then back to space
            cb = np.sqrt(1 + 3 * mu * mu); er = -2 * abs(mu) / cb; et = np.sqrt(s2m) / cb * (-1.); sq = np.sqrt(s2m)
            ux = mx / r / sq if sq > 0 else 0.; uy = my / r / sq if sq > 0 else 0.; th = -et * side                 # unit rho-hat; colatitude part
            vmx = er * mx / r + th * (mu * ux) * -1; vmy = er * my / r + th * (mu * uy) * -1; vmz = er * mu + th * sq
            vbx = ct * vmx + st * vmz; vz = -st * vmx + ct * vmz; vx = ca * vbx - sa * vmy; vy = sa * vbx + ca * vmy
            g = dop(M, r, x, y, z, kx, ky, kz, v * vx, v * vy, v * vz); a_ = P[I_fun_a] * rho
            T = P[I_fun_e] * (1 / r)**.55 * (1 + .10 * n2); q0, q1, q2 = light(tab, g * T); al += a_; s0 += a_ * q0; s1 += a_ * q1; s2 += a_ * q2
    if P[I_env_on] > 0:
        re = P[I_env_r]; ph = a * .15; n = fbm(x / r * 2.4, y / r * 2.4, z / r * 2.4 + 1.6 * np.log(r) - 3. * t, 81, 6, .6); n2 = ridge(x / r * 3.4, y / r * 3.4, z / r * 3.4 + 1.1 * np.log(r) - 2. * t, 87, 5, .6)
        rho = (r / re)**-6 if r < re else (r / re)**-4
        rho *= np.exp(.75 * n + 1.2 * (n2 - .35)); a_ = 2.2 / re * min(rho, 300.); T = P[I_env_T] * (r / re)**-.62 * (1 + .05 * n); v = .04 * min(r / re, 2.); q0, q1, q2 = light(tab, dop(M, r, x, y, z, kx, ky, kz, v * x / r, v * y / r, v * z / r) * T)
        al += a_; s0 += a_ * q0; s1 += a_ * q1; s2 += a_ * q2
    if P[I_fb_on] > 0 and r < P[I_fb_L] * 1.6:
        dp = phm - P[I_fb_phi]; dp -= 6.2831853 * np.floor(dp / 6.2831853 + .5); fx = np.cos(phm); fy = np.sin(phm); sl = mu * 1.2
        n = fbm(fx * 5 + .4 * L, fy * 5, L * 2.2 + 9 * t, 91, 5, .6); n2 = fbm(fx * 17, fy * 17, L * 7, 93, 5, .66)
        body = 1 - L / P[I_fb_L] * (1 + .10 * n + .05 * n2) - (dp / P[I_fb_w])**4 * .8; q = body / .05
        if q > -6:
            f = 1 / (1 + np.exp(-3 * q)); a_ = 26. * f; T = P[I_fb_T] * (1 + .11 * n + .13 * n2) * (1 + .5 * min(max(body, 0.), .5)) * (.72 + .42 * (1 / r)**1.5); g = np.sqrt(1 - 2 * M / r)
            q0, q1, q2 = light(tab, g * T); al += a_; s0 += a_ * q0; s1 += a_ * q1; s2 += a_ * q2
            hal = np.exp(-max(-body, 0.) / .22) * (1 - f) * np.exp(.9 * n2) * .10; al += hal * .2; j0 += hal * q0; j1 += hal * q1; j2 += hal * q2   # pairs leaking off, scattering the same light
    if P[I_j_closed] > 0 or P[I_j_open] > 0:
        fx = np.cos(phm); fy = np.sin(phm); sg = 1. if mu > 0 else -1.
        if P[I_j_closed] > 0 and L < P[I_Rlc]:
            u = np.log(L); n = fbm(fx * 6, fy * 6, u * 7, 21, 5, .7); e = P[I_j_closed] * r**-3.2 * np.exp(P[I_strands] * n - .5 * P[I_strands]**2) * smooth(1.02, 1.5, L); j0 += .9 * e; j1 += 1.0 * e; j2 += 1.35 * e
        if P[I_j_open] > 0:
            cap = np.sqrt(s2m) / np.sqrt(r / P[I_Rlc]); n = fbm(fx * 5, fy * 5, 3.3 + cap * 3, 22 + int(sg), 5, .7)      # 0 on the axis, 1 on the last open line
            if cap < 1.3: e = P[I_j_open] * r**-2.6 * np.exp(-((cap - .9 - .05 * n) / .11)**2) * np.exp(1.1 * n) * (1.3 if sg > 0 else 1.); j0 += .7 * e; j1 += .9 * e; j2 += 1.6 * e
    return al, s0, s1, s2, j0, j1, j2


# ---- the tracer -------------------------------------------------------------------------------------------------------
@inl
def acc(x, y, z, k):
    r2 = x * x + y * y + z * z; q = k / (r2 * r2 * np.sqrt(r2)); return x * q, y * q, z * q


@jit
def _row(iy, img, see, cam, w, h, spp, P, caps, tab, gal, rmed, octv, skydiff):
    M = P[I_M]; sky = np.zeros(3); dum = np.zeros(3)
    for ix in range(w):
        for sp in range(spp * spp):
            jx = (sp % spp + rnd(ix, iy, sp, 1)) / spp; jy = (sp // spp + rnd(ix, iy, sp, 2)) / spp
            a = (ix + jx - w / 2) * cam[12]; b = (h / 2 - iy - jy) * cam[12]; dx = cam[3] + a * cam[6] + b * cam[9]; dy = cam[4] + a * cam[7] + b * cam[10]; dz = cam[5] + a * cam[8] + b * cam[11]
            n = 1 / np.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n; x = cam[0]; y = cam[1]; z = cam[2]; r = np.sqrt(x * x + y * y + z * z); x0 = x; y0 = y; z0 = z
            q = np.sqrt(1 - 2 * M / r); rd = (x * dx + y * dy + z * dz) / r; vx = rd * x / r + (dx - rd * x / r) / q; vy = rd * y / r + (dy - rd * y / r) / q; vz = rd * z / r + (dz - rd * z / r) / q
            hx = y * vz - z * vy; hy = z * vx - x * vz; hz = x * vy - y * vx; b2 = hx * hx + hy * hy + hz * hz; K = -3 * M * b2; tr = 1.; c0 = 0.; c1 = 0.; c2 = 0.; hit = False; dt = 0.; jit_ = rnd(ix, iy, sp, 3); q0 = 1 / np.sqrt(1 - 2 * M / r)
            for step in range(900):
                rv = (x * vx + y * vy + z * vz) / r
                if r > rmed and rv > 0 and r > 12: break
                H = .12 * r if r > 1.6 else .06 + .1 * (r - 1)
                if r > rmed: H = max(min(H * 2, r - rmed * .995), .02) if rv < 0 else H * 2
                else:
                    H = min(H, .055 * r)
                    if P[I_d_on] > 0:
                        rc = np.sqrt(x * x + y * y); Hd = P[I_hr] * max(rc, P[I_rin] * .8); far = abs(z) - 3.6 * Hd
                        if rc > .7 * P[I_rin] - .2 and rc < 1.35 * P[I_rout]: H = min(H, .30 * Hd / (abs(vz) + .12)) if far < 0 else min(H, max(far / (abs(vz) + .02) * .8, .25 * Hd))
                    if P[I_fb_on] > 0 and r < P[I_fb_L] * 1.5: H = min(H, .022)
                    if P[I_fun_on] > 0 and r < 1.2 * P[I_rin]: H = min(H, .035 * r)
                if step == 0: H *= jit_
                a1x, a1y, a1z = acc(x, y, z, K); mx = x + .5 * H * vx; my = y + .5 * H * vy; mz = z + .5 * H * vz                  # classical RK4 for x'' = f(x)
                a2x, a2y, a2z = acc(mx, my, mz, K); a3x, a3y, a3z = acc(mx + .25 * H * H * a1x, my + .25 * H * H * a1y, mz + .25 * H * H * a1z, K)
                a4x, a4y, a4z = acc(x + H * vx + .5 * H * H * a2x, y + H * vy + .5 * H * H * a2y, z + H * vz + .5 * H * H * a2z, K)
                nx = x + H * vx + H * H / 6 * (a1x + a2x + a3x); ny = y + H * vy + H * H / 6 * (a1y + a2y + a3y); nz = z + H * vz + H * H / 6 * (a1z + a2z + a3z)
                ux = vx + H / 6 * (a1x + 2 * a2x + 2 * a3x + a4x); uy = vy + H / 6 * (a1y + 2 * a2y + 2 * a3y + a4y); uz = vz + H / 6 * (a1z + 2 * a2z + 2 * a3z + a4z)
                rn = np.sqrt(nx * nx + ny * ny + nz * nz); fr = 1.
                if rn < 1:                                                                                             # crossing on the cubic
                    lo = 0.; hi = 1.
                    for _ in range(22):
                        m = .5 * (lo + hi); m2 = m * m; m3 = m2 * m; A = 2 * m3 - 3 * m2 + 1; B = (m3 - 2 * m2 + m) * H; C_ = 1 - A; D = (m3 - m2) * H
                        X = A * x + B * vx + C_ * nx + D * ux; Y = A * y + B * vy + C_ * ny + D * uy; Z = A * z + B * vz + C_ * nz + D * uz
                        if X * X + Y * Y + Z * Z < 1: hi = m
                        else: lo = m
                    fr = hi; nx = X; ny = Y; nz = Z; hit = True; rn = 1.
                if min(r, rn) < rmed:
                    px = .5 * (x + nx); py = .5 * (y + ny); pz = .5 * (z + nz); pr = max(np.sqrt(px * px + py * py + pz * pz), 1.0001); sp_ = 1 / np.sqrt(vx * vx + vy * vy + vz * vz); ds = H * fr
                    al, s0, s1, s2, j0, j1, j2 = media(px, py, pz, pr, -vx * sp_, -vy * sp_, -vz * sp_, ds, P, tab, dum)
                    if al > 0:
                        e = np.exp(-min(al * ds, 60.)); f = tr * (1 - e) / al; c0 += f * s0; c1 += f * s1; c2 += f * s2; tr *= e
                    c0 += tr * j0 * ds; c1 += tr * j1 * ds; c2 += tr * j2 * ds
                    if tr < .002: break
                dt += H * fr; x = nx; y = ny; z = nz; vx = ux; vy = uy; vz = uz; r = rn
                if hit: break
            if hit and tr > .002:
                rd = -(x * vx + y * vy + z * vz); ca = min(max(rd, 0.), 1.); q = np.sqrt(1 - 2 * M)          # cos of emission angle, static frame
                kx = -vx * 1. ; tx = -vx - ca * x; ty = -vy - ca * y; tz = -vz - ca * z; kx = ca * x + q * tx; ky = ca * y + q * ty; kz = ca * z + q * tz
                be = 2 * np.pi * P[I_spin] / P[I_light_c] / q; g = 1 / np.sqrt(1 - be * be * (x * x + y * y)); D = 1 / (g * (1 - be * (-y * kx + x * ky))); mu = min(ca * D, 1.)
                an = -2 * np.pi * ((P[I_spin] * (P[I_t] - (dt - np.sqrt(x0 * x0 + y0 * y0 + z0 * z0) + 1) / P[I_light_c])) % 1.0); co = np.cos(an); si = np.sin(an); X = co * x - si * y; Y = si * x + co * y
                T = crust(X, Y, z, P, caps, octv)
                if P[I_fl_on] > 0: T = flame(X, Y, z, P, T)
                l0, l1, l2 = light(tab, T * D * q); ld = 1 + P[I_ld] * (.42822 + .92236 * mu - .085751 * mu * mu - 1); c0 += tr * ld * l0; c1 += tr * ld * l1; c2 += tr * ld * l2
            elif tr > .002:
                k3 = 0.
                if skydiff > 0:
                    for _ in range(40):                                                                                   # the bend still to come
                        r = np.sqrt(x * x + y * y + z * z)
                        if r > 400: break
                        H = .25 * r; ax, ay, az = acc(x + .5 * H * vx, y + .5 * H * vy, z + .5 * H * vz, K); x += H * vx + .5 * H * H * ax; y += H * vy + .5 * H * H * ay; z += H * vz + .5 * H * H * az; vx += H * ax; vy += H * ay; vz += H * az
                    n = 1 / np.sqrt(vx * vx + vy * vy + vz * vz); milky(vx * n, vy * n, vz * n, gal, sky); f = tr * skydiff * P[I_sky]; c0 += f * sky[0]; c1 += f * sky[1]; c2 += f * sky[2]
                see[iy, ix] += tr / (spp * spp)
            img[iy, ix, 0] += c0 / (spp * spp); img[iy, ix, 1] += c1 / (spp * spp); img[iy, ix, 2] += c2 / (spp * spp)


@par
def trace(cam, w, h, spp, P, caps, tab, gal, rmed, octv, skydiff):
    img = np.zeros((h, w, 3)); see = np.zeros((h, w))
    for iy in prange(h): _row(iy, img, see, cam, w, h, spp, P, caps, tab, gal, rmed, octv, skydiff)
    return img, see


def lens_images(M, r0, n=3000):
    """Direct and far-side images of the sky for a camera at r0: list of (theta(beta), side, gain(beta))."""
    from scipy.integrate import solve_ivp
    al = np.concatenate([np.linspace(1e-4, .6, n // 2, endpoint=False), np.linspace(.6, 2.6, n // 2)]); sw = np.full(al.size, np.nan)
    q = np.sqrt(1 - 2 * M / r0)
    # outgoing direction angle for each viewing angle: integrate the plane orbit u'' = 3 M u^2 - u, vectorised RK4 in small steps of path
    x = np.full(al.size, -r0); y = np.zeros(al.size); vx = np.cos(al); vy = np.sin(al) / q; K = -3 * M * (x * vy - y * vx)**2; dead = np.zeros(al.size, bool)
    f = lambda x, y: (K * x * (x * x + y * y)**-2.5, K * y * (x * x + y * y)**-2.5)
    for _ in range(700):
        r = np.hypot(x, y); H = np.where(r > 4e3, 0, np.minimum(.05 * r, 1e9)); dead |= r < 1; a, b = f(x, y); c, d = f(x + .5 * H * vx, y + .5 * H * vy); g, h = f(x + .5 * H * vx + .25 * H * H * a, y + .5 * H * vy + .25 * H * H * b); p, s = f(x + H * vx + .5 * H * H * c, y + H * vy + .5 * H * H * d)
        x, y, vx, vy = x + H * vx + H * H / 6 * (a + c + g), y + H * vy + H * H / 6 * (b + d + h), vx + H / 6 * (a + 2 * c + 2 * g + p), vy + H / 6 * (b + 2 * d + 2 * h + s)
    ga = np.where(dead, np.nan, np.unwrap(np.arctan2(vy, vx))); ok = np.isfinite(ga); al, ga = al[ok], ga[ok]; dg = np.gradient(ga, al); out = []
    for sg in (1, -1):
        m = ga * sg > 1e-5
        if m.sum() < 5: continue
        o = np.argsort(ga[m] * sg); G, A, D = (ga[m] * sg)[o], al[m][o], np.abs(dg[m][o])
        out.append((lambda b, G=G, A=A: np.interp(b, G, A, left=np.nan, right=np.nan), sg, lambda b, G=G, A=A, D=D: np.sin(np.interp(b, G, A)) / np.maximum(np.sin(b), 1e-5) / np.maximum(np.interp(b, G, D), 1e-5)))
    return out


def cap(colat, lon, radius, T, toward=0., shift=0., inner=0., ragged=.25, squash=1., threads=.55):
    """A hot region: oval if inner = 0, a crescent if a second circle of radius `inner`, moved by `shift`, is cut out."""
    a = np.array([np.sin(colat) * np.cos(lon), np.sin(colat) * np.sin(lon), np.cos(colat)]); e = np.array([-np.sin(lon), np.cos(lon), 0]); n = np.cross(a, e); b = np.cos(toward) * e + np.sin(toward) * n
    return np.concatenate([a, b, [radius, shift, inner, T, ragged, squash, threads]])


def render(cam, P, caps=(), tab=None, spp=2, rmed=0., octv=6, sky=None, skydiff=1.):
    """Linear picture. The sky (stars as points, diffuse band) is lensed by the same mass."""
    c = np.array(caps, float).reshape(-1, 13); img, see = trace(cam.pack(), cam.w, cam.h, spp, P, c, tab, GAL, float(rmed), octv, skydiff if sky is not None else 0.)
    if sky is not None: img = img + sky.project(cam, lens_images(P[I_M], np.linalg.norm(cam.eye))) / cam.pix**2 * see[..., None] * P[I_sky]
    return img
