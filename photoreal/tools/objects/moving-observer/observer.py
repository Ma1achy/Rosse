"""The observer: one frequency rule for all light, G = c = 1. EXACT unless a line says otherwise.

View directions point from the camera TOWARDS the source. The one number every pixel carries is

    g = nu_camera / nu_source = (k.u_camera) / (k.u_source)

    surface brightness   I_nu(nu)  = g^3 I_nu,source(nu / g)          (I_nu / nu^3 is the same for everyone)
    a line               I         = g^4 I_source, at wavelength lambda / g
    a point source       F_nu(nu)  = g^3 mu F_nu,source(nu / g),  mu = (solid angle seen) / (solid angle at the source sky)

In flat space mu = 1/g^2 comes out of the direction map by itself, so nothing here needs a second rule for stars.
Switches (all on by default) are exponents and blends in this one rule, never another code path:

    aberration   the direction is moved          (off: the camera looks along the star-frame direction)
    colour       the spectrum slides by g        (off: it stays put)
    beaming      total light is scaled by g^4    (off: total light of each pixel is kept)
    delay        sources are seen where they were (off: where they are now, in the star frame's time)
Colour and beaming split g^3 I(nu/g) into (g^4) x (I(nu/g)/g): the second factor keeps the light's total.
Each switch may also be any number from 0 to 1, which is what makes a change of travel mode free of jumps.
"""
from dataclasses import dataclass
import os, sys
import numpy as np

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'compact-objects'))   # last, so our own file names win
import rays as K


def gamma(beta): return 1 / np.sqrt(1 - np.sum(np.square(beta), -1))
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v, axis=-1, keepdims=True)


# ---- flat space ------------------------------------------------------------------------------------------------------
def to_stars(d, beta):
    """View directions d in the ship -> (directions in the star frame, g). beta: ship velocity in the star frame."""
    d = np.asarray(d, float); b = np.asarray(beta, float); v = np.linalg.norm(b)
    if v < 1e-300: return d.copy(), np.ones(d.shape[:-1])
    ga = 1 / np.sqrt((1 - v) * (1 + v)); ax = b / v; mu = d @ ax
    h = np.sum((d - ax)**2, -1) / 2                      # 1 - mu without the cancellation
    g = 1 / (ga * ((1 - v) + v * h))
    n = d + (((ga - 1) * mu - ga * v)[..., None]) * ax   # nu_star / nu_ship times the star-frame direction
    return n * g[..., None], g


def to_ship(n, beta):
    """The inverse: star-frame directions -> (ship directions, g)."""
    d, q = to_stars(n, -np.asarray(beta, float)); return d, 1 / q


def add(u, v):
    """Velocity of something moving at v in a frame that itself moves at u. Order matters (a rotation is left over)."""
    u, v = np.asarray(u, float), np.asarray(v, float); g = gamma(u); uv = np.sum(u * v, -1, keepdims=True); g = np.asarray(g)[..., None]
    return (u + v / g + g / (1 + g) * uv * u) / (1 + uv)


@dataclass
class Switches:
    aberration: float = 1.; colour: float = 1.; beaming: float = 1.; delay: float = 1.


def see(d, beta, s=Switches()):
    """The whole rule for flat space: directions to look up, the spectral slide gc, and the gain on I_nu.
    I_nu,seen(nu) = gain * I_nu,source(nu / gc). With everything on gain = g^3 and gc = g."""
    d = np.asarray(d, float); on, g = to_stars(d, np.asarray(beta, float) * s.aberration)
    if s.aberration != 1: g = to_ship(on, beta)[1]       # g belongs to the source direction, whatever is drawn where
    gc = g**s.colour; return on, gc, g**(4 * s.beaming) / gc, g


def point_gain(gc, gain, mu): return gain * mu


