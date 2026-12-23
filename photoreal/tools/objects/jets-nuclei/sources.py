"""Whole flows from a few physical numbers and a seed, at any time t. Lengths in kpc and time in Myr unless said.
Each builder returns (tubes, info). Shapes are analytic rules with measured sizes, not solutions of the flow equations."""
import numpy as np
import field as F, synch
BN = 2.4  # typical field of the noise where the light comes from, in its own unit
CKPC = 306.6  # c in kpc per Myr


def nub(b_ug, z=0.):
    """Break frequency in GHz for age 1 Myr in field b, per unit local field: feeds `field.sample`."""
    bi = 1e6 * synch.b_cmb(z); return (1590. / ((b_ug**2 + bi**2) * np.sqrt(1 + z)))**2 * b_ug / BN


def head(x, sharp=2.4): return np.clip(1 - np.clip(x, 0, 1)**sharp, 0, 1)**(1 / sharp)
def smooth(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)


def wander(z, seed, amp, wave, grow=1.):
    """Smooth sideways drift with no preferred phase: a sum of helical modes whose size grows along the flow (kink modes)."""
    g = np.random.default_rng(seed); x = z * 0; y = z * 0; L = z.max()
    for k, a in ((1., 1.), (1.9, .45), (3.4, .2)): p, q = g.random(2) * 2 * np.pi; m = g.choice([-1, 1]); w = 2 * np.pi * k / wave; x = x + a * (np.cos(w * z + p) - np.cos(p)); y = y + m * a * (np.sin(w * z + p) - np.sin(p))
    e = amp * (z / L)**grow; return x * e, y * e


def cygnus(seed=1, t=0., half=60., tilt=0., b=55., age=15.):
    """Powerful edge-brightened double. Hot spots at the ends, thin light jets, a cocoon of swept-back gas that grows older toward the core."""
    out = []; g = np.random.default_rng(seed)
    for sg in (1, -1):
        L = half * (1 if sg > 0 else .93); sd = seed * 100 + (0 if sg > 0 else 50); n = 200
        z = np.linspace(.06 * L, 1.055 * L, n); s = z / L; x, y = wander(z, sd + 3, .035 * L, 1.6 * L); p = np.stack([x, y, sg * z], 1)
        r = 13.5 * (half / 60) * (.30 + .70 * smooth(s, .0, .5)) * (1 - .22 * smooth(s, .5, 1.)) * head((s - .74) / .316, 2.6) + .15
        a = age * (1 - smooth(s, -.25, 1.12))**.9 + .1
        out.append(F.tube(p, r, (.22 + .35 * s**2 + .75 * smooth(s, .70, .98)**2) * smooth(s, .05, .3), seed=sd + 1, age=a, nub=nub(b), stretch=2.1, k_floor=.6, soft=.26 - .12 * s, bp=.07, bt=.09, edge_noise=.21, clump=1.0, flat=.28, F=1.9, a=(1.25, .70, .32), warp=.76, hollow=.35, sig=.32, spread=1.0, step=.009))
        # the jet: light, fast, with oblique shocks; it wanders and ends at the head
        zj = np.linspace(.004 * L, 1.0 * L, 320); xj, yj = wander(zj, sd + 7, .05 * L, .9 * L, 1.6); xl, yl = np.interp(zj, z, x), np.interp(zj, z, y); pj = np.stack([xl + xj, yl + yj, sg * zj], 1); rj = .10 + .62 * (zj / L)**.55; sh = []; q = .05 * L
        while q < .93 * L: sh.append((q, g.uniform(1., 5.), -1.2, .25, g.uniform(1.2, 3.), 0, .4)); q += (3. + 5 * g.random()) * 1.6 * np.interp(q, zj, rj) * 2.2
        out.append(F.tube(pj, rj, 7 * (1 - .4 * zj / L), seed=sd + 11, spine=.93, sheath=.72, stretch=5., twist=1.3 / rj, bp=.35, bt=.35, soft=.35, shocks=sh, clump=.5, a=(.8, .5, .3), step=.05, ic=1., edge_noise=.12))
        # hot spots: first impact, then a wider splash where the deflected flow meets the wall
        e = pj[-1]; dirn = F.unit(pj[-1] - pj[-12]); side = F.unit(np.cross(dirn, [.3, .8, .2])) * (1 if g.random() < .5 else -1)
        def blob(c, d, l, r0, amp, s1, s2): u = np.linspace(-1, 1, 40); q = np.asarray(c) + np.outer(u * l + .10 * l * u**2, d) + np.outer(.35 * l * u**2, side); return F.tube(q, r0 * np.sqrt(np.clip(1 - u**2, .004, 1)), amp, seed=s1, soft=.7, stretch=1.6, k_floor=.6, bp=.2, bt=.5, shocks=[(l * 1.35, s2, .35, .25, .5, 0, .3)], clump=.7, edge_noise=.2, flat=.15, step=.05)
        out.append(blob(e - dirn * .6, dirn, 1.3, .85, 34., sd + 21, 5.)); out.append(blob(e + side * 4.4 - dirn * 1.2, F.unit(side + .5 * dirn), 2.6, 1.5, 8., sd + 23, 3.))
    return out


