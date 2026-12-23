"""Picture sheets: python3 views.py OUTDIR [--draft] [--save-linear DIR] name ... Each function makes one sheet."""
import os, sys, time
import numpy as np
from PIL import Image
import field as F, sources as S, look as K, synch
from look import JY
DRAFT = False; W, H, SS = 1600, 900, 2; LIN = None
RADIO = np.array([.15, 1.4, 8.])  # GHz, shown as red, green, blue
EYE = np.array([4.76e5, 5.55e5, 6.66e5])


def size(w=None, h=None): w, h = w or W, h or H; return (w * 5 // 8, h * 5 // 8, 1) if DRAFT else (w, h, SS)
def keep(name, im):
    if LIN: np.save(os.path.join(LIN, name + '.npy'), im.astype(np.float32))


def radio_rgb(im, nus=RADIO): return im[..., :3] * (nus / 1.4)**.7  # a source of spectral index 0.7 is white


def sersic(w, h, px, c, re, n, mag, q, pa, temp, core=0.):
    y, x = np.mgrid[0:h, 0:w]; x = (x + .5 - c[0]) * px; y = (y + .5 - c[1]) * px; r = np.sqrt((x * np.cos(pa) + y * np.sin(pa))**2 + ((-x * np.sin(pa) + y * np.cos(pa)) / q)**2 + core**2); b = 2 * n - 1 / 3
    from math import gamma
    I = np.exp(-b * ((r / re)**(1 / n) - 1)); tot = 2 * np.pi * re * re * n * np.exp(b) * b**(-2 * n) * gamma(2 * n) * q; return (I / tot * 10**(-.4 * (mag - 22.5)))[..., None] * K._bb(np.array(temp))


def radio_view(name, title, sub, half, eye, mpc, host, *, soft=.05, pct=85., gain=1., sheet='', scale=100, seed=5, kw={}, up=(0, 1, 0), center=(0, 0, 0), z=0., sky=1., wh=(None, None), expo=1., cols=(.75,), **o):
    """A radio picture laid over an optical one of the same field. They are two exposures; the caption says so."""
    w, h, ss = size(*wh); tb = S.SOURCES[name](**kw); c = np.asarray(center, float); im = F.render(tb, w, h, c + F.unit(eye) * half * 50, c, half=half, up=up, nus=RADIO, ss=ss, c=S.CKPC); keep(sheet or name, im)
    v = K.glare(radio_rgb(im), 1.5, .015); m = np.percentile(v[..., 1][v[..., 1] > v[..., 1].max() * 1e-5], pct); r = K.film(np.maximum(K.rgb_stretch(v / m, soft), 0)**1.35 * .62 * gain, 1.12)
    px = 2 * half / w / (mpc * 1e3) * 206265  # arcsec
    sk = K.sky(w, h, px, seed, faint=25.5) * sky; f = F.unit(c - F.unit(eye) * half * 50 * 0 - F.unit(eye)); rr = F.unit(np.cross(-F.unit(eye), up)); uu = np.cross(rr, -F.unit(eye)); cc = ((-c @ rr) / half * w / 2 + w / 2, h / 2 - (-c @ uu) / half * w / 2)
    if host: sk = sk + sersic(w, h, px, cc, host[0] / (mpc * 1e3) * 206265, 4, host[1] + 5 * np.log10(mpc * 1e5), host[2], host[3], 4300, core=.25 * px)
    sk = K.film(K.D65 * K.glare(sk, 1.8, .03, .02) / 10**(-.4 * (21.3 - 22.5)) * expo); o_ = 1 - (1 - sk * .92) * (1 - r * .98)
    return K.label(K.to8(o_), title, sub, (scale / (2 * half) * w, '%g kpc' % scale)), im


def clusters(w, h, px, n, seed, c, rc, mean=23.4, sig=1.35):
    """Globular clusters as points: a Gaussian in magnitude, spread like the halo."""
    g = np.random.default_rng(seed); im = np.zeros((h, w, 3)); r = rc * np.sqrt(g.random(n)**-.9 - 1); p = g.random(n) * 2 * np.pi; x, y = c[0] + r * np.cos(p) / px, c[1] + .85 * r * np.sin(p) / px; ok = (x > 0) & (x < w - 1) & (y > 0) & (y < h - 1); m = g.normal(mean, sig, n)
    np.add.at(im, (y[ok].astype(int), x[ok].astype(int)), K._bb(g.choice([4600., 5600.], n)[ok] * g.lognormal(0, .05, ok.sum())) * (10**(-.4 * (m[ok] - 22.5)) / px**2)[:, None]); return im


def m87_field(half=1.35, center=(0, .62), wh=(None, None), nus=EYE, th=17., t=0., seed=1, ss=None):
    """The jet in kpc, turned so that it points to the upper right; the camera is `th` from its axis. Returns nMgy/arcsec2 when the
    whole jet is set to 3 mJy in the visible (PRIOR for M87), pixel size and the core's place."""
    w, h, s_ = size(*wh); ss = ss or s_; k = np.radians(th); eye = np.array([np.sin(k), 0, np.cos(k)]); ax = np.array([0, 0, 1.]) - eye * np.cos(k); ax /= np.linalg.norm(ax); perp = np.cross(eye, ax); rot = np.radians(24); up = np.sin(rot) * ax + np.cos(rot) * -perp; c = center[1] * ax * 1.0 + center[0] * perp
    im = F.render(S.m87(seed, t), w, h, c + eye * 60, c, half=half, up=up, nus=nus, ss=ss, c=S.CKPC, t=t); f = -eye; r = F.unit(np.cross(f, up)); u = np.cross(r, f); cc = ((-c @ r) / half * w / 2 + w / 2, h / 2 + (c @ u) / half * w / 2); px = 2 * half / w / 16.7e3 * 206265
    return im, px, cc


M87_FLUX = {}
def m87_scale():
    """Kernel units to nMgy/arcsec2, fixed once so that every zoom of the jet has the same light."""
    if not M87_FLUX: im, px, _ = m87_field(1.6, (0, .8), (640, 360), ss=1); M87_FLUX['k'] = 3e-3 * JY / (im[..., 1].sum() * px * px)
    return M87_FLUX['k']


def m87_scene(half, center, wh=(None, None), jet=1., expo=1., t=0., stars=True):
    k = m87_scale(); im, px, cc = m87_field(half, center, wh, t=t); h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x + .5 - cc[0]) * px, (y + .5 - cc[1]) * px / .93)
    gal = 10**(-.4 * (16.45 - 22.5)) * (1 + (r / 7.)**2)**-.62 * (1 + (r / .9)**1.2)**-.0; g = gal[..., None] * K._bb(np.array(4350.)); rng = np.random.default_rng(4)
    # surface brightness flicker from the finite number of giants per resolution element
    g = g * (1 + rng.normal(0, .05, (h, w, 1)) * (.03 / px)**.0); sc = im[..., :3] * k * jet
    nuc = np.zeros((h, w, 3)); iy, ix = int(cc[1]), int(cc[0])
    if 0 <= iy < h and 0 <= ix < w: nuc[iy, ix] = 10**(-.4 * (16.6 - 22.5)) / px**2 * np.array([.95, 1, 1.05])
    lin = g + sc + nuc + clusters(w, h, px, 5200, 9, cc, 26.) + (K.sky(w, h, px, 21, stars=900, faint=27, gal=4e4, glimit=25.5) if stars else 0); return lin, px, sc, im


