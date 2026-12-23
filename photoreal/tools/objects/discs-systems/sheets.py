"""Picture sheets. python sheets.py <name> [scale]; scale 0.3 for a quick look. Files go to out/."""
import math, sys, time
import numpy as np
from core import *
import system as sy, belts, lines, field
from field import disc_params, from_record
from transfer import Scene, Camera, planck
from pic import *

Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
px = lambda n: int(n * Q)
MM = (1250.0,)
ONLY = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None            # panels to draw; the sheet is joined when all exist


def _parts(name, ims, per, total, cols, sheet):
    import os
    from PIL import Image
    os.makedirs('out/parts', exist_ok=True)
    for k, im in enumerate(ims): im.save(f"out/parts/{name}-{(ONLY[k // per] if ONLY else k // per):02d}-{k % per}.png")
    f = [f'out/parts/{name}-{i:02d}-{j}.png' for i in range(total) for j in range(per)]
    if all(os.path.exists(p) for p in f): save(grid([Image.open(p) for p in f], cols), sheet)


def view(inc, dist, fov, w=1000, h=640, az=0.0, target=(0, 0, 0), ss=1):
    a, z = math.radians(inc), math.radians(az); s = math.sin(a) if inc > 0 else 1e-3
    return Camera((dist * s * math.sin(z), -dist * s * math.cos(z), dist * math.cos(a)), target, (0, 0, 1), fov, px(w), px(h), ss)


def kelvin(I, um): nu = C * 1e6 / um; return I * (C * 100)**2 / (2 * nu**2 * 1.380649e-16)


def light(scene, cam, um, stars=True, cover=1.0, seed=3, fine=0.25, density=1.0):
    I, T = scene.render(cam, fine); I = I / white(um)
    if stars: I = I + sky(cam, um, seed, density=density) * T
    return add_star(I, cam, scene, um, cover) if cover > 0 else I


def level(img, q=80): v = img[..., 1]; v = v[v > 0]; return np.percentile(v, q) if len(v) else 1.0


def bands():
    """One disc, three angles, three kinds of light."""
    F = disc_params(110, 62, 0.12, h100=9.5, flare=1.22, h_mm=0.10, r_mm=95, noise_amp=0.30, seed=5, sharp=8,
                    gaps=[(13, 3.2, .45, .06), (32, 5.0, .55, .10), (52, 7, .22, .03), (74, 6, .8, .35), (91, 7, .75, .2)])
    out = []; L, Te = 1.6, 4400
    V, N, M = Scene(F, L, Te, VIS), Scene(F, L, Te, NIR), Scene(F, L, Te, MM, scat=False)
    for inc in (0, 52, 89.3):
        c = view(inc, 2000, 17.5, az=20); au = 100 / (2000 * c.scale)
        name = {0: 'face-on', 52: 'inclined 52 degrees', 89.3: 'edge-on 89.3 degrees'}[inc]
        for S, um, nm in ((V, VIS, 'visible light'), (N, NIR, 'near infrared, 2.2 / 1.65 / 1.25 um')):
            I = light(S, c, um, cover=0.0 if inc < 80 else 1.0, density=0.15); G = glare(I, share=0.02)
            out.append(label(develop(G, level(I, 80), 40), f'{name}: {nm}', 'star covered by a mask' if inc < 80 else 'star hidden by the disc itself', (au, '100 au')))
        I, _ = M.render(c); K = beam(kelvin(I[..., 0], 1250), 1.6 * Q)
        out.append(label(heat(K, 0, np.percentile(K, 99.9)), f'{name}: 1.25 mm', f'brightness temperature, 0 to {np.percentile(K, 99.9):.0f} K, 6 au beam', (au, '100 au')))
    save(grid(out, 3), 'disc-three-angles-three-bands.jpg')


