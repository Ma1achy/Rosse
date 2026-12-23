# Does an edge show where one answer of the reflection chain hands over to the next? python3 -I edges.py folder width: reads chain0.. and world0.. (.mirror.f32) written by gpu/run.cjs.
# Neighbouring pixels are paired; where the share of the picture's answer changes, the jump in brightness with the chain is set against the jump at the same pairs with stored distances alone.
import os, sys, numpy as np
d, W = sys.argv[1], int(sys.argv[2])
def load(n):
    r = [np.fromfile(f'{d}/{n}{k}.mirror.f32', np.float32).reshape(-1, W, 4) for k in range(9) if os.path.exists(f'{d}/{n}{k}.mirror.f32')]; return np.mean(r, 0)
c, w = load('chain'), load('world'); lum = lambda a: a[..., :3] @ np.array([.2126, .7152, .0722]); C, V, S = lum(c), lum(w), c[..., 3]; mid = np.mean(V[S >= 0]) if (S >= 0).any() else 1
def pairs(ax):
    s = lambda a: (a[:, 1:], a[:, :-1]) if ax else (a[1:], a[:-1]); a, b = s(S); ok = (a >= 0) & (b >= 0); return ok, np.abs(a - b), np.abs(np.subtract(*s(C))), np.abs(np.subtract(*s(V)))
ok, step, dc, dv = [np.concatenate([x.ravel() for x in q]) for q in zip(pairs(0), pairs(1))]
rows = [('all pairs', ok), ('one answer', ok & (step < .02)), ('soft handover', ok & (step >= .02) & (step < .3)), ('hard handover', ok & (step >= .3))]
print(f'reflecting {np.mean(S >= 0):.2f} of the picture, mean {mid:.4f}, answered by the picture {np.mean(S[S >= 0]):.2f}')
for n, m in rows: print(f'{n:14s} {m.sum():7d} pairs   jump with chain {dc[m].mean() / mid if m.any() else 0:.4f}   without {dv[m].mean() / mid if m.any() else 0:.4f}   of the mean')
both = (S > .5); print(f'where the picture answers: chain over stored {C[both].sum() / V[both].sum():.3f}, difference per pixel {np.abs(C[both] - V[both]).mean() / V[both].mean():.3f}' if both.any() else 'the picture never answers')
