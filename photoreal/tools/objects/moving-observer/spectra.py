"""Light as spectra that can be slid by any frequency ratio. Units: I_nu in erg/s/cm2/Hz/sr, XYZ in cd/m2 (points: lux).

Three stores, and how each slides by g:
  blackbody at T     becomes a blackbody at gT                                                       EXACT
  bands              I_nu at log-spaced rest wavelengths, straight lines in log-log between them     APPROXIMATE, measured below
  lines              strength g^4, wavelength / g                                                    EXACT
"""
import json, os
import numpy as np
import observer as O                                      # puts compact-objects on the path
import units as U

HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(HERE, '..', '..', '..', 'src', 'photometric')
UM = np.linspace(.38, .74, 73)                            # the eye, um
_nu = U.C / (UM * 1e-4); EYE = U.cie(UM) * (_nu / UM)[:, None] * (UM[1] - UM[0]) * 683e-3
XYZ_RGB = np.linalg.inv(np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]))


def nu(um): return U.C / (np.asarray(um, float) * 1e-4)
def eye(i_nu): return np.asarray(i_nu) @ EYE              # I_nu on UM -> XYZ
def rgb(xyz): return U.rgb_of(xyz)


# blackbody colour for any g T, log-log table
_lt = np.linspace(2.3, 9, 3400); _bb = np.log(np.maximum(eye(U.planck_nu(_nu, 10.0**_lt[:, None])), 1e-300))
def blackbody(t):
    t = np.asarray(t, float); x = (np.log10(np.clip(t, 200., 9.9e8)) - _lt[0]) / (_lt[1] - _lt[0]); i = np.clip(x.astype(int), 0, len(_lt) - 2); f = (x - i)[..., None]
    return np.exp(_bb[i] * (1 - f) + _bb[i + 1] * f)


def line(um_rest, strength, g):
    """XYZ of a line of integrated radiance `strength` (erg/s/cm2/sr at the source) seen with ratio g."""
    g = np.asarray(g, float); return (g**4 * strength)[..., None] * U.cie(um_rest / g) * 683e-3 * 1.0


# ---- bands -----------------------------------------------------------------------------------------------------------
class Bands:
    """Log-spaced rest bands, `per` to an octave from lo to hi um. table(gs)[i] is the 3 x n matrix that turns the
    stored band values into XYZ at ratio gs[i], so a pixel costs three short dot products whatever g is."""

    def __init__(self, lo, hi, per):
        n = int(np.ceil(np.log2(hi / lo) * per)) + 1; self.um = lo * 2.0**(np.arange(n) / per); self.per, self.n = per, n

    def sample(self, um, i):
        """Each band is the mean over a triangle one band wide on each side, as a filter would record it."""
        t = (np.arange(-15, 16) / 16); w = 1 - abs(t); q = self.um[:, None] * 2.0**(t / self.per); v = loglog(q, um, i); w = w * ((q >= um[0]) & (q <= um[-1])); return (v * w).sum(1) / np.maximum(w.sum(1), 1e-300)

    def matrix(self, g):
        """Linear-in-value weights: I_nu(nu) = g^3 I(lambda g). The interpolation is linear in value here (a matrix can not
        be log-log); `read` is the log-log one."""
        x = np.log2(UM * g / self.um[0]) * self.per; i = np.floor(x).astype(int); f = x - i; M = np.zeros((3, self.n))
        for k, w in ((i, 1 - f), (i + 1, f)):
            ok = (k >= 0) & (k < self.n); np.add.at(M.T, k[ok], (EYE * w[:, None])[ok])
        return M * g**3

    def read(self, v, um):
        """Log-log between bands, zero outside."""
        x = np.log2(np.asarray(um) / self.um[0]) * self.per; i = np.clip(np.floor(x).astype(int), 0, self.n - 2); f = x - i; lv = np.log(np.maximum(v, 1e-300))
        out = np.exp(lv[..., i] * (1 - f) + lv[..., i + 1] * f); return np.where((x < -1e-9) | (x > self.n - 1 + 1e-9), 0, out)

    def see(self, v, g): return eye(g**3 * self.read(v, UM * g))


# ---- the galaxy's own spectra, from the renderer's tables --------------------------------------------------------------
_sed = None
def _json(*p):
    with open(os.path.join(SRC, *p)) as f: return json.load(f)
def seds():
    """Per 1e6 solar luminosities: F_nu at 1 Mpc in cgs on 256 wavelengths 0.1 to 1000 um. Same file the renderer reads."""
    global _sed
    if _sed is None:
        s = _json('default_sed_v2.json'); q = s['scrubber']; u = s['units']; J = 3.631e-29
        _sed = dict(um=np.array(q['wavelength_um']), age=np.array(s['grids']['log10_age_yr']), star=np.array(q['star_cont']) * u['lum_1e6_lsun_r_to_nmgy_mpc2'] * J,
                    dust=np.array(q['dust_diff']) * u['lum_1e6_lsun_r_to_nmgy_mpc2'] * J, umin=np.array(s['grids']['log10_u_min']))
        g = _json('physics', 'data', 'grain-optics.json'); _sed['gum'] = np.array(g['lambdaUm']); _sed['k'] = np.array(g['kRel'][0]); _sed['alb'] = np.array(g['albedo'][0]); _sed['asym'] = np.array(g['g'][0])
    return _sed


def stars_of(log_age, z=3): s = seds(); return s['star'][z, int(np.argmin(abs(s['age'] - log_age)))]
def loglog(x, xp, fp): return np.exp(np.interp(np.log(x), np.log(xp), np.log(np.maximum(fp, 1e-300)), left=-690, right=-690))
def extinction(um):
    """Extinction over extinction at 0.55 um. Below 0.0912 um hydrogen takes over; the curve is held there. APPROXIMATE."""
    s = seds(); return np.exp(np.interp(np.log(um), np.log(s['gum']), np.log(s['k'])))
def absorption(um):
    """What a wide beam loses: absorption plus the light scattered backwards out of it. APPROXIMATE stand-in for scattering."""
    s = seds(); f = 1 - s['alb'] * (1 + s['asym']) / 2; return np.exp(np.interp(np.log(um), np.log(s['gum']), np.log(s['k'] * f)))
T_CMB = 2.7255
