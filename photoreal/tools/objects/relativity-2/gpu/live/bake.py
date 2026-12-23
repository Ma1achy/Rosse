"""Builds live.html: the fall, live, in one file that opens in any browser with WebGPU. python gpu/live/bake.py OUT/live.html
Sky: 27 bands from 0.1 to 40 um (3 an octave) as 8-bit logarithms with mips; the 40,000 brightest stars as points; the rest smoothed in.
Paths: the four rows of struct Hole along two falls, for five strengths of the own-motion effects. Made here in 64 bits.
Left out against the CPU pictures: gas, emission lines, X-ray and radio sky, microwave background."""
import base64, gzip, math, os, sys
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..')); sys.path.insert(0, os.path.join(D, '..', '..')); sys.path.append(os.path.join(D, '..', '..', '..', 'moving-observer'))
import hole as H, fly as F, films as M, units as U, spectra as S, sky as K
from truth import rows
W, Hh, NB, PER, MIPS, NS = 768, 384, 27, 3, 6, 960; UM = .1 * 2**(np.arange(NB) / PER)


def shrink(a, w, h):
    """Mean over cells, any size."""
    f = lambda a, n: np.add.reduceat(np.repeat(a, 1, 0), (np.arange(n) * a.shape[0] // n), 0) / np.diff(np.append(np.arange(n) * a.shape[0] // n, a.shape[0])).reshape((-1,) + (1,) * (a.ndim - 1)); return np.moveaxis(f(np.moveaxis(f(a, h), 1, 0), w), 0, 1)


def smooth(a, deg):
    """Gaussian blur on the sphere's map, wider along longitude towards the poles. Keeps the light."""
    h, w = a.shape[:2]; s = deg / 180 * h; y = np.arange(h); k = np.exp(-.5 * ((y[:, None] - y) / s)**2); la = np.sin((y + .5) / h * np.pi); k = k * la[None, :]; k /= k.sum(1, keepdims=True); f = np.fft.rfftfreq(w)[None, :, None]; q = np.fft.irfft(np.fft.rfft(a, axis=1) * np.exp(-2 * (np.pi * f * (s / np.maximum(la, .02))[:, None, None])**2), w, axis=1); return np.maximum(np.einsum('ij,jkl->ikl', k, q), 0)


def bands(a, um0, per0):
    x = np.log2(UM / um0) * per0; i = np.clip(x.astype(int), 0, a.shape[-1] - 2); f = x - i; return np.exp(np.log(np.maximum(a[..., i], 1e-37)) * (1 - f) + np.log(np.maximum(a[..., i + 1], 1e-37)) * f)


def main(out):
    sk = F.sky(); s = sk.s; um0, per0 = 2**sk.um0, sk.per; dif = bands(shrink(np.exp(np.asarray(sk.lb[0], float)), W, Hh), um0, per0)
    V = s.star_light(np.arange(len(s.n)), np.ones(len(s.n)))[:, 1]; o = np.argsort(-V)[:40000]
    def chart(i, w, h):
        la = np.arcsin(np.clip(s.n[i, 2], -1, 1)); y = np.minimum(((np.pi / 2 - la) / np.pi * h).astype(int), h - 1); x = np.minimum(((np.arctan2(s.n[i, 1], s.n[i, 0]) + np.pi) / (2 * np.pi) * w).astype(int), w - 1); om = (np.cos(y / h * np.pi) - np.cos((y + 1) / h * np.pi)) * 2 * np.pi / w; b = np.zeros((h, w, NB))
        for k, u in enumerate(UM): np.add.at(b[..., k], (y, x), s.disc[i] * U.planck_nu(S.nu(u), s.T[i]) * np.exp(-s.av[i] / 1.086 * S.extinction(u)) / om)
        return b
    rest = np.setdiff1d(np.arange(len(s.n)), o); faint = smooth(chart(rest, 256, 128), 1.2); up = lambda b: np.repeat(np.repeat(b, W // b.shape[1], 1), Hh // b.shape[0], 0); dif = dif + smooth(up(faint), .5); bright = dif + smooth(up(smooth(chart(o, 256, 128), 2.)), .7)
    lo, hi = np.log(dif.min((0, 1))) - .05, np.log(np.maximum(dif, bright).max((0, 1))) + .05; rg = np.random.default_rng(0); blob = [np.stack([lo, hi - lo], -1).astype('<f4').tobytes()]
    for a in (dif, bright):
        for m in range(MIPS): blob.append(np.moveaxis(np.clip((np.log(a) - lo) / (hi - lo) * 255 + rg.random(a.shape), 0, 255).astype(np.uint8), 2, 0).tobytes()); a = K.half(a)
    # stars in cells of an even grid in longitude and height z
    n = s.n[o]; cz, cl = 128, 256; c = np.minimum(((1 - n[:, 2]) / 2 * cz).astype(int), cz - 1) * cl + np.minimum(((np.arctan2(n[:, 1], n[:, 0]) / (2 * np.pi) + .5) * cl).astype(int), cl - 1); q = np.argsort(c, kind='stable'); st = np.searchsorted(c[q], np.arange(cz * cl + 1)); i = o[q]
    blob += [st.astype('<u4').tobytes(), np.c_[s.n[i], s.disc[i], np.log(s.T[i]), s.av[i], 0 * i, 0 * i].astype('<f4').tobytes()]
    # colour of a blackbody, ln XYZ against ln T, 256 rows; colour weights of the bands' eight wavelengths
    lt = np.linspace(math.log(250), math.log(4e6), 256); blob.append(np.c_[np.log(np.maximum(S.blackbody(np.exp(lt)), 1e-37)), 0 * lt].astype('<f4').tobytes())
    import sky2 as Y; blob.append(np.r_[Y.WE, np.zeros((1, 8))].T.astype('<f4').tobytes())
    ext = np.linspace(math.log(.02), math.log(60), 128); blob.append(np.log(S.extinction(np.exp(ext))).astype('<f4').tobytes())
    for a, end in ((0., .016), (.9, H.rminus(.9) + .0025)):
        fl = F.Fly(a, th=math.radians(80 if not a else 77), rend=end); off = H.rminus(a) if a else 0; R = off + np.geomspace(40 - off, end * 1.0001 - off, NS); T = fl.path.t[-1] + (math.sqrt(2) / 3 * end**1.5 if not a else 0); z = np.zeros((NS, 88), np.float64)
        for j, r in enumerate(R):
            s0 = fl.state(r)
            for k in range(5):
                rr, at, way = rows(H.still(s0, a, k / 4), a)
                for m in range(4): z[j, k * 16 + m * 4:k * 16 + m * 4 + 4] = [*(F.B.T @ rr[m][:3]), rr[m][3]]
            z[j, 80:88] = [*at, *way, (T - fl.path.time_of(r)) * M.TM]
        blob.append(z.astype('<f4').tobytes())
    b = b''.join(blob); g = base64.b64encode(gzip.compress(b, 9)).decode(); t = open(D + '/page.html').read(); w = open(D + '/../observer.wgsl').read(); v = open(D + '/live.wgsl').read(); os.makedirs(os.path.dirname(out) or '.', exist_ok=True)
    open(out, 'w').write(t.replace('/*WGSL*/', w[w.index('// ---- a hole with spin'):] + v).replace('/*DATA*/', g)); print('bytes', len(b), 'page', os.path.getsize(out))


if __name__ == '__main__': main(sys.argv[1])