def m87():
    out = []; lin, px, sc, im = m87_scene(1.30, (0, .72)); keep('m87-visible', lin); w = lin.shape[1]; e = lambda v, m: K.to8(K.film(v * K.D65 / 10**(-.4 * (m - 22.5))))
    out.append(K.label(e(K.glare(lin, 2.6, .025, .015), 15.2), 'By eye, through a large telescope: jet of a giant elliptical, 17 degrees from our line of sight', 'True visible brightness: whole jet 3 mJy, galaxy centre 16.4 mag per square arcsec. The points are globular clusters, the warm glow is the galaxy.', (.5 / 2.6 * w, '0.5 kpc')))
    lin, px, sc, im = m87_scene(.36, (0, 1.16)); out.append(K.label(e(K.glare(lin, 2.2, .025, .015), 14.6), 'By eye, close: the bright front where the jet bends and widens', 'Same light and generator, 3.6 times closer. Threads are flux tubes; each knot is sharp on the side facing the core, where gas crosses the shock, and fades beyond.', (.1 / .72 * w, '100 pc')))
    lin, px, sc, im = m87_scene(16., (0, 0)); out.append(K.label(e(K.glare(lin, 2.2, .03, .02), 17.4), 'By eye, far: the jet is a small spark in its galaxy', 'Same light again. At this distance the jet is a line a few pixels wide.', (5 / 32 * w, '5 kpc')))
    return out