def approach():
    """The same young star from far away to inside its disc, in visible light with its real glare."""
    F = disc_params(110, 62, 0.12, h100=9.5, flare=1.22, h_mm=0.10, r_mm=95, noise_amp=0.30, seed=5, sharp=8,
                    gaps=[(13, 3.2, .45, .06), (32, 5.0, .55, .10), (52, 7, .22, .03), (74, 6, .8, .35), (91, 7, .75, .2)])
    S = Scene(F, 1.6, 4400, VIS); out = []; w, h = 1600, 900
    for name, eye, tgt, fov, q, sub in (
            ('0.6 light years', (0, -36000, 14000), (0, 0, 0), 24, None, 'a bright star; its disc is a smudge 25 pixels wide'),
            ('8,000 au', (0, -7300, 3300), (0, 0, 0), 14, 93, 'the lit upper face, the dark lane, and the far side glowing below it'),
            ('700 au', (150, -640, 235), (0, 0, 0), 48, 82, 'rings, the bright near side, the far wall of each gap'),
            ('75 au from the star, 22 au above the disc', (20, -72, 22), (-6, 0, 2), 62, 86, 'looking across the 52 au gap to the star')):
        c = Camera(eye, tgt, (0, 0, 1), fov, px(w), px(h)); I = light(S, c, VIS, seed=8, density=1.0, fine=0.2)
        clean = S.render(c, 0.5)[0] / white(VIS); mid = level(clean, q) if q else 6e-11
        out.append(label(develop(glare(I, share=0.03, knee=2.0), mid, 60), name, "visible light: " + sub))
    save(grid(out, 2), 'approach-visible.jpg')


def kinds():
    """Six discs, near infrared and millimetre: what planets, companions and tilted centres do."""
    h = lambda r: 0.095 * (r / 100)**0.22
    base = dict(h100=9.5, flare=1.22, h_mm=0.1, noise_amp=0.25)
    J = 9.54e-4; cases = [
        ('Spiral arms: a 6 Jupiter-mass planet at 115 au', disc_params(70, 55, 0.2, r_mm=60, spirals=[(115, 0.6, 6 * J, h(115))], gaps=[(115, 24, .05, .02)],
                      planet_discs=[(115 * math.cos(.6), 115 * math.sin(.6), 0.0, 4.6, 0.03 * MEARTH * 1000 / (2.5 * math.pi * 4.6**2 * field.AUCM**2))], **base), 28),
        ('A cleared centre: transition disc, ring at 45 au', disc_params(60, 60, 0.3, r_mm=85, cavity=42, cavity_depth=2e-4, **base), 40),
        ('A tilted inner disc (30 degrees) throws two shadows', disc_params(70, 60, 0.2, r_mm=80, warp=(6.0, math.radians(30), 0.5, 0.05), gaps=[(9, 4, .02, .01)], **base), 25),
        ('A slight tilt (6 degrees): one broad shadow side', disc_params(70, 60, 0.2, r_mm=80, warp=(7.0, math.radians(6), 2.2, 0.08), gaps=[(9, 4, .05, .02), (48, 6, .5, .1)], **base), 12),
        ('Sand trapped in a crescent at 62 au', disc_params(60, 55, 0.3, r_mm=62, cavity=36, cavity_depth=3e-3, arcs=[(62, 7, 0.75, 14, 3.9)], **base), 30),
        ('Two Saturn-mass planets at 22 and 58 au', disc_params(80, 60, 0.2, r_mm=85, gaps=[(22, 4.5, .15, .02), (58, 11, .12, .02)],
                      spirals=[(22, 2.2, 3e-4, h(22)), (58, 5.0, 3e-4, h(58))], **base), 48),
        ('A ring round a double star, open to 185 au', disc_params(120, 200, 0.3, r_mm=245, cavity=185, cavity_depth=1e-3, spirals=[(120, 1.0, 1e-3, h(120))], **base), 37),
        ('A 3 Jupiter-mass planet and its own disc, from 45 au away', disc_params(70, 60, 0.2, r_mm=85, gaps=[(40, 11, .03, .01)], spirals=[(40, -1.2, 3 * J, h(40))],
                      planet_discs=[(40 * math.cos(-1.2), 40 * math.sin(-1.2), 0.0, 1.7, 0.03 * MEARTH * 1000 / (2.5 * math.pi * 1.7**2 * field.AUCM**2))], **base), -1)]
    out = []
    for name, F, inc in (cases if ONLY is None else [cases[i] for i in ONLY]):
        N = Scene(F, 2.5, 4900, NIR, nf=72, packets=600000, t_packets=60000); c = view(inc, 2000, 11.5 if 'double' not in name else 24, 1000, 700, az=-25); au = 50 / (2000 * c.scale); bar = (au, '50 au')
        if inc < 0:
            p = np.array([40 * math.cos(-1.2), 40 * math.sin(-1.2), 0]); c = Camera(p + np.array([18, -34, 24]), p * 0.93, (0, 0, 1), 34, px(1000), px(700)); bar = (5 / (45 * c.scale), '5 au')
        I = light(N, c, NIR, cover=0.0, density=0.15, seed=4)
        r2 = 1.0; out.append(label(develop(glare(I, share=0.01), level(I, 78 if inc >= 0 else 50), 45), name, 'near infrared, star masked', bar))
        M = Scene(F, 2.5, 4900, MM, scat=False, t_packets=60000); K = beam(kelvin(M.render(c)[0][..., 0], 1250), 1.8 * Q if inc >= 0 else 0.7)
        out.append(label(heat(K, 0, np.percentile(K, 99.8)), name, f'1.25 mm, 0 to {np.percentile(K, 99.8):.0f} K, ' + ('5 au beam' if inc >= 0 else 'no beam blur'), bar))
    _parts('kinds', out, 2, 8, 4, 'kinds-of-disc.jpg')


