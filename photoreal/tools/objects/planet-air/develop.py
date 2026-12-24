"""Light to picture, like a camera. Linear light in cd/m2, glare from its true brightness, exposure, white balance, film.
python3 develop.py IN.lin OUT.png [ev=0] [glare=1] [wb=5500] [stars=0] [auto=1] [fov=70]"""
import sys
import numpy as np
from PIL import Image
Y = np.array([.2126, .7152, .0722])
def load(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[8:], '<f4').reshape(h, w, -1).astype(np.float64)

# ------------------------------------------------------------------ glare
def psf(n, px, strength):
    """Scatter in lens and eye. The share of light sent to angle t (degrees) follows the CIE glare law, 10/t^3 + 5/t^2 per
    steradian beyond a tenth of a degree (PRIOR), joined to a small soft core. Same law for sun, sky and snow."""
    y, x = np.indices((n, n)) - n // 2; t = np.hypot(x, y) * px; om = np.radians(px)**2
    a = np.maximum(t, .5 * px); k = (10 / (a**3 + .02) + 5 / (a**2 + .02)) * 1.0 * om * strength; k[n // 2, n // 2] = 0; s = k.sum(); k[n // 2, n // 2] = max(1 - s, 0); return np.fft.ifftshift(k), s
def core(n, share, r0=.9):
    """The inner part of a long lens's blur, which the eye's law above does not reach: `share` of the light in a Moffat spot, 1/r^4 outward (form RECALLED, size OURS)."""
    y, x = np.indices((n, n)) - n // 2; k = (1 + (x * x + y * y) / r0**2)**-2.; return np.fft.ifftshift(k / k.sum() * share)
def spread(L, px, strength, tele=0.):
    h, w = L.shape[:2]; n = int(2**np.ceil(np.log2(max(h, w) * 1.6))); K, s = psf(n, px, strength); K = K * (1 - tele) + core(n, tele) if tele else K; F = np.fft.rfft2(K); out = np.empty_like(L[..., :3])
    for c in range(3): out[..., c] = np.fft.irfft2(np.fft.rfft2(L[..., c], (n, n)) * F, (n, n))[:h, :w]
    return out

# ------------------------------------------------------------------ colour
M = np.array([[.4124564, .3575761, .1804375], [.2126729, .7151522, .0721750], [.0193339, .1191920, .9503041]]); BRAD = np.array([[.8951, .2664, -.1614], [-.7502, 1.7135, .0367], [.0389, -.0685, 1.0296]])
def planckian(T):
    """Daylight locus above 5000 K, black body below."""
    if T >= 5000: x = -4.6070e9 / T**3 + 2.9678e6 / T**2 + .09911e3 / T + .244063; y = -3 * x * x + 2.87 * x - .275
    else: x = -.2661239e9 / T**3 - .2343589e6 / T**2 + .8776956e3 / T + .179910; y = -.9549476 * x**3 - 1.37418593 * x * x + 2.09137015 * x - .16748867
    return np.array([x / y, 1, (1 - x - y) / y])
def balance(T):
    """Matrix in linear sRGB that makes light of temperature T look white."""
    a, b = BRAD @ planckian(T), BRAD @ planckian(6504); A = np.linalg.inv(BRAD) @ np.diag(b / a) @ BRAD; return np.linalg.inv(M) @ A @ M
def gamut(x):
    """Colours no screen can show keep hue and brightness and lose only the saturation they must; the last tenth is eased in."""
    g = (x @ Y)[..., None]; m = x.min(-1, keepdims=True); k = np.where(g > 0, 1 - m / np.maximum(g, 1e-30), 0); f = np.where(k > .8, .8 + .2 * (1 - np.exp(-(k - .8) / .2)), k); return g + (x - g) * np.where(k > 1e-6, f / np.maximum(k, 1e-6), 1)
def film(x, toe=1.3, white=1.0, sat=1.18):
    """One curve for each colour layer: a gentle toe, straight middle, long shoulder. Neighbouring layers leak a little,
    so very bright colour runs to white through its own hue. sat: colour stocks and cameras deepen colour by about a fifth
    (inter-layer effect); set 1 for a plain record."""
    g = (x @ Y)[..., None]; x = np.maximum(g + (x - g) * sat, 0)
    m = x.max(-1, keepdims=True); w = .5 * np.maximum(m - .8, 0) / (m + .8); x = x * (1 - w) + w * (.5 * m + .5 * (x @ Y)[..., None])      # bright light fills the neighbouring layers
    A = np.array([[.93, .05, .02], [.025, .95, .025], [.02, .05, .93]]); x = np.maximum(x @ A.T, 0); return 1 - np.exp(-white * x**toe * 1.05)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9)**(1 / 2.4) - .055)