def m87_radio():
    """5, 15 and 43 GHz, and the field direction from the same light."""
    im, px, cc = m87_field(1.30, (0, .72), nus=np.array([5., 15., 43.])); keep('m87-radio', im); h, w = im.shape[:2]; v = K.glare(im[..., :3] * (np.array([5., 15., 43.]) / 15)**.32, 1.5, .012); m = np.percentile(v[..., 1], 99.6); out = []; lin, *_ = m87_scene(1.30, (0, .72), jet=0.); bg = K.film(K.glare(lin, 1.8, .02) * K.D65 / 10**(-.4 * (13.8 - 22.5))) * .8
    r = K.film(K.rgb_stretch(v / m, .5) * .9); out.append(K.label(K.to8(1 - (1 - bg) * (1 - r)), 'Radio, 5 to 43 GHz: the same jet, over a dimmed optical view of its galaxy', 'Upper edge brighter: a wound field is seen side-on there and end-on at the other edge. White is a spectrum of index 0.3; the jet, at 0.62, is warmer. ', (.5 / 2.6 * w, '0.5 kpc')))
    I = K.glare(im[..., [0, 0, 0]], 1.5, .012)[..., 0]; qu = np.stack([K.glare(np.maximum(s * im[..., i:i + 1], 0), 1.5, .012)[..., 0] for i in (4, 5) for s in (1, -1)]); Q, U = qu[0] - qu[1], qu[2] - qu[3]; a = .5 * np.arctan2(U, Q) + np.pi / 2; p = np.hypot(Q, U) / np.maximum(I, 1e-30) * synch.pol_fraction(2.24); import colorsys
    hue = (a / np.pi) % 1; k = 2 * np.pi * (hue[..., None] - np.array([0, 1 / 3, 2 / 3])); c = .5 + .5 * np.cos(k); sat = np.clip(p / .55, 0, 1)[..., None]; c = 1 - sat * (1 - c); r = c * (K.stretch(I / np.percentile(I, 99.2), .10) * .8)[..., None].clip(0, 1); lit = I > np.percentile(I, 98.5) * 2e-2
    print('polarised fraction of the lit jet: median %.2f, 90%% %.2f' % (np.median(p[lit]), np.percentile(p[lit], 90)))
    out.append(K.label(K.to8(np.clip(1 - (1 - bg) * (1 - r), 0, 1)), 'Direction of the magnetic field on the sky, from the polarised light at 5 GHz', 'Hue = direction (red across the page, green and blue the two diagonals), strong colour = strongly polarised, white = cancelled.', (.5 / 2.6 * w, '0.5 kpc'))); return out


def cygnus(): return fourkinds(1)


def fourkinds(n=4):
    J = 'Radio 0.15, 1.4, 8 GHz as red, green, blue (old gas is red) over an optical exposure of the same field. Survey-style stretch.'; out = []
    out.append(radio_view('cygnus', 'Edge-brightened double, seen 70 degrees from the jet', J, 74, (1, 0, .36), 240, (9., -23., .8, .4), scale=50, soft=.12, pct=93, seed=27)[0])
    if n == 1: return out
    out.append(radio_view('plume', 'Slow, edge-dimmed plumes, 52 degrees from the jet', J, 80, (1, 0, .78), 72, (11., -23.2, .85, 1.2), scale=50, soft=.004, pct=92, seed=8)[0])
    out.append(radio_view('tailed', 'Narrow-angle tail: a galaxy falling through a cluster', J, 112, (1, .35, .30), 73, (5., -22., .8, .2), scale=50, soft=.012, up=(-.2, 1, .28), center=(0, 0, 84), seed=11)[0])
    out.append(radio_view('restarted', 'Restarted source: a young pair inside a dying one', J, 350, (1, 0, .2), 420, (12., -23., .75, 2.), scale=200, soft=.02, seed=14)[0]); return out


def base_wide(): return base((2, 3))