def cradle():
    """A protostar in its falling envelope, and the same place during an outburst."""
    out = []; jobs = [(k, um, nm) for k in range(3) for um, nm in ((VIS, 'visible'), (NIR, 'near infrared'))]
    case = (('Class 0 (0.08 Myr)', 60, 3000, 42, 6, 4000), ('Class I (0.35 Myr)', 60, 900, 85, 3, 4000), ('Class I in outburst, 90 times brighter', 60, 900, 85, 270, 6500))
    for k, um, nm in (jobs if ONLY is None else [jobs[i] for i in ONLY]):
        name, disc, env, ang, L, Te = case[k]
        F = disc_params(disc, 45, 0.15 * math.sqrt(L), h100=10, flare=1.2, h_mm=0.25, r_mm=45, noise_amp=0.3, seed=9, envelope=env, env_radius=1700, cavity_angle=math.radians(ang), f_large=0.9)
        S = Scene(F, L, Te, um, nf=48, packets=2400000 if k == 0 else 900000, t_packets=40000); c = view(68, 14000, 34, 1000, 760, az=10); c.r, c.u = c.r * math.cos(.35) + c.u * math.sin(.35), c.u * math.cos(.35) - c.r * math.sin(.35)
        I = light(S, c, um, density=0.08, seed=6, fine=0.35); mid = level(I, 88) / (90 if k == 2 else 1)
        out.append(label(develop(glare(I, share=0.01), mid, 60), name, nm + (', same exposure as before the outburst' if k == 2 else ''), (1000 / (14000 * c.scale), '1000 au')))
    _parts('cradle', out, 1, 6, 2, 'cradle-and-outburst.jpg')


