"""Every picture on the images branch. python3 sheets.py OUT name [name ...]; run several names in parallel processes."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import globe as G, worlds, truth, cheap, scenes as S, aurora as A, refract as F, giant, earthlike as EL
from weather import *
from optics import *
import clouds as C
OUT = '.'
def font(n):
    import matplotlib; return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans.ttf'), n)
def write(name, img, labels=(), size=22):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('u1')); d = ImageDraw.Draw(im)
    for x, y, t in labels: d.text((x, y), t, font=font(size), fill=(235, 235, 235), stroke_width=2, stroke_fill=(0, 0, 0))
    im.save(f'{OUT}/{name}.jpg', quality=92); print('wrote', name, im.size, flush=True)
def starfield(W, H, seed=1, n=2600, scale=1.):
    """A plain random star field, faint as the exposure allows; the renderer's own sky goes here."""
    r = np.random.default_rng(seed); im = np.zeros((H, W, 3)); x, y = r.integers(1, W - 1, n), r.integers(1, H - 1, n); f = np.minimum(.05 * r.random(n)**-.75, 1.) * scale; c = np.array([[1, .82, .65], [1, .95, .9], [.85, .92, 1.]])[r.integers(0, 3, n)]
    im[y, x] += c * f[:, None]
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): im[y + dy, x + dx] += c * f[:, None] * .22
    return im
WE = lambda level=.8, d=1.: G.white_exposure(sun_irradiance(LAM) / d**2, level=level)

def earth(): I = G.earth_globe(1500, lon=52, lat=16, phase=38, tilt=14, t=20 * DAY, half=1.04); write('earth-globe', np.maximum(G.develop(I, exposure=WE(1.2)), 0))
def earth_crescent(): I = G.earth_globe(1200, lon=200, lat=-20, phase=118, tilt=8, t=23 * DAY, half=1.04); write('earth-crescent', G.develop(I, exposure=WE(1.8)))
def jupiter(): I, _ = G.giant_globe('jupiter', 1500, lon=20, lat=-9, phase=18, half=1.03); write('jupiter-globe', G.develop(I, exposure=WE(1.05, 5.203)))
def jupiter_close(): I, _ = G.giant_globe('jupiter', 1500, lon=-8, lat=-14, phase=30, half=.34, center=(-.06, -.12)); write('jupiter-spot', G.develop(I, exposure=WE(1.15, 5.203)))
def saturn(): I, _ = G.giant_globe('saturn', 1300, lon=10, lat=62, phase=35, half=.62, center=(0., .32)); write('saturn-hexagon', G.develop(I, exposure=WE(1.15, 9.58)), [(20, 20, 'Saturn from 62 N: the six-sided jet at 76 N (rings left out)')])
def neptune(): I, _ = G.giant_globe('neptune', 1100, lon=8, lat=-22, phase=20); write('neptune-globe', G.develop(I, exposure=WE(.85, 30.1)))

