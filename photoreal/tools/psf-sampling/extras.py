"""The questions around the versions, one small experiment each, on synthetic light. python3 extras.py [name ...]; prints and keeps extras.json"""
import numpy as np, psf as M, synth, sys, json, os
R = {}
def say(k, **v): R[k] = {a: (np.round(b, 5).tolist() if hasattr(b, 'tolist') or isinstance(b, (list, tuple)) else round(float(b), 5)) for a, b in v.items()}; print(k, R[k], flush=True)
def rel(I, T, c=12): return M.error(I, T, c)

def field_varying():
    """a spread that doubles from the middle to the edge. Truth: every source point spread by its own width (the light's place decides, not the pixel's)."""
    h, w = 96, 160; n = 12; L = synth.scene('dust', h, w, 24); D = M.Dense(L, 4, 24); y, x = (np.mgrid[:L.shape[0], :L.shape[1]] + .5) / 4 - 24; f = 2.5 + 2.5 * np.clip(np.hypot(x - w / 2, y - h / 2) / (w / 2), 0, 1); ws = np.linspace(2.5, 5, n); K = [M.with_pixel(M.gaussian([q] * 3, 12)) for q in ws]
    def variable(z, width, kernels):      # sum over a few fixed widths, each source shared between its two nearest
        out = 0
        for i, k in enumerate(kernels): out = out + M.conv(z * np.clip(1 - np.abs((width - ws[i]) / (ws[1] - ws[0])), 0, 1)[..., None], k)
        return out
    pix = lambda a: .25 * (a[1::4, 1::4] + a[2::4, 1::4] + a[1::4, 2::4] + a[2::4, 2::4])[24:24 + h, 24:24 + w]
    T = pix(variable(L, f, K)); one = pix(variable(np.ones_like(L[..., :1]), f, K)); say('field varying: even light under it', smallest=one[8:-8, 8:-8].min(), largest=one[8:-8, 8:-8].max())
    z = 0
    for j in range(16): V, X, Y = M.blocks(lambda a, b, p: D(a - 24, b - 24, p), h + 48, w + 48, 2, j); z = z + M.scatter(V, X - 24, Y - 24, h, w, 4, 24)
    z = z * 4 / 16 * 16; a = pix(variable(z, f, K)); C = a[..., :3] / a[..., 3:] * one; mid = M.today(D, M.gaussian([3.75] * 3, 12), h, w, 2, 16); H = {q: M.shared(D, M.gaussian([q] * 3, 12), h, w, 2, 16) for q in ws[::3].tolist() + [5.]}; q = sorted(H); g = f[24 * 4 + 2::4, 24 * 4 + 2::4][:h, :w]; t = 0
    for i, v in enumerate(q):
        l = 0 if i == 0 else np.clip((g - q[i - 1]) / (v - q[i - 1]), 0, 1); r = 1 if i == len(q) - 1 else np.clip(1 - (g - v) / (q[i + 1] - v), 0, 1); t = t + ((l if i else 1) * (g <= v) + r * (g > v))[..., None] * H[v]
    say('field varying: rms error', one_kernel_for_the_frame=rel(mid, T), each_ray_its_own_kernel=rel(C, T), five_shared_blurs_mixed_by_place=rel(t, T))