def plume(seed=1, t=0., half=70., b=8., age=60., theta=52.):
    """Edge-dimmed, slow family (3C 31 kind): narrow cone, sudden flare at 1.1-3.5 kpc, then a meandering plume that dims outward."""
    out = []; g = np.random.default_rng(seed)
    for sg in (1, -1):
        sd = seed * 100 + (0 if sg > 0 else 50); z = np.concatenate([np.geomspace(.02, 4, 90), np.linspace(4, half, 330)[1:]]); s = z / half
        x, y = wander(z, sd + 3, .085 * half, .62 * half, 1.35); p = np.stack([x, y, sg * z], 1)
        r = .02 + np.tan(np.radians(6.7)) * np.minimum(z, 1.1); r = r + (1.0 * smooth(z, 1.1, 3.6)) + np.tan(np.radians(11.)) * np.maximum(z - 2.2, 0)**.86 * (1 + .12 * np.sin(z * .32 + sd))
        sp = .80 * (1 - smooth(z, 3., 4.2)) + .55 * smooth(z, 3., 4.2) * (1 - smooth(z, 4., 14.)) + .22 * smooth(z, 4., 14.)
        # brightness per volume: dim inner cone, jump at the flare, then falling as the plume widens; field and particles drop together
        amp = 260 * (.12 + .88 * smooth(z, .9, 1.4)) * (1 + z / 2.4)**-2.05 * (1 - smooth(s, .45, 1.)) + 1e-6; sh = [(q, h, -1.1, .3, 1.1, 0, .5) for q, h in ((1.25, 3.), (1.9, 2.2), (2.7, 1.8), (3.9, 1.3), (5.4, 1.), (7.6, .8), (11., .8))]
        out.append(F.tube(p, r, amp, seed=sd + 1, age=age * smooth(z, 3., half)**1.0, nub=nub(b), spine=sp, sheath=sp * .35, stretch=1.9 + 1.2 * (z < 3), twist=.55 / r, bp=.22 * (z < 4) + .04, bt=.16, soft=.45 + .35 * s, edge_noise=.16, clump=.95, flat=.45, F=1.9, a=(1.2, .64, .28), warp=.70, spread=1.0, sig=.32, step=.010, shocks=sh, alpha=.6))
    return out


def tailed(seed=1, t=0., length=210., b=6., age=110.):
    """Narrow-angle tail (NGC 1265 kind): both jets are swept back by the wind of a moving galaxy, thicken, twist round each other and age."""
    out = []
    for sg in (1, -1):
        sd = seed * 100 + (0 if sg > 0 else 50); q = np.linspace(0, 1, 420)**1.5; L = q * length; rc = 15. * (1 if sg > 0 else .8)
        side = sg * rc * 1.45 * (1 - np.exp(-L / rc)); back = np.maximum(L - rc * (1 - np.exp(-L / rc)), 0); w = smooth(L, 25, 170); ph = L / 46 + (0 if sg > 0 else np.pi) + .8
        x, y = wander(np.maximum(L, 1e-6), sd + 3, 10., 95., 1.3); c = side * (1 - w) + w * 6.5 * np.cos(ph) * (1 + .3 * L / length); d = w * 6. * np.sin(ph)
        p = np.stack([d + .6 * y, c + x, back], 1); r = .16 + .045 * np.minimum(L, 30.) + .34 * np.maximum(L - 14, 0)**.66; s = L / length
        sh = [(v, h, .4, .25, 1.6, 0, .5) for v, h in ((2.2, 3.), (4.6, 4.), (7., 2.), (10.5, 5.), (13.5, 2.5), (19., 1.4))]
        amp = 150 * (1 + L / 6.)**-1.55 * (1 - smooth(s, .5, 1.)) * smooth(L, .1, 1.) + 1e-6; out.append(F.tube(p, r, amp, seed=sd + 1, age=age * smooth(s, .02, 1.)**.9, nub=nub(b), spine=.4 * np.exp(-L / 12), sheath=.2 * np.exp(-L / 12), stretch=3.2, twist=.35 / r, bp=.25, bt=.1, soft=.4 + .4 * s, edge_noise=.2, clump=1., flat=.4, F=1.9, a=(1.2, .66, .3), warp=.62, spread=1.05, sig=.31, step=.010, shocks=sh, alpha=.62))
    return out


