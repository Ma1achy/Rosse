"""One star from mass, age, metallicity, rotation and seed: its surface light at any point, band and time.

Everything is a function of (parameters, seed, t). No state is stored between times.
Exact: energy budget (mean of sigma T^4 over the sphere is L), shape, limb darkening given the atmosphere tables.
Approximate: every pattern (granules, spots, faculae, clouds) and every scaling law; labels are in stars-close.md.
"""
import numpy as np
from core import *
from evolve import evolve
from atmosphere import atmosphere, LAM, MU, BANDS
from shape import Roche, rotating, elr_flux, sphere
from field import Field, seed_pairs


def cie_xyz(um):
    """Wyman, Sloan & Shirley 2013 multi-lobe fit of the CIE 1931 observer."""
    n = np.asarray(um) * 1000
    g = lambda m, a, b: np.exp(-0.5 * ((n - m) * np.where(n < m, a, b))**2)
    return np.stack([0.362 * g(442.0, 0.0624, 0.0374) + 1.056 * g(599.8, 0.0264, 0.0323) - 0.065 * g(501.1, 0.0490, 0.0382),
                     0.821 * g(568.8, 0.0213, 0.0247) + 0.286 * g(530.9, 0.0613, 0.0322),
                     1.217 * g(437.0, 0.0845, 0.0278) + 0.681 * g(459.0, 0.0385, 0.0725)])


XYZ2RGB = np.array([[3.2406, -1.5372, -0.4986], [-0.9689, 1.8758, 0.0415], [0.0557, -0.2040, 1.0570]])
FINE = np.linspace(0.38, 0.78, 201)
CIE = cie_xyz(FINE)


def visible(i_nu_at):
    """Luminance-weighted linear sRGB of a spectrum, from a function um -> I_nu. Units: erg/s/cm2/um/sr weighted by CIE."""
    i_lam = i_nu_at(FINE) / FINE**2
    return XYZ2RGB @ np.trapezoid(CIE * i_lam, FINE, axis=1) * C * 1e4


class Table:
    """Band intensity against local temperature and mu, at one gravity. log I is interpolated in 1/T."""

    def __init__(self, t_lo, t_hi, logg, feh, n=14):
        self.x = np.linspace(1 / t_hi, 1 / t_lo, n)
        atm = [atmosphere(round(float(1 / x), 1), round(float(logg), 2), round(float(feh), 2)) for x in self.x]
        self.spec = np.stack([a.i for a in atm])                         # [T, lam, mu]
        self.band = {b: np.log(np.maximum(np.stack([a.band_i(b) for a in atm]), 1e-250)) for b in BANDS}
        rgb = np.stack([[visible(lambda u, m=m, a=a: np.interp(u, LAM, a.i[:, m])) for m in range(len(MU))] for a in atm])
        # Interpolate luminance in log and chromaticity linearly: channels can be negative for the reddest spectra.
        lum = rgb @ np.array([0.2126, 0.7152, 0.0722])
        self.lum = np.log(np.maximum(lum, 1e-250)); self.chroma = rgb / np.maximum(lum, 1e-250)[..., None]

    def _w(self, t, mu):
        u = np.clip((1 / t - self.x[0]) / (self.x[1] - self.x[0]), 0, len(self.x) - 1.000001)
        i = u.astype(int); fu = u - i
        m = np.clip(np.interp(mu, MU, np.arange(len(MU))), 0, len(MU) - 1.000001)
        j = m.astype(int); fm = m - j
        return i, j, fu, fm

    @staticmethod
    def _mix(a, i, j, fu, fm):
        if a.ndim == 3:
            fu, fm = fu[..., None], fm[..., None]
        return (a[i, j] * (1 - fu) + a[i + 1, j] * fu) * (1 - fm) + (a[i, j + 1] * (1 - fu) + a[i + 1, j + 1] * fu) * fm

    def __call__(self, band, t, mu):
        w = self._w(np.asarray(t, float), np.asarray(mu, float))
        if band == 'rgb':
            return np.exp(self._mix(self.lum, *w))[..., None] * self._mix(self.chroma, *w)
        return np.exp(self._mix(self.band[band], *w))


