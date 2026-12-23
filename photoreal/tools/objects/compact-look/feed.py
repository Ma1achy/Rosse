"""A feeding binary marched as one medium: disc, rim bulge, spray, gas stream, wind, and a Roche-shaped companion.

Frame: turns with the orbit, separation 1, accretor at the origin, donor at (1, 0, 0), gas and orbit counter-clockwise.
EXACT: Roche shape, ballistic stream path, transfer along each ray for the given gas, mean disc flux (tested).
APPROXIMATE: grey opacity, vertical profile, spiral shocks, bulge, wind, one scattering, no bent rays (under a pixel here).
"""
from common import *
import binary as B

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stars-close'))

NAMES = ('q t rd hr tau tex shock bulge phi_i r_i spot_T spray warp warp_ph wind wL0 wL1 wL2 '
         'st_w st_tau st_T over rin seed rwd Twd pot0 xl1 lit t2').split()
IX = {n: i for i, n in enumerate(NAMES)}
for _n in NAMES: globals()['K_' + _n] = IX[_n]
NR = 256


@inl
def pot(x, y, z, q):
    m2 = q / (1 + q); r1 = np.sqrt(x * x + y * y + z * z); r2 = np.sqrt((x - 1)**2 + y * y + z * z); return -(1 - m2) / r1 - m2 / r2 - .5 * ((x - m2)**2 + y * y)


@inl
def grad(x, y, z, q):
    m2 = q / (1 + q); a = (1 - m2) / (x * x + y * y + z * z)**1.5; b = m2 / ((x - 1)**2 + y * y + z * z)**1.5; return a * x + b * (x - 1) - (x - m2), (a + b - 1) * y, (a + b) * z


@jit
def donor_hit(ox, oy, oz, dx, dy, dz, P):
    R = 1.02 * (1 - P[K_xl1]); cx = ox - 1; b = cx * dx + oy * dy + oz * dz; D = b * b - (cx * cx + oy * oy + oz * oz) + R * R
    if D <= 0: return 1e9
    s = np.sqrt(D); t0 = max(-b - s, 0.); t1 = -b + s; q = P[K_q]; n = 48; lo = t0
    if t1 <= 0: return 1e9
    for k in range(1, n + 1):
        t = t0 + (t1 - t0) * k / n; x = ox + t * dx
        if x > P[K_xl1] and pot(x, oy + t * dy, oz + t * dz, q) < P[K_pot0]:
            hi = t
            for _ in range(20):
                m = .5 * (lo + hi); x = ox + m * dx
                if x > P[K_xl1] and pot(x, oy + m * dy, oz + m * dz, q) < P[K_pot0]: hi = m
                else: lo = m
            return hi
        lo = t
    return 1e9


@inl
def wrap(a): return a - 6.283185307 * np.floor(a / 6.283185307 + .5)


@jit
def disc_shape(r, ph, P):
    """Mid-plane height, scale height and shock strength at (r, azimuth)."""
    rd = P[K_rd]; x = r / rd; H = P[K_hr] * r * x**.25
    # two trailing arms: a sharp front that the gas runs into, then a slow fall-off
    a = 2 * (ph - .9 + 3.1 * np.log(x) + .12 * noise(np.cos(ph) * 1.7, np.sin(ph) * 1.7, r * 6, 301)); u = a / 6.283185307; u -= np.floor(u); sh = P[K_shock] * smooth(.12, .8, x) * (np.exp(-u / .16) * smooth(0., .035, u) + .12 * np.exp(-(1 - u) / .03))
    d = wrap(ph - P[K_phi_i]); d2 = d if d > 0 else d * 6.; g = P[K_bulge] * np.exp(-d2 * np.sign(d2) / 1.15) * smooth(.62, .97, x)
    m = P[K_bulge] * .35 * np.exp(-(wrap(d - 3.3) / .7)**2) * smooth(.7, 1., x)                               # the second, weaker bulge half an orbit on
    z0 = r * P[K_warp] * x**1.5 * np.sin(ph - P[K_warp_ph])
    return z0, H * (1 + .45 * sh + g + m) * np.sqrt(max(1 - smooth(.74, 1.17, x), .03)), sh, d