def base(which=(0, 1, 2, 3)):
    """86, 230 and 345 GHz. Units: r_g."""
    import base as B
    w, h, ss = size(); out = []; J = '86, 230, 345 GHz as red, green, blue; a flat spectrum is white, thin light is orange, self-absorbed light blue.'
    for i in which:
        name, d, inc, half, roll, aim, soft, tau, ttl = (('near', 600., 72., 17., -52., 5., .05, .005, 'The foot of the jet and the hole: 34 r_g across, seen 72 degrees from the axis'), ('m87', 2000., 17., 15., -70., 0., .05, .0012, 'The same foot from 17 degrees, as M87 is seen: down the near jet, whose light partly fills the shadow'), ('middle', 4000., 60., 130., -60., 45., .22, .005, 'Middle: 260 r_g across. The edge that turns toward us is brightest, the far jet dimmer'), ('far', 40000., 60., 1900., -60., 900., .30, .005, 'Far: 3800 r_g across. The parabola starts to look like a cone'))[i]
        t = time.time(); _, o = B.view(w, h, d, inc, half, ss=ss, roll=roll, aim=aim, tau0=tau, rmax=2.6 * half); o = o.reshape(h, ss, w, ss, -1).mean((1, 3)); keep('base-' + name, o); v = o[..., :3]; v = K.glare(v / np.percentile(v[..., 1], 96.5 if half < 50 else 98.8), 1.5, .02); g = v.mean(-1, keepdims=True); v = np.maximum(g + (v - g) * 2., 0)
        bg = K.film(K.glare(K.sky(w, h, .05, 33 + i, stars=5000 if half > 50 else 0, faint=25, gal=0, bright=17.), 1.8, .02) * K.D65 / 60.) * o[..., 6:7] * .8; r = K.film(K.rgb_stretch(v, soft) * .95)
        out.append(K.label(K.to8(1 - (1 - bg) * (1 - r)), ttl, J + (' Stars: another exposure.' if half > 50 else ''), ((10, 5, 50, 1000)[i] / (2 * half) * w, '%g r_g' % (10, 5, 50, 1000)[i]))); print(name, '%.0f s' % (time.time() - t), flush=True)
    return out


def nucleus(which=(0, 1, 2, 3, 4, 5)):
    import nucleus as N
    w, h, ss = size(); out = []
    for i in which:
        inc, half, ir, ttl = ((24., 5., False, 'By eye, 24 degrees from the axis: the bare nucleus, its broad-line clouds and the inner dust'), (64., 13., False, 'By eye, 64 degrees: the near dust hides the nucleus, light escapes through the open cone'), (88., 17., False, 'By eye, edge-on: two lit cones and a ragged dark lane'), (24., 5., True, 'Infrared (3.6, 12, 30 micron), 24 degrees'), (64., 13., True, 'Infrared (3.6, 12, 30 micron), 64 degrees: hot inner edge, warm cone wall, cool disc'), (88., 17., True, 'Infrared (3.6, 12, 30 micron), edge-on'))[i]
        m, tc, rd, _ = N.nucleus(w, h, inc, half, ss=ss, ir=ir, grid=(720, 360, 240)); keep('nucleus-%d%s' % (inc, 'ir' if ir else ''), m); v = m[..., :3]; q = v / np.percentile(v, 96.5, axis=(0, 1)) if ir else v / np.percentile(v[..., 1], 95 if inc > 40 else 93) * K.D65; q = K.glare(q, 1.8, .02, 0)
        st = K.glare(K.sky(w, h, .06, 40 + i, stars=22000, faint=25, gal=0), 1.8, .02, .01) * K.D65 / 14.; g = np.random.default_rng(i); front = K.glare(K.sky(w, h, .06, 60 + i, stars=3500, faint=24, gal=0), 1.8, .02, .01) * K.D65 / 14.; bg = K.film(st * m[..., 3:6] + front) if not ir else 0 * st
        r = K.film(K.rgb_stretch(q, .03 if not ir else .06) * .9); out.append(K.label(K.to8(1 - (1 - bg) * (1 - r)), ttl, ('Scattered light and the red glow of 1500 K dust. Optical depth to the nucleus %.1f. Stars of the bulge are a second, longer exposure.' % tc) if not ir else 'Heat of the dust alone. Each band is scaled by itself: blue is hot dust near the edge of melting, red is cool dust in shadow.', (((1, 5, 5) * 2)[i] / (2 * half) * w, '%g pc' % ((1, 5, 5) * 2)[i]))); print(ttl, tc, flush=True)
    return out