def granule_raw(p, seed, slot):
    """Bright cells with dark lanes. Raw value; Star uses the measured mean and rms below."""
    q = p + 0.20 * np.stack([value_noise(p * 1.9 + k * 9.1, seed + k) for k in range(3)], -1)
    q = q + 0.07 * np.stack([value_noise(p * 5.3 + k * 4.7, seed + 5 + k) for k in range(3)], -1)
    f1, f2, cid = worley(q, seed, slot)
    e = f2 - f1
    lane = 0.6 * np.exp(-(e / 0.11)**2) + 0.4 * np.exp(-(e / 0.33)**2)      # a sharp core and soft shoulders
    return (0.60 + 0.60 * cid) * (1 - lane) - 0.12 * np.exp(-(f1 / 0.26)**2) + 0.12 * value_noise(p * 4.3, seed + 9)


def _stats():
    rng = np.random.default_rng(3); p = rng.uniform(0, 400, (400000, 3))
    # Points on a plane cut, as on a sphere of large radius.
    p[:, 2] = 200 + 0.31 * p[:, 0] + 0.17 * p[:, 1]
    v = granule_raw(p, 11, 0)
    return float(v.mean()), float(v.std())


GRAN_MEAN, GRAN_RMS = _stats()
UMBRA, PENUMBRA, SPOT_B = 0.72, 0.25, 3000.0     # vertical field over peak at the umbra and penumbra rims