def jupiter_bands():
    """One weather field, four windows."""
    px = 760; n = px * 2; I, f = G.giant_globe('jupiter', px, lon=20, lat=-9, phase=10, half=1.03); vis = G.develop(I, exposure=WE(1.05, 5.203)); im = []
    for lam, tint in ((.34, (.75, .7, 1.)), (.889, (1., .85, .75))):
        J, _ = G.giant_globe('jupiter', px, lon=20, lat=-9, phase=10, half=1.03, lams=np.array([lam]), f=f); q = J[..., 0]; im.append((np.clip(q / np.percentile(q[q > 0], 99.5), 0, 1)**(1 / 2.0))[..., None] * np.array(tint))
    # 5 um: the 260 K air below shines through where the clouds are thin
    lat0 = f['lat0']; d = np.interp(lat0, giant.BELT[:, 0], giant.BELT[:, 1]) + .13 * f['s1'] + .10 * f['s2']; hot = np.exp(-((lat0 - 7.8) / 1.5)**2) * np.clip(f['s1'] - .1, 0, 1.6); tau = 5.2 - 4.0 * np.clip(d, 0, 1.15) - 1.3 * hot + 3 * f['white'] + 6 * f['spot'] - 2.2 * f['ring']; u, v = G.grid(n, 1.03); Cm = G.camera(20, -9); pole = Cm @ np.array([0, 0, 1.]); sc = 1 / (1 - .0649)**2 - 1
    op = u * pole[0] + v * pole[1]; a = 1 + sc * pole[2]**2; b = sc * op * pole[2]; c = u * u + v * v + sc * op**2 - 1; dd = b * b - a * c; on = dd > 0; mu = np.sqrt(np.clip(1 - (u * u + v * v)[on], .02, 1)); q = np.zeros((n, n)); q[on] = np.exp(-np.clip(tau, .1, 9) / mu**.8); q = q.reshape(px, 2, px, 2).mean((1, 3)); q = (q / np.percentile(q, 99.7)).clip(0, 1)**.6
    im.append(np.stack([np.minimum(q * 1.7, 1), q**1.5, .55 * q**3.2], -1)); s = np.concatenate([np.concatenate([vis, im[0]], 1), np.concatenate([im[1], im[2]], 1)], 0)
    write('jupiter-bands', s, [(16, 14, 'visible'), (px + 16, 14, 'ultraviolet 0.34 um'), (16, px + 14, 'methane band 0.889 um: only high haze shines'), (px + 16, px + 14, '5 um heat through the gaps (night and day)')])