def gas():
    """Carbon monoxide channel maps and the velocity field."""
    F = disc_params(90, 75, 0.3, h100=9.5, flare=1.22, h_mm=0.1, r_mm=85, noise_amp=0.0, gaps=[(48, 7, .2, .04), (85, 9, .4, .1)])
    S = Scene(F, 1.8, 4500, (1.65,)); c = view(47, 20000, 3.0, 1000, 700, az=0); v = np.round(np.arange(-4.2, 4.21, 0.2), 6)
    I, cont = lines.cube(S, c, 1.2, v, turb=0.06); T = np.maximum(lines.kelvin(I) - lines.kelvin(cont)[..., None], 0); T = beam(T, 2.0 * Q)
    out = [label(heat(T[..., k], 0, 90, 0.8), f'{v[k] + 0.0:+.1f} km/s' if v[k] else 'at rest', 'CO 2-1, 0 to 90 K' if k == 9 else '') for k in (9, 12, 15, 18, 21, 27)]
    m0 = T.sum(-1); m1 = (T * v).sum(-1) / np.maximum(m0, 1e-9); cm = matplotlib.colormaps['RdBu_r'](np.clip(m1 / 5 + 0.5, 0, 1))[..., :3]
    out.append(label(heat(m0, 0, np.percentile(m0, 99.7), 0.8), 'All velocities added', 'the two CO surfaces and the cold midplane'))
    out.append(label(cm * np.clip(m0 / np.percentile(m0, 75), 0, 1)[..., None], 'Mean velocity', 'red recedes, blue approaches, +-2.5 km/s'))
    save(grid(out, 4), 'gas-in-motion.jpg')


def debris():
    """Four thin, old discs."""
    out = []; N = belts.NB
    def row(**k):
        r = np.zeros(N); r[[belts.R0, belts.WIDTH, belts.HR, belts.TAU, belts.HALO, belts.LUMP, belts.INNER, belts.SEED]] = 100, 30, .04, 1e-3, .12, .3, 5, 3
        for a, b in k.items(): r[getattr(belts, a)] = b
        return r
    def shot(name, sub, B, c, L, Te, um, q, cover, bar=None, depth=40, n=64, dens=0.5):
        I, T = belts.image(np.array(B), c, L, Te, um, n); I = I / white(um) + sky(c, um, 12, density=dens)
        rs = math.sqrt(L) * (TSUN / Te)**2 * RSUN / AU; x, y, z = c.project((0, 0, 0))
        if cover: 
            from pic import _splat; _splat(I, np.array([x]), np.array([y]), (np.array([planck(C * 1e6 / u, Te) for u in um]) / white(um) * math.pi * (rs / np.linalg.norm(c.eye) / c.scale)**2 * cover)[None])
        out.append(label(develop(glare(I, share=0.004), level(belts.image(np.array(B), c, L, Te, um, 24)[0] / white(um), q), depth), name, sub, bar))
    c = view(89.2, 6000, 10, 1600, 900); c.r, c.u = c.r * math.cos(.5) + c.u * math.sin(.5), c.u * math.cos(.5) - c.r * math.sin(.5)
    shot('A needle: edge-on belt with a second, tilted plane', 'visible light, star masked; 20 Myr, 1.75 suns', [row(R0=105, WIDTH=70, TAU=2.2e-3, HR=.035, HALO=.35), row(R0=62, WIDTH=50, TAU=1.6e-3, HR=.03, INC=math.radians(6), NODE=0.0)], c, 8.7, 8000, VIS, 97, 0, (200 / (6000 * c.scale), '200 au'))
    shot('A narrow, off-centre ring', 'visible light, star masked; the planet inside gives it e = 0.12', [row(R0=135, WIDTH=16, TAU=2e-3, HR=.02, ECC=.12, PERI=2.4, HALO=.10, LUMP=.35)], view(65, 6000, 5.2, 1600, 900, az=30), 16, 8600, VIS, 86, 0, None)
    shot('Two belts and clumps held by a planet', 'visible light, star masked', [row(R0=90, WIDTH=22, TAU=1.5e-3, CLUMP=.7, CLN=2, CLPHI=.8, HR=.03), row(R0=14, WIDTH=6, TAU=2e-3, HALO=0, INNER=2)], view(35, 5000, 4.6, 1600, 900), 6, 7500, VIS, 86, 0, None)
    # From a planet at 1 au in a dusty system, looking 60 degrees from the sun just after dusk: 5 times our own zodiacal cloud.
    z = row(); z[:] = 0; z[belts.R0], z[belts.TAU], z[belts.KINDB], z[belts.INNER], z[belts.WIDTH] = 1.0, 2.0e-7, 1, .03, 1
    a = math.radians(38); e = np.array([0, -1.0, 0.004]); c = Camera(e, e + np.array([math.sin(a), math.cos(a), 0.30]), (0, 0, 1), 62, px(1600), px(900))
    shot('Zodiacal light from 1 au, 5 times our own dust', 'visible light; the star is 38 degrees left of centre, out of view', [z], c, 1.0, 5772, VIS, 90, 0, None, 25, 96, 1.0)
    save(grid(out, 2), 'debris-discs.jpg')


