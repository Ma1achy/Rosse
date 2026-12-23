"""Ring systems: depth, particle brightness and dust against radius, from a table of measured features plus a seed.
Lengths in planet radii. Meant to be taken over by cloud/rings-small-bodies: a system is only sheets of arrays (Sheet).
Saturn's edges and gaps: PDS and Cassini tables (SECONDHAND) where the document says so, else PRIOR. Fine structure is seeded."""
import numpy as np
from dataclasses import dataclass, field
from numba import njit

LAM = np.array([.40, .44, .48, .52, .56, .60, .64, .69])
@dataclass
class Sheet:
    """One flat sheet on an even radius grid. tau: depth square to the sheet; w: big-particle albedo at LAM; dust: share of tau in dust."""
    r0: float; dr: float; tau: np.ndarray; w: np.ndarray; dust: np.ndarray; thick: float = 0.; wake: np.ndarray = None; w_dust: np.ndarray = None
@dataclass
class System:
    name: str; R_km: float; sheets: list; kind: int = 0; par: np.ndarray = field(default_factory=lambda: np.zeros(16)); power: float = 3.09; surge: float = .5

@njit(cache=True)
def _vn(x, seed, oc, gain):
    """One-dimensional value noise with smooth joins, zero mean, near unit spread."""
    o = np.zeros(x.size)
    for i in range(x.size):
        a = 1.; s = 0.; f = 1.
        for k in range(oc):
            y = x[i] * f + 17.3 * k; j = int(np.floor(y)); t = y - j; t = t * t * t * (t * (6 * t - 15) + 10); h = []
            for q in (j, j + 1):
                n = (q * 374761393 + (seed + k * 101) * 668265263) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; h.append((n ^ (n >> 16)) / 4294967295. * 2 - 1)
            s += a * (h[0] * (1 - t) + h[1] * t); f *= 2.03; a *= gain
        o[i] = s
    return o * 1.9 * np.sqrt(1 - gain * gain) / np.sqrt(1 - gain**(2 * oc)) if gain < 1 else o * 1.9 / np.sqrt(oc)
def noise(r, scale, seed, oc=5, gain=.7): return _vn(np.ascontiguousarray(r / scale), seed, oc, gain)
def step(x, a, w): return .5 * (1 + np.tanh((x - a) / w))
def tint(*v): return np.interp(LAM, [.40, .46, .52, .58, .64, .70], v)
ICE_B, ICE_A, DIM = tint(.55, .745, .86, .945, 1., 1.02), tint(.64, .80, .89, .955, 1., 1.02), tint(.62, .74, .85, .94, 1., 1.04)