@jit
def gas(x, y, z, P, Tr, path, tab, ct, st_, fine):
    """Opacity (per separation) and source colour, plus once-scattered light."""
    r = np.sqrt(x * x + y * y); rd = P[K_rd]; al = 0.; s0 = 0.; s1 = 0.; s2 = 0.; j0 = 0.; j1 = 0.; j2 = 0.; ph = np.arctan2(y, x)
    if r < 1.3 * rd:
        rr = max(r, .004); z0, H, sh, dph = disc_shape(rr, ph, P); H = max(H, .0006); zz = (z - z0) / H
        if abs(zz) < 5.5:
            xi = ct * x - st_ * y; yi = st_ * x + ct * y; tx = shear(xi, yi, zz * .22, rr, 1 / np.sqrt(1 + P[K_q]), P[K_t], 2.6, 6 if fine else 3, .60, 400 + int(P[K_seed]), .42) if rr > .006 else 0.
            hs = np.exp(-(dph / .30)**2 * (6. if dph < 0 else .5) - ((r - P[K_r_i]) / (.10 * rd))**2)
            lump = fbm(x / rd * 9, y / rd * 9, z / rd * 16 + 3 * P[K_t], 420, 5, .62) if (r > .72 * rd and fine) else 0.
            zz /= 1 + P[K_tex] * .15 * tx + (.03 + .25 * hs) * lump * smooth(.7, 1., r / rd); edge = 1 - smooth(.76, 1.16, r / rd * (1 - .035 * tx - .018 * lump) - .10 * hs); inner = smooth(.8, 1.15, r / P[K_rin]) if P[K_rin] > .004 else 1.
            rho = np.exp(-.5 * zz * zz) * edge * inner * np.exp(P[K_tex] * .8 * tx + .15 * lump * smooth(.75, 1., r / rd))
            if rho > 1e-7:
                f = np.log(max(rr / rd, 1e-4)) * (-(NR - 1) / 9.2103); i = min(max(int(f), 0), NR - 2); f -= i; tau = P[K_tau] * min((rr / rd)**-.75, 12.); a = 2 * tau / (2.5066 * H) * rho
                te = Tr[i] * (1 - f) + Tr[i + 1] * f; e = np.exp(-.5 * zz * zz); az = abs(zz); up = tau * edge * e / (az * .7 + np.sqrt(.12 * zz * zz + .64)) * .8     # depth of gas above this height
                T = te * (.75 * (min(up, 2.2) + .6667))**.25 * (1 + P[K_tex] * .17 * tx + .20 * sh)
                if P[K_lit] > 0 and rr > .012:          # relief: slopes that face the centre catch more of its light
                    f = .955; tb = shear(xi * f, yi * f, zz * .22, rr * f, 1 / np.sqrt(1 + P[K_q]), P[K_t], 2.6, 4, .60, 400 + int(P[K_seed]), .42); z1, H1, sh1, d1 = disc_shape(rr * .955, ph, P); rel = 1.1 * (tx - tb) + 7. * min(max(H / H1 - 1 - .057, -.10), .12); away = 1 - .955 * smooth(.66, .93, r / rd); T *= max(min(max(1 + P[K_lit] * rel * away, .10), 1.9) * (1 - P[K_lit] * (1 - away)), .035)**.25   # past its thickest ring the disc faces outward: no direct light
                T = (T**4 + (P[K_spot_T] * (1 + .10 * lump) * np.sqrt(hs))**4 * smooth(.5, .9, r / rd))**.25
                q0, q1, q2 = light(tab, T); al += a; s0 += a * q0; s1 += a * q1; s2 += a * q2
    # spray thrown up where the stream lands, and gas that flows over the rim
    if P[K_spray] > 0:
        dp = wrap(ph - P[K_phi_i]) - .05; hz = rd * (.045 + .09 * smooth(-.05, .5, dp) * np.exp(-max(dp, 0.) / .6)); d2 = (dp / (.55 if dp > 0 else .10))**2 + ((r - P[K_r_i] * (1 - .10 * max(dp, 0.))) / (.085 * rd))**2 + (z / hz)**2
        if d2 < 9:
            n = fbm(dp * 5 - 9 * P[K_t], r / rd * 17, z / rd * 15 - dp * 2.2, 431, 5, .62); a = P[K_spray] * np.exp(-.9 * d2 + 1.0 * n); T = P[K_spot_T] * (.74 + .07 * n) * np.exp(-.16 * d2); q0, q1, q2 = light(tab, T); al += a; s0 += a * q0; s1 += a * q1; s2 += a * q2
    # the stream: strands and knots are a function of (flight time - t), so they move without any history
    if x > -.25 and y > -.35 and abs(z) < .16:
        best = 1e9; k = 0; n = path.shape[0]
        for i in range(0, n, 6):
            d = (x - path[i, 0])**2 + (y - path[i, 1])**2
            if d < best: best = d; k = i
        for i in range(max(k - 5, 0), min(k + 6, n)):
            d = (x - path[i, 0])**2 + (y - path[i, 1])**2
            if d < best: best = d; k = i
        vx = path[k, 2]; vy = path[k, 3]; v = np.sqrt(vx * vx + vy * vy) + 1e-6; side = ((x - path[k, 0]) * -vy + (y - path[k, 1]) * vx) / v; along = ((x - path[k, 0]) * vx + (y - path[k, 1]) * vy) / v
        w = P[K_st_w] * (path[k, 5] + (path[min(k + 1, n - 1), 5] - path[max(k - 1, 0), 5]) * .5 * along / .003 * 0.); tf = path[k, 4] + along / max(v, .25) - P[K_t]
        if best < 20 * w * w and abs(along) < w and k > 0:
            n1 = fbm(tf * 5., side / w * .5, z / w * .5, 441, 5, .62); n2 = fbm(tf * 1.6, side / w * 1.9, z / w * 1.9, 443, 4, .6); wob = .35 * noise(tf * 4, 1.5, .3, 445)
            zc = 0.; ins = r < P[K_r_i] * .98; amp = 1.
            if ins: hh = P[K_hr] * r * (r / rd)**.25; zc = 2.6 * hh * (1 if z > 0 else -1); amp = P[K_over] * smooth(.06, .3, r / rd)
            u = (side / w - wob)**2 + ((z - zc) / (w * .8))**2; a = amp * P[K_st_tau] / w * np.exp(-.5 * u) * np.exp(.75 * n1 + .7 * n2) * min(1.3, .3 / v + .25)
            if a > 1e-5: p = smooth(0., .62, 1 - r / P[K_xl1]); T = (P[K_t2] * (1 - p) + 1.2 * P[K_st_T] * p) * (1 + .07 * n1); q0, q1, q2 = light(tab, T); al += a; s0 += a * q0; s1 += a * q1; s2 += a * q2
    # wind: hot gas lifted off the disc; it glows by scattering the inner disc's light
    if P[K_wind] > 0:
        R = np.sqrt(r * r + z * z + 4e-4); mu = abs(z) / R; op = r / (abs(z) + .06 * rd)
        g = smooth(.10, .4, mu) * smooth(.12, .55, op)
        if g > 1e-3 and R < 1.6:
            phw = ph + P[K_t] * 1. - 1.2 * np.log(R); n = fbm(np.cos(phw) * op * 2.2, np.sin(phw) * op * 2.2, 1.2 * np.log(R) - 6 * P[K_t], 451, 5, .62)
            a = P[K_wind] * g * np.exp(.95 * n) * (.12 / (R + .05))**2 * 6; c = a * 2 * mu / (R * R) * .0063326 ; al += a; j0 += c * P[K_wL0]; j1 += c * P[K_wL1]; j2 += c * P[K_wL2]
    return al, s0 + j0, s1 + j1, s2 + j2


