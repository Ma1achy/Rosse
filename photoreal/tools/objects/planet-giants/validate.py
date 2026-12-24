"""Compare with measurement: python3 validate.py jupiter ... Prints albedo by band, limb falloff, winds, storms, energy slope. About a minute each."""
import sys
import numpy as np, giants as G, columns as C, flow
from optics import sun_irradiance
from scipy.ndimage import label, gaussian_filter
SEEN = dict(jupiter=(.44, .54, .51), saturn=(.34, .50, .57), uranus=(.56, .49, .26), neptune=(.56, .44, .23))       # geometric albedo B V R, Mallama 2017, PRIOR
for k in sys.argv[1:]:
    W = G.weather(k); g = G.GIANTS[k]; n = 220; a = (np.arange(n) + .5) / n * 2 - 1; u, v = np.meshgrid(a, -a); on = u * u + v * v < .999; N = np.stack([u, v, np.sqrt(np.maximum(1 - u * u - v * v, 0))], -1)[on]; s = np.array([0, 0, 1.]); E = sun_irradiance(C.LAM) / g.au**2; B = []; prof = []
    for lon in (0, 120, 240): P = np.ascontiguousarray(N @ G.camera(lon, 0.)); c, d, h, o, r = G.paint(k, P, W, None, 500.); L = G.shade(k, N, s, c, d); B.append(L.mean(0) * np.pi / E); m = N[:, 2]; prof.append([L[(abs(m - x) < .04)].mean(0) / E * np.pi for x in (.95, .7, .45, .25)])
    A = np.mean(B, 0); w = lambda c0, b: (np.exp(-.5 * ((C.LAM - c0) / b)**2)); bv = [np.sum(A * w(*q)) / np.sum(w(*q)) for q in ((.442, .035), (.54, .035), (.64, .045))]; p = np.mean(prof, 0); K = [np.polyfit(np.log([.95 * .95, .7 * .7, .45 * .45, .25 * .25]), np.log(np.array([.95, .7, .45, .25]) * p[:, i]), 1)[0] for i in (1, 4, 7)]
    print(f'{k}: albedo B V R {bv[0]:.2f} {bv[1]:.2f} {bv[2]:.2f}, seen {SEEN[k]}; Minnaert k at .44 .56 .69 um: {K[0]:.2f} {K[1]:.2f} {K[2]:.2f}')
    psi = W.run['psi'][-1]; ny = len(psi); dl = np.pi / ny; la = -90 + (np.arange(ny) + .5) * 180 / ny; ub = -np.gradient(psi.mean(1), dl) / W.F.R; t = np.interp(la, W.F.jets[:, 0], W.F.jets[:, 1]); ok = abs(la) < 80; print(f'  winds: rms difference from the measured table {np.sqrt(np.mean((ub - t)[ok]**2)):.1f} m/s, correlation {np.corrcoef(ub[ok], t[ok])[0, 1]:.3f}; fastest {ub[ok].max():.0f} at {la[ok][ub[ok].argmax()]:.0f}')
    tr = W.src[len(W.src) // 2, 1, 2:-2, 2:-2]; f = tr * 1.; hi = [label(gaussian_filter(q, 1.) > .18)[1] for q in (f, -f)]; print(f'  vortices stronger than 0.18 f45: {hi[0]} anticyclones, {hi[1]} cyclones')
    F = np.abs(np.fft.rfft((psi - psi.mean(1, keepdims=True)), axis=1) / psi.shape[1])**2; band = (abs(la) > 25) & (abs(la) < 65); m = np.arange(F.shape[1]); e = (F[band] * (m / (W.F.R * np.cos(np.radians(la[band]))[:, None]))**2).mean(0); sl = lambda a, b: np.polyfit(np.log(m[a:b]), np.log(e[a:b]), 1)[0]; print(f'  meridional energy slope by east-west wavenumber 8-40: {sl(8, 40):.2f}; 60-200: {sl(60, 200):.2f}')
    print('  cloud bases:', '; '.join(f'{a} {b:.2g} bar' for a, b, *_ in __import__('decks').bases(__import__('decks').KNOWN[k])))
