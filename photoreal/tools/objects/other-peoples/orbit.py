"""What each people shows from orbit: python3 orbit.py plan.json OUTDIR [names]. Our own small tracer: a sphere with land grown from noise, a thin air that scatters once, clouds, a low sun; the settlements are the plots of
the same plan file, averaged over a picture cell (their true reflectance, shade or warmth), and what they send down wind or stream. True sizes: where a town is smaller than a cell it changes that cell by its share and no more.
APPROXIMATE: flat-sheet clouds, single scattering, no terrain relief beyond shading. Writes NAME-orbit.png and NAME-orbit-band.png."""
import json, math, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1600, 1000; PLAN = {q['id']: q for q in json.load(open(sys.argv[1]))}; OUT = sys.argv[2]; F = ImageFont.load_default
def grid(seed):
    r = np.random.RandomState(seed); return r.rand(64, 64, 64).astype(np.float32)
G = {}
def noise(p, s):
    g = G.setdefault(s, grid(s)); i = np.floor(p).astype(int); f = p - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + g[(i[..., 0] + a) & 63, (i[..., 1] + b) & 63, (i[..., 2] + c) & 63] * (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
    return o * 2 - 1
def fbm(p, s, n=7, k=.52): return sum(noise(p * 2.03 ** i + 7.1 * i, s + i) * k ** i for i in range(n))
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); mix = lambda a, b, t: np.array(a) * (1 - t[..., None]) + np.array(b) * t[..., None]
unit = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
#            radius km, height km, tilt of view, fov, sun (az from view, el at centre), star colour, air: Rayleigh depth rgb, haze
SEE = dict(umbrel=dict(R=5900, h=16, down=42, fov=36, sun=(62, 14), star=(1.45, .92, .48), air=(.07, .15, .36), haze=.05), thrum=dict(R=6900, h=420, down=24, fov=40, sun=(48, 9), star=(1.12, 1, .84), air=(.12, .25, .56), haze=.20),
           weft=dict(R=6300, h=1100, down=43, fov=46, sun=(-52, 26), star=(1, 1, 1), air=(.045, .098, .23), haze=.05), pend=dict(R=6100, h=40, down=38, fov=36, sun=(74, 20), star=(1.18, 1, .78), air=(.09, .19, .44), haze=.09), latch=dict(R=6200, h=12, down=52, fov=34, sun=(-66, 13), star=(.95, 1, 1.08), air=(.045, .098, .23), haze=.04), toll=dict(R=10800, h=300, down=30, fov=40, sun=(0, -90), star=(0, 0, 0), air=(0, 0, 0), haze=0))
