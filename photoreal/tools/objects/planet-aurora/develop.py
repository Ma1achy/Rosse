"""From linear light to a picture. Glare first (from true brightness), then exposure, then a film-like curve, each its own step.
Swap for `photoreal/tools/develop/` when `cloud/glow` pushes it."""
import numpy as np
XYZ2RGB = np.array([[3.2406, -1.5372, -.4986], [-.9689, 1.8758, .0415], [.0557, -.2040, 1.0570]])
import os, sys; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'planet-atmospheres'))
def glare(I, share=.10, core=.8, wide=(4., 14., 50.), w=(.55, .3, .15)):
    """Lens and eye scatter: a tight core plus wide wings holding `share` of the light. Energy kept."""
    from scipy.ndimage import gaussian_filter as g
    k = I.shape[1] / 1600.; f = lambda A, s: np.stack([g(A[..., c], s * k, mode='nearest') for c in range(A.shape[-1])], -1); return (1 - share) * f(I, core) + share * sum(q * f(I, s) for q, s in zip(w, wide))
def gamut(rgb, floor=.12):
    """A camera's filters overlap, so a pure line is never pure: mix towards grey until the least channel is `floor` of luminance."""
    Y = np.maximum(rgb @ np.array([.2126, .7152, .0722]), 1e-12)[..., None]; m = rgb.min(-1, keepdims=True); k = np.clip((floor * Y - m) / np.maximum(Y - m, 1e-12), 0, 1); return np.maximum(rgb + (Y - rgb) * k, 0)
def film(x, cross=.045, gamma=1.32, pivot=.16):
    """Exposure in, 0-1 display-linear out. A straight middle steeper than life (film and camera curves are about 1.3), a shoulder to white; layers leak a little."""
    x = np.maximum(x @ (np.eye(3) * (1 - 3*cross) + cross), 0); x = pivot * (x / pivot)**gamma; return 1 - np.exp(-1.15 * x)
def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, 12.92*x, 1.055 * x**(1/2.4) - .055)
def camera(I, exposure, share=.10, seed=0):
    """I: [h, w, 7], see light.py. exposure: multiplies cd/m^2 (1/exposure = the light that prints near white)."""
    x = gamut(glare(I[..., 4:7], share), .02) * exposure; y = srgb(film(x)); n = np.random.default_rng(seed).uniform(-.5, .5, y.shape) / 255; return np.clip(np.round((y + n) * 255), 0, 255).astype(np.uint8)
def eye(I, scale=None):
    """What a dark-adapted person sees: rods without colour below about 0.003 cd/m^2, cones above 3 (CIE 191 mix, simplified)."""
    G = glare(I[..., :4], .14); Y = np.maximum(G[..., 1], 1e-9); m = np.clip((np.log10(Y) + 3.0) / 3.3, 0, 1)[..., None]; rgb = gamut(G[..., :3] @ XYZ2RGB.T); rod = G[..., 3:4] * .42 * np.array([.92, 1., 1.10]); x = m * rgb + (1 - m) * rod
    if scale is None: scale = .5 / max(np.percentile(x[..., 1], 97), 2e-4)**.9               # the eye adapts, not quite fully
    n = np.random.default_rng(0).uniform(-.5, .5, x.shape) / 255; return np.clip(np.round((srgb(film(x * scale)) + n) * 255), 0, 255).astype(np.uint8)
def down(I, ss): h, w, c = I.shape; return I.reshape(h // ss, ss, w // ss, ss, c).mean((1, 3))
def save(path, img):
    from PIL import Image
    Image.fromarray(img).save(path)
