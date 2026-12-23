"""Saturn's rings at middle distance, in closed form: moon wakes and wavy gap edges, bending wave, propellers, tall clumps, straw, spokes.
Lengths in km. Every feature follows from a place, a size and a seed; nothing is stored and nothing is simulated.
form() gives (radius to read in the depth table, factor on depth, height of the sheet, depth of floating dust)."""
import numpy as np
from numba import njit
R_S = 60268.
from scene_noise import _h, vn2
# moons in gaps: orbit, half-width of the cleared lane, pull (mass over the planet's), longitude
MOON = np.array([[133584., 161., 8.7e-12, 1.02], [136505., 17.5, 1.36e-13, .90]])
# large propellers of the outer A ring: orbit, longitude, Hill radius of the body (Bleriot .615, Earhart .37: Tiscareno 2010)
PROP = np.array([[134912., .93, .615], [133797., .985, .37], [134340., .87, .30], [135660., .96, .33], [134050., .915, .25]])
BW = np.array([131900., 1500., .45, 130.])                             # Mimas 5:3 bending wave: starts here, runs inward; wavelength = 1500 / distance; peak height .4 to .8 km published; damping length
EDGE_B = 117500.                                                       # where ringmodel.py puts it (117,570 is the mean of the two-lobed edge)
@njit(cache=True, fastmath=True)
def wrap(a): return (a + np.pi) % (2 * np.pi) - np.pi
@njit(cache=True, fastmath=True)
def propeller(x, y, h, k=0):
    """Log-depth and height round a buried moonlet. x outward, y along the orbit: the inner arm runs ahead, the outer one trails. k: seed; no two are alike:
    the arms differ in length, depth and reach, the body is off centre between them (Seiler and others 2018 model such uneven ones), and the passing moonlet leaves ripples 3 pi x distance long."""
    s = 1. if x > 0 else -1.; X = abs(x); q = 0.; m = 21 if s > 0 else 41; u, v, w = _h(k, m, 811), _h(k, m, 812), _h(k, m, 813)
    e = min(max((2.6 * h - y * s) / (4.5 * h), 0.), 1.); e = e * e * (3 - 2 * e)      # an arm begins softly beside the body
    if e > 0:
        Y = max(-y * s, 0.) + .5 * h; n = 1 + .16 * vn2(Y / (9 * h), .5, 821 + k, 0) + .10 * vn2(Y / (2.6 * h), .5, 822 + k, 0); c = (1.7 + .5 * u) * h * n; W = (.70 + .45 * v) * h * (.45 + .55 * min(Y / (8 * h), 1.)) * n; L = (130 + 190 * w) * h; q -= e * (2.1 + 1.0 * u) * np.exp(-Y / L) * np.exp(-((X - c) / W)**2)
        q += e * (.75 + .4 * v) * np.exp(-Y / (1.7 * L)) * np.exp(-((X - 3.7 * h * n) / (.75 * h))**2) + e * .5 * np.exp(-Y / (.6 * L)) * np.exp(-((X - .35 * h) / (.5 * h))**2); D = max(X, 1.6 * h); q += e * .55 * np.exp(-Y / (60 * h)) * np.sin(2 * Y / (3 * D) * 2.2 + 6 * u) * np.exp(-((X - 4.2 * h) / (2.2 * h))**2)
    f = 1 + .5 * vn2(x / h * 1.3, y / h * .8, 823 + k); b = np.exp(-(x * x + (y / (1.8 + 1.4 * u))**2) / (h * h) * f); return q + 1.3 * b, .7 * h * np.exp(-(x * x + (y / 6)**2) / (1.3 * h)**2)