# ---- light-travel delay ----------------------------------------------------------------------------------------------
def emission_time(t, x, path, delay=1., it=60):
    """Star-frame time at which light now at (t, x) left a source on `path(t) -> position`. Contraction (factor = the
    source's speed over c) then done; converges for any motion slower than light."""
    te = np.asarray(t, float) + 0.
    for _ in range(it): te = t - delay * np.linalg.norm(np.asarray(x) - path(te), axis=-1)
    return te


def emission_time_uniform(x0, v, t, x):
    """Closed form for a source at x0 + v t: the earlier root of |x - x0 - v te| = t - te."""
    r = np.asarray(x, float) - x0 - np.asarray(v, float) * np.asarray(t)[..., None]; v = np.asarray(v, float)
    a = 1 - v @ v; b = r @ v; return t - (b + np.sqrt(b * b + a * np.sum(r * r, -1))) / a


def g_flat(n, beta_cam, beta_src):
    """g for a camera and a source that both move, n = star-frame direction from camera to source. Order of factors
    does not matter: both are dot products with the same k."""
    n = np.asarray(n, float); bc, bs = np.asarray(beta_cam, float), np.asarray(beta_src, float)
    return gamma(bc) * (1 + n @ bc) / (gamma(bs) * (1 + n @ bs))


def expansion(z): return 1 / (1 + np.asarray(z, float))
"""Factor for light from redshift z between observers at rest in the expansion. It multiplies g; so does everything else."""


# ---- constant thrust -------------------------------------------------------------------------------------------------
def rocket(tau, a):
    """Ship clock tau, felt acceleration a (c = 1) from rest: star time, distance, speed, gamma."""
    s, c = np.sinh(a * tau), np.cosh(a * tau); return s / a, (c - 1) / a, s / c, c


# ---- a spinning hole -------------------------------------------------------------------------------------------------
def zamo(r, th, a):
    """(lapse, dragging rate, circumference radius) at Boyer-Lindquist r, theta."""
    s, c = np.sin(th), np.cos(th); q = r * r + a * a * c * c; dl = r * r - 2 * r + a * a; S = (r * r + a * a)**2 - dl * a * a * s * s
    return np.sqrt(q * dl / S), 2 * a * r / S, np.sqrt(S / q) * s


def velocity(kind, r, th, a, omega=None):
    """Velocity (radial out, theta, phi) against the observer carried round with space. Exact.
    'carried' zero; 'hover' stays over the same stars; 'fall' dropped from rest far away; 'orbit' equatorial circle, with the
    spin; 'counter' against it; 'rate' any fixed angular rate omega."""
    N, w, R = zamo(r, th, a)
    if kind == 'carried': return np.zeros(3)
    if kind == 'fall': return np.array([-np.sqrt(1 - N * N), 0, 0])
    om = dict(hover=0., orbit=1 / (r**1.5 + a), counter=-1 / (r**1.5 - a), rate=omega)[kind]; b = (om - w) * R / N
    if abs(b) >= 1: raise ValueError('no such observer here')
    return np.array([0, 0, b])


def hole_camera(d, r, th, a, vel):
    """Ship view directions (radial out, theta, phi) -> the start of the rays in rays.py, with energy = g for sources at
    rest far away. A boost, then camera_local. This is the general form of camera_local's beta_phi."""
    n, g = to_stars(d, vel); cam = K.camera_local(n, r, th, a); cam['energy'] = cam['energy'] * g; return cam


def hole_map(d, r, th, a, vel, N=40):
    """Directions on the far sky, g, and which pixels are the shadow."""
    sh = d.shape[:-1]; cam = hole_camera(d.reshape(-1, 3), r, th, a, vel); R = K.Rays(cam, a, N).run()
    return R.direction.reshape(d.shape), R.energy.reshape(sh), (R.captured | ~R.done).reshape(sh)


def sky_g(kind, r, th, a, lam, side=0.):
    """Closed form for g of light from rest at infinity with axial impact lam = L_z/E, for observers on circles."""
    N, w, R = zamo(r, th, a); b = velocity(kind, r, th, a)[2]
    return ((1 - w * lam) / N - b * lam / R) / np.sqrt(1 - b * b)