def ioncone():
    import nucleus as N
    w, h, ss = size(); half = 5.5; m, mask = N.ion_cone(w, h, half, ss=ss); keep('ioncone', m); s = m[..., :3] / np.percentile(m[..., 1], 95) * 1.0; ha, o3 = m[..., 3:4], m[..., 4:5]; k = np.percentile(ha + o3, 97.5); c = (ha * np.array([1., .10, .20]) + o3 * np.array([.04, .85, .55])) / k; bg = K.sky(w, h, 2 * half / w / 6e4 * 206265, 77, stars=2500, faint=25)
    a = K.glare(s * .55 * K.D65 * np.array([1.12, 1, .82]) + bg * K.D65 / 60. + c * .05, 1.8, .02, .01); b = K.glare(s * .13 * K.D65 * np.array([1.12, 1, .82]) + bg * K.D65 / 60. + K.rgb_stretch(c, .35) * 1.15, 1.8, .02, .01); q = (2 / (2 * half) * w, '2 kpc')
    return [K.label(K.to8(K.film(a)), 'By eye: a galaxy with a hidden active nucleus', 'Starlight, dust lanes and, faintly, the green of doubly ionised oxygen.', q), K.label(K.to8(K.film(b)), 'Line filters: the nucleus lights the galaxy\'s own gas in two ragged cones', 'Red: hydrogen. Green: doubly ionised oxygen. The rays are shadows of single clouds in the torus; starlight dimmed six times.', q)]


def youngstar(which=(0, 1, 2)):
    import yso as Y
    w, h, ss = size(); out = []
    for i in which:
        half, c, st, ir, ttl, bar = ((33500., 0., 70., False, 'By eye: the whole flow of a young star', 10000), (5200., 3300., 24., False, 'By eye, near the star: a chain of small bow shocks, the lit cavity and the shadow of the disc', 1000), (33500., 0., 70., True, 'Infrared, 2.1 micron: the light of shocked hydrogen molecules, through the dust', 10000))[i]
        m = Y.view(w, h, half, center=c, ss=ss if i == 1 else 1 if DRAFT else 2, step=st); keep('youngstar-%d' % i, m); sky = K.sky(w, h, half * 2 / w / 400, 12 + (i == 1), stars=9000 if i != 1 else 30000, gal=0, faint=24.5, bright=15.5)
        if ir: k = np.percentile(m[..., 3], 99.3); s = m[..., 3:4] / k * np.array([1., .52, .20]) + m[..., 11:12] * 60 * np.array([.75, .9, 1.]) + sky * m[..., 10:11] * np.array([1.3, 1, .8]) / 25
        else: k = np.percentile(m[..., 0] + m[..., 1], 99.2 if i == 0 else 98.2); s = (m[..., 0:1] * np.array([1., .115, .21]) + m[..., 1:2] * np.array([.95, .13, .02]) + m[..., 2:3] * np.array([.02, .8, .5])) / k + m[..., 4:7] * K.D65 * (45 if i == 0 else 14) + sky * K.D65 * m[..., 7:10] / 25
        s = K.glare(s, 1.6, .02, .008); out.append(K.label(K.to8(K.film(K.rgb_stretch(s, .45) * .8)), ttl, ('Hydrogen red with a little blue; ionised sulphur deeper red, behind each front; green only where the shock is fastest.' if not ir else 'Warm colour marks one line at 2.12 micron. Background stars shine through the core that is black by eye.') + ' Fronts move at 300 km/s.', (bar / (2 * half) * w, '%g au' % bar))); print(ttl, flush=True)
    return out