@jit
def reach(x, y, z, dx, dy, dz, P):
    """A safe step length: long in empty space, a fraction of a scale height inside the gas."""
    r = np.sqrt(x * x + y * y); rd = P[K_rd]; H = max(P[K_hr] * max(r, .012) * (min(r, 1.2 * rd) / rd)**.25 * (1 + .5 * P[K_bulge]), .0006); top = 4.6 * H + abs(P[K_warp]) * r * 1.2; h = .20
    if r > 1.3 * rd: h = min(h, max(.5 * (r - 1.28 * rd), .012))
    elif abs(z) > top: h = min(h, max((abs(z) - top) / (abs(dz) + .15), .35 * H))
    else: h = min(h, .24 * H * (1 - .55 * smooth(.72, 1.1, r / rd)) / (abs(dz) + .17))
    if x > -.25 and y > -.3 and y < .5 and abs(z) < .17 and x < 1: h = min(h, .013 if P[K_st_tau] > 0 else .2)
    if P[K_wind] > 0 and r * r + z * z < 2.6: h = min(h, .022 + .06 * np.sqrt(r * r + z * z))
    if P[K_spray] > 0 and (x - P[K_r_i] * np.cos(P[K_phi_i]))**2 + (y - P[K_r_i] * np.sin(P[K_phi_i]))**2 + z * z < .08: h = min(h, .012)
    return h


