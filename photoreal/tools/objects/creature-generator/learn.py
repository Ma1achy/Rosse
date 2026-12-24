"""learn.py: fits the weights of taste.rs to judged/*.tsv and judged/turned-down.txt. Nine numbers and their squares, a straight line through the odds, held small. Prints the Rust line and how well it does on bodies it has not seen (each world left out in turn)."""
import glob, re, numpy as np
bad = set()
for l in open('judged/turned-down.txt'):
    if l[0] != '#': a = l.split(':')[0].split(); bad |= {(a[0], int(n)) for n in a[1:]}
X, y, g = [], [], []
for p in sorted(glob.glob('judged/*.tsv')):
    w = re.search(r'(\w+)\.tsv', p)[1]
    for l in open(p).read().splitlines()[1:]:
        r = l.split('\t')
        if len(r) < 15: continue
        X.append([float(v) for v in r[5:14]]); y.append(0 if (w, int(r[0])) in bad else 1); g.append(w)
X, y, g = np.array(X), np.array(y), np.array(g)
X[:, 8] = 1.0  # nothing to compare with when judged one by one
def fit(X, y, l=2.0):
    F = np.hstack([X, X * X]); m, s = F.mean(0), F.std(0) + 1e-6; Z = np.hstack([(F - m) / s, np.ones((len(F), 1))]); w = np.zeros(Z.shape[1]); k = np.where(y == 1, len(y) / (2 * y.sum()), len(y) / (2 * (1 - y).sum())); R = np.eye(len(w)) * l; R[-1, -1] = 1e-6
    for _ in range(60):
        p = 1 / (1 + np.exp(-Z @ w)); H = (Z * (k * p * (1 - p))[:, None]).T @ Z + R; w -= np.linalg.solve(H, Z.T @ (k * (p - y)) + R @ w)
    v = w[:-1] / s; return v[:9], v[9:], w[-1] - (v * m).sum()
score = lambda f, X: X @ f[0] + (X * X) @ f[1] + f[2]
hit = []
for w in sorted(set(g)):
    f = fit(X[g != w], y[g != w]); q = score(f, X[g == w]) > 0; t = y[g == w] == 1; hit.append((w, (q & t).sum(), t.sum(), (~q & ~t).sum(), (~t).sum()))
for w, a, b, c, d in hit: print(f'{w} left out: keeps {a} of {b} good ones, turns down {c} of {d} bad ones')
f = fit(X, y); q = score(f, X); print(f'all: keeps {((q > 0) & (y == 1)).sum()} of {(y == 1).sum()}, turns down {((q <= 0) & (y == 0)).sum()} of {(y == 0).sum()}')
r = lambda v: '[' + ', '.join(f'{x:.3f}' for x in v) + ']'
print(f'pub const LEARNED: ([f64; 9], [f64; 9], f64) = ({r(f[0])}, {r(f[1])}, {f[2]:.3f});')