def xray():
    """Hot gas of the cluster round the powerful double: cavities, squeezed rim, bow shock; inverse Compton and hot spots on top."""
    w, h, ss = size(); half = 100.; k = 1.55 * 1.0; e = F.unit((1, 0, .36)); im = F.render(S.cygnus(), w, h, e * 5000, (0, 0, 0), half=half, up=(0, 1, 0), nus=RADIO, ss=ss, c=S.CKPC, gas=(1., 22., .52, 0., 68., 34., k, 0., 0., 1.)); keep('xray', im); th = im[..., 6]; ic = im[..., 3]
    g = np.random.default_rng(1); t = th / th.max(); q = np.minimum(ic / np.percentile(ic[ic > 0], 99.5), 1.); base = K.stretch(t, .02) - 0; y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x + .5 - w / 2), (y + .5 - h / 2)) / w * 2 * half
    b = np.geomspace(1, half * 1.4, 40); idx = np.digitize(r, b); med = np.array([np.median(t[idx == i]) if (idx == i).any() else np.nan for i in range(41)]); prof = np.exp(np.interp(np.log(r + 1), np.log(np.concatenate([[1], b]) + 1)[np.isfinite(med)], np.log(med[np.isfinite(med)]))); rel = t / prof; out = []; px = 2 * half / w / 240e3 * 206265; st = K.film(K.glare(K.sky(w, h, px, 6, faint=25, gal=0), 1.8, .02) * K.D65 / 14.) * .7
    pal = lambda v: np.stack([np.clip(v, 0, 1)**2.2 * .75, np.clip(v, 0, 1)**1.35 * .72, np.clip(v, 0, 1)**.8], -1); C1 = K.glare((base + .16 * K.stretch(q, .1))[..., None], 1.6, .01)[..., 0]
    out.append(K.label(K.to8(1 - (1 - st) * (1 - pal(C1 * .92))), 'X-ray: the hot gas pushed aside by the lobes', 'Thermal light of the cluster gas (bremsstrahlung, density squared) with cavities where the lobes are, a squeezed shell, faint inverse Compton light.', (50 / (2 * half) * w, '50 kpc')))
    m = K.glare(rel[..., None], 1.6, .01)[..., 0]; out.append(K.label(K.to8(pal(np.clip((m - .62) / .95, 0, 1))), 'The same, divided by its mean profile', 'The usual way to show cavities (dark) and the shell inside the bow shock (bright). Contrast: shell +%.0f%%, cavity %.0f%%.' % (100 * (np.percentile(m, 98) - 1), 100 * (np.percentile(m, 2) - 1)), (50 / (2 * half) * w, '50 kpc'))); return out


def clip(frames=144, out='clip', wh=(1280, 720), part=(0, 1)):
    """Frames of a camera that follows a jet while the flow streams past it. 24 a second; one second = 520 years."""
    w, h = wh; os.makedirs(out, exist_ok=True); sky0 = None
    for f in range(part[0], frames, part[1]):
        u = f / frames; t = .02 + f / 24 * 520e-6; zc = .30 + 1.35 * u; d = .30 + .22 * u; look = np.array([0, 0, zc + .12]); eye = np.array([d * np.cos(.5 * u), d * np.sin(.5 * u), zc - .20]); im = F.render(S.stream(2, t), w, h, eye, look, fov=52, up=(.35, -1, .42), nus=EYE, ss=1, t=t, c=S.CKPC)
        fw = F.unit(look - eye); lon = np.arctan2(fw[1], fw[0]); s0 = K.sky(w, h, .5, 90, stars=2500, faint=23, gal=0, bright=17.5) if sky0 is None else sky0; sky0 = s0; s1 = np.roll(s0, -int(lon * w / np.radians(52)) % w, 1); v = im[..., :3] / .2; s = v * K.D65 + s1 * K.D65 / 5. + np.array([.022, .018, .013])
        K.to8(K.film(K.rgb_stretch(K.glare(s, 1.7, .03), .25))).save('%s/f%04d.png' % (out, f)); print(f, flush=True)


def rings():
    J = 'Radio 0.15, 1.4, 8 GHz as red, green, blue over an optical exposure. Survey-style stretch.'
    return [radio_view('rings', 'Repeated outbursts: strong jets, no hot spots, nested arcs in the lobes', J, 285, (1, 0, .55), 660, (22., -24., .7, .5), scale=100, soft=.05, pct=95, seed=18, up=(.12, 1, 0))[0]]


def save(ims, name, out, cols=1): (ims if isinstance(ims, Image.Image) else K.grid(ims, cols)).save(os.path.join(out, name))


if __name__ == '__main__':
    a = sys.argv[1:]; out = a.pop(0)
    if '--draft' in a: a.remove('--draft'); DRAFT = True
    if '--save-linear' in a: i = a.index('--save-linear'); LIN = a[i + 1]; del a[i:i + 2]; os.makedirs(LIN, exist_ok=True)
    os.makedirs(out, exist_ok=True)
    for n in a:
        t = time.time(); r = globals()[n]()
        if isinstance(r, list):
            for i, im in enumerate(r): im.save(os.path.join(out, '%s-%d.png' % (n, i + 1)))
        else: r.save(os.path.join(out, n + '.png'))
        print(n, '%.0f s' % (time.time() - t), flush=True)
