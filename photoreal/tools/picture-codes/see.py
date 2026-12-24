"""How visible is the mark? Compares a picture with its marked copy, in units of the eye's threshold (1 = just seen half the time).
   see.py <original folder> <marked folder> [pixels per degree ...]
Model (ours, simplified): linear light on a screen of 200 cd/m2 with 0.2 cd/m2 of stray light; brightness and blue-yellow contrast against
the local mean over a degree; each filtered by a contrast sensitivity curve through measured points; divided by 1 + (the picture's own
filtered contrast)^0.7 for masking. Brightness points: threshold contrast .008 at 1 to 4 cycles a degree, .011 at 6, .02 at 10, .05 at 16, .2 at 25
(castleCSF data for the first, Barten's fall for the rest), raised by (1 + (4 / L)^0.5) in the dark. Blue-yellow: .045 at 1, .04 at 4 at most, .2 at 8, 1 at 14."""
import glob, os, sys, numpy as np
from PIL import Image

def light(a): a = a / 255.; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def curve(f, pts): x, y = np.log(np.array([p[0] for p in pts])), np.log(np.array([p[1] for p in pts])); return np.exp(-np.interp(np.log(np.maximum(f, 1e-3)), x, y, right=20))
def seen(orig, mark, ppd):
    h, w = orig.shape[:2]; f = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]) * ppd
    A, B = 200 * light(orig.astype(np.float64)), 200 * light(mark.astype(np.float64))
    Y = lambda c: c @ np.array([.2126, .7152, .0722]); S = lambda c: c @ np.array([.02, .11, .87])
    out = {}
    low = np.exp(-(f / 1.) ** 2)
    for name, get, pts in (('light', Y, [(1, .008), (4, .008), (6, .011), (10, .02), (16, .05), (25, .2)]), ('blue', S, [(1, .045), (4, .04), (8, .2), (14, 1)])):
        a, b = get(A), get(B); mean = np.maximum(np.fft.irfft2(np.fft.rfft2(a) * low, (h, w)), 0) + .2
        T = curve(f, pts) * (f > .3); d = np.fft.irfft2(np.fft.rfft2((b - a) / mean) * T, (h, w)); own = np.fft.irfft2(np.fft.rfft2((a - mean) / mean) * T, (h, w))
        k = 1 + (4 / mean) ** .5
        host = np.sqrt(np.maximum(np.fft.irfft2(np.fft.rfft2((own / k) ** 2) * np.exp(-(f / .7) ** 2), (h, w)), 0))
        v = np.abs(d) / k / (1 + host ** .7); out[name] = (np.sqrt((v ** 2).mean()) * 2 ** .5, np.percentile(v, 99.9))
    e = ((orig.astype(np.float64) - mark) ** 2).mean(); out['psnr'] = 10 * np.log10(255 ** 2 / max(e, 1e-9))
    return out
if __name__ == '__main__':
    ppds = [float(x) for x in sys.argv[3:]] or [87, 43.5]
    for p in sorted(glob.glob(sys.argv[2] + '/*.png')):
        o = np.asarray(Image.open(os.path.join(sys.argv[1], os.path.basename(p))).convert('RGB')); m = np.asarray(Image.open(p).convert('RGB')); h, w = min(1000, o.shape[0]), min(1600, o.shape[1]); s = np.s_[o.shape[0] // 2 - h // 2:o.shape[0] // 2 + h // 2, o.shape[1] // 2 - w // 2:o.shape[1] // 2 + w // 2]
        r = [seen(o[s], m[s], k) for k in ppds]
        print(f"{os.path.basename(p)[:-4]:24s} PSNR {r[0]['psnr']:5.1f} dB  " + '  '.join(f"at {k:g}/deg: light {q['light'][0]:.2f} (99.9 % {q['light'][1]:.2f}) blue {q['blue'][0]:.2f} ({q['blue'][1]:.2f})" for k, q in zip(ppds, r)))
