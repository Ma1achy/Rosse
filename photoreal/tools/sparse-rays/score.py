"""score.py <prefix> [arm ...]: every arm's moving frames against the many-phase reference.
med/p99/over2: worst channel, 8-bit levels. bias: mean signed. detail: fine-scale (9 px high-pass) luma
transfer onto the reference, 1 = as sharp. grain: fine-scale residual RMS. flick: RMS of the frame-to-frame
change of the signed error. Fine-scale numbers leave out point stars (|high-pass| > 15 in the reference, 3 px grown)."""
import sys, glob, os, json
import numpy as np
R = '$LAB/tmp/bakeoff/sparse-rays/raw/'
W, H = 3024, 1890
load = lambda n: np.fromfile(R + n + '.rgba', np.uint8).reshape(H, W, 4)[..., :3].astype(np.float32)
def box(x, n=9):
    for ax in (0, 1):
        p = np.pad(x, [(n // 2 + 1, n // 2) if a == ax else (0, 0) for a in (0, 1)], mode='edge').cumsum(ax, dtype=np.float64)
        x = ((np.take(p, range(n, p.shape[ax]), ax) - np.take(p, range(0, p.shape[ax] - n), ax)) / n).astype(np.float32)
    return x
def grow(m, k=3):
    for ax in (0, 1):
        a = m.copy()
        for s in range(1, k + 1): a |= np.roll(m, s, ax) | np.roll(m, -s, ax)
        m = a
    return m
hp = lambda x: (lambda y: y - box(y))(x.mean(-1))
def main(prefix, arms):
    n = len(glob.glob(R + prefix + '-ref-*.rgba'))
    arms = arms or sorted({os.path.basename(f)[len(prefix) + 1:].rsplit('-', 1)[0] for f in glob.glob(R + prefix + '-*-0.rgba')} - {'ref'})
    ref = [load(f'{prefix}-ref-{k}') for k in range(n)]
    hr = [hp(x) for x in ref]
    ok = [~grow(np.abs(x) > 15) for x in hr]
    out = {}
    print(f'{prefix:22s} med  p99  p99.9  over2%   bias  detail  grain  flick')
    for a in arms:
        if not all(os.path.exists(f'{R}{prefix}-{a}-{k}.rgba') for k in range(n)): print('  ' + a, 'incomplete'); continue
        rows, prev, fl = [], None, []
        for k in range(n):
            x = load(f'{prefix}-{a}-{k}'); e = x - ref[k]; w = np.abs(e).max(-1); hx = hp(x)[ok[k]]; h = hr[k][ok[k]]
            t = float((hx * h).sum() / (h * h).sum())
            rows.append([np.median(w), np.percentile(w, 99), np.percentile(w, 99.9), 100 * (w > 2).mean(), e.mean(), t, float(np.sqrt(((hx - h) ** 2).mean()))])
            if prev is not None: fl.append(float(np.sqrt(((e - prev) ** 2).mean())))
            prev = e
        m = np.mean(rows, 0); out[a] = [float(v) for v in m] + [float(np.mean(fl)) if fl else None]
        print(f'  {a:20s} {m[0]:3.0f} {m[1]:4.0f} {m[2]:6.0f} {m[3]:7.2f} {m[4]:+6.2f} {m[5]:7.3f} {m[6]:6.3f} {out[a][-1] or 0:6.3f}')
    json.dump(out, open(R + prefix + '-score.json', 'w'))
if __name__ == '__main__': main(sys.argv[1], sys.argv[2:])
