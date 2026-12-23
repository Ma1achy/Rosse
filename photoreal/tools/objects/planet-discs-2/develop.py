"""Linear light to picture: telescope glare from the true brightness, exposure, then a film curve with a long shoulder.
`local` < 1 is an eye- or print-like local exposure (dodging): a smooth brightness map is raised to that power. It is named on every
picture that uses it; local = 1 is a plain camera."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter


def glare(img, core=0.8, share=0.05, knee=2.5, spikes=0.0):
    """Tight core (pixels) plus wings falling as angle^-3 out to the frame: `share` of all light. Optional four faint spikes."""
    h, w = img.shape[:2]; H, W = 2 * h, 2 * w; y, x = np.meshgrid(np.fft.fftfreq(H, 1 / H), np.fft.fftfreq(W, 1 / W), indexing='ij'); r2 = x * x + y * y
    k = np.exp(-r2 / (2 * core**2)); k *= (1 - share) / k.sum(); q = (1 + r2 / knee**2)**-1.5
    if spikes:
        s = 0
        for a in (0.6, 0.6 + math.pi / 2): u, v = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a); s = s + np.exp(-0.5 * (v / 0.8)**2) / (1 + (np.abs(u) / 14)**2.2)
        q = q / q.sum() * (1 - spikes) + s / s.sum() * spikes
    k += share * q / q.sum(); K = np.fft.rfft2(k)
    return np.stack([np.fft.irfft2(np.fft.rfft2(img[..., c], (H, W)) * K, (H, W))[:h, :w] for c in range(3)], -1)


def lum(a): return np.maximum(a @ np.array([0.2126, 0.7152, 0.0722]), 0)


def film(img, mid, local=1.0, latitude=1.0, sat=1.0, radius=0.06, toe=1.0):
    """`mid` lands on middle grey. Curve per channel in a slightly widened space, so strong light turns pale while its edges stay coloured."""
    img = np.maximum(img, 0) / mid; L = lum(img) + 1e-7
    if local < 1:
        b = np.exp(gaussian_filter(np.log(L), radius * img.shape[1], mode='nearest')); s = np.exp(gaussian_filter(np.log(L), radius * img.shape[1] / 5, mode='nearest')); b = np.sqrt(b * s)
        img = img * (np.maximum(b, 1.0)**(local - 1))[..., None]                       # only bright parts are held back; shadows are not lifted
    if sat != 1: g = lum(img)[..., None]; img = np.maximum(g + (img - g) * sat, 0)
    A = np.array([[.86, .10, .04], [.07, .87, .06], [.05, .11, .84]]); x = img @ A.T
    c = 1.18 * toe; n = c / latitude; x = x**n; y = x / (x + 4.55)         # grey 1 -> 0.18
    y = np.clip(y @ np.linalg.inv(A).T * 1.0, 0, 1)
    return np.where(y < 0.0031308, 12.92 * y, 1.055 * np.maximum(y, 1e-9)**(1 / 2.4) - 0.055)
