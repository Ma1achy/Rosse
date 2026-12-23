"""Synthetic light with known answers, so ray placement is tested apart from the march. Rays per pixel on the x axis; every curve is the mean of a few seeds."""
import numpy as np, psf as M, sys, json, os
def cloud(n, beta, seed, bands=3):
    """k^-beta/2 amplitude noise, made log-normal: dust-like light with bright knots"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n); k = np.hypot(f[:, None], f[None]); k[0, 0] = 1; a = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * k ** (-beta / 2)).real; a = (a - a.mean()) / a.std(); return np.exp(.9 * a)
def scene(name, h=128, w=192, m=48, q=4):
    H, W = (h + 2 * m) * q, (w + 2 * m) * q; n = max(H, W); y, x = (np.mgrid[:H, :W] + .5) / q - m
    if name == 'dust': c = cloud(n, 2.7, 1)[:H, :W]; t = 1.5 * cloud(n, 2.7, 2)[:H, :W]; return np.stack([c * np.exp(-t * k) for k in (.6, 1., 1.6)], -1)
    if name == 'edge':      # opaque lanes with sharp sides over bright even light, and one bright line
        d = np.abs(np.sin((x + .37 * y) / 21) * 21) - 5 + 3 * np.log(cloud(n, 3, 3)[:H, :W]); I = np.where(d > 0, 1., .02); I = np.where(np.abs(x - .2 * y - 150) < .6, 30., I); return np.stack([I, I * .9, I * .7], -1)
    if name == 'knots':     # small bright spots on a smooth floor: what sparse rays miss
        I = np.full((H, W), 1.); r = np.random.default_rng(4)
        for cx, cy, s in zip(r.uniform(-m, w + m, 1500), r.uniform(-m, h + m, 1500), r.uniform(.3, 1.2, 1500)):
            a, b = int((cy + m) * q), int((cx + m) * q); z = slice(max(a - 24, 0), a + 25), slice(max(b - 24, 0), b + 25); I[z] += 20 * np.exp(-((x[z] - cx) ** 2 + (y[z] - cy) ** 2) / 2 / s ** 2)
        return np.stack([I, I, I], -1)
SPREADS = dict(narrow=lambda: M.gaussian([1.2, .9, .7], 6), hst=lambda: M.spiked([3.2, 2.4, 1.9], 28), seeing=lambda: M.moffat([5.2, 5.6, 6.], 40, 2.9), wide=lambda: M.gaussian([14., 12., 10.], 30))
COSTS = [(8, 1), (4, 1), (2, 1), (1, 1), (4, 16), (2, 16), (1, 16)]      # block, frames
def curves(name, spread, seeds=(0, 1), versions='ABCEFH'):
    L = scene(name); D = M.Dense(L, 4, 48); P = SPREADS[spread](); T = D.truth(P); out = {}
    for v in versions:
        f = M.VERSIONS[v]
        for s, fr in COSTS:
            out[f'{v} {s} {fr}'] = np.sqrt(np.mean([M.error(f(D, P, D.h, D.w, s, fr, i), T, 16) ** 2 for i in seeds]))
    return out
if __name__ == '__main__':
    d = os.environ.get('PS_DATA', 'out'); r = {}
    print('rays a pixel ', ' '.join(f'{fr / s ** 2:7g}' for s, fr in COSTS))
    for n in ('dust', 'edge', 'knots'):
        for p in SPREADS:
            r[f'{n} {p}'] = c = curves(n, p); print(n, p, 'Neff', M.neff(M.with_pixel(SPREADS[p]())).round(1), flush=True)
            for v in 'ABCEFH': print('  ', v, ' '.join(f"{c[f'{v} {s} {fr}'] * 100:7.2f}" for s, fr in COSTS), flush=True)
            json.dump({k: {a: float(b) for a, b in z.items()} for k, z in r.items()}, open(d + '/synth.json', 'w'), indent=1)
