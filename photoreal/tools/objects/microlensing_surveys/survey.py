"""Surveys: where, when and how often each telescope looks, and the events it would record."""
import base, numpy as np
from dataclasses import dataclass
import galaxy as G, stars as S, observe as O, single, mass
from units import *

mass.use('mended')


@dataclass(frozen=True)
class Survey:
    name: str; ins: O.Instrument; fields: tuple    # (l, b, square degrees)
    cadence: float; night: float                    # days between frames; share of a day in which it can look (1 in space)
    clear: float                                    # share of nights or frames kept
    seasons: tuple                                  # (start, end) days from the first
    slow: tuple = ()                                # (start, end, cadence) of thin coverage
    lim: float = 23.                                # sources counted to this magnitude
    note: str = ''


_RF = tuple((l, -1.2, .281) for l in (-.418, -.009, .400, .809, 1.218))
_H = YR / 2                                          # seasons half a year apart, spring and autumn
_S = tuple((k * _H, k * _H + 70.5) for k in (0, 1, 2, 7, 8, 9))                                  # six fast seasons at both ends of five years; exact dates undecided
_L = tuple((k * _H, k * _H + 70.5, 5.) for k in (3, 4, 5, 6))
ROMAN = Survey('Roman', O.ROMAN, _RF, 12.1 / 1440, 1., .98, _S, _L, 25., 'five fields at b = -1.2; F146 every 12.1 min, six seasons of 70.5 d, four thin ones')
ROMAN_GC = Survey('Roman, Galactic Centre field', O.ROMAN, ((0., -.125, .281),), 12.1 / 1440, 1., .98, _S, _L, 25.)
ROMAN_C7 = Survey('Roman, 2019 design', O.replace(O.ROMAN, texp=46.8), tuple((l, b, .28) for l, b in ((0., -1.6), (.41, -1.6), (.82, -1.6), (1.23, -1.6), (.2, -.85), (.61, -.85), (1.02, -.85))), 15.16 / 1440, 1., .98, tuple((k * _H, k * _H + 72) for k in (0, 1, 2, 7, 8, 9)), (), 25.)     # layout PRIOR, area 1.96 SEARCH
OGLE = Survey('OGLE-IV', O.OGLE, ((1.087, -2.389, 1.4),), 1 / 24., .30, .65, tuple((k * YR, k * YR + 250) for k in range(1)), (), 21., 'one field, 60 min')
KMT = Survey('KMTNet', O.KMT, ((1.0, -1.8, 4.), (.8, -3.2, 4.), (-1.6, -2.5, 4.)), 15 / 1440, .80, .55, ((0, 250),), (), 21.5, 'three prime fields at 4 an hour, three sites')
RUBIN = Survey('Rubin', O.RUBIN, ((1.0, -2.5, 9.6),), 4., 1., .85, tuple((k * YR, k * YR + 240) for k in range(10)), (), 23.5, 'one pointing at a mean of 4 d; cadence undecided')
EUCLID = Survey('Euclid, with Roman (idea only)', O.EUCLID, _RF, 1 / 24., 1., .95, ((0., 30.),), (), 24., 'no such campaign is agreed')


def epochs(sv, rng, t0=0., slow=True):
    """Moments of exposure (days), with nights, weather and lost frames."""
    out = []
    for a, b in sv.seasons:
        t = np.arange(a, b, sv.cadence); t = t[np.mod(t, 1.) < sv.night]; day = np.floor(t).astype(int)
        good = rng.random(day.max() - day.min() + 1) < sv.clear if sv.night < 1 else None
        out.append(t[good[day - day.min()]] if good is not None else t[rng.random(len(t)) < sv.clear])
    if slow: out += [np.arange(a, b, c) for a, b, c in sv.slow]
    return np.sort(np.concatenate(out)) + t0


def faint_light(sight, ins, n=200000, rng=None):
    """(mean light of unresolved stars, e/s a pixel; blend drawer). A star is blended with all others whose image falls within half a width of it."""
    rng = rng or np.random.default_rng(5); lim = 30.; s = sight.draw(n, rng, ins.band, lim); f = O.rate(ins, s['mag'][:, ins.band]); per = s['total'] / 3600.**2      # stars per square arcsec
    area = np.pi * (ins.fwhm / 2)**2; lam = per * area; order = np.argsort(f); cum = np.cumsum(f[order]) / n * per
    # stars resolved from their neighbours: brighter than the magnitude at which there is one star per 10 beams
    k = int(np.clip(n * (1 - .1 / max(lam, .1)), 0, n - 1)); back = cum[k] * ins.pixel**2
    def blend(m, g):
        c = g.poisson(lam, m); return np.array([f[g.integers(0, n, int(v))].sum() for v in c]) if lam < 400 else np.full(m, f.mean() * lam)
    return back, blend