def _pick(m=1.0, feh=0.12):
    """A Sun-like star with a long-lived, ringed disc, small inner planets and two outer giants."""
    best = None
    for k in range(6000):
        ms = sy.mature(m, feh, k)
        g = [p for p in ms['planets'] if 60 < p.mass < 1000 and 3 < p.a < 40]; inn = [p for p in ms['planets'] if p.a < 2.5]
        if len(g) < 2 or max(p.mass for p in ms['planets']) > 1000 or len(inn) < 3 or any(p.mass > 30 for p in inn): continue
        life = sy.disc_life(Rand(k), m)
        if not 3.5 < life < 9: continue
        s = sy.at(ms, m, feh, k, 1.0)
        score = min(s.disc.dust, 60) + 25 * sum(q[3] < 0.35 and 8 < q[0] < 0.9 * s.disc.r_mm for q in s.disc.gaps) - 40 * (s.disc.warp_tilt > 0)
        if best is None or score > best[0]: best = (score, k)
    return best[1]


def ages():
    """One generated system at five ages: light, millimetre glow and a map of what orbits where."""
    import matplotlib.pyplot as plt
    key = _pick(); print('key', key); out = []; w, h = 1000, 620
    A = (0.1, 1, 10, 100, 5000)
    for age in (A if ONLY is None else [A[i] for i in ONLY]):
        s = sy.generate(1.0, 0.12, age, key); d = s.disc; t = f'{age:g} million years'
        print(age, d.phase, f'dust {d.dust:.1f} gas {d.gas:.0f} rc {d.rc:.0f} gaps {len(d.gaps)}', [f'{p.mass:.2g}@{p.a:.2f}' for p in s.planets], [f'{b.r:.0f} L{b.lum:.0e}' for b in s.belts])
        if d.phase != 'none':
            F = from_record(s, 0.25); L = s.lum + s.accretion_lum; far = 9000 if d.envelope > 0.05 else 2000; fov = 17 if far == 2000 else 38
            c = view(55, far, fov, w, h, az=20); bar = 1000 if far == 9000 else 100; au = bar / (far * c.scale)
            S = Scene(F, L, s.teff, NIR, nf=1 if not d.spirals else 64, t_packets=80000, packets=900000); I = light(S, c, NIR, cover=0.0 if far == 2000 else 1.0, density=0.12)
            out.append(label(develop(glare(I, share=0.01), level(I, 94), 45), t, f'near infrared; {d.dust:.0f} Earth masses of dust, light {L:.1f} suns', (au, f'{bar} au')))
            c = view(55, 2000, 11, w, h, az=20); M = Scene(F, L, s.teff, MM, scat=False, t_packets=80000); K = beam(kelvin(M.render(c)[0][..., 0], 1250), 1.6 * Q)
            out.append(label(heat(K, 0, np.percentile(K, 99.8)), t, f'1.25 mm, 0 to {np.percentile(K, 99.8):.0f} K', (50 / (2000 * c.scale), '50 au')))
        else:
            B = belts.rows(s, zodi=0.0); R = max(b.r for b in s.belts); dist = 25 * R; c = view(55, dist, 8.5, w, h, az=20)
            bar = 50; au = bar / (dist * c.scale); peak = max(b.tau for b in s.belts)
            I = belts.image(B, c, s.lum, s.teff, VIS, 64)[0] / white(VIS); mid = level(I, 85); I = I + sky(c, VIS, 5, density=0.06)
            out.append(label(develop(glare(I, share=0.01), mid, 40), t, f'visible light, star masked; the brightest belt catches {1e6 * max(b.lum for b in s.belts):.2g} millionths of the starlight', (au, '50 au')))
            J = belts.image(B, c, s.lum, s.teff, (1250.0,), 64)[0][..., 0]; K = beam(kelvin(J, 1250) * 1e3, 3 * Q); mx = np.percentile(K, 99.8)
            out.append(label(heat(K, 0, mx), t, f'1.25 mm, 0 to {mx:.2g} mK', (au, '50 au')))
        out.append(orbits_map(s, t, w, h))
    _parts('ages', out, 3, 5, 3, 'one-system-five-ages.jpg')


