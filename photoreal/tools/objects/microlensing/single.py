"""One lens. Angles in units of theta_E. EXACT unless marked."""
import numpy as np


def amp(u):
    """Total magnification of a point source."""
    u = np.asarray(u, float); return (u * u + 2) / (u * np.sqrt(u * u + 4))


def excess(u):
    """A - 1 without cancellation at large u."""
    u = np.asarray(u, float); s = u * np.sqrt(u * u + 4); return 4 / (s * (u * u + 2 + s))


def images(u):
    """(theta+, theta-, mu+, |mu-|): signed positions along the lens-source line, measured from the lens."""
    u = np.asarray(u, float); s = np.sqrt(u * u + 4); e = excess(u) / 2
    return (u + s) / 2, -2 / (u + s), 1 + e, e


def centroid(u):
    """Shift of the light centre away from the true source position."""
    u = np.asarray(u, float); return u / (u * u + 2)




_X, _W = np.polynomial.legendre.leggauss(48)


def _ellip(phi, kc2):
    """Incomplete F and E by quadrature in v = asinh(tan phi), where 1/Delta is smooth even for kc -> 0."""
    v = np.arcsinh(np.tan(phi)); F = 0.; E = 0.
    n = 6
    for j in range(n):
        x = v[..., None] * (j + (_X + 1) / 2) / n
        c2 = 1 / np.cosh(x)**2; d = np.sqrt(kc2[..., None] * (1 - c2) + c2)
        F = F + np.sum(_W * np.sqrt(c2) / d, -1) * v / 2 / n
        E = E + np.sum(_W * np.sqrt(c2) * d, -1) * v / 2 / n
    return F, E


def excess_integral(u0, tau):
    """Integral of A - 1 from 0 to tau, along u^2 = u0^2 + tau^2. Closed form in elliptic integrals:
    ((u0^2+2) F - b^2 E + b^2 tan(phi) Delta)/b - tau, b^2 = u0^2+4, tan(phi) = tau/u0, k^2 = 4/b^2."""
    u0, tau = np.broadcast_arrays(np.abs(np.asarray(u0, float)), np.asarray(tau, float))
    b2 = u0 * u0 + 4; b = np.sqrt(b2); t = np.abs(tau)
    phi = np.arctan2(t, u0); F, E = _ellip(phi, u0 * u0 / b2)
    # b^2 tan Delta / b - t, rationalised; tan Delta = t sqrt(t^2+b^2)/(b sqrt(t^2+u0^2))
    r = np.sqrt((t * t + b2) / (t * t + u0 * u0)); tail = t * 4 / ((t * t + u0 * u0) * (r + 1))
    return np.sign(tau) * (((u0 * u0 + 2) * F - b2 * E) / b + tail)


def amp_mean(u0, t0, t1):
    """Mean magnification over an exposure: what a frame of any length must show."""
    t0, t1 = np.broadcast_arrays(np.asarray(t0, float), np.asarray(t1, float))
    return 1 + (excess_integral(u0, t1) - excess_integral(u0, t0)) / (t1 - t0)


# --- source with a size ---------------------------------------------------------------------------
def disc_uniform(u, rho, n=400):
    """Uniform disc. Radial integral done exactly (int A u du = u sqrt(u^2+4)/2), angle by quadrature."""
    u, rho = np.broadcast_arrays(np.asarray(u, float), np.asarray(rho, float))
    U, R = u[..., None], rho[..., None]; G = lambda x: x * np.sqrt(x * x + 4) / 2
    x, w = np.polynomial.legendre.leggauss(n)
    # inside: all angles from the lens. outside: only |sin a| < rho/u, with a = asin(rho/u sin s)
    a = np.pi * (x + 1) / 2
    root = np.sqrt(np.maximum(R * R - (U * np.sin(a))**2, 0))
    inside = np.sum(w * G(np.maximum(U * np.cos(a) + root, 0)), -1) * np.pi / 2 * 2
    s = np.pi / 2 * x; q = np.minimum(R / np.maximum(U, 1e-300), 1); sa = q * np.sin(s); ca = np.sqrt(1 - sa * sa)
    h = R * np.cos(s); lo = np.maximum(U * ca - h, 0)
    out = np.sum(w * (G(U * ca + h) - G(lo)) * h / np.maximum(U * ca, 1e-300), -1) * np.pi / 2
    return np.where(u < rho, inside, out) / (np.pi * rho**2)