def draw_events(sv, n=4000, seed=1, umax=1., kinds=None, field=0, raw=400000, pbh=0., census=None):
    """n events drawn as the sky makes them on one field. 'per': real events per draw per square degree per year for |u0| < umax."""
    l, b, _ = sv.fields[field]; rng = np.random.default_rng([seed, field, 11]); sight = S.Sight(l, b); keep = {}
    def src(m, g, u): s = sight.draw(m, g, sv.ins.band, sv.lim); keep.update(s); return s['D'], s['v']
    r = G.sightline(l, b, n=raw, seed=int(rng.integers(1 << 31)), source=src); w = r['w'] * umax
    if kinds is not None: w = np.where(np.isin(r['kind'], kinds), w, 0)
    total = w.sum() * keep['total']; i = rng.choice(raw, n, p=w / w.sum()); thE, re = einstein(r['m'][i], r['dl'][i], r['ds'][i]); pick = {k: r[k][i] for k in ('te', 'kind', 'm', 'dl', 'ds', 'two', 'wide')}
    ins = sv.ins; back, blend = faint_light(sight, ins, rng=rng); mag = keep['mag'][i]
    return dict(pick, thE=thE, re=re, u0=rng.uniform(-umax, umax, n), t0=rng.random(n), mag=mag, r=keep['r'][i], rho=keep['r'][i] * RSUN / r['ds'][i] / thE,
                piE=(1 / r['dl'][i] - 1 / r['ds'][i]) / thE, phi=rng.uniform(0, 2 * np.pi, n), blend=blend(n, rng), back=back, per=total / n, stars=keep['total'], gamma=r['gamma'], tau=r['tau'], sight=sight)


_Z = None
def light(u, rho):
    """Magnification of a star with a size: table of the reference code (0.6 per cent for rho < 0.1), exact disc for larger stars."""
    global _Z
    if _Z is None: _Z = single.near_table(64)
    u = np.maximum(np.abs(u), 1e-9)
    if rho > .15: return np.where(u < 12 * rho + 3, np.interp(u, *_disc(rho)), single.amp(u))
    z, b0, b1 = _Z; return single.amp(u) * np.where(u < 7.9 * rho, np.interp(u / rho, z, b0) - .3 * np.interp(u / rho, z, b1), 1.)


def _disc(rho):
    x = np.unique(np.r_[np.linspace(1e-6, 2 * rho, 120), np.linspace(2 * rho, 12 * rho + 3, 200)]); return x, single.disc_limb(x, np.full_like(x, rho), .3)


def curve(ev, k, t, sv, rng=None):
    """Light curve of event k at times t: (light in units of the source's, true model, error), with blend. Flux errors follow the light at that moment."""
    ins = sv.ins; m = ev['mag'][k, ins.band]; fs = O.rate(ins, m); fb = ev['blend'][k]; A = light(np.hypot(ev['u0'][k], (t - ev['t0'][k]) / ev['te'][k]), ev['rho'][k]); f = fs * A + fb
    n = O.pixels(ins); b = (10**(-.4 * (ins.sky - ins.zp)) * ins.pixel**2 + ins.dark + ev['back']) + ins.read**2 / ins.texp; e = np.sqrt((f + n * b) / ins.texp + (ins.floor * f)**2)
    e = np.where(f * ins.texp * O.psf(ins).max() > ins.full, np.inf, e); y = f if rng is None else f + e * np.where(np.isfinite(e), rng.normal(size=len(t)), 0); return y / fs, f / fs, e / fs


def found(ev, sv, seed=2, slow=True):
    """Test every event. Each gets a random peak time within the survey's whole span, thin times and gaps included.
    Returns (chi2 above a constant star, points in a row above 3 sigma, u0 < 1 peak inside a season)."""
    rng = np.random.default_rng([seed, 12]); T = epochs(sv, rng, slow=slow); a, b = sv.seasons[0][0], sv.seasons[-1][1]; pad = 0.; n = len(ev['te']); ev['t0'] = rng.uniform(a - pad, b + pad, n); ev['span'] = (b - a + 2 * pad) / YR
    out = np.zeros((n, 2)); step = max(len(T) // 60000, 1)
    for k in range(n):
        w = 6 * ev['te'][k] * max(1., ev['rho'][k]) + .02; i, j = np.searchsorted(T, [ev['t0'][k] - w, ev['t0'][k] + w])
        if j - i < 3: continue
        t = T[i:j]; s = max(len(t) // 3000, 1); t = t[::s]; _, f, e = curve(ev, k, t, sv); g = np.isfinite(e); iv = np.where(g, 1 / np.where(g, e, 1)**2, 0)
        # the best constant: from the points near the event and the rest of the survey at its base level
        base_ = 1 + ev['blend'][k] / O.rate(sv.ins, ev['mag'][k, sv.ins.band]); rest = max(len(T) - (j - i), 0) / s * np.median(iv); c = (iv @ f + rest * base_) / (iv.sum() + rest) if iv.sum() + rest > 0 else 0
        out[k, 0] = s * (iv @ (f - c)**2 + rest * (base_ - c)**2); h = (f - base_) * np.sqrt(iv) > 3; run = np.diff(np.where(np.r_[True, ~h, True])[0]) - 1; out[k, 1] = run.max() * s
    ev['chi2'], ev['run'] = out.T; ev['season'] = np.any([(ev['t0'] > p) & (ev['t0'] < q) for p, q in sv.seasons], 0); return out


DCHI, RUN = 500., 6                                  # as in the Roman forecasts: 500 for events, 300 with 6 points in a row for free planets
def ok(ev, dchi=DCHI, run=RUN): return (ev['chi2'] > dchi) & (ev['run'] >= run)
def number(ev, sel, sv, field=0): return ev['per'] * sel.sum() * sv.fields[field][2] * ev['span']       # over the whole survey, one field


def shift(u): return u / (u * u + 2)                 # astrometric shift in Einstein radii, resolved from any blend