def orbits_map(s, title, w, h):
    """Distance along a log axis: planets by size and make-up, moons as a count, belts and disc as bands."""
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(w / 140, h / 140), dpi=140 * Q, facecolor='#191919'); ax.set_facecolor('#191919')
    ax.set_xscale('log'); ax.set_xlim(0.03, 300); ax.set_yscale('log'); ax.set_ylim(0.008, 8000)
    d = s.disc
    if d.phase != 'none':
        r = np.geomspace(max(d.r_in, d.cavity, 0.031), min(3 * d.rc, 299), 300)
        ax.fill_between(r, 0.008, 0.008 * (1 + 60 * (r / d.rc)**-0.5 * np.exp(-r / d.rc)), color='#383838', lw=0); ax.text(max(r[0], .04) * 1.1, 0.0115, 'gas and dust disc', color='#9c9c9c', fontsize=11)
    for b in s.belts: ax.axvspan(b.r - b.width / 2, b.r + b.width / 2, color='#383838', lw=0); ax.text(b.r, 3500, 'icy belt' if b.parent == 'icy' else 'rocky belt', color='#9c9c9c', fontsize=10, ha='center')
    col = lambda p: '#338ced' if p.gas < 0.01 else '#00a888' if p.gas < 0.5 else '#e76624'
    for p in s.planets:
        ax.plot([p.a * (1 - p.e), p.a * (1 + p.e)], [p.mass] * 2, color='#9c9c9c', lw=1.2)
        ax.scatter([p.a], [p.mass], s=30 + 34 * p.radius**1.3, color=col(p), edgecolor='#191919', lw=1.5, zorder=3)
        if p.moons and p.mass > 0.02: ax.annotate(f'{len(p.moons)} moon' + 's' * (len(p.moons) > 1), (p.a, p.mass), (0, -20 - p.radius), textcoords='offset points', ha='center', color='#9c9c9c', fontsize=9)
    for n, c in (('rock', '#338ced'), ('rock with a gas envelope', '#00a888'), ('gas giant', '#e76624')): ax.scatter([], [], s=70, color=c, label=n)
    ax.legend(loc='upper left', bbox_to_anchor=(0, 0.93), frameon=False, labelcolor='#efefef', fontsize=11)
    ax.set_xlabel('distance from the star, au', color='#9c9c9c', fontsize=12); ax.set_ylabel('mass, Earths', color='#9c9c9c', fontsize=12)
    ax.tick_params(colors='#9c9c9c', labelsize=11); ax.xaxis.set_major_formatter('{x:g}'); ax.yaxis.set_major_formatter('{x:g}')
    for k in ax.spines: ax.spines[k].set_visible(False)
    ax.grid(color='#383838', lw=0.6); ax.set_axisbelow(True)
    ax.set_title(f'{title}: {len(s.planets)} bod{'y' if len(s.planets) == 1 else 'ies'}, star {s.star_mass:.2f} suns, light {s.lum:.2g} suns', color='#efefef', fontsize=14, loc='left')
    fig.tight_layout(); fig.canvas.draw(); a = np.asarray(fig.canvas.buffer_rgba())[..., :3]; plt.close(fig)
    from PIL import Image
    return Image.fromarray(a).resize((px(w), px(h)), Image.LANCZOS)


