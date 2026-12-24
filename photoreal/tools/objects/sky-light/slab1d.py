"""How good can a scaled, short-series cloud be? Slab, no loss, real drops (9 um, 561 nm). Mean scattered light by depth, by a many-stream solution with the
full phase function, against shorter series with a share f of the peak left in the beam. python3 slab1d.py"""
import numpy as np
d = np.fromfile('out/drop.ph', '<f4')[4:].reshape(-1, 4)[:, 2].astype(float); th = np.pi * (np.arange(1024) / 1023)**2; tf = np.pi * (np.arange(16369) / 16368)**2; p = np.interp(tf, th, d); mu = np.cos(tf)
def chis(L): P0, P1 = np.ones_like(mu), mu; o = []; w = np.abs(np.gradient(mu)); s = (p * w).sum(); 
def leg(L, x): P = [np.ones_like(x), x]; [P.append(((2 * l + 1) * x * P[l] - l * P[l - 1]) / (l + 1)) for l in range(1, L)]; return np.array(P[:L])
chi = -np.trapezoid(leg(64, mu) * p, mu, axis=1) / 2; chi /= chi[0]
def solve(T, m0, f, c, N=16, K=160, sky=0., om=1.):
    """Mean scattered light at depths (true depth), and light reflected. c: moments kept, already scaled; f: share left in the beam."""
    x, w = np.polynomial.legendre.leggauss(N); x = np.concatenate([.5 * (x + 1), -.5 * (x + 1)]); w = np.concatenate([w, w]) * .25; L = len(c); P = leg(max(L, 2), x)[:L]; Ps = leg(max(L, 2), np.array([m0]))[:L, 0]      # x > 0: downward
    kern = np.einsum('l,li,lj->ij', (2 * np.arange(L) + 1) * c, P, P) * w[None]; first = np.einsum('l,li,l->i', (2 * np.arange(L) + 1) * c, P, Ps) / (4 * np.pi)
    s = 1 - om * f; t = np.linspace(0, T * s, K + 1); h = t[1] - t[0]; n = 2 * N; A = np.zeros((n * K, n * K)); b = np.zeros(n * K); wo = om * (1 - f) / s
    # cell means M; edges by exact exponential steps with an even source
    a = np.exp(-h / np.abs(x)); B = (1 - a) * np.abs(x) / h; beam = m0 / h * (np.exp(-t[:-1] / m0) - np.exp(-t[1:] / m0)); Q = wo * first[:, None] * beam[None]
    M = np.zeros((n, K)); 
    # direct: unknown source S = wo kern M + Q; M = G S, G by direction (lower or upper triangular)
    G = []
    for i in range(n): g = np.zeros((K, K)); idx = np.arange(K); g[idx, idx] = 1 - B[i]; q = np.subtract.outer(idx, idx) if x[i] > 0 else -np.subtract.outer(idx, idx); g = np.where(q > 0, (1 - a[i]) * a[i]**np.maximum(q - 1, 0) * B[i], g); G.append(g)
    big = np.eye(n * K)
    for i in range(n):
        for j in range(n): big[i * K:(i + 1) * K, j * K:(j + 1) * K] -= wo * kern[i, j] * G[i]
    rhs = np.concatenate([G[i] @ Q[i] + (sky * B[i] * a[i]**np.arange(K) if x[i] > 0 else 0) for i in range(n)]); M = np.linalg.solve(big, rhs).reshape(n, K); S = wo * kern @ M + Q; up = [sum(S[i, k] * (1 - a[i]) * a[i]**k for k in range(K)) for i in range(N, n)]
    return .5 * (t[1:] + t[:-1]) / s, w @ M + beam / (4 * np.pi) - np.exp(-.5 * (t[1:] + t[:-1]) / s / m0) / (4 * np.pi), 2 * np.pi * sum(2 * w[i] * abs(x[i]) * u for i, u in zip(range(N, n), up)) / m0
if __name__ == '__main__':
    print('g', chi[1], 'chi2', chi[2], 'chi3', chi[3], 'chi4', chi[4])
    for T, m0 in ((8, .8), (30, .8), (30, .3)):
        t0, r, R = solve(T, m0, chi[32], (chi[:32] - chi[32]) / (1 - chi[32]), 20, 120); at = [.02, .06, .15, .3, .5, .7, .85, .95]; g = lambda t, v: np.interp(np.array(at) * T, t, v); ref = g(t0, r); print(f'depth {T}, star cosine {m0}: reflected {R:.3f}, mean light', np.round(ref, 4))
        for name, f, L in (('L1 f=chi2', chi[2], 2), ('L1 f=g^2', chi[1]**2, 2), ('L1 f=.7', .7, 2), ('L1 f=.6', .6, 2), ('L2 f=chi3', chi[3], 3), ('L3 f=chi4', chi[4], 4)):
            t, v, Q = solve(T, m0, f, (chi[:L] - f) / (1 - f), 20, 120); print(f'   {name:10s} reflected {Q:.3f}  ratio', np.round(g(t, v) / ref, 3))