@jit
def _row(iy, img, see, cam, w, h, spp, P, Tr, path, tab, dmap, gal, skydiff):
    sky = np.zeros(3); ct = np.cos(P[K_t]); st_ = np.sin(P[K_t]); nv, nu = dmap.shape
    for ix in range(w):
        for sp in range(spp * spp):
            a = (ix + (sp % spp + rnd(ix, iy, sp, 1)) / spp - w / 2) * cam[12]; b = (h / 2 - iy - (sp // spp + rnd(ix, iy, sp, 2)) / spp) * cam[12]
            dx = cam[3] + a * cam[6] + b * cam[9]; dy = cam[4] + a * cam[7] + b * cam[10]; dz = cam[5] + a * cam[8] + b * cam[11]; n = 1 / np.sqrt(dx * dx + dy * dy + dz * dz); dx *= n; dy *= n; dz *= n
            ox = cam[0]; oy = cam[1]; oz = cam[2]; tr = 1.; c0 = 0.; c1 = 0.; c2 = 0.; td = donor_hit(ox, oy, oz, dx, dy, dz, P); bb = ox * dx + oy * dy + oz * dz; rr = ox * ox + oy * oy + oz * oz; what = 1 if td < 1e8 else 0
            if P[K_rwd] > 0:
                D = bb * bb - rr + P[K_rwd]**2
                if D > 0 and -bb - np.sqrt(D) > 0 and -bb - np.sqrt(D) < td: td = -bb - np.sqrt(D); what = 2
            D = bb * bb - rr + 1.7**2; t0 = 0.; t1 = 0.
            if D > 0: t0 = max(-bb - np.sqrt(D), 0.); t1 = min(-bb + np.sqrt(D), td)
            t = t0; first = True; k = 0
            while t < t1 and tr > .003 and k < 1500:
                k += 1; x = ox + t * dx; y = oy + t * dy; z = oz + t * dz; H = min(reach(x, y, z, dx, dy, dz, P), t1 - t + 1e-6)
                if first: H *= rnd(ix, iy, sp, 3); first = False
                m = t + rnd(ix, iy, sp, 9 + k) * H; al, s0, s1, s2 = gas(ox + m * dx, oy + m * dy, oz + m * dz, P, Tr, path, tab, ct, st_, True); t += H
                if al > 0: e = np.exp(-min(al * H, 60.)); f = tr * (1 - e) / al; c0 += f * s0; c1 += f * s1; c2 += f * s2; tr *= e
            if tr > .003:
                if what > 0:
                    x = ox + td * dx; y = oy + td * dy; z = oz + td * dz
                    if what == 1:
                        gx, gy, gz = grad(x, y, z, P[K_q]); g = np.sqrt(gx * gx + gy * gy + gz * gz); mu = max(-(gx * dx + gy * dy + gz * dz) / g, 0.); X = x - 1; r = np.sqrt(X * X + y * y + z * z)
                        v = min(max((z / r * .5 + .5) * nv - .5, 0.), nv - 1.001); u = (np.arctan2(y, X) / 6.283185307 + .5) * nu - .5; u -= nu * np.floor(u / nu); iv = int(v); iu = int(u); fv = v - iv; fu = u - iu; i2 = (iu + 1) % nu; iu = iu % nu
                        T = (dmap[iv, iu] * (1 - fu) + dmap[iv, i2] * fu) * (1 - fv) + (dmap[iv + 1, iu] * (1 - fu) + dmap[iv + 1, i2] * fu) * fv; ld = (1 - .62 * (1 - mu)) / .7933
                    else: T = P[K_Twd]; mu = max(-(x * dx + y * dy + z * dz) / P[K_rwd], 0.); ld = (1 - .3 * (1 - mu)) / .9
                    q0, q1, q2 = light(tab, T); c0 += tr * ld * q0; c1 += tr * ld * q1; c2 += tr * ld * q2
                else: milky(dx, dy, dz, gal, sky); f = tr * skydiff; c0 += f * sky[0]; c1 += f * sky[1]; c2 += f * sky[2]; see[iy, ix] += tr / (spp * spp)
            n = 1 / (spp * spp); img[iy, ix, 0] += c0 * n; img[iy, ix, 1] += c1 * n; img[iy, ix, 2] += c2 * n


@par
def trace(cam, w, h, spp, P, Tr, path, tab, dmap, gal, skydiff):
    img = np.zeros((h, w, 3)); see = np.zeros((h, w))
    for iy in prange(h): _row(iy, img, see, cam, w, h, spp, P, Tr, path, tab, dmap, gal, skydiff)
    return img, see


@par
def heat(pts, src, P, Tr, path, tab):
    """Share of central light reaching each point from each source point, through the disc's own gas (this makes the penumbra)."""
    n = pts.shape[0]; out = np.zeros(n)
    for i in prange(n):
        s_ = 0.
        for j in range(src.shape[0]):
            dx = pts[i, 0] - src[j, 0]; dy = pts[i, 1] - src[j, 1]; dz = pts[i, 2] - src[j, 2]; tau = 0.
            for k in range(64):
                f = ((k + .5) / 64)**1.3; r = np.sqrt((src[j, 0] + f * dx)**2 + (src[j, 1] + f * dy)**2)
                if r > 1.25 * P[K_rd] or r < .004: continue
                z0, H, sh, d = disc_shape(r, np.arctan2(src[j, 1] + f * dy, src[j, 0] + f * dx), P); zz = (src[j, 2] + f * dz - z0) / H; w = np.sqrt(dx * dx + dy * dy + dz * dz) * 1.3 * ((k + .5) / 64)**.3 / 64
                tau += w * 2 * P[K_tau] / (2.5066 * H) * np.exp(-.5 * zz * zz) * (1 - smooth(.86, 1.14, r / P[K_rd])) * .5
            s_ += np.exp(-min(tau, 50.))
        out[i] = s_ / src.shape[0]
    return out


class System:
    """m1, m2 in solar masses, P in hours, mdot in g/s through the disc, lx in erg/s of central X-rays."""

    def __init__(self, m1, m2, p_hr, mdot, lx=0., kind='wd', t2=None, hr=.035, tau=30., tex=.6, shock=.8, bulge=.9, spray=6., warp=0., wind=0., spot=None, over=.12, seed=1, rin=None, rdisc=1., t=0., albedo=.5, twd=16000., mdot_tr=None, flat=None, spots=True, st_tau=.9):
        self.a = a = B.separation(m1, m2, p_hr); q = m2 / m1; self.q, self.kind, self.lx, self.t = q, kind, lx, t; P = self.P = np.zeros(len(NAMES)); s = self.set
        xl = B.l1(q); rd = rdisc * B.tidal_radius(q); path = B.stream(q, .05 * rd); r = np.hypot(path[:, 0], path[:, 1]); far = np.argmax(np.diff(r) > 0) if (np.diff(r) > 0).any() else len(r); path, r = path[:far], r[:far]; i = np.argmax(r < 1.0 * rd)
        sp = np.hypot(path[:, 2], path[:, 3]); ds = np.hypot(*np.diff(path[:, :2], axis=0).T); tf = np.concatenate([[0], np.cumsum(2 * ds / np.maximum(sp[1:] + sp[:-1], .5))]); L = np.concatenate([[0], np.cumsum(ds)])
        g = np.linspace(0, L[-1], 420); wid = np.interp(g, L, np.clip(1.15 - 1.0 * (xl - r) / xl, .42, 1.15) * (1 + .9 * np.exp(-L / .045)))
        self.path = np.stack([np.interp(g, L, path[:, 0]), np.interp(g, L, path[:, 1]), np.interp(g, L, path[:, 2]), np.interp(g, L, path[:, 3]), np.interp(g, L, tf), wid], 1)
        self.r1 = 6.9e8 * (m1 / .8)**-.6 if kind == 'wd' else 1.2e6 if kind == 'ns' else 6 * U.rg(m1); rin = rin or max(self.r1 / a, 0)
        s(q=q, t=t, rd=rd, hr=hr, tau=tau, tex=tex, shock=shock, bulge=bulge, phi_i=np.arctan2(path[i, 1], path[i, 0]), r_i=.97 * rd, spray=spray, warp=warp, warp_ph=.6, st_w=.0125, st_tau=st_tau, over=over, rin=rin, seed=seed, xl1=xl, pot0=B.potential(xl, 0, 0, q) - 2e-3, rwd=self.r1 / a if kind == 'wd' else 0, Twd=twd)
        x = np.exp(-np.arange(NR) * 9.2103 / (NR - 1)); rc = x * rd * a; self.r_cm = rc; r0 = max(self.r1, rin * a * .75 if rin * a > 1.5 * self.r1 else 0)
        v = 3 * U.G * U.MSUN * m1 * mdot / (8 * np.pi * rc**3) * np.maximum(1 - np.sqrt(np.minimum(r0 / rc, 1)), .02); irr = lx * (1 - albedo) / (4 * np.pi * rc**2) * hr * 3.0 * x**.25 * .25
        if flat: v = U.SIGMA * (flat * x**-.35)**4                                                      # between outbursts: not steady, nearly flat in T
        s(lit=float(np.clip((irr / (v + irr))[0], 0, 1))); k4 = 1 + 6 * (tex * .17)**2; self.Tr = ((v + irr) / U.SIGMA / k4)**.25; self.Tr0 = ((v + irr) / U.SIGMA)**.25
        mt = mdot if mdot_tr is None else mdot_tr; self.spot = U.G * U.MSUN * m1 * mt / (2 * rd * a)     # light of the landing stream, erg/s
        ts = spot or np.clip((self.spot / (U.SIGMA * 2 * (.30 * rd * a) * (.10 * rd * a)))**.25, 6500, 22000); s(spot_T=ts, st_T=min(max(.52 * ts, 4300), 9000))
        eye = eye_table(); lv = np.stack([[light(eye, T)[c] for T in self.Tr] for c in range(3)], 1); s(**{'wL%d' % c: float(np.pi * np.trapezoid(lv[::-1, c] * 2 * np.pi * (rc[::-1] / a), rc[::-1] / a)) for c in range(3)}, wind=wind)
        self.t2 = t2 or np.interp(m2, [.08, .1, .2, .4, .6, .8, 1., 1.4, 2.5, 6], [2600, 2900, 3250, 3500, 4000, 5000, 5780, 6600, 9500, 18000]); s(t2=self.t2); self._donor(m2, p_hr, albedo, spots)

    def set(self, **k):
        for n, v in k.items(): self.P[IX[n]] = v

    def _donor(self, m2, p_hr, albedo, spots, nv=640):
        """Temperature map of the companion: stars-close pattern x gravity darkening + heat from the centre through the disc."""
        q, a = self.q, self.a; nu = 2 * nv; c = (np.arange(nv) + .5) / nv * 2 - 1; f = ((np.arange(nu) + .5) / nu - .5) * 2 * np.pi; n = np.stack(np.broadcast_arrays((np.sqrt(1 - c * c))[:, None] * np.cos(f), np.sqrt(1 - c * c)[:, None] * np.sin(f), c[:, None]), -1)
        pat = np.ones((nv, nu))
        if spots:
            d = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache'); f_ = '%s/%g_%g_%g_%d_%d.npy' % (d, m2, p_hr, self.t2, self.P[K_seed], nv)
            if os.path.exists(f_): pat = np.load(f_)
            else:                                                                                     # the generator takes 40 s for this map: keep it
                from star import Star
                st = Star(m2, 3000., period_days=p_hr / 24, seed=5 + int(self.P[K_seed]), teff=float(self.t2)); g = [slice(k, k + 80) for k in range(0, nv, 80)]
                pat = np.concatenate([st.temperature(n[k].reshape(-1, 3), 1.3, 2.2 / nv)[0].reshape(-1, nu) for k in g]) / st.t0; os.makedirs(d, exist_ok=True); np.save(f_, pat)
        lo, hi = np.full((nv, nu), 1e-3), np.full((nv, nu), 1 - self.P[K_xl1]); p0 = self.P[K_pot0]
        for _ in range(26):
            m = (lo + hi) / 2; p = n * m[..., None]; i = (B.potential(p[..., 0] + 1, p[..., 1], p[..., 2], q) < p0) & (p[..., 0] + 1 > self.P[K_xl1]); lo, hi = np.where(i, m, lo), np.where(i, hi, m)
        p = n * lo[..., None] + np.array([1., 0, 0]); g = B.gradient(p, q); gn = np.linalg.norm(g, axis=-1); beta = .08 if self.t2 < 7000 else .25; w = gn / np.average(gn); T = self.t2 * np.maximum(w, .02)**beta * pat
        src = np.array([[x * .10, y * .10, z] for x, y in ((0, 0), (.5, .3), (-.4, .5), (.1, -.6)) for z in (-.055, -.03, -.012, .012, .03, .055)]); k = slice(None, None, 4); s = heat(p[k, k].reshape(-1, 3).copy(), src, self.P, self.Tr, self.path, eye_table()).reshape(nv // 4, nu // 4)
        s = np.minimum(2 * s, 1)                     # half of the sources sit on each side of the disc: a point above it sees one bright face, which is all it can see
        from scipy.ndimage import zoom
        s = zoom(s, 4, order=1, mode='nearest', grid_mode=True); r = np.linalg.norm(p, axis=-1); mu = np.maximum(-(p * g).sum(-1) / r / gn, 0); lum = self.lx + (U.G * 1.989e33 * 0 + self._uv()); fx = (1 - albedo) * lum * mu * s / (4 * np.pi * (r * a)**2)
        # surface flows carry a little of the heat round the edge of the lit side: two passes of a wide blur
        from scipy.ndimage import gaussian_filter
        fx = .88 * fx + .12 * gaussian_filter(fx, 26, mode=('nearest', 'wrap')); self.map = (T**4 + fx / U.SIGMA)**.25; self.share = s

    def _uv(self):
        r = self.r_cm[::-1]; return 2 * np.trapezoid(U.SIGMA * self.Tr0[::-1]**4 * 2 * np.pi * r, r) if self.kind == 'wd' else 0.

    def render(self, cam, spp=2, sky=None, gain=0., tab=None):
        tab = eye_table() if tab is None else tab; im, see = trace(cam.pack(), cam.w, cam.h, spp, self.P, self.Tr, self.path, tab, self.map, GAL if sky is None else sky.gal, gain if sky is not None else 0.)
        return im if sky is None else im + sky.project(cam) / cam.pix**2 * see[..., None] * gain