def statistics():
    """The generator against published numbers."""
    import matplotlib.pyplot as plt, population as pop
    n = 20000; D = {c: pop.draw(c, n)[0] for c in 'FGKM'}; ink, dim, blue, orange = '#191919', '#666666', '#257de0', '#f47230'
    plt.rcParams.update({'font.size': 11, 'axes.edgecolor': dim, 'axes.labelcolor': dim, 'xtick.color': dim, 'ytick.color': dim, 'text.color': ink})
    fig, A = plt.subplots(2, 3, figsize=(18, 11), dpi=110 * Q, facecolor='white')
    # 1 rates against papers
    big = lambda c, lo, hi: np.sum((D[c]['kind'] == 4) & (D[c]['mass'] > 30) & (D[c]['a'] > lo) & (D[c]['a'] < hi)) / n
    mean = lambda f: (f('G') + f('K')) / 2
    rows = [('G: 0.5-16 Earth radii, under 400 d', pop.rate(D['G'], n, (.5, 16), (.78, 400)), 1.67, .16, .21), ('K: same', pop.rate(D['K'], n, (.5, 16), (.78, 400)), 2.56, .24, .29),
            ('F: same', pop.rate(D['F'], n, (.5, 16), (.78, 400)), .89, .16, .23), ('M: 1-4 radii, under 200 d', pop.rate(D['M'], n, (1, 4), (.5, 200)), 2.5, .2, .2),
            ('M: 1-1.5 radii, under 50 d', pop.rate(D['M'], n, (1, 1.5), (.5, 50)), .56, .05, .06), ('M: 1.5-2 radii, under 50 d', pop.rate(D['M'], n, (1.5, 2), (.5, 50)), .46, .05, .07),
            ('G, K: giants at 2-8 au', mean(lambda c: big(c, 2, 8)), .14, None, None), ('G, K: giants at 8-32 au', mean(lambda c: big(c, 8, 32)), .09, None, None)]
    ax = A[0, 0]; y = np.arange(len(rows))[::-1]
    ax.errorbar([r[2] for r in rows], y + .12, xerr=[[r[3] or 0 for r in rows], [r[4] or 0 for r in rows]], fmt='o', ms=9, color=orange, label='published'); ax.plot([r[1] for r in rows], y - .12, 'o', ms=9, color=blue, label='this generator')
    ax.set_yticks(y, [r[0] for r in rows]); ax.set_xscale('log'); ax.set_xlim(.05, 5); ax.xaxis.set_major_formatter('{x:g}'); ax.set_xlabel('planets per star'); ax.legend(frameon=False, loc='lower right'); ax.set_title('Planets per star', loc='left')
    # 2 radii
    ax = A[0, 1]; r = np.concatenate([D[c]['radius'][(D[c]['period'] < 100) & (D[c]['kind'] <= 2)] for c in 'GK']); b = np.geomspace(.6, 6, 46)
    ax.hist(r, b, weights=np.full(len(r), 100 / (2 * n)), color=blue, rwidth=.88); ax.set_xscale('log'); ax.set_xticks([.7, 1, 1.5, 2, 3, 4, 6], ['0.7', '1', '1.5', '2', '3', '4', '6']); ax.minorticks_off(); ax.set_ylim(0, ax.get_ylim()[1] * 1.12); ax.axvspan(1.7, 2.0, color='#efefef', zorder=0); ax.text(1.85, ax.get_ylim()[1] * .98, 'measured gap', ha='center', va='top', color=dim)
    ax.set_xlabel('radius, Earths'); ax.set_ylabel('planets per 100 stars, per bin'); ax.set_title('Two sizes of small planet (G and K stars, under 100 d)', loc='left')
    # 3 period-radius
    ax = A[0, 2]; k = (D['G']['kind'] == 1); q = np.random.default_rng(1).permutation(np.flatnonzero(k))[:5000]; ax.scatter(D['G']['period'][q], D['G']['radius'][q], s=8, color=blue, alpha=.5, lw=0)
    P = np.geomspace(1, 300, 50); ax.plot(P, 1.9 * (P / 10)**-.10, color=orange, lw=2); ax.text(1.05, 2.55, 'measured gap, P^-0.10', color=ink, va='bottom'); ax.set_xscale('log'); ax.set_yscale('log'); ax.set_ylim(.6, 6); ax.set_xlim(1, 300)
    ax.set_yticks([.7, 1, 1.5, 2, 3, 4], ['0.7', '1', '1.5', '2', '3', '4']); ax.minorticks_off(); ax.xaxis.set_major_formatter('{x:g}'); ax.set_xlabel('period, days'); ax.set_ylabel('radius, Earths'); ax.set_title('Starlight strips the closer, lighter ones', loc='left')
    # 4 multiplicity
    ax = A[1, 0]; d = {c: np.concatenate([D[x][c] + (i * n if c == 'star' else 0) for i, x in enumerate('FGK')]) for c in pop.COLS}; m = pop.transits(d, 3 * n)[1]; x = np.arange(1, 5)
    kep = np.array([1637, 346, 119, 43]); ax.bar(x - .2, m[1:5] / m[1], .36, color=blue, label='this generator'); ax.bar(x + .2, kep / kep[0], .36, color=orange, label='Kepler'); ax.set_yscale('log'); ax.set_ylim(.01, 1.5); ax.set_xticks(x); ax.yaxis.set_major_formatter('{x:g}')
    ax.set_xlabel('planets seen to transit in one system'); ax.set_ylabel('systems, relative to one planet'); ax.legend(frameon=False); ax.set_title('Too many pairs and triples seen, by about a half', loc='left')
    # 5 mass-radius
    ax = A[1, 1]; q = np.random.default_rng(2).permutation(len(D['G']['mass']))[:7000]; ax.scatter(D['G']['mass'][q], D['G']['radius'][q], s=7, color=blue, alpha=.45, lw=0, label='this generator')
    sun = dict(Mercury=(.0553, .383), Venus=(.815, .95), Earth=(1, 1), Mars=(.107, .532), Jupiter=(317.8, 10.97), Saturn=(95.2, 9.14), Uranus=(14.5, 3.98), Neptune=(17.1, 3.87))
    ax.scatter([v[0] for v in sun.values()], [v[1] for v in sun.values()], s=70, color=orange, edgecolor='white', lw=1.5, zorder=3, label='Solar System')
    for a, v in sun.items():
        if a in ('Mercury', 'Mars', 'Earth', 'Saturn', 'Jupiter', 'Neptune'): ax.annotate(a, v, (8, -13), textcoords='offset points')
    ax.set_xscale('log'); ax.set_yscale('log'); ax.xaxis.set_major_formatter('{x:g}'); ax.yaxis.set_major_formatter('{x:g}'); ax.set_xlabel('mass, Earths'); ax.set_ylabel('radius, Earths'); ax.legend(frameon=False, loc='upper left'); ax.set_title('Mass and radius', loc='left')
    # 6 resonance by age
    ax = A[1, 2]; f = pop.near_resonance(1.0, (50, 500, 5000), 2500); x = np.arange(3); pub = [(.70, .15), (.24, .08), (.15, .02)]
    ax.errorbar(x + .06, [p[0] for p in pub], [p[1] for p in pub], fmt='o', ms=10, color=orange, label='published'); ax.plot(x - .06, list(f.values()), 'o', ms=10, color=blue, label='this generator'); ax.set_xticks(x, ['50 Myr', '500 Myr', '5,000 Myr']); ax.set_ylim(0, 1); ax.set_xlim(-.4, 2.4)
    ax.set_ylabel('share of neighbours near resonance'); ax.legend(frameon=False); ax.set_title('Resonant chains break with age', loc='left')
    for ax in A.flat:
        for k in ('top', 'right'): ax.spines[k].set_visible(False)
        ax.grid(color='#efefef'); ax.set_axisbelow(True)
    fig.tight_layout(pad=2.0); fig.canvas.draw(); a = np.asarray(fig.canvas.buffer_rgba())[..., :3]
    from PIL import Image
    save(Image.fromarray(a), 'generator-statistics.png')


if __name__ == '__main__':
    t = time.time(); globals()[sys.argv[1]](); print(f'{time.time() - t:.0f} s')