def rods(x, L):
    """Night sight: colour fades and shifts to blue below about 1 cd/m2 (used only for eye pictures)."""
    g = (x @ np.array([.10, .55, .35]))[..., None]; k = np.clip((np.log10(np.maximum(L @ Y, 1e-9)) + 2.7) / 2.7, 0, 1)[..., None]; return x * k + g * np.array([.80, .95, 1.25]) * (1 - k)

# ------------------------------------------------------------------ stars
def stars(I, px, seed=4, gain=1.):
    """Naked-eye star counts and colours in true brightness, dimmed and reddened by the air each one is seen through."""
    r = np.random.default_rng(seed); h, w = I.shape[:2]; n = r.poisson(h * w * px * px / 41253 * 10**(.51 * 11.5 + .5)); m = 11.5 + np.log10(r.random(n) + 1e-12) / .51; lux = 10**(-.4 * (m + 14.18)) * gain; T = 10**r.normal(3.80, .13, n)
    c = np.stack([(T / 6500)**-.9, np.ones(n), (T / 6500)**1.1], -1); c /= (c @ Y)[:, None]; x, y = r.random(n) * (w - 1), r.random(n) * (h - 1); i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j; out = np.zeros((h, w, 3)); om = np.radians(px)**2
    for a, b, q in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)): np.add.at(out, (j + b, i + a), (lux / om * q)[:, None] * c)
    return out * I[..., 3:6]
def meter(L):
    """Camera metering: the log mean of the scene, leaving out the sun."""
    y = np.maximum(L @ Y, 1e-9); y = y[y > np.percentile(y, 97) * 1e-3]; return np.exp(np.mean(np.log(np.minimum(y, np.percentile(y, 97)))))
def develop(I, fov=70., ev=0., glare=1., wb=5500., star=0., key=None, eye=False, tele=0.):
    L = I[..., :3]; px = np.degrees(2 * np.tan(np.radians(fov) / 2) / L.shape[1]); L = L + (stars(I, px, gain=star) + 1.6e-4 * np.array([.95, 1.03, .85]) * (I[..., 3:6] > 0).any(-1, keepdims=True) * np.sqrt(np.maximum(I[..., 3:6], 0)) if star else 0);     # night glow stand-in: `planet-aurora` owns it
    G = spread(L, px, .04 * glare, tele) if glare else L; k = key or .42 / meter(I[..., :3]); x = G @ balance(wb).T * k * 2.**ev
    if eye: x = rods(x, G)
    return srgb(film(gamut(x)))
def save(x, path): r = np.random.default_rng(0); Image.fromarray(np.clip(x * 255 + r.random(x.shape), 0, 255).astype('u1')).save(path)
if __name__ == '__main__':
    kv = dict(a.split('=') for a in sys.argv[3:]); g = lambda k, d: float(kv.get(k, d)); save(develop(load(sys.argv[1]), g('fov', 70), g('ev', 0), g('glare', 1), g('wb', 5500), g('stars', 0), g('key', 0) or None, g('eye', 0) > 0), sys.argv[2])