@njit(cache=True, fastmath=True)
def form(r, phi, w, t):
    r1 = r; q = 0.; z = 0.; dust = 0.
    for m in range(MOON.shape[0]):                                    # a passing moon lifts the orbits: streamlines swing 3 pi x distance long, bunching as they shear
        a, lane, mu, f0 = MOON[m]; x = r - a; D = abs(x)
        if D > 14 * lane + 30 or D < .5 * lane: continue
        y = wrap(phi - f0) * a * (-1. if x > 0 else 1.)               # km since the meeting; the inside runs ahead
        if y <= 0: continue
        D1 = max(D, lane * .93); ps = 2 * y / (3 * D1); cy = ps / 6.2831853
        if cy > 12 or 3 * np.pi * D1 / max(ps, 1.) < 1.2 * w and cy > 2: continue
        A = 2.24 * mu * (a / D1)**2 * a * (2.2 if m == 1 else 1.); f = np.exp(-(cy / 5.)**2) * min(cy * 6, 1.); u = A * f * np.sin(ps); g = -f * A / D1 * (2 * np.sin(ps) + ps * np.cos(ps)); r1 -= u * (1. if x > 0 else -1.); q -= np.log(max(1 + min(max(g, -.80), 3.), .2)) * min(1., 2.5 * lane / D1 + .3)
        if m == 1: z += 1.0 * np.exp(-max(D - lane, 0.) / 7.) * max(np.sin(ps + .9), 0.)**2 * f
    x = BW[0] - r
    if 0 < x < 4 * BW[3]:                                             # bending wave, four arms
        l = BW[1] / max(x, 20.)
        if l > 1.5 * w: z += BW[2] * np.exp(-(x / BW[3])**2) * min(x / 22., 1.) * np.sin(np.pi * x * x / BW[1] + 4 * phi)
    if 132500 < r < 136450:
        for m in range(PROP.shape[0]):
            x = r - PROP[m, 0]; h = PROP[m, 2]
            if abs(x) > 9 * h or w > 6 * h: continue
            y = wrap(phi - PROP[m, 1]) * PROP[m, 0]
            if abs(y) > 2200 * h: continue
            a, b = propeller(x, y, h, m); q += a * min(1., 1.2 * h / w); z += b
    if w < .35 and 126750 < r < 132000:                               # belts of small ones: one seat every 3 x 60 km, body 30 to 120 m
        i, j = int(np.floor(r / 3.)), int(np.floor(phi * 129000 / 60.))
        for b in range(-1, 2):
            if _h(i, j + b, 501) > .4: continue
            h = .03 + .09 * _h(i, j + b, 502)**3; x = r - (i + .25 + .5 * _h(i, j + b, 503)) * 3.; y = (phi * 129000 / 60. - j - b - _h(i, j + b, 504)) * 60.; a, c = propeller(x, y, h, (i * 31 + j + b) & 1023); q += a; z += c
    x = EDGE_B - r
    if -400 < x < 1200:                                               # outer edge of the B ring: two broad lobes, and tall heaps along part of it
        k = np.exp(-max(x, 0.) / 500.); r1 += -(38. * np.cos(2 * (phi - .55)) + 9 * vn2(phi * 40, 1.5, 611)) * k; e = EDGE_B - r1; L = phi * EDGE_B; on = min(max(1.5 * vn2(L / 9000., .5, 612) + .75, 0.), 1.)
        if -4 < e < 60 and w < 40: g_ = vn2(L / 260., .5, 616); v = max(vn2((L + 1.5 * e) / (26. + 14 * g_), .5, 613) * .6 + vn2((L + 2 * e) / 9., .5, 614) * .45 + .35 * vn2((L + 2.5 * e) / 3.1, e / 9., 617) + .20 * vn2((L + 2.5 * e) / 1.3, e / 4., 618) + .10 + .25 * g_, 0.); f = min(max((e + 1.5) / 4., 0.), 1.); f = f * f * (3 - 2 * f); on *= f; z += 3.1 * on * v**1.25 * (1 + .45 * vn2(L / 4., e / 6., 615) + .3 * vn2(L / 1.7, e / 2.2, 619)) * np.exp(-max(e, 0.) / (7. + 5 * g_)); q += on * (.9 * v - .1) * np.exp(-max(e, 0.) / 14.)
    if w < 6 and 122100 < r < 136700:                                 # straw: loose bunches, km wide, drawn out and leaning; strong in the troughs of the great waves
        s = .22
        for m in range(3):
            c, k = ((125270., 190.), (132300., 260.), (134260., 170.))[m]; u = r - c
            if u > -25: s += 1.3 * np.exp(-(u / k)**2) * min((u + 25) / 50, 1.)
        L = phi * r; a = r * .94 + L * .34; b = L * .94 - r * .34; v = 0.
        for m in range(4):
            l = (3.1, 1.35, .62, .29)[m]; f = min(max(l / (1.4 * w) - .5, 0.), 1.)
            if f > 0: v += f * vn2(a / l, b / (l * (9., 8., 7., 6.)[m]), 620 + m) * (.8, .75, .55, .4)[m]
        q += min(s, 1.3) * v * .55 - .02
    if 99000 < r < 113500:                                            # spokes: fine dust lifted off the B ring; radial at birth, then sheared
        n = 46; u = phi / 6.2831853 * n; j = int(np.floor(u))
        for b in range(-1, 2):
            k = (j + b) % n
            if _h(k, 3, 701) > .6 or vn2(k * .19, .5, 702, 0) < -.15: continue
            age = 2.6 * _h(k, 4, 701); lo, hi = 100500 + 5000 * _h(k, 5, 701), 107500 + 5500 * _h(k, 6, 701); om = 6.2831853 / 10.66 * ((112300 / r)**1.5 - 1); c = (j + b + .5 + .4 * (_h(k, 7, 701) - .5)) / n * 6.2831853 - age * om * .55; d = wrap(phi - c) * r; W = (800 + 1300 * _h(k, 8, 701)) * (.5 + (hi - r) / (hi - lo) * .9 if r < hi else .5)
            e = (r - lo) / (hi - lo); g = np.exp(-(d / W)**2 * (1 + .5 * vn2(r / 900., d / 700. + 9 * k, 703))) * min(max(e * 5, 0.), 1.) * min(max((1 - e) * 3, 0.), 1.); dust += .055 * _h(k, 9, 701)**.5 * g * (1 + .45 * vn2(d / 240., r / 3300., 704) + .3 * vn2(d / 90., r / 1700., 705))
    return r1, q, z, max(dust, 0.)
