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
            ('0.6 light years', (0, -36000, 14000), (0, 0, 0), 24, None, 'a bright star; its disc is 25 pixels wide and lost in the glare'),
            ('8,000 au', (0, -7300, 3300), (0, 0, 0), 14, 93, 'the disc is a small oval in the glare'),
            ('700 au', (150, -640, 235), (0, 0, 0), 48, 82, 'rings, the bright near side, the far wall of each gap'),
            ('75 au from the star, 22 au above the disc', (20, -72, 22), (-6, 0, 2), 62, 72, 'looking across the 52 au gap to the star')):
        c = Camera(eye, tgt, (0, 0, 1), fov, px(w), px(h)); I = light(S, c, VIS, seed=8, density=1.0, fine=0.2)
        clean = S.render(c, 0.5)[0] / white(VIS); mid = level(clean, q) if q else 6e-11
        out.append(label(develop(glare(I, share=0.03, knee=2.0), mid, 60), name, "visible light: " + sub))
    save(grid(out, 2), 'approach-visible.jpg')


def kinds():
    """Six discs, near infrared and millimetre: what planets, companions and tilted centres do."""
    h = lambda r: 0.095 * (r / 100)**0.22
    base = dict(h100=9.5, flare=1.22, h_mm=0.1, noise_amp=0.25)
    J = 9.54e-4; cases = [
        ('Spiral arms: a 6 Jupiter-mass planet at 115 au', disc_params(70, 55, 0.2, r_mm=60, spirals=[(115, 0.6, 6 * J, h(115))], gaps=[(115, 24, .05, .02)], **base), 28),
        ('A cleared centre: transition disc, ring at 45 au', disc_params(60, 60, 0.3, r_mm=85, cavity=42, cavity_depth=2e-4, **base), 40),
        ('A tilted inner disc (30 degrees) throws two shadows', disc_params(70, 60, 0.2, r_mm=80, warp=(6.0, math.radians(30), 0.5, 0.05), gaps=[(9, 4, .02, .01)], **base), 25),
        ('A slight tilt (6 degrees): one broad shadow side', disc_params(70, 60, 0.2, r_mm=80, warp=(7.0, math.radians(6), 2.2, 0.08), gaps=[(9, 4, .05, .02), (48, 6, .5, .1)], **base), 12),
        ('Sand trapped in a crescent at 62 au', disc_params(60, 55, 0.3, r_mm=62, cavity=36, cavity_depth=3e-3, arcs=[(62, 7, 0.75, 14, 3.9)], **base), 30),
        ('Two Saturn-mass planets at 22 and 58 au', disc_params(80, 60, 0.2, r_mm=85, gaps=[(22, 4.5, .15, .02), (58, 11, .12, .02)],
                      spirals=[(22, 2.2, 3e-4, h(22)), (58, 5.0, 3e-4, h(58))], **base), 48)]
    out = []
    for name, F, inc in cases:
        N = Scene(F, 2.5, 4900, NIR, nf=72, packets=1600000, t_packets=100000); c = view(inc, 2000, 11.5, 1000, 700, az=-25); au = 50 / (2000 * c.scale)
        I = light(N, c, NIR, cover=0.0, density=0.15, seed=4)
        r2 = 1.0; out.append(label(develop(glare(I, share=0.01), level(I, 78), 45), name, 'near infrared, star masked', (au, '50 au')))
        M = Scene(F, 2.5, 4900, MM, scat=False, t_packets=100000); K = beam(kelvin(M.render(c)[0][..., 0], 1250), 1.8 * Q)
        out.append(label(heat(K, 0, np.percentile(K, 99.8)), name, f'1.25 mm, 0 to {np.percentile(K, 99.8):.0f} K, 5 au beam', (au, '50 au')))
    save(grid(out, 4), 'kinds-of-disc.jpg')


def cradle():
    """A protostar in its falling envelope, and the same place during an outburst."""
    out = []
    for age, name, disc, env, ang, L in ((0, 'Class 0 (0.08 Myr)', 60, 5200, 38, 6), (1, 'Class I (0.35 Myr)', 60, 900, 85, 3), (2, 'Class I in outburst (90 times brighter)', 60, 900, 85, 270)):
        F = disc_params(disc, 45, 0.15 * math.sqrt(L), h100=10, flare=1.2, h_mm=0.25, r_mm=45, noise_amp=0.3, seed=9, envelope=env, env_radius=2600, cavity_angle=math.radians(ang))
        for um, nm in ((VIS, 'visible'), (NIR, 'near infrared')):
            S = Scene(F, L, 4000 if age < 2 else 6500, um, packets=1500000, t_packets=80000); c = view(72, 14000, 24 if age == 0 else 20, 1000, 1000, az=10); c.r, c.u = c.r * math.cos(.35) + c.u * math.sin(.35), c.u * math.cos(.35) - c.r * math.sin(.35)
            I = light(S, c, um, density=0.5, seed=6); au = 1000 / (14000 * c.scale)
            if age != 2 or um is VIS: keep = level(I, 88)
            if age == 1: ref = {**(ref if um is NIR else {}), nm: keep}
            mid = ref[nm] if age == 2 else keep
            out.append(label(develop(glare(I, share=0.01), mid, 60), name, nm + (', same exposure as before the outburst' if age == 2 else ''), (au, '1000 au')))
    save(grid(out, 2), 'cradle-and-outburst.jpg')


def gas():
    """Carbon monoxide channel maps and the velocity field."""
    F = disc_params(90, 75, 0.3, h100=9.5, flare=1.22, h_mm=0.1, r_mm=85, noise_amp=0.0, gaps=[(48, 7, .2, .04), (85, 9, .4, .1)])
    S = Scene(F, 1.8, 4500, (1.65,)); c = view(47, 20000, 2.3, 1000, 700, az=0); v = np.arange(-4.2, 4.21, 0.3)
    I, cont = lines.cube(S, c, 1.2, v, turb=0.06); T = np.maximum(lines.kelvin(I) - lines.kelvin(cont)[..., None], 0); T = beam(T, 2.0 * Q)
    out = [label(heat(T[..., k], 0, 45, 0.8), f'{v[k]:+.1f} km/s', 'CO 2-1, 0 to 45 K' if k == 2 else '') for k in range(2, 13, 2)]
    m0 = T.sum(-1); m1 = (T * v).sum(-1) / np.maximum(m0, 1e-9); cm = matplotlib.colormaps['RdBu_r'](np.clip(m1 / 5 + 0.5, 0, 1))[..., :3]
    out.append(label(heat(m0 * 0.3, 0, np.percentile(m0, 99.7) * 0.3, 0.8), 'All velocities added', 'the two CO surfaces and the cold midplane'))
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
    # From a planet at 1 au in a dusty system, looking 60 degrees from the sun just after dusk: 30 times our own zodiacal cloud.
    z = row(); z[:] = 0; z[belts.R0], z[belts.TAU], z[belts.KINDB], z[belts.INNER], z[belts.WIDTH] = 1.0, 2.5e-6, 1, .03, 1
    a = math.radians(38); e = np.array([0, -1.0, 0.004]); c = Camera(e, e + np.array([math.sin(a), math.cos(a), 0.30]), (0, 0, 1), 75, px(1600), px(900))
    shot('Zodiacal light from 1 au, 30 times our own dust', 'visible light; the star is 38 degrees left of centre, out of view', [z], c, 1.0, 5772, VIS, 90, 0, None, 25, 96, 1.0)
    save(grid(out, 2), 'debris-discs.jpg')


if __name__ == '__main__':
    t = time.time(); globals()[sys.argv[1]](); print(f'{time.time() - t:.0f} s')