class Star:
    def __init__(self, mass, age_myr, feh=0.0, period_days=None, seed=1, state=None, **over):
        self.mass, self.age, self.feh, self.seed = mass, age_myr, feh, int(seed)
        s = state or evolve(mass, age_myr, feh)
        self.state, self.kind = s, s.phase
        self.teff, self.logg, self.lum, self.radius = s.teff, s.logg, s.lum, s.radius
        for k, v in over.items():
            setattr(self, k, v)
        if over:
            self.lum = self.radius**2 * (self.teff / TSUN)**4
        self.rcm = self.radius * RSUN
        g = 10**self.logg
        # Convective envelope: cool dwarfs, all cool giants, white dwarfs below about 14,000 K (hydrogen skin).
        edge = 14000 if self.kind == 'white_dwarf' else 8300 if self.logg > 3.5 else 7000
        self.convective = float(1 - smoothstep(0.88 * edge, 1.04 * edge, self.teff))
        self.tau_c = 12.3 / np.sqrt(self.lum)                                    # Reiners et al. 2022, days
        if self.logg < 3.5: self.tau_c = 60.0
        self.period = period_days or self._period()
        crit = np.sqrt(G * s.mass * MSUN / self.rcm**3)
        self.omega = 2 * np.pi / (self.period * DAY)
        # Solve for the equatorial Kepler ratio with the oblate equator included.
        w = self.omega / crit
        for _ in range(30):
            w = min(self.omega / crit * (1 + w * w / 2)**0.5 * (1 if w < 0.05 else (rotating(min(w, 0.95)).req**1.5) / (1 + w * w / 2)**0.5), 0.95)
        self.shape = rotating(w)
        self.rossby = self.period / self.tau_c
        self._activity()
        self._granules(g)
        self._dark()
        if not self.shape.sphere():
            n, wt = sphere(48, 4); r = self.shape.radius(n); p = n * r[..., None]
            cos = np.abs(np.sum(self.shape.normal(p) * n, -1))
            f = elr_flux(self.shape, p); a = wt * r**2 / cos
            self.area = float(a.sum()); self.elr = self.area / float(np.sum(f * a))
        else:
            self.area, self.elr = 4 * np.pi, 1.0
        self.f0 = self.lum * LSUN / (self.area * self.rcm**2)                    # mean surface flux
        self.t0 = (self.f0 / SB)**0.25
        lo = min(self.t_umbra, self.t0 * 0.62) * 0.96
        hi = self.t0 * (1.45 if not self.shape.sphere() else 1.30)
        if self.kind == 'protostar': hi = max(hi, 9500)
        self.table = Table(max(lo, 250), hi, np.clip(self.logg, -0.5, 9), np.clip(self.feh, -4, 0.5))
        self._now = None; self._curve = {}

    def _period(self):
        u = float(rand(self.seed, 501))
        k, m = self.kind, self.mass
        if k == 'white_dwarf': return 0.3 + 2 * u
        if k == 'brown_dwarf': return 0.15 + 0.6 * u
        if k == 'protostar': return 2 + 8 * u
        if self.logg < 3.5: return self.radius * 50.6 / (1 + 4 * u if self.teff < 7500 else 30 + 60 * u)
        if m > 1.3: return self.radius * 50.6 / (60 + 190 * u)                   # v in km/s
        return 25.4 * (self.age / 4570)**0.5 * (min(self.tau_c / 12.3, 6))**0.5   # Skumanich braking

    def _activity(self):
        ro = self.rossby
        self.spot_cover = 0.0; self.cycle = 0.0; self.dipole = 0.0; self.fossil = False
        hot = self.convective
        if self.kind == 'white_dwarf': hot = 0
        if self.kind == 'brown_dwarf': hot = 0.0
        self.spot_cover = 0.25 * min(1.0, (ro / 0.21)**-2.25) * hot
        if self.logg < 1.5: self.spot_cover = 0.0                                 # huge cells, not solar spots
        self.bmean = hot * (2050 * ro**-0.11 if ro < 0.13 else 199 * ro**-1.26)
        self.cycle = 4018 * (self.period / 25.4)**0.5                             # days; ours, the law is disputed
        self.dipole = min(5.0 * (max(ro, 0.13) / 2.0)**-1.7, 500) * hot
        self.lx = self.lum * LSUN * 10**-3.13 * (min(1, (ro / 0.13)**-2.7)) * hot
        if self.logg < 2.2 and self.kind != 'protostar': self.lx *= 1e-4 if self.logg < 1.5 else 0.05
        if self.teff > 15000 and self.kind != 'white_dwarf':
            self.lx = self.lum * LSUN * 10**-6.91
        if hot == 0 and 7500 < self.teff < 25000 and self.kind == 'main_sequence' and rand(self.seed, 77) < 0.1:
            self.fossil, self.dipole = True, 1500.0                               # Ap/Bp star
        self.fx = self.lx / (4 * np.pi * self.rcm**2)
        self.t_corona = 0.11e6 * max(self.fx, 1.0)**0.26                          # Johnstone & Guedel 2015
        # Loop heating follows the X-ray output; a solar active region gives 1. Ours.
        self.heat = float(np.clip((self.fx / 2.7e4)**0.45, 0.02, 60)) if hot > 0 and self.lx > 0 else 0.0

    def _granules(self, g):
        # Trampedach et al. 2013 size; contrast is our plane through four published anchors.
        self.gran = 10**(1.3210 * np.log10(self.teff) - 1.0970 * self.logg + 0.0306) * 1e8 / self.rcm
        c = 15 + 40 * np.log10(self.teff / TSUN) - 1.6 * (self.logg - 4.44)
        self.gran_rms = float(np.clip(c, 1.0, 24.0)) / 100 * self.convective
        self.gran_life = 420 * (GSUN / g) * np.sqrt(self.teff / TSUN) / DAY       # days
        self.super = min(30e8 / 1.35e8 * self.gran, 0.7)                          # solar ratio of the two scales
        if self.kind == 'brown_dwarf': self.gran_rms = 0
        self.plume = 0.45 * self.gran_rms if self.logg < 1.5 else 0.0
        if self.teff > 18000 and self.kind != 'white_dwarf':
            self.gran, self.gran_rms = 0.12, 0.012                                # iron-bump convection, weak patches

    def _dark(self):
        t = self.teff
        x = np.clip(t, 2600, 6200)
        self.t_umbra = (-3.58e-5 * x * x + 0.801 * x + 666.5) * t / x if t > 2600 else 0.94 * t   # Herbst et al. 2021
        self.t_pen = t - 0.46 * (t - self.t_umbra)

    # ---- time-dependent record -------------------------------------------------------------------------------------
    def omega_lat(self, lat):
        """Angular speed relative to the equator, rad/day. Solar law scaled by the star's own shear."""
        s2 = np.sin(lat)**2
        shear = np.deg2rad(2.396 * s2 + 1.787 * s2 * s2)
        return -shear * min((self.teff / TSUN)**1.0, 1.6) * self.convective * min(1.0, 25.4 / self.period)

    def at(self, t_days):
        """Field, spots and energy budget at a time. Cached for the last time asked."""
        if self._now and self._now[0] == t_days:
            return self._now[1]
        ph = lambda b: (b / self.cycle) % 1.0
        polar = smoothstep(4.0, 2.0, self.period) if self.convective else 0.0      # fast rotation carries spots poleward
        lat0 = lambda b: np.deg2rad(6 + 22 * np.exp(-2.6 * ph(b))) * (1 - polar) + 1.05 * polar
        wid = lambda b: np.deg2rad(5) + 0.22 * polar
        sat = float(smoothstep(1.0, 0.2, self.rossby))
        env = lambda b: (sat + (1 - sat) * 2.2 * np.sin(np.pi * min(ph(b) / 0.95, 1))**2 * np.exp(0.8 * (0.4 - ph(b))))
        med, top = 1.2e-4, 0.012
        mean_area = 2.2e-4
        n = self.spot_cover / mean_area
        if n > 26: med *= n / 26; mean_area *= n / 26; top = 0.05; n = 26
        lat0.cycle = self.cycle
        pairs = []
        if self.spot_cover > 1e-7:
            pairs = seed_pairs(self.seed, t_days, lambda b: n * env(b), type('L', (), {'__call__': lambda s, b: lat0(b), 'cycle': self.cycle})(),
                               wid, self.omega_lat, 0, life=30.0, area_med=med, max_area=top, peak=SPOT_B)
        flip = np.cos(np.pi * (t_days / self.cycle - 0.4)) * (1 if not self.fossil else 0) + (1 if self.fossil else 0)
        tilt = 0.12 if not self.fossil else 0.9
        a = 2 * np.pi * float(rand(self.seed, 88))
        m = 0.5 * self.dipole * flip * np.array([np.sin(tilt) * np.cos(a), np.sin(tilt) * np.sin(a), np.cos(tilt)])
        v = 4e7 if self.logg > 3 else 2e6
        f = Field(m, pairs, 2.5, self.omega, v, self.rcm)
        # Blocked flux: closed form over the spots, so the quiet surface can carry the rest.
        fp = (UMBRA**(-2 / 3) - 1) / (PENUMBRA**(-2 / 3) - 1)
        area = sum(p.area for p in pairs)
        r4 = lambda T: (T / self.teff)**4
        blocked = area * (fp * (1 - r4(self.t_umbra)) + (1 - fp) * (1 - r4(self.t_pen)))
        now = {'field': f, 'pairs': pairs, 'quiet': (1 / max(1 - blocked, 0.3))**0.25, 'area': area, 'blocked': blocked}
        self._now = (t_days, now)
        return now

    # ---- surface ---------------------------------------------------------------------------------------------------
    def temperature(self, p, t_days, footprint=0.0, detail=True):
        """Local effective temperature and facular strength at surface points p (body frame, unit mean radius).
        footprint is the pixel size on the surface in stellar radii: patterns finer than it fade to their mean flux."""
        now = self.at(t_days)
        n = unit(p); lat = np.arcsin(np.clip(n[..., 2], -1, 1))
        flux = np.ones(p.shape[:-1]) if self.shape.sphere() else elr_flux(self.shape, p) * self.elr
        t = self.t0 * flux**0.25 * now['quiet']
        # Patterns ride with the local rotation; the shear is taken out in the hashed time slots.
        def drift(slot_mid):
            a = self.omega_lat(lat) * (t_days - slot_mid)
            c, s = np.cos(a), np.sin(a)
            return np.stack([c * n[..., 0] + s * n[..., 1], -s * n[..., 0] + c * n[..., 1], n[..., 2]], -1)
        eps = 0.0
        def cells(size, life, seed):
            u = t_days / life; k = np.floor(u); f = u - k
            w0, w1 = np.cos(0.5 * np.pi * f), np.sin(0.5 * np.pi * f)               # keeps the rms constant
            out = 0.0
            for j, w in ((int(k), w0), (int(k) + 1, w1)):
                if w < 1e-4: continue
                out = out + w * (granule_raw(drift(j * life) / size + 40.5, seed, j) - GRAN_MEAN) / GRAN_RMS
            return out
        fade = lambda size: np.exp(-(footprint / (0.45 * size))**2)
        if detail and self.gran_rms > 0:
            fd = fade(self.gran)
            if np.max(fd) > 1e-3:
                eps = eps + fd * self.gran_rms * cells(self.gran, self.gran_life, self.seed + 11)
        def slots(life, fn):
            """Blend a pattern between two hashed time slots so that nothing jumps at a slot edge."""
            u = t_days / life; k = int(np.floor(u)); f = float(smoothstep(0, 1, u - k))
            return (fn(k) * (1 - f) if f < 1 else 0) + (fn(k + 1) * f if f > 0 else 0)
        if detail and self.plume > 0:                                               # hot plumes far larger than one cell
            eps = eps + self.plume * slots(8 * self.gran_life, lambda k: (fbm(drift(k * 8 * self.gran_life) * 2.1 + 3.7, self.seed + 61 + k, 3) / 0.27))
        net = 0.35
        if detail and self.gran_rms > 0 and self.logg > 2:
            fd = fade(self.super)
            if np.max(fd) > 1e-3:
                def web(k):
                    f1, f2, _ = worley(drift(k * 1.0) / self.super + 20.5, self.seed + 21, k)
                    return np.exp(-((f2 - f1) / 0.10)**2)
                net = 0.35 + fd * (slots(1.0, web) - 0.35)
        if self.kind == 'brown_dwarf':
            # Zonal cloud bands and storms, strongest across the L to T change (1100-1400 K).
            amp = 0.008 + 0.035 * np.exp(-((self.teff - 1250) / 200)**2)
            q = np.stack([n[..., 0] * 1.5, n[..., 1] * 1.5, 5 * n[..., 2]], -1)
            jets = 0.5 * np.sin(9 * lat + 2 * float(rand(self.seed, 5)))
            a = 0.7 * jets * np.sin(t_days * 0.9 + 3 * lat)      # bounded shear: jets that wander, not wind up
            c, s = np.cos(a), np.sin(a)
            q = np.stack([c * q[..., 0] - s * q[..., 1], s * q[..., 0] + c * q[..., 1], q[..., 2]], -1)
            eps = eps + 4 * amp * (1.1 * np.tanh(2.2 * fbm(q * 1.7, self.seed + 31, 5) + 0.5 * np.sin(11 * lat)))
        if self.fossil:
            # Chemical patches near the magnetic poles redistribute flux between bands; here as +-3 % in flux.
            m = unit(now['field'].m); c = np.sum(n * m, -1)
            eps = eps + 0.05 * (c * c - 1 / 3) * (1 + 0.5 * fbm(n * 3, self.seed + 41, 3))
        t = t * np.maximum(1 + eps, 0.05)**0.25
        fac = np.zeros(p.shape[:-1])
        if now['pairs']:
            f = now['field']
            br = np.zeros(p.shape[:-1]); pen = br.copy(); umb = br.copy(); fibre = br.copy()
            for j, (q, at) in enumerate(zip(f.q, f.pos)):
                rs = np.linalg.norm(at); d = 1 - rs; c = np.sum(n * at, -1) / rs
                near = c > np.cos(min(12 * d, 3.0))
                if not np.any(near): continue
                nn = n[near]; x = nn * 1.0 - at; r = np.linalg.norm(x, axis=-1)
                b = np.abs(q) * np.sum(x * nn, -1) / r**3 / SPOT_B                   # vertical field over peak
                br[near] += b
                # Penumbral filaments: noise along the radius from the pole, with a fixed physical width.
                ax = unit(np.cross(at, [0.0, 0.3, 1.0])); ay = np.cross(at / rs, ax)
                az = np.arctan2(np.sum(nn * ay, -1), np.sum(nn * ax, -1)); rho = np.arccos(np.clip(c[near], -1, 1)) / d
                k = max(40.0, 2 * np.pi * 0.9 * d / max(0.45 * self.gran, 0.006 * d))
                sd = self.seed + 2 * now['pairs'][j // 2].uid + j % 2
                fine = float(np.exp(-(np.min(footprint) / (0.2 * d))**2)) if detail else 0.0
                fil = 0.0
                if fine > 1e-3:
                    ring = lambda f, w: value_noise(np.stack([np.cos(az) * f / 6.28, np.sin(az) * f / 6.28, rho * w], -1), sd)
                    fil = 0.6 * ring(k, 2.6) + 0.5 * ring(0.4 * k, 1.7)
                    lump = fbm((nn - unit(at)) / d * 0.9 + 9.5, sd, 3)                              # irregular outline
                    edge = 1 + fine * (0.42 * lump + 0.15 * fil)
                else: edge = 1.0
                bb = b * edge
                w = np.clip(np.max(np.atleast_1d(footprint)) / d, 0.03, 0.5) * 0.5
                pen[near] = np.maximum(pen[near], smoothstep(PENUMBRA * (1 - w), PENUMBRA * (1 + w), bb))
                umb[near] = np.maximum(umb[near], smoothstep(UMBRA * (1 - w), UMBRA * (1 + w), bb))
                fibre[near] += fine * fil * (bb > 0.8 * PENUMBRA)
            ratio_p, ratio_u = self.t_pen / self.teff, self.t_umbra / self.teff
            q0 = now['quiet']
            quiet_t = self.t0 * flux**0.25; tp = quiet_t * ratio_p * (1 + 0.075 * np.clip(fibre, -1, 1)); tu = quiet_t * ratio_u * np.maximum(1 + 0.35 * eps, 0.05)**0.25
            t4 = t**4 * (1 - pen) + pen * ((1 - umb) * tp**4 + umb * tu**4)
            t = t4**0.25
            fac = smoothstep(0.004, 0.10, br) * (1 - pen) * (0.35 + 0.65 * net / 0.35 * 0.5)
        return t, np.clip(fac + (0.10 * net if self.spot_cover > 1e-4 else 0), 0, 1)

    def radiance(self, band, p, view, t_days, footprint=0.0, detail=True):
        """Intensity leaving p towards the unit vector view: erg/s/cm2/Hz/sr for a band, linear sRGB for 'rgb'."""
        mu = np.clip(np.sum(self.shape.normal(p) * view, -1), 0, 1)
        t, fac = self.temperature(p, t_days, footprint, detail)
        # Hot walls of small flux tubes: brighter towards the limb, turning over near mu = 0.2.
        t = t * (1 + fac * (0.002 + 0.022 * (1 - mu) * smoothstep(0.0, 0.2, mu)))
        out = self.table(band, t, np.maximum(mu, 0.02))
        if detail and self.gran_rms > 0:
            # A pattern with zero mean in bolometric flux is not zero-mean in one band. Take the excess out.
            a2 = (self.gran_rms * np.exp(-(footprint / (0.45 * self.gran))**2))**2 + self.plume**2
            out = out / (1 + self._curvature(band) * a2[..., None] if band == 'rgb' and np.ndim(a2) else 1 + self._curvature(band) * a2)
        return out

    def _curvature(self, band):
        """Second-order response of a band to zero-mean flux ripples: <I(T(1+e)^1/4)> = I(T)(1 + k <e^2>)."""
        if band not in self._curve:
            e, m = 0.08, np.array([0.7]); f = lambda x: self.table(band, np.array([self.t0 * (1 + x)**0.25]), m)[0]
            self._curve[band] = (f(e) + f(-e) - 2 * f(0.0)) / (2 * e * e * f(0.0))
        return self._curve[band]

    def disc_flux(self, band, view, t_days, n=360, detail=False):
        """Integral of I cos dA over the visible surface divided by R^2: L_nu = 4 pi R^2 x its mean over directions.
        Orthographic; view is a body-frame unit vector."""
        view = unit(np.asarray(view, float)); side = unit(np.cross(view, [0.123, 0.271, 0.9])); up = np.cross(side, view)
        if self.shape.sphere():      # equal-area rings: no edge error
            r = np.sqrt((np.arange(n) + 0.5) / n); ph = (np.arange(2 * n) + 0.5) * np.pi / n
            x, y = (r[:, None] * np.cos(ph)).ravel(), (r[:, None] * np.sin(ph)).ravel(); da = np.pi / x.size
            hit = np.ones(x.size, bool); p = x[:, None] * side + y[:, None] * up + np.sqrt(1 - x * x - y * y)[:, None] * view
        else:
            e = 1.25; g = (np.arange(n) + 0.5) / n * 2 * e - e; x, y = (v.ravel() for v in np.meshgrid(g, g)); da = (2 * e / n)**2
            o = x[:, None] * side + y[:, None] * up + 6 * view
            t = self.shape.hit(o, np.broadcast_to(-view, o.shape)); hit = np.isfinite(t); p = o[hit] - t[hit][:, None] * view
        i = self.radiance(band, p, view, t_days, np.sqrt(da) if not detail else 0.0, detail)
        return np.sum(i, 0) * da

    def light_curve(self, band, inclination, times):
        """Cheap closed form of the rotating star's light: one term per spot. Relative to the spotless disc."""
        ld = np.array([self.table(band, np.array([self.t0]), np.array([m]))[0] for m in MU]); ld1 = ld
        norm = 2 * np.trapezoid(ld * MU, MU) + ld[0] * MU[0]**2
        cu = self.table(band, np.array([self.t_umbra]), np.array([0.6]))[0] / self.table(band, np.array([self.t0]), np.array([0.6]))[0]
        cp = self.table(band, np.array([self.t_pen]), np.array([0.6]))[0] / self.table(band, np.array([self.t0]), np.array([0.6]))[0]
        fp = (UMBRA**(-2 / 3) - 1) / (PENUMBRA**(-2 / 3) - 1)
        out = []
        for t in times:
            now = self.at(t); a = -self.omega * DAY * t
            v = np.array([np.sin(inclination) * np.cos(a), np.sin(inclination) * np.sin(a), np.cos(inclination)])
            q = self.table(band, np.array([self.t0 * now['quiet']]), np.array([0.7]))[0] / self.table(band, np.array([self.t0]), np.array([0.7]))[0]
            s = q
            for p in now['pairs']:
                for at in (p.plus, p.minus):
                    m = float(np.dot(unit(at), v))
                    if m > 0: s -= 4 * p.area / 2 * m * np.interp(m, MU, ld1) / norm * (q - fp * cu - (1 - fp) * cp * q)
            out.append(s)
        return np.array(out)
