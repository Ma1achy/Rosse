"""Truth, ours, and the error map, side by side. python3 pair.py TRUTH.lin OURS.lin OUT.png NAME [film options]"""
import sys, numpy as np, camera as P, develop as D
from PIL import Image, ImageDraw
Y = P.RGB.T @ np.array([.2126, .7152, .0722]); (T, S), A = P.load(sys.argv[1]), P.load(sys.argv[2])[0]; o = {k: v for k, v in P.args(sys.argv[5:]).items() if k != 'stars'}
def box(a, k): h, w = a.shape[0] // k * k, a.shape[1] // k * k; return a[:h, :w].reshape(h // k, k, w // k, k, -1).mean((1, 3))
k = 6; t, a, s = box(T, k) @ Y, box(A, k) @ Y, np.sqrt(box(S**2, k)) @ np.abs(Y) / k; r = np.log2(np.maximum(a, 1e-30) / np.maximum(t, 1e-30)); dark = t < 3e-3 * np.percentile(t, 99)      # places a camera would show black are left grey
v = np.clip(r / .6, -1, 1)[..., None]; grey = np.array([238., 238., 235]); m = np.where(v > 0, grey + (np.array([178, 24, 43]) - grey) * v, grey + (np.array([33, 102, 172]) - grey) * -v); m[dark] = 120
im = [Image.fromarray((np.clip(P.picture(x, **o), 0, 1) * 255).astype('u1')) for x in (T, A)]; w, h = 800, 450; C = Image.new('RGB', (3 * w, h + 34), (18, 18, 18)); d = ImageDraw.Draw(C)
for i, x in enumerate(im + [Image.fromarray(m.astype('u1'))]): C.paste(x.resize((w, h), Image.LANCZOS if i < 2 else Image.NEAREST), (i * w, 34))
ok = ~dark; e = 100 * (a[ok] / t[ok] - 1); n = 100 * np.sqrt(np.mean((s[ok] / t[ok])**2)); txt = f'mean {100 * (a[ok].sum() / t[ok].sum() - 1):+.1f} %, rms {np.sqrt(np.mean(e**2)):.1f} % over blocks of 6 x 6 pixels, of which the truth\'s noise {n:.1f} %'
for i, q in enumerate((f'{sys.argv[4]}: traced truth', 'ours', f'ours over truth: blue 34 % darker, red 52 % brighter at the ends. {txt}')): d.text((i * w + 8, 10), q, fill=(235, 235, 210))
C.save(sys.argv[3]); print(sys.argv[4], txt)