def saturn(seed=7, n=65536):
    """D, C, B, Cassini Division, A, F on a 1.2 km grid, then G and E."""
    R = 60268.; km = np.linspace(66900, 141500, n); I = lambda *p: np.interp(km, [q[0] for q in p], [q[1] for q in p]); box = lambda a, b, w=6.: step(km, a, w) * step(-km, -b, w)
    N = lambda s, k, oc=5, g=.7: noise(km, s, seed + k, oc, g); t = np.zeros(n)
    # D: dust; C: slow rise, plateaus, gaps with ringlets
    dust = 1. * box(60000, 74491); t += box(66900, 74491) * (2e-4 * np.exp((km - 71000) / 2200) * np.exp(.5 * N(900, 1))).clip(0, 2e-3) + 1e-3 * np.exp(-((km - 71710) / 60)**2) + 8e-4 * np.exp(-((km - 67580) / 25)**2)
    c = I((74491, .045), (77500, .07), (80500, .09), (83000, .06), (86000, .085), (89000, .10), (90500, .10), (91975, .24)) * np.exp(.16 * N(1300, 2, 7, .75))
    for a, w, d in ((76265, 90, .16), (77160, 170, .30), (79265, 200, .28), (82040, 210, .30), (84750, 190, .42), (85700, 170, .38), (86440, 140, .34), (88400, 110, .40), (89190, 170, .40), (89850, 130, .42), (90500, 90, .38)): p = box(a - w / 2 - 20, a + w / 2 + 20, 14); c = c * (1 - p) + p * d * (1 + .12 * N(60, 3)) + p * .10 * (np.exp(-((km - a + w / 2) / 22)**2) + np.exp(-((km - a - w / 2) / 22)**2))
    for a, b, rl, wd, d in ((77750, 77920, 77883, 12, 1.1), (87342, 87610, 87510, 32, 1.4), (88702, 88732, 88716, 8, 1.), (90200, 90222, 0, 0, 0)): c *= 1 - box(a, b, 4); c += (d * box(rl - wd, rl + wd, 3) if d else 0)
    t += c * box(74491, 91975, 25)
    # B: four regions; the second flips between two states, the third is almost opaque
    b1 = 1.25 * np.exp(.20 * N(900, 4, 7, .8)) + .35 * np.exp(-((km - 92500) / 180)**2); b2 = 1.35 + 2.3 * step(N(620, 5, 6, .7), .05, .35) + .3 * N(110, 6); b3 = 4.6 + .9 * N(420, 7) + .4 * N(60, 8); b4 = 2.7 * np.exp(.33 * N(820, 9, 7, .75)); m = lambda a, w=60.: step(km, a, w)
    b = b1 * (1 - m(99000)) + b2 * m(99000) * (1 - m(104500, 120)) + b3 * m(104500, 120) * (1 - m(110000, 200)) + b4 * m(110000, 200); t += b.clip(.6) * box(91975, 117500, 1.5)
    # Cassini Division: gaps by name, bands between, ramp to A
    d = .085 * np.exp(.35 * N(330, 10)) + .07 * box(118280, 118590, 10) * 0 + .10 * box(118640, 118920, 25) + .13 * box(119000, 119390, 40) + .06 * box(120320, 120900, 60) + I((120900, 0), (122050, .10))
    for a, b_ in ((117500, 117932), (118188, 118283), (118597, 118630), (118931, 118969), (119403, 119407), (119848, 120086), (120231, 120246), (120305, 120318)): d *= 1 - .995 * box(a, b_, 4)
    t += d * box(117500, 122050, 5) + .55 * box(117806, 117830, 4) + .08 * box(119990, 120035, 5)
    # A: high inner part, long flat, two gaps, trains of waves
    a = I((122050, .72), (122600, 1.0), (123700, .90), (124500, .66), (126500, .48), (130500, .43), (133400, .52), (135000, .56), (136770, .62)) * np.exp(.055 * N(700, 11, 7, .85)); wv = np.ones(n)
    #   (resonance, wavelength scale km^2, strength, reach km): crests narrow outward
    for L, S, A_, D in ((125270, 5200, .30, 260), (130700, 5200, .34, 260), (132300, 7600, .55, 330), (134260, 5400, .36, 230), (131900, -6000, .22, 260), (128950, 2400, .2, 120), (130450, 2300, .2, 110), (131590, 2300, .2, 110), (132720, 2300, .22, 110), (133200, 2200, .2, 100), (134680, 2200, .24, 100), (135130, 2200, .24, 100), (135550, 2200, .25, 100), (135900, 2200, .26, 90), (136190, 2200, .26, 90), (136420, 2100, .24, 70)):
        x = (km - L) * np.sign(S); on = x > 0; ph = np.pi * x * x / abs(S) / 1.; wv *= 1 + on * A_ * 1.8 * (np.exp(1.1 * np.cos(ph - 1.)) / 1.33 - .95) * np.minimum(x / 25, 1).clip(0) * np.exp(-(np.abs(x) / D)**2)
    a = a * wv.clip(.15); a *= 1 - box(133423, 133745, 1.2); a *= 1 - box(136487, 136522, 1.2); t += a * box(122050, 136770, 1.2)
    enc = .012 * np.exp(-((km - 133584) / 9)**2) + .006 * np.exp(-((km - 133484) / 9)**2) + .005 * np.exp(-((km - 133700) / 10)**2); t += enc
    # Roche Division and F: a bright core inside a dust skirt and side strands
    t += 2.5e-4 * box(136770, 139400, 200) + .0010 * np.exp(-((km - 137630) / 60)**2); f = .24 * np.exp(-((km - 140220) / 14)**2) + .030 * np.exp(-((km - 140220) / 130)**2) + .035 * np.exp(-((km - 140060) / 16)**2) + .022 * np.exp(-((km - 140390) / 18)**2); t += f
    dust = np.clip(dust + box(136800, 142000) + (enc > 1e-4) * box(133423, 133745) * .9 + .02, 0, .97); dust = np.where((km > 139800), .75, dust)
    # albedo of the big particles by region, at 0.65 um
    fine = N(240, 12, 7, .8); w = I((66900, .25), (74491, .26), (83000, .29), (90500, .33), (91900, .50), (93000, .74), (99000, .82), (104500, .86), (117500, .84), (117512, .44), (120500, .46), (122000, .62), (122700, .72), (133000, .73), (136770, .74), (141500, .60)); bw = .6 * noise(km, 700, seed + 13, 7, .82) + .4 * fine; w = 1 - (1 - w) * np.exp(-.42 * bw * box(92000, 117500, 400) - .07 * fine * box(122050, 136770) - .10 * fine * (1 - box(91900, 200000))); mix = box(92000, 117500, 900)[:, None]; dim = np.clip(box(60000, 91500, 500) + box(117500, 122000, 300), 0, 1)[:, None]
    col = (ICE_B * mix + ICE_A * (1 - mix)) * (1 - dim) + DIM * dim; wake = .85 * box(123500, 132500, 1500) + .3 * box(133000, 136700, 500) + .12 * box(92000, 99500, 800)
    main = Sheet(km[0] / R, (km[1] - km[0]) / R, t, (w[:, None] * col).clip(0, .97), dust, wake=wake)
    r = np.linspace(2.55, 8.2, 4096); g = 4e-6 * step(r, 2.755, .004) * np.exp(-np.maximum(r - 2.775, 0) / .055) * step(r, 2.72, .01); e = 5e-6 * np.where(r < 3.95, (np.maximum(r, 1) / 3.95)**15, (r / 3.95)**-7)
    return System('saturn', R, [main, Sheet(r[0], r[1] - r[0], g + e, np.full((4096, 8), .5), np.ones(4096), thick=.05, w_dust=tint(1.0, .98, .95, .92, .90, .88))], kind=1, par=np.array([140220 / R, 400 / R] + [0.] * 14))