def restarted(seed=1, t=0., half=300., inner=98., b=2.6, age=190.):
    """Double-double: old lobes with no hot spots, dim, steep and with a lost edge, and a small fresh pair inside them."""
    out = []; g = np.random.default_rng(seed)
    for sg in (1, -1):
        L = half * (1 if sg > 0 else .88); sd = seed * 100 + (0 if sg > 0 else 50); z = np.linspace(.03 * L, L, 260); s = z / L; x, y = wander(z, sd + 3, .09 * L, 1.9 * L); p = np.stack([x, y, sg * z], 1)
        r = 62 * (half / 300) * (.42 + .58 * smooth(s, .0, .55)) * head((s - .60) / .41, 2.2) + .5
        out.append(F.tube(p, r, (.05 + .10 * smooth(s, .4, .95)) * smooth(s, .02, .3), seed=sd + 1, age=age * (1 - .35 * smooth(s, .3, 1.)), nub=nub(b), stretch=1.6, k_floor=.6, soft=.75, bp=.05, bt=.10, edge_noise=.30, clump=1.1, flat=.5, F=1.8, a=(1.2, .6, .24), warp=.82, spread=1.0, sig=.33, hollow=.2, step=.010, edge_b=.5))
        Li = inner * (1 if sg > 0 else 1.08); z = np.linspace(.2, Li, 220); s = z / Li; xi, yi = np.interp(z, p[:, 2] * sg, x) * .5, np.interp(z, p[:, 2] * sg, y) * .5; q = np.stack([xi, yi, sg * z], 1)
        r = 10.5 * (.42 + .55 * smooth(s, 0, .6)) * head((s - .70) / .31, 2.4) + .15; out.append(F.tube(q, r, (.7 + 4 * smooth(s, .5, .98)**2) * smooth(s, .05, .4), seed=sd + 5, age=16 * (1 - s) + .1, nub=nub(9.), stretch=2.2, k_floor=.6, soft=.3, bp=.1, bt=.1, edge_noise=.18, clump=.7, flat=.4, F=1.8, a=(1.1, .6, .3), sig=.3, spread=1.0, step=.010))
        sh = [(v, g.uniform(1, 3), -1.2, .3, 2., 0, .4) for v in np.cumsum(g.uniform(4, 9, 8))]; out.append(F.tube(q, .15 + .012 * z, 60, seed=sd + 7, spine=.9, sheath=.6, stretch=5., twist=1.2 / (.15 + .012 * z), bp=.35, bt=.3, soft=.4, shocks=sh, step=.05))
        e = q[-6]; d = F.unit(q[-6] - q[-16]); u = np.linspace(-1, 1, 30); out.append(F.tube(e + np.outer(u * 3.4 - 2., d), 2.5 * np.sqrt(np.clip(1 - u * u, .004, 1)), 60., seed=sd + 9, soft=.7, stretch=1.6, k_floor=.6, shocks=[(4.6, 5., .4, .3, .5, 0, .3)], clump=.6, edge_noise=.2, step=.05))
    return out