def stars_and_dust():
    """200 stars behind a sharp-edged lane: dim each at its own place then blur (truth), against dimming after the blur, and against dust read from a step-up of sparse rays"""
    h, w = 128, 192; q = 4; m = 32; H, W = (h + 2 * m) * q, (w + 2 * m) * q; y, x = (np.mgrid[:H, :W] + .5) / q - m; tau = np.where(np.abs(np.sin((x + .4 * y) / 17)) < .45, 5., .1)[..., None]; r = np.random.default_rng(2); sx, sy = r.uniform(4, w - 4, 400), r.uniform(4, h - 4, 400); flux = 10 ** r.uniform(0, 2, 400)
    P = M.gaussian([3.] * 1, 10); D = M.Dense(tau, q, m); t = D(sx, sy)[..., 0]; Pp = M.with_pixel(P); c = Pp.shape[-1] // 2
    def draw(f):
        o = np.zeros((h, w, 1)); a = np.arange(-9, 10)
        for X, Y, F in zip(sx, sy, f):
            i, j = int(Y), int(X); yy, xx = i + a, j + a; ok = (yy >= 0) & (yy < h), (xx >= 0) & (xx < w); py = np.rint((yy + .5 - Y) * 4).astype(int) + c; px = np.rint((xx + .5 - X) * 4).astype(int) + c; o[np.ix_(yy[ok[0]], xx[ok[1]])] += F * 16 * Pp[0][np.ix_(py[ok[0]], px[ok[1]])][..., None]
        return o
    T = draw(flux * np.exp(-t)); E = D.truth(P); blurT = M.Dense(np.exp(-tau), q, m).truth(P); e = lambda I: float(np.sqrt(((I - T) ** 2).mean()) / T.mean())
    say('stars behind dust: rms error / mean', dimmed_after_the_blur=e(draw(flux) * blurT))
    for s, fr in ((2, 1), (2, 16), (4, 16)):
        V = np.mean([M.blocks(D, h, w, s, j)[0] for j in range(fr)], 0); up = M.stepup(V, s, h, w)[..., 0]; g = up[sy.astype(int), sx.astype(int)]; say(f'stars behind dust: read from rays {s} px apart, {fr} frames', error=e(draw(flux * np.exp(-g))))