def lines(R, rows, n, lo, hi, w0, dusty=0., background=()):
    """Narrow rings: (radius km, width km, tau, dust share, edge sharpness)."""
    km = np.linspace(lo, hi, n); t = np.zeros(n); d = np.zeros(n)
    for a, w, tau, du in rows: x = (km - a) / (w / 2); k = np.exp(-np.abs(x)**8 * np.log(2)); t += tau * k; d += tau * du * k
    for a, b, tau in background: k = step(km, a, 60) * step(-km, -b, 60); t += tau * k; d += tau * k * .7
    return Sheet(lo / R, (km[1] - km[0]) / R, t, np.repeat(w0[None], n, 0), np.where(t > 0, d / np.maximum(t, 1e-30), 0.))
URANUS = [(41837, 1.6, .3, 0), (42234, 2., .45, 0), (42571, 2.4, .3, 0), (44718, 7.4, .38, 0), (45661, 8., .30, 0), (47176, 1.7, .35, 0), (47200, 42., .02, .1), (47627, 2.2, 1.4, 0), (48300, 4.8, .45, 0), (48294, 12., .02, .1), (50024, 2.2, .12, .8), (51149, 58., 1.35, 0)]
def uranus(n=131072):
    """Ten narrow, charcoal-dark rings. The outer one is an ellipse, wide and thin at one end. Slightly red-grey particles."""
    R = 25559.; s = lines(R, URANUS, n, 41000, 51600, .055 * tint(.92, .95, .98, 1., 1.02, 1.03), background=[(37000, 41350, 1.5e-4), (43000, 43700, 2e-5)]); return System('uranus', R, [s], kind=2, par=np.array([51149 / R, .00794, 38. / 58, 60 / R] + [0.] * 12), power=2.6)
def neptune(n=131072):
    """Two thin dusty rings, two faint broad ones, and the arcs."""
    R = 24764.; s = lines(R, [(62933, 26., .0045, .4), (53200, 110., .0032, .5), (57200, 100., .0009, .5)], n, 40700, 63600, .06 * tint(.85, .9, .95, 1., 1.05, 1.08), background=[(40900, 42900, 8e-5), (53250, 57200, 8e-5)]); s.w_dust = tint(.55, .62, .70, .78, .84, .88)
    return System('neptune', R, [s], kind=3, par=np.array([62933 / R, 40 / R] + [0.] * 14), power=2.6)