def rings(seed=1, t=0., half=240., b=12., age=75.):
    """Hercules A kind: strong meandering jets with no hot spots, bulbous lobes and nested bright arcs from earlier outbursts."""
    out = []; g = np.random.default_rng(seed)
    for sg in (1, -1):
        L = half * (1 if sg > 0 else .95); sd = seed * 100 + (0 if sg > 0 else 50); z = np.linspace(.02 * L, L, 260); s = z / L; x, y = wander(z, sd + 3, .05 * L, 1.7 * L); p = np.stack([x, y, sg * z], 1)
        r = 60 * (half / 240) * (.20 + .80 * smooth(s, .02, .55)) * head((s - .55) / .46, 2.1) + .5; arcs = [(L * v, 2.6 * h, .62, .07, .20, 0, .12) for v, h in (((.30, 2.), (.44, 3.4), (.60, 4.), (.78, 4.4), (.93, 2.5)) if sg > 0 else ((.36, 1.1), (.7, 1.5), (.92, 1.6)))]
        out.append(F.tube(p, r, (.10 + .16 * s) * smooth(s, .03, .25), seed=sd + 1, age=age * (1 - .6 * smooth(s, .1, 1.)), nub=nub(b), stretch=1.5, k_floor=.6, soft=.32, bp=.05, bt=.1, edge_noise=.2, clump=.9, flat=.6, F=1.8, a=(1.1, .6, .26), warp=.82, spread=1.0, sig=.32, hollow=.45, shocks=arcs, step=.009))
        zj = np.concatenate([np.geomspace(.3, 20, 60), np.linspace(20, .80 * L, 260)[1:]]); xj, yj = wander(zj, sd + 7, .055 * L, .42 * L, 1.3); q = np.stack([np.interp(zj, z, x) + xj, np.interp(zj, z, y) + yj, sg * zj], 1); rj = .25 + 5.2 * (zj / L)**.62 * 1.1; sh = []; v = 6.
        while v < .75 * L: sh.append((v, g.uniform(.8, 4.5), .5, .3, g.uniform(1., 2.4), 0, .6)); v += g.uniform(2.2, 5.5) * np.interp(v, zj, rj) * 1.2
        out.append(F.tube(q, rj, (30 if sg > 0 else 22) * (1 + zj / 30)**-1.15 * (1 - smooth(zj / L, .55, .80)), seed=sd + 11, age=2 * zj / L, nub=nub(b), spine=.75 * np.exp(-zj / 160), sheath=.3 * np.exp(-zj / 160), stretch=3., twist=1.1 / rj, bp=.25, bt=.25, soft=.5, shocks=sh, clump=.9, a=(1., .75, .45), F=1.6, warp=.6, spread=1.3, edge_noise=.17, step=.02))
    return out


def precess(seed=1, t=0., half=45., cone=20., turns=2.2, b=20.):
    """Jets whose axis goes round a cone: matter flies straight, the pattern is a corkscrew (SS 433 on parsecs; bent doubles on kpc)."""
    out = []; g = np.random.default_rng(seed)
    for sg in (1, -1):
        sd = seed * 100 + (0 if sg > 0 else 50); z = np.linspace(.05, 1, 420) * half; ph = 2 * np.pi * (turns * z / half - t) + 1.; a = np.tan(np.radians(cone)); p = np.stack([sg * z * a * np.cos(ph), sg * z * a * np.sin(ph), sg * z], 1); r = .095 * half * (.03 + (z / half)**1.2); S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        sh = [(v, g.uniform(1, 5), .5, .25, g.uniform(.8, 2.), 0, .5) for v in np.cumsum(g.uniform(.03, .09, 44)) * half if v < S[-1]]
        out.append(F.tube(p, r, 12 * (z / half + .06)**-1.9 * (1 - smooth(z / half, .55, 1.)) + 1e-6, seed=sd + 1, spine=.26, sheath=.2, stretch=2.4, twist=.5 / r, bp=.2, bt=.2, soft=1.1, shocks=sh, clump=2.4, flat=.2, edge_noise=.42, spec=12., F=1.6, step=.02, spread=1.6, age=34 * z / half, nub=nub(b)))
    return out


