"""The point star the renderer draws today, and how a close-up star joins it without a step.

The renderer gives every star the spectrum of a stellar population of some age and metallicity
(src/photometric/spectra.ts, compileBandLut) times its red-band luminosity. This is the Python twin of that light.
"""
import json, os
import numpy as np
from core import *
from star import Star
from atmosphere import atmosphere

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'photometric')
SOLAR_LNU = 4 * np.pi * (3.085678e19**2) * 3.631e-20 * 10**(-0.4 * 4.65)       # erg/s/Hz of one Lsun,r, as in spectra.ts


class PointLight:
    """L_nu per unit red-band solar luminosity, on the renderer's 256-point grid with its MaStar correction."""

    def __init__(self):
        sed = json.load(open(os.path.join(SRC, 'default_sed_v2.json'))); m = json.load(open(os.path.join(SRC, 'mastar.json')))
        self.um = np.array(sed['scrubber']['wavelength_um']); self.z = np.array(sed['grids']['log10_z_solar'])
        self.a = np.array(sed['grids']['log10_age_yr']); s = np.array(sed['scrubber']['star_cont'])
        self.raw = s.copy()
        for iz, row in enumerate(m['flux']):
            for ia, red in enumerate(row):
                for k, v in enumerate(red):
                    mix = min(1, (k + 1) / 2, (len(red) - k) / 2)
                    s[iz, ia + m['firstAge'], m['firstBin'] + k] += mix * (v - s[iz, ia + m['firstAge'], m['firstBin'] + k])
        self.s = s
        self.bands = self._weights()

    def _weights(self):
        text = open(os.path.join(SRC, 'generated', 'config.ts')).read()
        i = text.index('export const REGISTERED_BANDS'); out = {}
        for line in text[i:].split('\n')[1:]:
            line = line.strip().rstrip(',')
            if not line.startswith('{'): break
            b = json.loads(line); w = np.zeros(256)
            for k, v in b['weights']: w[k] = v
            out[b['id']] = w
        return out

    def spectrum(self, log_age, log_z):
        a = np.clip(log_age, self.a[0], self.a[-1]); z = np.clip(log_z, self.z[0], self.z[-1])
        i = np.clip(np.searchsorted(self.a, a) - 1, 0, len(self.a) - 2); j = np.clip(np.searchsorted(self.z, z) - 1, 0, len(self.z) - 2)
        f = (a - self.a[i]) / (self.a[i + 1] - self.a[i]); g = (z - self.z[j]) / (self.z[j + 1] - self.z[j])
        return (1 - g) * ((1 - f) * self.s[j, i] + f * self.s[j, i + 1]) + g * ((1 - f) * self.s[j + 1, i] + f * self.s[j + 1, i + 1])

    def band(self, name, log_age, log_z):
        return float(self.spectrum(log_age, log_z) @ self.bands[name])


def star_lnu(star, um):
    """Mean over directions of the star's spectral luminosity, erg/s/Hz: the disc-integrated atmosphere."""
    f = np.zeros(len(um)); now = star.at(0.0)
    if star.shape.sphere():
        return atmosphere(round(star.teff, 1), round(float(np.clip(star.logg, -0.5, 9)), 2), round(star.feh, 2)).flux_at(um) * star.area * star.rcm**2
    from shape import sphere, elr_flux
    n, w = sphere(16, 2); r = star.shape.radius(n); p = n * r[..., None]
    a = w * r**2 / np.abs(np.sum(star.shape.normal(p) * n, -1)); t = star.t0 * (elr_flux(star.shape, p) * star.elr)**0.25
    for i in range(8):
        f += atmosphere(round(float(t[i, 0]), 0), round(float(star.logg), 2), round(star.feh, 2)).flux_at(um) * a[i].sum() * 2
    return f * star.rcm**2


def match_record(light, lum_r, log_age, log_z, seed=1, giant=None):
    """Find the star a catalogue record can be: exact red luminosity, colour as close as single stars allow.
    Returns the star and the factor per band by which its light must be multiplied to equal the point exactly."""
    target = light.spectrum(log_age, log_z)
    g, r, i = (target @ light.bands[k] for k in ('sdss.g', 'sdss.r', 'sdss.i'))
    want = -2.5 * np.log10(g / r)
    best = None
    for teff in np.geomspace(2600, 40000, 40):
        # Radius from the luminosity; gravity from the mass that such a star would have.
        logg = 4.4
        for _ in range(4):
            f = atmosphere(round(teff, 0), round(logg, 1), round(float(np.clip(log_z, -2, 0.3)), 1)).flux_at(light.um)
            rad = np.sqrt(lum_r * SOLAR_LNU / (f @ light.bands['sdss.r']) / (4 * np.pi)) / RSUN
            lbol = rad**2 * (teff / TSUN)**4
            m = np.clip(lbol**(1 / 3.5), 0.1, 60)
            logg = float(np.clip(np.log10(GSUN * m / rad**2), -0.5, 5.3))
        c = -2.5 * np.log10((f @ light.bands['sdss.g']) / (f @ light.bands['sdss.r']))
        if best is None or abs(c - want) < best[0]: best = (abs(c - want), teff, logg, rad, m, lbol, f)
    _, teff, logg, rad, m, lbol, f = best
    return {'teff': teff, 'logg': logg, 'radius': rad, 'mass': m, 'lum': lbol, 'want': want, 'miss': best[0],
            'factor': {b: float(target @ w) * lum_r * SOLAR_LNU / float(f @ w) / (4 * np.pi * (rad * RSUN)**2) for b, w in light.bands.items() if w[:-1].sum() > 0.5}}


def disc_weight(diameter_px):
    """Share of the light drawn as a resolved disc; the rest stays in the point. Smooth, reaches 0 and 1 exactly."""
    return smoothstep(1.0, 3.0, diameter_px)