def family():
    """Solved from gas, haze and ground alone; no pattern."""
    px = 380; names = [('venus', .7233), ('mars', 1.524), ('titan', 9.55), ('saturn', 9.58), ('uranus', 19.2), ('neptune', 30.1), ('jupiter', 5.203), ('hot_jupiter', None)]; tiles = []; u, v = G.grid(px * 3, 1.1); s = G.star_dir(42, 12)
    for n, d in names:
        w = worlds.ALL[n](); L = np.zeros((px * 3, px * 3, len(LAM)))
        for k, lam in enumerate(LAM): sky = G.Saved(f'fam-{n}', worlds.ALL[n], lam); o = np.stack([u * sky.r[0], v * sky.r[0], np.full(u.shape, 3 * sky.r[-1])], -1).reshape(-1, 3); near = (u * u + v * v).ravel() < (sky.r[-1] / sky.r[0])**2; J = np.zeros(u.size); J[near] = sky.radiance(o[near], np.array([0, 0, -1.]), s)[0]; L[..., k] = J.reshape(u.shape)
        E = w.irradiance(LAM); X = L.reshape(px, 3, px, 3, -1).mean((1, 3)); tiles.append(G.develop(X, exposure=1.15 * np.pi / to_xyz(E)[1], balance=n != 'hot_jupiter'))
    s = np.concatenate([np.concatenate(tiles[:4], 1), np.concatenate(tiles[4:], 1)], 0); write('family', s, [(10 + px * (i % 4), 8 + px * (i // 4), n[0].replace('_', ' ')) for i, n in enumerate(names)], 20)

def _panorama(w, key, el, W=1600, H=300, fov=150., eye=2., pitch=20., lams=LAM):
    f = np.radians(fov); az = np.linspace(-f / 2, f / 2, W); e = np.radians(np.linspace(pitch + H / W * fov / 2, pitch - H / W * fov / 2, H)); Az, El_ = np.meshgrid(az, e); d = np.stack([np.cos(El_) * np.sin(Az), np.cos(El_) * np.cos(Az), np.sin(El_)], -1).reshape(-1, 3); s = S.star(el, 0); L = np.zeros((H * W, len(lams)))
    for k, lam in enumerate(lams): sky = S.sky_for(w, lam, key); I, T = sky.radiance(np.array([0, 0, w.radius + eye]), d, s); y = worlds.layers(w, lam); tau = truth.depth(y.r, y.ext, 0, y.r[0] + eye, float(s[2])) if s[2] > 0 else 99.; L[:, k] = I + np.where(d @ s > np.cos(.00465), np.exp(-tau) * sky.E / (np.pi * .00465**2), 0)      # the disc itself dims by the full depth
    return L.reshape(H, W, -1)
def skies():
    red = worlds.earth(aod=.08, star=(3300., .3, .15), ground=[[.5, .08]]); land = [[.4, .04], [.55, .1], [.7, .2]]; rows = []; lab = []
    thick = worlds.earth(aod=.05, ground=land); thick.p0 = 1.013e6; thick.name = 'Dense'; thick.T = [[1.013e6, 300], [1e5, 230], [2e4, 210], [100, 220], [.01, 190]]
    for i, (w, k, el, t, key) in enumerate([(worlds.earth(ground=land), 'e', 40, 'Earth, star at 40 degrees', .26), (worlds.earth(ground=land), 'e', 1.5, 'Earth, 1.5 degrees', .22), (worlds.earth(ground=land), 'e', -5, 'Earth, 5 degrees below the horizon', .16), (worlds.mars(), 'm', 40, 'Mars, 40 degrees', .26), (worlds.mars(), 'm', 3, 'Mars, 3 degrees', .2), (worlds.titan(), 't', 30, 'Titan, 30 degrees', .25), (red, 'r', 25, 'Earth air under a 3300 K star', .25), (thick, 'd', 40, 'ten times Earth\'s air', .25)]):
        L = _panorama(w, k, el); Y = to_xyz(L)[..., 1]; rows.append(G.develop(L, exposure=key / np.median(Y[:200]), balance=True)); lab.append((14, 300 * i + 8, f'{t}   (zenith side {np.median(Y[:40]):.2g} cd/m2)')); print(t, np.median(Y[:40]), flush=True)
    write('skies', np.concatenate(rows, 0), lab, 20)

def mars_low_star():
    """The blue glow: cheap above, Monte Carlo below, one exposure."""
    w = worlds.mars(); W, H = 72, 26; f = np.radians(56); az = np.linspace(-f / 2, f / 2, W); e = np.radians(np.linspace(20.5, .3, H)); A_, E_ = np.meshgrid(az, e); d = np.stack([np.cos(E_) * np.sin(A_), np.cos(E_) * np.cos(A_), np.sin(E_)], -1).reshape(-1, 3); s = S.star(3.2, .4); o = np.array([0, 0, w.radius + 2.]); a, b = (np.zeros((H, W, len(LAM))) for _ in range(2))
    from scipy.ndimage import zoom
    for k, lam in enumerate(LAM): a[..., k] = S.sky_for(w, lam, 'm').radiance(o, d, s)[0].reshape(H, W); b[..., k] = truth.radiance(w, lam, o, d, s, 1400)[0].reshape(H, W)
    ex = .6 / np.percentile(to_xyz(b)[..., 1], 97); up = lambda x: np.exp(zoom(np.log(x), (18, 1600 / W, 1), order=1)); write('mars-low-star', np.concatenate([G.develop(up(a), exposure=ex), G.develop(up(b), exposure=ex)], 0), [(14, 10, 'cheap tables: too bright and too white close to the star'), (14, 26 * 18 + 10, 'Monte Carlo (coarse grid, smoothed): blue within about 8 degrees')])

def _cloud_view(name, vol, el, az, eye, pitch, fov, level, W=1600, H=900, yaw=0., x=0., aod=.09, sea=False, key='v', compare=False, near=.8, labels=()):
    w = worlds.earth(aod=aod); s = S.star(el, az); L = vol.light(s, True); d = S.rays(W, H, fov, pitch, yaw).reshape(-1, 3); o = np.array([x, 0, float(eye)]); h = -eye / np.minimum(d[:, 2], -1e-6); p = o + d * h[:, None]; gt = np.exp(-.2 * C.sample(vol, L[0], p[:, 0], p[:, 1], np.full(len(p), 20.)))
    if sea: g = np.stack([S.ground_colour(p, l, 'sea') for l in LAM], -1)
    else:
        q = np.array([fbm(a / 2600, b / 2600, .5, 9, 5) if abs(a) + abs(b) < 6e4 else 0. for a, b in p[:, :2]]); m = np.clip(.5 + .5 * q, 0, 1)[:, None]; g = m * np.interp(LAM, [.39, .5, .55, .6, .68, .7], [.025, .04, .09, .06, .05, .2]) + (1 - m) * np.interp(LAM, [.39, .5, .6, .7], [.05, .10, .17, .24])
    ex = WE(level); show = lambda q: G.develop(S.compose(q, d, eye, s, w, key, g, gt).reshape(H, W, -1), exposure=ex); a = show(C.march(vol, o, d, s, light=L, near_detail=0. if compare else near))
    if compare: b = show(C.path(vol, o, d, s, spp=compare, albedo=.08, tmax=1.2e5)); a = np.concatenate([a, b], 0)
    write(name, a, labels)
def cumulus(): _cloud_view('cumulus-ground', C.Volume(C.cumulus(n=400, clouds=60, size=1500, seed=3), 40., 40., periodic=True), 32, 60, 300, 12, 70, 1.5)
def above(): _cloud_view('clouds-low-star', C.Volume(C.cumulus(n=400, nz=95, clouds=58, size=1700., height=1500., seed=21), 40., 40., periodic=True), 7, 24, 3300, -9, 66, 1.9, sea=True)
def inside(): v = C.Volume(C.cumulus(n=400, nz=95, clouds=58, size=1900., height=1700., seed=21), 40., 40., periodic=True); i = np.unravel_index(np.argmax(v.e[:, :, 40] > .02), v.e.shape[:2]); _cloud_view('cloud-edge', v, 30, 75, 1700, 2, 75, 1.2, x=7300.)
def storm(): n = 620; _cloud_view('thunderstorm', C.Volume(C.storm(n=n, dx=130., dz=130., nz=110), 130., 130., x0=-.42 * n * 130, y0=12e3), 27, 228, 5200, 4.5, 72, .92, sea=True)
def compare():
    e = C.cumulus(n=320, clouds=40, size=1500, seed=3); _cloud_view('clouds-cheap-and-truth', C.Volume(e, 40., 40., periodic=True), 38, 130, 1500, 2, 70, 1.0, W=1000, H=520, compare=48, key='v', labels=[(14, 10, 'cheap: closed-form cloud light, one march'), (14, 530, 'truth: path traced, 48 paths a pixel')])

def lightning():
    n = 480; e = C.storm(n=n, dx=165., dz=165., nz=88); v = C.Volume(e, 165., 165., x0=-.42 * n * 165, y0=16e3); W, H = 1600, 900; d = S.rays(W, H, 66, 6.).reshape(-1, 3); eye = 1800.; o = np.array([0, 0, eye]); s = S.star(40, 200); q = C.march(v, o, d, s, near_detail=.8); q[:, 0] *= 1
    # moonlight (a 0.25 lux full moon) plus three flashes inside the cloud: diffusion from buried points, seen at each pixel's own cloud depth
    moon = 2.4e-6; X = S.compose(q, d, eye, s, worlds.earth(aod=.09), 'v', np.stack([S.ground_colour(d, l, 'sea') for l in LAM], -1)) @ np.eye(len(LAM)) * moon; rgb = to_rgb(X); hit = o + d * q[:, 3:4]; F_ = np.zeros(len(d)); cx, cy = 0., 16e3 + .5 * n * 165
    q2 = 1 - C.FIT[1]; mean_ext = .05 * .55
    for (x, y, z, J) in ((-1500, cy - 5200, 6200, 5e5), (5200, cy - 3500, 8200, 2e5), (-7600, cy - 6000, 3600, 2.5e5)):       # joules of visible light
        r = np.linalg.norm(hit - np.array([x, y, z]), axis=1); t = q2 * mean_ext * np.maximum(r, 150.); F_ += J * 683 * .33 / (4 * np.pi**2) * (q2 * mean_ext)**2 / np.maximum(t, .6)**2 * np.exp(-r / 6500.) * np.clip((hit[:, 2] - 900) / 300, .02, 1)
    T_ = .05; rgb = rgb + (F_ / T_ * q[:, 2])[:, None] * np.array([.86, .95, 1.25])
    img = rgb.reshape(H, W, 3); im = Image.new('F', (W * 2, H * 2)); dr = ImageDraw.Draw(im); f = np.tan(np.radians(33)); p = np.radians(6.)
    for seg in np.concatenate([A.channel(5, (-1200, cy - 11500, 2100), (-2900, cy - 12500, 0), .17), A.channel(9, (9500, cy - 5000, 2300), (12200, cy - 6500, 0), .15)]):
        P = []
        for a in (seg[:3], seg[3:6]): r = a - o; yy = r[1] * np.cos(p) + r[2] * np.sin(p); zz = -r[1] * np.sin(p) + r[2] * np.cos(p); P += [(r[0] / yy / f + 1) * W, (1 - zz / yy / f * W / H) * H]
        dr.line(P, fill=float(max(np.asarray(im)[0, 0], 0) + seg[6]), width=2 if seg[6] > .5 else 1)
    ch = np.asarray(im).reshape(H, 2, W, 2).mean((1, 3)); img = img + ch[..., None] * np.array([.9, .95, 1.15]) * 6.
    write('lightning', G.develop_rgb(img, .30), [(16, 14, '1/20 s exposure, full moon, three flashes in cloud and two to the sea')])

def hurricane():
    t = 20.5 * DAY; V, D, info = EL.storms(t, 11); k = [i for i in range(len(V)) if info[i, 0] == 2 and info[i, 1] > .95][0]; c = V[k, :3]; dx = 2850.; n = 900; nz = 72; dz = 230.; y0 = -250e3; x0 = -.5 * n * dx
    lat = np.arcsin(c[2]); lon = np.arctan2(c[1], c[0]); dist = 820e3; base = unit(np.degrees(lon), np.degrees(lat) - np.degrees(dist / EL.R)); east = np.array([-base[1], base[0], 0]) / np.hypot(base[0], base[1]); north = np.cross(base, east)
    x, y = np.meshgrid(x0 + (np.arange(n) + .5) * dx, y0 + (np.arange(n) + .5) * dx, indexing='ij'); r = np.hypot(x, y); a = r / EL.R; P = np.cos(a)[..., None] * base + (np.sin(a) / np.maximum(r, 1))[..., None] * (x[..., None] * east + y[..., None] * north); w, _ = EL.weather(P.reshape(-1, 3), t, 11, px_km=2.6); w = w.reshape(n, n, 4)
    z = (np.arange(nz) + .5) * dz / 1e3; tau = np.minimum(w[..., 0], 60) * 1.0; top = np.clip(w[..., 1], 1.2, 15.); bot = np.where(top > 6, .8, .7); h = (z - bot[..., None]) / (top - bot)[..., None]; prof = np.clip(h * 6, 0, 1) * np.clip((1 - h) * 3, 0, 1) * (.35 + .65 * np.clip(h, 0, 1)); prof /= np.maximum(prof.sum(-1, keepdims=True), 1e-6); e = tau[..., None] * prof / dz + w[..., 2:3] * np.exp(-((z - 13.2) / .5)**2) / (np.exp(-((z - 13.2) / .5)**2).sum() * dz)
    _cloud_view('hurricane-orbit', C.Volume(e.astype(np.float32), dx, dz, x0, y0), 33, 75, 410e3, -29, 72, 1.25, sea=True, near=.75, aod=.07)

def aurora():
    W, H = 1600, 800
    for name, latc, eye, pitch, fov, ex, seed in (('aurora-orbit', 53, 410., -15., 74, 13., 3), ('aurora-ground', 65.5, .2, 21., 92, 19., 5)):
        d = S.rays(W, H, fov, pitch).reshape(-1, 3); up = unit(0, latc); n = np.array([-up[2], 0, up[0]]); e = np.cross(n, up); D = d @ np.stack([e, n, up]); X = A.glow(up * (6371 + eye), D, seed=seed, strength=3.); dip = -np.arccos(6371 / (6371 + eye)); sky = d[:, 2] > np.sin(dip)
        img = G.develop_rgb(X, ex).reshape(H, W, 3); st = starfield(W, H, 4, 3000).reshape(-1, 3) * sky[:, None]; img = 1 - (1 - img) * (1 - .8 * st.reshape(H, W, 3))
        if eye < 1: ridge = np.array([.035 + .03 * fbm(a * 3, .3, .7, 2, 6) for a in np.linspace(-1.2, 1.2, W)]); img = img * (d[:, 2].reshape(H, W) > ridge)[..., None] + (d[:, 2].reshape(H, W) <= ridge)[..., None] * np.array([.004, .010, .008])
        write(name, img)

def low_star():
    w = worlds.earth(aod=.035); row = []; lab = []
    for i, (c, warm, h, t) in enumerate(((-.46, None, 12., 'still air: flattened, green upper rim'), (-.50, (1.6, 1.2), 15., 'sea 1.6 K warmer than the air: a mirage foot'), (-.6, (5., 6., 45.), 25., 'layer 5 K colder above 45 m: cut and stepped'))):
        I, el, az = F.low_star(w, h, warm, c, px=640, half=.36, tilt=-.06); sky = S.sky_for(w, .55, 'ls'); bg = np.stack([S.sky_for(w, l, 'ls').radiance(np.array([0, 0, w.radius + h]), np.stack([0 * el, np.cos(el), np.sin(el)], -1), S.star(.2, 0))[0] for l in LAM], -1); I = I + bg[:, None]; row.append(G.develop(I, exposure=.40 / np.percentile(to_xyz(I)[..., 1], 99), balance=True)); lab.append((12 + 640 * i, 10, t))
    a = np.concatenate(row, 1); e = np.radians(np.linspace(-.3, .2, 900)); bend, _, hit = F.Bend(w, .55, (1.6, 1.2)).ray(15., e); last = np.degrees((e - bend)[hit == 0].min()) - .2666 + .016
    I, el, az = F.low_star(w, 15., (1.6, 1.2), last, px=1920, half=.13, tilt=-.13, lams=np.linspace(.39, .70, 40)); lit = np.nonzero(I.sum((1, 2)) > 0)[0]; m = int(np.clip(lit.mean() - 210, 0, max(len(I) - 420, 0))); I = I[m:m + 420]; fl = np.linspace(.39, .70, 40); b = G.develop(I, fl, exposure=.42 / np.percentile(to_xyz(I, fl)[I.sum(-1) > 0][:, 1], 90)); print('centre at', last); write('low-star', np.concatenate([a, b], 0), lab + [(12, a.shape[0] + 10, 'last moments, 5 times larger: the green flash')], 20)

def rings():
    """Refracted and scattered light round a dark planet: mid-eclipse from the Moon, and a transit limb."""
    w = worlds.earth(aod=.04); W, H = 1600, 620; R0 = w.radius; px = 260. # m per pixel
    out = []
    for kind in ('eclipse', 'transit'):
        zz = (np.arange(H)[::-1] - 60) * 160.; L = np.zeros((H, len(LAM)))
        for k, lam in enumerate(LAM):
            b = F.Bend(w, lam); D, tau = b.limb(R0 + zz + .5); sky = G.Saved('ring', lambda: worlds.earth(aod=.04), lam); E = sky.E; dist, star = (3.84e8, .00465) if kind == 'eclipse' else (1e14, .00465); Is = E / (np.pi * star**2)
            # light leaves the limb point bent by D: it comes from the star if the undeviated line lands on the disc
            off = np.abs(np.nan_to_num(D, nan=9.) - R0 / dist) if kind == 'eclipse' else np.nan_to_num(D, nan=9.); L[:, k] = np.where(off < star, Is * np.exp(-tau), 0)
            s = np.array([0, 0, -1.]); o = np.stack([0 * zz, R0 + zz, np.full(H, 3e7)], -1); L[:, k] += sky.radiance(o, np.array([0, 0, -1.]), np.array([0, .0001, -1.]) / 1.)[0]
        Y = to_xyz(L)[:, 1]; img = G.develop(np.repeat(L[:, None], W, 1), exposure=(.55 if kind == 'eclipse' else .75) / Y.max()); out.append(img); print(kind, 'peak cd/m2', Y.max(), 'bright band km', zz[Y > .02 * Y.max()].min() / 1e3, zz[Y > .02 * Y.max()].max() / 1e3)
    # the whole ring as seen from the Moon
    n = 1000; u, v = G.grid(n * 2, 1.06); r = np.hypot(u, v); L = np.zeros((n * 2, n * 2, len(LAM))); zz = np.linspace(-1e3, 9e4, 3000)
    for k, lam in enumerate(LAM):
        b = F.Bend(w, lam); D, tau = b.limb(R0 + zz + .5); sky = G.Saved('ring', lambda: worlds.earth(aod=.04), lam); Is = sky.E / (np.pi * .00465**2); o = np.stack([0 * zz, R0 + zz, np.full(3000, 3e7)], -1); q = np.where(np.abs(np.nan_to_num(D, nan=9.) - R0 / 3.84e8) < .00465, Is * np.exp(-tau), 0) + sky.radiance(o, np.array([0, 0, -1.]), np.array([0, .0001, -1.]))[0]
        cum = np.concatenate([[0], np.cumsum(.5 * (q[1:] + q[:-1]) * np.diff(zz))]); p = 1.06 / n * R0; h = (r - 1) * R0; L[..., k] = (np.interp(h + p / 2, zz, cum) - np.interp(h - p / 2, zz, cum)) / p
    L = L.reshape(n, 2, n, 2, -1).mean((1, 3)); Y = to_xyz(L)[..., 1]; ring = G.develop(L, exposure=.55 / np.percentile(Y[Y > 0], 99.0)); ring = 1 - (1 - ring) * (1 - .7 * starfield(n, n, 8, 900) * (np.hypot(*G.grid(n, 1.06)) > 1.012)[..., None])
    c = np.zeros((n, 1600, 3)); c[:, :n] = ring; c[:490, n + 10:] = out[0][-490:, :590]; c[510:, n + 10:] = out[1][-490:, :590]
    write('rings', c, [(14, 10, 'Earth from the Moon in mid-eclipse'), (n + 22, 10, 'its limb, 160 m a pixel'), (n + 22, 520, 'limb in mid-transit, from far away')], 20)

def motion():
    """The same place through time."""
    tiles = []; lab = []; W, H = 640, 320; P, _, _ = lonlat_grid(1536, 768); sel = None
    for i, day in enumerate((20, 20.5, 21, 22, 24, 60)):
        lo = np.radians(np.linspace(0, 80, W)); la = np.radians(np.linspace(50, 10, H)); Lo, La = np.meshgrid(lo, la); Q = np.stack([np.cos(La) * np.cos(Lo), np.cos(La) * np.sin(Lo), np.sin(La)], -1).reshape(-1, 3); c, _ = EL.weather(Q, day * DAY, 11, px_km=13, trace_grid=1024); a = 1 - 1 / (1 + .13 * (c[:, 0] + c[:, 2])); g = np.where(EL.surface(Q, 11, 13)[:, None] > 0, [.13, .14, .07], [.012, .035, .09]); tiles.append(((g * (1 - a[:, None]) + .95 * a[:, None]).clip(0, 1)**(1 / 2.2)).reshape(H, W, 3)); lab.append((10 + W * (i % 3), 8 + H * (i // 3), f'day {day}'))
    for i, day in enumerate((40, 41, 43, 46, 52, 400)):
        t = day * DAY; lon0 = -20 + 2.4e-3 * day * 1 ; lo = np.radians(lon0 + np.linspace(-45, 45, W)); la = np.radians(np.linspace(0, -45, H)); Lo, La = np.meshgrid(lo, la); Q = np.stack([np.cos(La) * np.cos(Lo), np.cos(La) * np.sin(Lo), np.sin(La)], -1).reshape(-1, 3); f = giant.field('jupiter', lonlat=Q, t=t); b = np.interp(f['lat0'], giant.BELT[:, 0], giant.BELT[:, 1]); v = np.clip((b + .13 * f['s1'] + .1 * f['s2']) * (1 - .85 * f['white']) * (1 - .8 * f['ring']) * (1 - f['spot']) + f['spot'] * (.75 + .1 * f['s2']), 0, 1.2)[:, None]; tiles.append((np.array([.80, .77, .70]) * (1 - v) + np.array([.42, .22, .10]) * v).clip(0, 1).reshape(H, W, 3)**(1 / 1.6)); lab.append((10 + W * (i % 3), 8 + H * (2 + i // 3), f'day {day}'))
    write('motion', np.concatenate([np.concatenate(tiles[i:i + 3], 1) for i in range(0, 12, 3)], 0), lab, 20)

def approach():
    """One planet at one exposure from a dot to a globe, each size rendered on its own with its own noise cut-off. Printed: its total light over the largest one's."""
    big = G.earth_globe(1024, lon=52, lat=16, phase=38, tilt=14, t=20 * DAY, half=1.05, ss=1); tot = big.sum((0, 1)); W = 1600; c = np.zeros((560, W, 3)); x = 20; lab = []; c = starfield(W, 560, 3, 900, .5)
    sizes = []
    for n in (512, 256, 128, 64, 32, 16, 8, 4, 2):
        q = G.earth_globe(n, lon=52, lat=16, phase=38, tilt=14, t=20 * DAY, half=1.05, trace_grid=1536, ss=1 if n > 200 else max(1, 64 // n)); sizes.append((n, float(q.sum() * (1024 // n)**2 / tot.sum()))); im = G.develop(q, exposure=WE(1.2)); y = 30 + (512 - n) // 2; k = im.max(-1, keepdims=True) > .02; c[y:y + n, x:x + n] = np.where(k, im, c[y:y + n, x:x + n]); lab.append((x, 544 - 18, f'{n} px') if n > 40 else (x - 4, 300, f'{n}')); x += n + 60
    print('light against size', sizes); write('approach', c, lab, 14)

def errors():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    d = np.load(os.path.join(G.CACHE, 'errors.npz'), allow_pickle=True)['rows']; names = []; 
    for r in d:
        if (r[0], r[2]) not in names: names.append((r[0], r[2]))
    plt.rcParams.update({'font.size': 12, 'axes.spines.top': False, 'axes.spines.right': False}); fig, ax = plt.subplots(figsize=(13, 11), dpi=120); y = np.arange(len(names))[::-1]
    for c, col, lab, k in ((5, '#2a6fbb', 'ours: mean and flux', .2), (6, '#d1662b', "Hillaire 2020's closure on the same shells", -.2)):
        v = np.array([np.mean([float(r[c]) for r in d if (r[0], r[2]) == n]) for n in names]); ax.barh(y + k, v, .36, color=col, label=lab); [ax.text(a + (1.2 if a >= 0 else -1.2), b + k, f'{a:+.0f}', va='center', ha='left' if a >= 0 else 'right', fontsize=9, color='#444') for a, b in zip(v, y)]
    ax.axvline(0, color='#444', lw=1); ax.set_yticks(y, [f'{a}, star at {b} deg' for a, b in names]); ax.set_xlim(-112, 60); ax.set_xlabel('sky brightness from the ground, more than 37 degrees from the star: error against Monte Carlo (%)'); ax.legend(frameon=False, loc='upper left'); fig.tight_layout(); fig.savefig(f'{OUT}/sky-errors.png'); print('wrote sky-errors')

if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[2:]: globals()[n]()
