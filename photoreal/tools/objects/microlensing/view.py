"""One lens, three ways of drawing it, and where each hands over.
  point   : one star, flux times A, moved to the light centre
  images  : two to five stars at the image places, each with its own flux
  rays    : the picture traced backwards through the lens; every star is its real disc
All three come from the same lens equation, so they agree where they meet. exact() is the Schwarzschild truth."""
import numpy as np
from numba import njit, prange
import single, multi
from units import *


def spots(u, thE, kind, A=None):
    """(positions, fluxes) on the sky, lens at the origin, for a unit star at vector u (complex, in theta_E).
    A: magnification with the star's size included; shared between the images as for a point."""
    r = abs(u)
    if kind == 'plain': return np.array([u * thE]), np.array([1.])
    if kind == 'point': return np.array([(u + u / (r * r + 2)) * thE]), np.array([single.amp(r) if A is None else A])
    a, b, m, n = single.images(r); d = u / r if r > 0 else 1; return np.array([a * d, b * d]) * thE, np.array([m, n]) * (1 if A is None else A / (m + n))


def share_images(sep_px, lo=.15, hi=.3):
    """Weight of the two-image form; the rest is the single point. Between lo and hi pixels both are drawn, summing to one."""
    x = np.clip((sep_px - lo) / (hi - lo), 0, 1); return x * x * (3 - 2 * x)


def splat(img, pos, flux, sigma, colour=None):
    """Add Gaussian stars, integrated over each pixel. pos complex in pixels (pixel centres on integers)."""
    from scipy.special import erf
    H, W = img.shape[:2]; R = int(np.ceil(6 * sigma)) + 1
    for k, (p, f) in enumerate(zip(np.atleast_1d(pos), np.atleast_1d(flux))):
        cx, cy = int(round(p.real)), int(round(p.imag)); x0, x1, y0, y1 = max(cx - R, 0), min(cx + R + 1, W), max(cy - R, 0), min(cy + R + 1, H)
        if x0 >= x1 or y0 >= y1: continue
        s = sigma * np.sqrt(2); ex = erf((np.arange(x0, x1 + 1) - .5 - p.real) / s); ey = erf((np.arange(y0, y1 + 1) - .5 - p.imag) / s)
        a = f * np.diff(ey)[:, None] * np.diff(ex)[None] / 4
        img[y0:y1, x0:x1] += a if img.ndim == 2 else a[..., None] * (colour[k] if colour is not None else 1)
    return img


@njit(parallel=True, cache=True, error_model='numpy')
def rays(n, half, ss, zl, el, S, R, F, G):
    """Backward picture: n x n pixels across [-half, half] theta_E, ss^2 rays each, lens bodies zl, el. Stars S (complex),
    radii R, colour flux F (k, bands), limb darkening G (k, bands). Surface brightness is kept; only area changes."""
    nb = F.shape[1]; out = np.zeros((n, n, nb)); h = 2 * half / n
    for j in prange(n):
        for i in range(n):
            for a in range(ss * ss):
                z = -half + (i + (a % ss + .5) / ss) * h + 1j * (-half + (j + (a // ss + .5) / ss) * h); y = z
                for k in range(len(zl)): y -= el[k] / np.conj(z - zl[k])
                for k in range(len(S)):
                    d = abs(y - S[k]) / R[k]
                    if d < 1:
                        m = np.sqrt(1 - d * d)
                        for b in range(nb): out[j, i, b] += F[k, b] * (1 - G[k, b] * (1 - 1.5 * m)) / (np.pi * R[k]**2) * h * h / (ss * ss)
                        break
    return out


# --- strong-field truth ----------------------------------------------------------------------------
_gx, _gw = np.polynomial.legendre.leggauss(200)


def sweep(theta, ro, rs):
    """Azimuth swept by a ray that leaves a static observer at ro (units GM/c^2) at angle theta from the hole's centre and
    reaches radius rs > ro on the far side. EXACT Schwarzschild, by quadrature. nan if captured."""
    b = ro * np.sin(theta) / np.sqrt(1 - 2 / ro)
    if b <= 3 * np.sqrt(3): return np.nan
    c = np.cos(np.arccos(-3 * np.sqrt(3) / b) / 3); r0 = 2 * b / np.sqrt(3) * c     # closest approach
    q = 1 / r0
    def leg(r):                                   # u from 1/r up to q; u = q (1 - v^2) clears the turning point
        v = np.sqrt(1 - r0 / r); x = v * (_gx + 1) / 2
        # 1/b^2 - u^2 (1 - 2u) = (q - u) [ (q + u) - 2 (q^2 + q u + u^2) ]
        u = q * (1 - x * x); f = (q + u) - 2 * (q * q + q * u + u * u); return np.sum(_gw * 2 * np.sqrt(q) / np.sqrt(f)) * v / 2
    return leg(ro) + leg(rs)


def exact(beta, ro, rs_d):
    """First image on each side of a star that would appear beta (rad) from the hole, rs_d = distance hole to star.
    Returns [(theta, magnification)]. Observer static; the common blueshift is left out so that A can be compared."""
    from scipy.optimize import brentq
    ph = _phi(beta, ro, rs_d); out = []; tE = np.sqrt(4 / ro * rs_d / (ro + rs_d)); crit = np.arcsin(3 * np.sqrt(3) * np.sqrt(1 - 2 / ro) / ro)
    for sgn in (1, -1):
        g = lambda t: sweep(t, ro, rs_d) - (np.pi - ph if sgn > 0 else np.pi + ph)
        lo, hi = crit * 1.0005, min(3 * tE + 3 * beta + 3 * crit, 1.5); t = brentq(g, lo, hi, xtol=1e-16, rtol=1e-14)
        h = 1e-4 * t; dphi = abs(sweep(t + h, ro, rs_d) - sweep(t - h, ro, rs_d)) / (2 * h)
        # solid angle ratio seen from the observer, against the flat one at beta
        e = 1e-4 * beta; dph = (_phi(beta + e, ro, rs_d) - _phi(beta - e, ro, rs_d)) / (2 * e)
        out.append((sgn * t, np.sin(t) / np.sin(ph) / dphi * dph * np.sin(ph) / np.sin(beta)))
    return out


def _phi(beta, ro, rs):
    """Angle at the hole between the outward axis and a star seen at beta in flat space."""
    x = ro * np.sin(beta) / rs; return beta + np.arcsin(x)