WORD = dict(umbrel='UMBREL from 16 km: pale towns on the slopes that face the sun, fields below, frost behind every ridge', thrum='THRUM from 420 km: the cloud over the city is its own warm breath', weft='WEFT from 1100 km: bands of bloom down stream of each city', pend='PEND from 40 km: the town cannot be seen; only the gorge', latch='LATCH from 12 km: a river bank. The nest cannot be told from the ground', toll='TOLL: nothing to see. Hardly any light leaves this world, and that from the vents')
BAND = dict(umbrel=('10 um: sunlit fronts and frozen strips', 'heat'), thrum=('10 um: the city and its plume, 60 K warmer than the cloud tops round it', 'heat'), weft=('ratio of blue to green light: how much grows in the water', 'bloom'), pend=('10 um: the gorge is cool; the town is too small to show from here', 'heat'), latch=('10 um, winter night: one nest at -5 C on a plain at -18 C', 'heat'), toll=('4 um through the one clear window of the air: vents, and town stone warmed by them', 'heat'))
def draw(n):
    S = SEE[n]; R, h = S['R'], S['h']; e = np.array([0, 0, R + h]); dn = math.radians(S['down']); t = math.tan(math.radians(S['fov']) / 2); f = np.array([math.cos(dn), 0, -math.sin(dn)]); r = np.array([0, -1., 0]); u = np.cross(r, f); X, Y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, (1 - (np.arange(H) + .5) / H * 2) * H / W); d = unit(f + r * (X * t)[..., None] + u * (Y * t)[..., None])
    b = d @ e; q = b * b - (e @ e - R * R); hit = (q > 0) & (b < 0); s = np.where(hit, -b - np.sqrt(np.maximum(q, 0)), 0); p = e + d * s[..., None]; m = unit(p); a0, el = map(math.radians, S['sun']); cy = f * 1.; c0 = e + f * ((R + h - R) / math.sin(dn)); mid = unit(c0[None])[0]; east = unit(np.cross(np.array([0, 1., 0]), mid)[None])[0]; north = np.cross(mid, east); sun = math.cos(el) * (math.cos(a0) * east + math.sin(a0) * north) + math.sin(el) * mid
    x, y = (p @ east) - (c0 @ east), (p @ north); mu = m @ sun; cell = s * 2 * t / W / np.maximum(.08, -(d * m).sum(-1)); star = np.array(S['star']); km = max(h, 1.)
    def town(cx, cy, val, back):  # share of each cell that is roof, from the plots of the plan
        o = np.zeros((H, W)); L = PLAN[n]['lots']
        for l in L: rr = math.sqrt(max(l['len'] * l['wide'], 1)) / 2000; dx, dy = x - cx - l['x'] / 1000, y - cy - l['y'] / 1000; w = np.maximum(cell * .7, rr); g = np.exp(-(dx * dx + dy * dy) / (2 * (w * .6) ** 2)); o += g * np.minimum(1, rr * rr * 4 / (w * w * 2.26))
        return np.clip(o, 0, 1)
    P3 = np.stack([x, y, 0 * x], -1); L = km * .5; relief = fbm(P3 / L + 3, 11, 9, .56); ex = cell; relx = fbm((P3 + np.stack([.02 * L + 0 * x, 0 * x, 0 * x], -1)) / L + 3, 11, 9, .56); rely = fbm((P3 + np.stack([0 * x, .02 * L + 0 * x, 0 * x], -1)) / L + 3, 11, 9, .56); gx, gy = (relx - relief) / .02, (rely - relief) / .02
    amp = dict(umbrel=.045, thrum=.02, weft=0, pend=.07, latch=.018, toll=.1)[n]; nn = unit(m - east * (gx * amp)[..., None] - north * (gy * amp)[..., None]); mun = np.clip(nn @ sun, 0, 1); T = 288 + 0 * x; glint = 0
    v = fbm(P3 / (L * .23) + 9, 31, 6)
    if n == 'umbrel':
        A = mix((.045, .040, .042), (.17, .12, .085), sm(-.3, .55, v + relief * .5)); sea = sm(-.16, -.19, relief); A = mix((1, 1, 1), (1, 1, 1), sea) * A * (1 - sea)[..., None] + np.array([.02, .025, .035]) * sea[..., None]; shade = sm(.10, -.02, mun) * (1 - sea); A = A * (1 - .5 * shade[..., None]) + .5 * shade[..., None] * np.array([.62, .66, .72]); T = 272 + 16 * mun * (1 - sea) + 8 * sea
        for i in range(26):
            R0 = np.random.RandomState(i); cx, cy = (0, 0) if i == 0 else ((R0.rand() - .5) * 34, (R0.rand() - .5) * 26)
            if sea.flat[np.argmin((x - cx) ** 2 + (y - cy) ** 2)] > .02: continue  # nobody of this people builds on water
            k = town(cx, cy, 0, 0) * (1 if i == 0 else .8); A = A * (1 - k[..., None]) + np.array([.46, .36, .27]) * k[..., None]; T = T * (1 - k) + (293 * k); fld = np.exp(-(((x - cx) / .9) ** 2 + ((y - cy) / 1.3) ** 2)) * sm(-.1, .2, np.sin((y - cy) * 34 + 2 * v)); A = A * (1 - .5 * fld[..., None]) + .5 * fld[..., None] * np.array([.10, .085, .035]); mun = mun * (1 - k) + np.maximum(mun, .55) * k
    elif n == 'thrum':
        A = mix((.05, .055, .035), (.24, .17, .10), sm(-.35, .5, v)); T = 306 + 3 * v
    elif n == 'weft':
        A = np.zeros((H, W, 3)) + np.array([.012, .036, .062]); isl = 0; w0 = 1.6 * fbm(P3 / 420 + 1, 51, 4); w1 = fbm(P3 / 260 + 40, 61, 5); B = 0 * x
        for i in range(16): R0 = np.random.RandomState(100 + i); cx, cy = (-120, 40) if i == 0 else ((R0.rand() - .35) * 1700, (R0.rand() - .5) * 1500); dx, dy = -(x - cx), (y - cy) + 70 * w0 * np.clip((-(x - cx)) / 200, 0, 2) + 28 * w1 * np.clip((-(x - cx)) / 60, 0, 1.5); wd = 7 + .085 * np.clip(dx, 0, 1e9); B += np.exp(-(dy / wd) ** 2) * sm(-4, 14, dx) * np.exp(-np.clip(dx, 0, 1e9) / 620) * (.55 + .45 * np.sin(dx / 23 + 5 * w1)) * (.7 + .5 * v)
        B = np.clip(B, 0, 1.2); A = A + B[..., None] * np.array([.020, .150, .045]); T = B; hv = unit(sun - d); nh = np.clip((m * hv).sum(-1), 0, 1); glint = .55 * np.exp(-(1 - nh) / .010) * (mu > 0)
    elif n in ('pend', 'latch'):
        if n == 'pend':
            g = np.abs(y - 1.6 * np.sin(x / 5) - .8 * v); g2 = np.abs(x * .5 + y * .4 + 6 - 1.2 * v); c = np.minimum(g, g2 + .1); gorge = sm(.055, .03, c); ed = sm(.4, .05, c); A = mix((.30, .19, .12), (.44, .30, .19), sm(-.4, .4, v + .3 * np.sin(relief * 60))); A = A * (1 - .35 * ed[..., None]); mun = mun * (1 - gorge * .85); T = 289 + 4 * mun - 5 * gorge + 0 * v; k = np.exp(-((x / .06) ** 2)) * gorge; T = T + 6 * k * np.minimum(1, .02 / cell)
        else: A = mix((.20, .155, .085), (.34, .27, .15), sm(-.5, .5, v)); sp = sm(.35, .6, fbm(P3 / .25 + 5, 71, 4)); A = A + sp[..., None] * .10; bank = np.exp(-((y - .35 * np.sin(x * 1.7) - .1 * v) / .035) ** 2); mun = mun * (1 - .55 * bank); T = 255 + 2 * v; k = town(0, .0, 0, 0); A = A * (1 - k[..., None]) + np.array([.27, .185, .115]) * k[..., None]; hal = np.exp(-(x * x + y * y) / (2 * .05 ** 2)); A = A * (1 - .45 * hal[..., None]) + .45 * hal[..., None] * np.array([.22, .165, .11]); T = T * (1 - k) + 268 * k
    else:
        A = np.zeros((H, W, 3)); mun = 0 * x; T = 482 + 5 * v; E = np.zeros((H, W))
        for i in range(60): R0 = np.random.RandomState(500 + i); cx, cy = (0, 0) if i == 0 else ((R0.rand() - .4) * 900, (R0.rand() - .5) * 700 + 40 * math.sin(i)); rr = .004 * (1 + 30 * R0.rand() ** 6); w = np.maximum(cell, rr); g = np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * w * w)); E += g * np.minimum(1, (rr / w) ** 2); T = T + 300 * g * np.minimum(1, (rr / w) ** 2 * 8) + 9 * np.exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * 5. ** 2)) * (R0.rand() < .3)
    air = np.array(S['air']); hz = S['haze']; cosv = np.clip(-(d * m).sum(-1), .03, 1); am = 1 / (cosv + .15 * (np.degrees(np.arccos(cosv)) * -1 + 93.885) ** -1.253); mus = np.clip(mu, .0, 1); ams = 1 / (mus + .15 * np.maximum(93.885 - np.degrees(np.arccos(np.clip(mu, -1, 1))), .5) ** -1.253); tau = air + hz; ext = np.exp(-tau * am[..., None]); sunT = np.exp(-tau * ams[..., None]) * (mu > -.03)[..., None]; ph = (d @ sun); fr = .0597 * (1 + ph ** 2); g = .74; fm = .0796 * (1 - g * g) / (1 + g * g - 2 * g * ph) ** 1.5
    day = sm(-.07, .06, mu); sca = (air * fr[..., None] + hz * fm[..., None]) / tau * (1 - ext) * star * np.exp(-tau * np.minimum(ams, 9)[..., None] * .55) * day[..., None] * 4.4
    sky = star * (.10 * day * np.clip(mu + .1, 0, 1))[..., None] * (1 - np.exp(-tau * 2)) * np.array([.7, 1, 1.4]); C = A * (star * sunT * mun[..., None] + sky) + glint[..., None] * star * sunT if isinstance(glint, np.ndarray) else A * (star * sunT * mun[..., None] + sky)
    # cloud sheet; over the floating city a street of it, born where the warm air rises
    ctr = 1 - .85 * np.exp(-(x * x + y * y) / (km * .30) ** 2); cl = dict(umbrel=-.12, thrum=.42, weft=.16, pend=-.35, latch=-.6, toll=-9)[n]; cp = P3 / (km * .33) * np.array([1, .55, 1]) + {'umbrel': 13, 'thrum': 77, 'weft': 41, 'pend': 5, 'latch': 23, 'toll': 1}[n]; wv = fbm(cp * .7, 81, 5); k = sm(.32 - cl * .7, .9 - cl * .4, fbm(cp + wv[..., None] * .5, 91, 8, .6) + .15) * ctr if cl > -1 else 0 * x
    if n == 'thrum':
        dx = x; mw = fbm(P3 / 30 + 5, 95, 5); wd = 2.2 + .10 * np.clip(dx, 0, 1e9); pl = np.exp(-((y + 9 * mw * np.clip(dx / 60, 0, 1.6)) / wd) ** 2) * sm(-2, 3, dx) * np.exp(-np.clip(dx, 0, 1e9) / 170); lump = np.clip(.7 + .9 * fbm(P3 / 7 + 2, 97, 6), 0, 1.4); k = k * (1 - .75 * np.exp(-(x * x + y * y) / 60. ** 2)); k = np.maximum(k, np.clip(pl * lump * 1.15, 0, .97)); cit = town(0, 0, 0, 0); C = C * (1 - cit[..., None]) + cit[..., None] * star * sunT * .55 * np.maximum(mus, .2)[..., None]; T = T + 0 * x; T = T * (1 - .8 * k) + 268 * .8 * k; T = np.maximum(T, T + 44 * pl * np.exp(-np.clip(dx, 0, 1e9) / 60)); T = T * (1 - cit) + 326 * cit
    sh = np.clip(mus * 1.1 + .02, 0, 1); C = C * (1 - k[..., None]) + k[..., None] * .72 * star * (sunT ** .8 * sh[..., None] + .05 * day[..., None]); C = C * ext + sca; C[~hit] = 0
    miss = ~hit; bb = np.where(miss, -b, 0); near = np.sqrt(np.maximum((e @ e) - bb ** 2, 0)) - R; q0 = unit(e + d * bb[..., None]) @ sun; lim = np.exp(-np.maximum(near, 0) / 8.) * sm(-.10, .12, q0) * miss; path = np.minimum(38, 38 * np.exp(-np.maximum(near, 0) / 8.)); C += (lim[..., None] * star * (air * fr[..., None] + hz * fm[..., None] * np.exp(-np.maximum(near, 0) / 2.)[..., None]) / tau * (1 - np.exp(-tau * path[..., None])) * np.exp(-tau * 6) * 4.4)
    st = np.random.RandomState(5).rand(H, W); C += (miss * (st > .99955) * (st - .99955) * 900 * np.exp(-60 * lim))[..., None] * .25
    if n == 'toll': C = E[..., None] * np.array([1.0, .20, .015]) * 2.2
    ex = 1.7 / max(np.percentile(C.max(-1)[hit], 97), 1e-4) if n != 'toll' else 1.; o = 1 - np.exp(-C * ex * .8); o = np.clip(o, 0, 1) ** (1 / 2.2); im = Image.fromarray((o * 255 + np.random.RandomState(1).rand(H, W, 1)).clip(0, 255).astype(np.uint8)); D = ImageDraw.Draw(im); D.text((30, H - 46), WORD[n], font=F(26), fill=(235, 235, 235)); im.save(f'{OUT}/{n}-orbit.png')
    word, kind = BAND[n]; from band_key import KEY, ramp
    lo, hi, lab = (0, 1.1, lambda q: f'{q:.1f}') if kind == 'bloom' else ((474, 512, lambda q: f'{q - 273:.0f} C') if n == 'toll' else (np.percentile(T[hit], 1) - 2, np.percentile(T[hit], 99.97) + 1, lambda q: f'{q - 273.15:.0f} C')); Z = T if kind != 'bloom' else T * (1 - k); o = ramp((Z - lo) / (hi - lo)); o[~hit] = (3, 3, 10); im = Image.fromarray(o.clip(0, 255).astype(np.uint8)); D = ImageDraw.Draw(im)
    for i in range(420): D.line([(40 + i, H - 60), (40 + i, H - 42)], fill=tuple(int(q) for q in ramp(np.array([i / 420]))[0]))
    for i in range(5): D.text((28 + i * 105, H - 38), lab(lo + (hi - lo) * i / 4), font=F(20), fill=(235, 235, 235))
    D.text((40, H - 96), f'{n.upper()}, {word}', font=F(24), fill=(235, 235, 235)); im.save(f'{OUT}/{n}-orbit-band.png'); print(n)
for n in (sys.argv[3].split(',') if len(sys.argv) > 3 else SEE): draw(n)