def m87(seed=1, t=0., length=1.9, theta=17., counter=True):
    """The kiloparsec jet of an M87 kind of galaxy, in kpc. Knots: standing shock at 0.09 kpc projected, moving fronts further out,
    a strong oblique front at 1/2 of the length (knot A) where the jet bends and widens. Double helix of threads."""
    out = []; th = np.radians(theta); k = 1 / np.sin(th)  # projected -> true length
    for sg in ((1, -1) if counter else (1,)):
        z = np.geomspace(.004, 1.12, 460) * length * k; pr = z / k; x, y = wander(z, seed * 100 + 3 + (sg < 0), .032 * length, .62 * length * k, 2.); p = np.stack([x, y, sg * z], 1); r = .0035 + .021 * (pr / .9)**1.0 * (1 - smooth(pr, .55, 1.3) * .25) + .055 * smooth(pr, 1.25, 2.1); r = r * (1 + .10 * np.sin(np.log(pr + .05) * 9))
        kn = [(.085, 9., -.5, .3, 1.6), (.235, 4.5, .3, .2, 2.2), (.33, 2.2, -.8, .4, 1.6), (.50, 5., .3, .2, 2.6), (.66, 3., -.9, .4, 1.8), (.735, 2.2, .4, .3, 1.6), (.975, 17., .30, .10, 1.5), (1.10, 10., -.55, .35, 1.6), (1.32, 9., .35, .15, 2.0), (1.42, 4., -.6, .4, 1.6), (1.60, 2.5, .4, .3, 1.5)]
        S = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); v = .75 * CKPC * t; sh = []
        for i, (q, h, c, u, d) in enumerate(kn): q = q * length / 1.9 * k; q = q + (v if i % 2 else 0); sh.append((np.interp(q, z, S), .42 * h, c / k * 2.2, u * k * .5, d * k * .8, 0, .5 * k * .5))
        gam = .97 - .27 * smooth(pr, .7, 1.7); amp = 900 * (pr + .03)**-1.0 * (1 - .75 * smooth(pr, 1.45, 2.0)) * smooth(pr, .008, .03)
        out.append(F.tube(p, r, amp, seed=seed * 100 + 1, spine=gam, sheath=gam * .78, stretch=2.6 * k * .62, twist=1.25 / (r * k), bp=.42, bt=.30, soft=.32, edge_noise=.12, edge_b=2.2, hollow=.75, clump=.55, flat=.10, F=1.5, a=(1.2, .7, .42), warp=.55, spread=1.25, sig=.24, step=.026, spec=14., shocks=sh, alpha=.62, age=.0002 + .0010 * pr, nub=nub(250.)))
    return out


def stream(seed=1, t=0., length=2.4):
    """A straight stretch of kiloparsec jet for the clip, in kpc and Myr. Threads are patches of finite life carried by the flow; fronts
    are launched at known dates and move at 0.75c; standing shocks stay. Any t can be drawn alone."""
    z = np.linspace(.02, length, 420); g = np.random.default_rng(seed); x, y = wander(z, seed + 3, .05 * length, .8 * length, 1.3); p = np.stack([x, y, z], 1); r = .012 + .036 * (z / length)**.9; v = .75 * CKPC; every = .27 / v; k0 = int(np.floor(t / every)); sh = [(q, 3., -.7, .5, 1.6, 0, .4) for q in (.22, .52, .95, 1.5)]
    for k in range(14):
        i = (k0 - k) % 500; h = np.random.default_rng(seed * 1000 + i); q = v * (t - (k0 - k + .6 * h.random()) * every)
        if .03 < q < length: sh.append((q, h.uniform(4., 14.) * smooth(q, .03, .2), h.uniform(.3, .8), .15, h.uniform(1., 2.4), 0, .45))
    amp = 700 * (z + .06)**-.9 * smooth(z, .02, .06) * (1 - smooth(z, .86 * length, length)) + 1e-6
    return [F.tube(p, r, amp, seed=seed * 100 + 1, spine=.94, sheath=.72, stretch=2.6, twist=.6 / r, bp=.4, bt=.3, soft=.4, edge_noise=.17, edge_b=1.2, hollow=.45, clump=.8, flat=.12, F=1.5, a=(1.2, .7, .42), warp=.55, spread=1.3, sig=.24, step=.026, spec=14., shocks=sh, alpha=.62, vp=v, life=.11 / v * 2.2)]


SOURCES = dict(cygnus=cygnus, plume=plume, tailed=tailed, restarted=restarted, rings=rings, precess=precess, m87=m87)