def layers():
    """one shared finish against a separate blur for each layer: same picture when both spots are the same; what is left when they are not"""
    for n, P in dict(fwhm3=M.gaussian([3.], 10), fwhm2=M.gaussian([2.], 8), fwhm1=M.gaussian([1.], 6), fwhm05=M.gaussian([.5], 6)).items():
        Pp = M.with_pixel(P); g = {}
        for k, A in dict(star_spline=M.spline(), today_held=M.rebuild_kernel(2), today_first=M.rebuild_kernel(2, True)).items():
            B, miss = M.finish(Pp, A); today = np.abs(M.full(Pp[0], A) - np.pad(Pp[0], A.shape[0] // 2)).sum() / 2; g[k] = [today, miss[0]]
        say(f'spot {n}: light misplaced, [blurred twice as today, with the finish B]', **g)

def bend():
    """a point-mass lens of 20 px: rays fired by screen place and bent, spread on the screen; against spreading the unbent sky and bending that"""
    h, w = 128, 128; L = synth.scene('dust', 192, 192, 48); D = M.Dense(L, 4, 48); r2 = lambda X, Y: np.maximum((X - 64) ** 2 + (Y - 64) ** 2, 9.); f = lambda X, Y, p: D(64 + 32 + (X - 64) * (1 - 400 / r2(X, Y)), 64 + 32 + (Y - 64) * (1 - 400 / r2(X, Y)))
    y, x = (np.mgrid[:4 * (h + 48), :4 * (w + 48)] + .5) / 4 - 24; B = M.Dense(f(x, y, 0), 4, 24); P = M.gaussian([4.] * 3, 12); T = B.truth(P); S = M.Dense(np.pad(M.conv(L, M.unit(M.gaussian([4.] * 3, 12))), 0), 4, 48); g = lambda X, Y: S(96 + (X - 64) * (1 - 400 / r2(X, Y)), 96 + (Y - 64) * (1 - 400 / r2(X, Y))); yy, xx = np.mgrid[:h, :w] + .5
    say('lens: rms error, 4 rays a pixel', C=rel(M.spread(f, P, h, w, 2, 16), T), H=rel(M.shared(f, P, h, w, 2, 16), T), today=rel(M.today(f, P, h, w, 2, 16), T), blur_put_on_the_sky_before_bending=rel(g(xx, yy), T))

def pages():
    """a stored page of texel q px, read bilinearly, then the finish that knows the page's own blur; against today's (blurred again in full). Also a page baked with the spread, then zoomed 1.5 times"""
    h, w = 128, 192; D = M.Dense(synth.scene('dust', h, w, 48), 4, 48); P = M.gaussian([4.] * 3, 12); T = D.truth(P); Pp = M.with_pixel(P)
    for s in (1, 2, 4): V = np.stack([np.add.reduceat(np.add.reduceat(D.L[192:-192, 192:-192, b], np.arange(0, 4 * h, 4 * s), 0), np.arange(0, 4 * w, 4 * s), 1) for b in range(3)], -1) / (4 * s) ** 2; I = M.stepup(V, s, h, w); say(f'page, texel {s} px: rms error', blurred_again=rel(M.conv(I, M.on_pixels(Pp)), T), finish_knows_it=rel(M.conv(I, M.finish(Pp, M.rebuild_kernel(s))[0]), T))
    say('page baked with the spread, view 1.5 times closer', width_wrong_by=.5, error=rel(D.truth(M.gaussian([6.] * 3, 16)), T))

def motion():
    """blur added by fetching a kept picture again and again: weight a of the new frame, shift f of a pixel a frame. Spread (1-a)/a f(1-f) px^2 an axis for a bilinear fetch; kept rays with their places add none"""
    x = np.zeros(257); x[128] = 1; k = np.arange(257) - 128
    for a in (1 / 16, .1, .25):
        for f in (.5, .2):
            acc = np.zeros(257); p = np.array([1.]); weight = a; tot = 0; q = x.copy(); v = 0
            for t in range(400): tot += weight * float((q * k * k).sum() - (q * k).sum() ** 2); weight *= 1 - a; q = (1 - f) * q + f * np.roll(q, 1); q = q if (q * k).sum() < 100 else np.roll(q, -100)
            say(f'motion: new frame weight {a:.3g}, shift {f}', bilinear_px2=tot, formula=(1 - a) / a * f * (1 - f))

def colours():
    """one ray for all bands. B: what a ray aimed by the luminance mean costs each band; C: nothing"""
    for n in ('hst', 'jwst', 'roman', 'sdss', 'ideal'):
        f = f"{os.environ['PS_DATA']}/kernels/{n}.f32"
        if not os.path.exists(f): continue
        a = np.fromfile(f, 'f4').reshape(3, -1); k = int(a.shape[1] ** .5); P = np.maximum(M.with_pixel(M.unit(a.reshape(3, k, k).astype(float))), 0); m = np.tensordot(M.LUMA, P, 1); say(f'colours {n}', aimed_variance_factor=[(p * p / np.maximum(m, 1e-12))[m > 1e-9].sum() for p in P], largest_weight=[(p / np.maximum(m, 1e-300))[m > 1e-9].max() for p in P], pixels_under_the_spread=M.neff(P))

def normalise():
    """dividing by the weight that arrived against trusting the average: even light and dust"""
    for n in ('dust', 'edge'):
        D = M.Dense(synth.scene(n, 128, 192, 48), 4, 48); P = M.gaussian([4.] * 3, 12); T = D.truth(P)
        for s, fr in ((2, 1), (2, 16)): say(f'normalise {n} {s} px {fr} frames', divided=rel(M.spread(D, P, 128, 192, s, fr), T), not_divided=rel(M.spread(D, P, 128, 192, s, fr, normalise=False), T), brightness_divided=float(M.spread(D, P, 128, 192, s, fr).mean() / T.mean()))
if __name__ == '__main__':
    names = sys.argv[1:] or ['colours', 'motion', 'layers', 'stars_and_dust', 'pages', 'bend', 'normalise', 'field_varying']; o = os.environ['PS_DATA'] + '/extras.json'
    if os.path.exists(o): R.update(json.load(open(o)))
    for n in names: globals()[n](); json.dump(R, open(o, 'w'), indent=1)