def wide(seed=3, n=65536):
    """After the reading of J1407b by Kenworthy & Mamajek 2015: rings to 0.6 AU, a clean gap at 0.4 AU, tens of bands. THEORETICAL. Radii in planet radii (one Jupiter: 71,492 km)."""
    r = np.linspace(2.1, 1256., n); g = np.random.default_rng(seed); t = np.zeros(n); e = np.concatenate([np.geomspace(2.3, 40, 16) * np.exp(g.uniform(-.06, .06, 16)), np.sort(g.uniform(45, 1250, 42)), [1256]]); hue = np.zeros(n)
    for a, b in zip(e[:-1], e[1:]): m = step(r, a, .02 + a * .0008) - step(r, b, .02 + a * .0008); t += np.exp(g.normal(-1.0, 1.35)) * m; hue += g.normal(0, 1) * m
    x = r / 1256.; t *= np.exp(.35 * noise(r, 26., seed, 8, .8) + .25 * noise(np.log(r) * 40, 1., seed + 5, 7, .8)); t *= 1 - .998 * step(r, 838, .8) * step(-r, -871, .8)
    for q in (118., 236., 402., 575., 1043.): h = q * .011; t *= 1 - .985 * step(r, q - h, .3) * step(-r, -q - h, .3)
    t = np.minimum(t, 5.) * step(-r, -1250, 1.5); w = (.60 + .09 * hue + .05 * noise(r, 90., seed + 9, 5, .6) + .055 * noise(np.log(r) * 50, 1., seed + 21, 9, .86)).clip(.3, .85)[:, None]; q = np.clip(1.1 * x + .22 * hue, 0, 1)[:, None]; w = w * (tint(.34, .50, .67, .84, 1., 1.08) * (1 - q) + tint(.74, .84, .91, .96, 1., 1.01) * q)
    return System('wide', 71492., [Sheet(r[0], r[1] - r[0], t, w, np.full(n, .12), w_dust=tint(.6, .7, .8, .88, .95, 1.))], kind=5, power=2.6)
def rock(seed=11, n=32768):
    """A rock ring round a warm planet, inside the Roche limit for rock. THEORETICAL (Schlichting & Chang 2011; Tomkins 2024 for one round Earth)."""
    r = np.linspace(1.28, 2.42, n); t = np.interp(r, [1.28, 1.34, 1.42, 1.55, 1.60, 1.78, 1.92, 1.93, 1.955, 1.96, 2.1, 2.28, 2.36, 2.42], [0, .05, .16, .28, 1.0, 1.7, 1.2, .02, .03, .7, .55, .42, .3, 0]) * np.exp(.34 * noise(r, .05, seed, 8, .8) + .12 * noise(r, .006, seed + 1, 5, .8)); t *= 1 - .97 * step(r, 2.205, .0008) * step(-r, -2.216, .0008); t *= 1 - .9 * step(r, 1.502, .001) * step(-r, -1.51, .001)
    w = (.40 + .05 * noise(r, .08, seed + 2, 6, .75))[:, None] * tint(.50, .64, .78, .90, 1., 1.05); return System('rock', 6900., [Sheet(r[0], r[1] - r[0], t, w, np.full(n, .05), w_dust=tint(.7, .8, .88, .94, 1., 1.02))], power=2.8)
def young(seed=5, n=32768):
    """A moon torn apart some hundred orbits ago: mean depth here, clumps and arcs in scene.modulate (kind 4). THEORETICAL."""
    r = np.linspace(1.25, 3.1, n); t = np.interp(r, [1.25, 1.4, 1.6, 1.85, 2.0, 2.2, 2.5, 2.8, 3.1], [0, .05, .25, .55, .75, .5, .24, .08, 0]) * np.exp(.25 * noise(r, .07, seed, 7, .8)); w = (.86 + .05 * noise(r, .1, seed + 2, 6, .75)).clip(.6, .96)[:, None] * tint(.93, .97, .99, 1., 1., .99)          # hardly any dirt yet
    return System('young', 60268., [Sheet(r[0], r[1] - r[0], t, w, np.full(n, .22), w_dust=tint(.75, .82, .9, .95, 1., 1.))], kind=4)