@njit(cache=True, fastmath=True)
def tall(r):
    """Where the sheet has heights worth a shadow search."""
    return EDGE_B - 1500 < r < EDGE_B + 700 or 136300 < r < 136700 or 131400 < r < 132100 or 133300 < r < 136000
@njit(cache=True, fastmath=True)
def relief(r, phi, w, s, z0, t):
    """Slope light and cast shadow of the lifted sheet: factor on sunlight for a sheet of middling depth."""
    e = max(.5 * w, .15); c, q = np.cos(phi), np.sin(phi); sr, sp, sz = s[0] * c + s[1] * q, -s[0] * q + s[1] * c, s[2]; zr = (form(r + e, phi, w, t)[2] - form(r - e, phi, w, t)[2]) / (2 * e); zp = (form(r, phi + e / r, w, t)[2] - form(r, phi - e / r, w, t)[2]) / (2 * e); m = (abs(sz) - (zr * sr + zp * sp) * (1. if sz > 0 else -1.)) / max(abs(sz), 1e-3); k = 1 + .55 * (min(max(m, 0.), 3.) - 1)
    ta = abs(sz) / max(np.sqrt(sr * sr + sp * sp), 1e-6); S = 1.
    if ta < .35:                                                      # walk toward the Sun; the highest crest is 4 km
        lim = 4. / ta; d = max(.5 * w, .3)
        for i in range(48):
            if d > lim: break
            z = form(r + d * sr / np.sqrt(sr * sr + sp * sp), phi + d * sp / np.sqrt(sr * sr + sp * sp) / r, w, t)[2]; b = (z * (1. if sz > 0 else -1.) - z0 * (1. if sz > 0 else -1.) - d * ta) / max(.06 + .15 * d * ta, .02)
            if b > 0: S = min(S, 1 - .93 * min(b, 1.))
            d *= 1.13; d += .25 * w
        hs = np.sqrt(sr * sr + sp * sp); ur, up_ = sr / hs, sp / hs   # narrow crests at known edges would slip between steps: look at each edge itself
        for m in range(3):
            rb = (EDGE_B + 38. * np.cos(2 * (phi - .55)), MOON[1, 0] - MOON[1, 1], MOON[1, 0] + MOON[1, 1])[m]
            if abs(rb - r) > lim + 30: continue
            for i in range(22 if m == 0 else 14):
                q = rb + (13. - 1.6 * i if m == 0 else (i - 6.5) * 1.1); D = q * q - (r * up_)**2
                if D < 0: continue
                D = np.sqrt(D)
                for g in (-1., 1.):
                    d = -r * ur + g * D
                    if d < .2 or d > lim: continue
                    z = form(q, phi + np.arctan2(d * up_, r + d * ur), max(w * .3, .3), t)[2] * (1. if sz > 0 else -1.); b = (z - z0 * (1. if sz > 0 else -1.) - d * ta) / (.05 + .05 * d * ta)
                    if b > 0: S = min(S, 1 - .93 * min(b, 1.))
    return k * S
