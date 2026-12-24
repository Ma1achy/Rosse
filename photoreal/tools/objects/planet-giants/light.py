"""From light to a picture: linear light in cd/m2, then lens glare, exposure and film, each separate and named."""
import numpy as np
from scipy.fft import rfft2, irfft2, next_fast_len

LUM = np.array([.2126, .7152, .0722])
def glare(X, scatter=.035, core=.6, wing=None):
    """Lens scatter: a small core blur, plus a share of all light spread in wide wings falling as 1/r^3. Keeps total light except past the frame."""
    h, w = X.shape[:2]; H, W = next_fast_len(2 * h), next_fast_len(2 * w); y = np.fft.fftfreq(H, 1 / H)[:, None]; x = np.fft.fftfreq(W, 1 / W)[None]; r2 = x * x + y * y
    a = wing or w / 260; k = np.exp(-.5 * r2 / core**2); k /= k.sum(); K = (1 - scatter) * k
    for s, f in ((a, .45), (a * 5, .35), (a * 22, .20)): q = (1 + r2 / s**2)**-1.5; K = K + scatter * f * q / q.sum()
    Kf = rfft2(K, workers=4); return np.stack([irfft2(rfft2(X[..., c], (H, W), workers=4) * Kf, (H, W), workers=4)[:h, :w] for c in range(X.shape[-1])], -1)
def film(X, exposure, knee=.45, sat=1.):
    """Exposure, a shoulder rolling to white, and the screen's transfer curve. Hue is kept in the mid tones and fades in the highlights."""
    X = np.asarray(X, float) * exposure; Y = np.maximum(X @ LUM, 1e-12)[..., None]; X = Y + (X - Y) * sat; lo = np.minimum(X.min(-1, keepdims=True), 0); X = Y + (X - Y) * np.clip(Y / np.maximum(Y - lo, 1e-12), 0, 1)
    f = lambda v: np.where(v < knee, v, knee + (1 - knee) * (1 - np.exp(-(v - knee) / (1 - knee)))); X = .5 * f(X) + .5 * X * f(Y) / Y; m = X.max(-1, keepdims=True); g = np.minimum(f(Y), 1); X = np.where(m > 1, g + (X - g) * np.clip((1 - g) / np.maximum(m - g, 1e-6), 0, 1), X)
    X = np.clip(X, 0, 1); return np.where(X < .0031308, 12.92 * X, 1.055 * np.maximum(X, 1e-9)**(1 / 2.4) - .055)
def save(path, img):
    from PIL import Image
    g = np.random.default_rng(1).random(img.shape) - .5; Image.fromarray((np.clip(img * 255 + g * .9, 0, 255) + .5).astype('u1')).save(path)
def stars(h, w, rad_per_px, seed=3, faint=9.):
    """A real count of stars for this field (log N = 0.45 m - 0.35 or so over the sky, PRIOR), each with its true light in cd/m2 per pixel."""
    g = np.random.default_rng(seed); X = np.zeros((h, w, 3)); share = h * w * rad_per_px**2 / (4 * np.pi); n = g.poisson(min(10**(.47 * faint + .9) * share, 4e5)); m = faint + np.log10(np.maximum(g.random(n), 1e-9)) / .47
    T = np.exp(g.normal(np.log(6500), .35, n)); c = np.stack([np.exp(-14388 / (l * T)) / (l / .55)**5 for l in (.61, .55, .46)], -1); ref = np.array([np.exp(-14388 / (l * 5772)) / (l / .55)**5 for l in (.61, .55, .46)]); c = c / ref; c /= (c @ LUM)[:, None]
    f = 2.54e-6 * 10**(-.4 * m) / rad_per_px**2; np.add.at(X, (g.integers(0, h, n), g.integers(0, w, n)), c * f[:, None]); return X
