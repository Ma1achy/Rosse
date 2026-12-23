"""Numbers to compare with maps and simulations: thread width, contrast, skewness, power spectrum, knots, equipartition field,
true visible brightness, and what the march costs. python3 measure.py"""
import numpy as np
import field as F, sources as S, synch as Y, views as V
KPC = 3.0857e21


def image(name, w=1200, h=700, half=74., eye=(1, 0, .36), nus=V.RADIO, ss=1, **k): return F.render(S.SOURCES[name](**k), w, h, F.unit(eye) * 5000, (0, 0, 0), half=half, up=(0, 1, 0), nus=nus, ss=ss), 2 * half / w


def threads(im, px, box):
    y0, y1, x0, x1 = box; a = im[y0:y1, x0:x1, 1]; from numpy.fft import fft2, fftfreq
    k = np.exp(-.5 * (np.hypot(*np.meshgrid(np.arange(-40, 41), np.arange(-40, 41))) / 18.)**2); k /= k.sum(); H, W = a.shape; f = np.zeros_like(a); f[:81, :81] = k; f = np.roll(f, (-40, -40), (0, 1)); smooth = np.fft.irfft2(np.fft.rfft2(a) * np.fft.rfft2(f), a.shape); ok = smooth > .3 * np.percentile(smooth, 80); d = np.where(ok, a / np.maximum(smooth, 1e-30) - 1, 0); q = d[ok]; sk = ((q - q.mean())**3).mean() / q.std()**3
    w = np.outer(np.hanning(H), np.hanning(W)); P = np.abs(fft2((a / a.mean() - 1) * w))**2; kr = np.hypot(fftfreq(H)[:, None], fftfreq(W)[None]); b = np.geomspace(4 / min(H, W), .16, 14); p = np.array([P[(kr >= u) & (kr < v)].mean() for u, v in zip(b, b[1:])]); c = np.sqrt(b[1:] * b[:-1]); s = np.polyfit(np.log(c), np.log(p), 1)[0]
    # width of bright ridges: full width at half height above the local mean, across the steepest direction
    wd = []; ys, xs = np.where((d[20:-20, 20:-20] > np.percentile(d, 98)))
    for y, x in list(zip(ys + 20, xs + 20))[::7]:
        best = 99
        for t in np.arange(0, np.pi, np.pi / 8):
            n = 0
            for sg in (1, -1):
                for r in range(1, 20):
                    if d[int(round(y + sg * r * np.sin(t))), int(round(x + sg * r * np.cos(t)))] < .5 * d[y, x]: break
                n += r - .5
            best = min(best, n)
        wd.append(best * px)
    return dict(rms=float(q.std()), skew=float(sk), slope=float(s), width=np.percentile(wd, [16, 50, 84]))


if __name__ == '__main__':
    im, px = image('cygnus', ss=2); r = threads(im, px, (364,456,200,480)); print('Powerful double, lobe: threads %s kpc wide (16, 50, 84%%), local contrast rms %.2f, skewness %.2f, power spectrum slope %.2f' % (np.round(r['width'], 2), r['rms'], r['skew'], r['slope']))
    row = im[..., 1].max(0); print('hot spot / lobe surface brightness: %.0f' % (im[..., 1].max() / np.median(im[..., 1][im[..., 1] > im[..., 1].max() * 1e-3])))
    sp = np.log((im[..., 1].sum(0) + 1e-30) / (im[..., 0].sum(0) + 1e-30)) / np.log(1.4 / .15); x = (np.arange(1200) + .5) * px - 74; print('spectral index 0.15-1.4 GHz along the source:', [(int(q), round(float(sp[int((q + 74) / px)]), 2)) for q in (8, 15, 25, 35, 45, 53)])
    f = im[..., :3].sum((0, 1)) * px * px; L = 1.1e35; vol = 2 * np.pi * (11.5 * KPC)**2 * 48 * KPC; j = L / (4 * np.pi) / vol; b, k = Y.b_equipartition(j, 1.4e9, 2.4); print('Cygnus A luminosity 1.1e35 erg/s/Hz (PRIOR) in our lobe volume: equipartition field %.0f microgauss (builder assumes 55)' % (b * 1e6)); print('whole-source index %.2f' % (np.log(f[1] / f[0]) / np.log(1.4 / .15)))
    im, px = image('plume', ss=2, half=80., eye=(1, 0, .78)); r = threads(im, px, (250, 380, 180, 330)); print('Slow plume: threads %s kpc, rms %.2f, skewness %.2f, slope %.2f' % (np.round(r['width'], 2), r['rms'], r['skew'], r['slope'])); s = im[..., 1].sum(0); m = 600; print('jet/counter-jet at 2, 5, 20 kpc projected:', [round(float(s[m - int(q / px) - 2:m - int(q / px) + 3].sum() / s[m + int(q / px) - 2:m + int(q / px) + 3].sum()), 1) for q in (2, 5, 20)])
    k = V.m87_scale(); im, px, cc = V.m87_field(1.3, (0, .72), (1200, 675), ss=2); mu = 22.5 - 2.5 * np.log10(np.maximum(im[..., 1] * k, 1e-9)); print('M87-like jet, visible: peak %.1f, 1%% brightest %.1f, median of lit part %.1f mag/arcsec2' % (mu.min(), np.percentile(mu[mu < 24], 1), np.median(mu[mu < 24])))
    for n, h in (('cygnus', 74.), ('plume', 80.), ('restarted', 350.), ('rings', 285.), ('m87', 2.)):
        T, N, P, H = F.pack(S.SOURCES[n]()); m, _ = image(n, 400, 225, h) if n != 'm87' else (V.m87_field(1.3, (0, .72), (400, 225), ss=1)[0], 0); st = m[..., 4 + 3 - 1 + 1]; print('%-10s %2d tubes, %4d kB of nodes, steps a pixel: mean %.0f, lit pixels %.0f, worst %.0f' % (n, len(N), N.sum() * F.NC * 4 / 1024, st.mean(), st[m[..., 1] > 0].mean(), st.max()))