def disc_limb(u, rho, gamma, n=24, m=200):
    """Linear limb darkening S = 1 - Gamma (1 - 1.5 mu), as uniform discs stacked in mu."""
    x, w = np.polynomial.legendre.leggauss(n); y = (x + 1) / 2; mu = y * y; w = w / 2 * 2 * y
    u, rho = np.broadcast_arrays(np.asarray(u, float), np.asarray(rho, float))
    r = np.sqrt(1 - mu * mu)
    # S(r) falls to S(edge) = 1 - Gamma; the rest is a pile of discs with weight dS/dmu, area r^2
    A = disc_uniform(u[..., None], rho[..., None] * r, m)
    return (1 - gamma) * disc_uniform(u, rho, m) + 1.5 * gamma * np.sum(w * r * r * A, -1)


def near_table(n=64, zmax=8.):
    """B0(z), B1(z), z = u/rho, for rho << 1: A = A(u) (B0 - Gamma B1). APPROXIMATE, error of order rho^2 and the table step.
    Knots crowd towards the star's edge, z = 1, where the slope is infinite: s = sign(z-1) |z-1|^0.4, evenly spaced in s."""
    s = np.linspace(-1, (zmax - 1)**.4, n); z = 1 + np.sign(s) * np.abs(s)**2.5; z[0] = 1e-6; r = 1e-4
    b0 = disc_uniform(z * r, r) * z * r; b1 = b0 - disc_limb(z * r, r, 1.) * z * r
    return z, b0, b1


def sources(paths, light, blend=0.):
    """Several stars behind one lens. paths: (stars, times) complex places in theta_E (orbiting pairs: add each star's own offset);
    light: (stars, times) each star's own light then, so spots, pulsation and eclipses are included; blend: unlensed neighbours.
    Returns (total light, light centre). EXACT for point stars."""
    u = np.abs(paths); f = np.asarray(light) * amp(u); tot = f.sum(0) + blend
    return tot, (f * (paths + paths / (u * u + 2))).sum(0) / f.sum(0)


# --- wave optics ----------------------------------------------------------------------------------
def wave_w(m, lam_nm):
    """w = 4 pi r_s / lambda = 8 pi G M / (c^2 lambda), M in solar masses."""
    return 8 * np.pi * 1.476625038e3 * np.asarray(m, float) / (np.asarray(lam_nm, float) * 1e-9)


def wave_amp(w, u):
    """|F|^2 of a point lens in full wave optics (one colour, point source). EXACT; slow (mpmath)."""
    import mpmath as mp
    if w == 0: return 1.
    f = mp.hyp1f1(mp.mpc(0, w / 2), 1, mp.mpc(0, w * u * u / 2))
    return float(mp.pi * w / (1 - mp.exp(-mp.pi * w)) * abs(f)**2)


def wave_cap(w):
    """Greatest possible gain, at u = 0."""
    w = np.asarray(w, float); return np.where(w < 1e-12, 1., np.pi * w / -np.expm1(-np.pi * np.maximum(w, 1e-12)))


def amp_runtime(u, rho=0., w=np.inf, gamma=0.):
    """What the frame uses (APPROXIMATE, errors measured in the document): soften u by the source and by diffraction.
    u_eff^2 = u^2 + c^2, c chosen so the peak is right for each: 1 + excess(c) = peak."""
    def core(peak):  # u at which the point formula gives this magnification
        a2 = peak * peak; return np.sqrt(2 * (peak / np.sqrt(np.maximum(a2 - 1, 1e-300)) - 1))
    c2 = 0.
    if np.any(np.asarray(rho) > 0): c2 = c2 + core(disc_limb(1e-9, np.asarray(rho, float), gamma))**2
    if np.all(np.isfinite(w)): c2 = c2 + core(np.maximum(wave_cap(w), 1 + 1e-12))**2
    return 1 + excess(np.sqrt(np.asarray(u, float)**2 + c2))
