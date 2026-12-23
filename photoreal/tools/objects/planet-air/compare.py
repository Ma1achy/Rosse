"""Speed against error. python3 compare.py methods|steps|bands|worlds"""
import sys, itertools, numpy as np, air, cheap, green as G
from check import *
E4 = [40., 5., .5, -3.]; I3 = [3, 8, 13]; near = np.array([v in ((3, 1), (3, 10)) for v in VIEWS])
def score(P, T, e):
    r = P / T - 1; w = 1 / (e / T + .01)**2; f = lambda k: 100 * np.sqrt((r[k]**2 * w[k]).sum() / w[k].sum()); return ' '.join(f'{f((j, ~near)):5.1f}' for j in range(len(T))) + '  | ' + ' '.join(f'{f((j, near)):5.1f}' for j in range(len(T)))
def ours(world, els, opt): P, n = probe(world, [(2, *v, s) for s in els for v in VIEWS], ['bend=0', *opt.split()]); return P.reshape(len(els), len(VIEWS), -1)[..., I3], n
def old(world, els, closure):
    w = air.RECORDS[world](); out = np.zeros((len(els), len(VIEWS), 3)); d = np.array([ray(*v) for v in VIEWS])
    for k, i in enumerate(I3):
        S = cheap.Sky(w, LAM[i], closure=closure); o = np.array([0, 0, S.r[0] + 2.])
        for j, s in enumerate(els): out[j, :, k] = S.radiance(o, d, ray(s, 0))[0]
    return out
def methods(world='earth', els=E4, extra=True):
    T, e = reference(world, els, I3); print(f'{world}: rms error % at star heights {els}, open sky | near the star')
    print('  scattered once only      ', score(ours(world, els, 'multi=0')[0], T, e)); print('  isotropic later light    ', score(old(world, els, 'hillaire'), T, e)); print('  earlier 3-number closure ', score(old(world, els, 'moments'), T, e))
    for o in ('order=1 delta=0.5', 'order=2 delta=0.5', 'order=4', 'order=6'): P, n = ours(world, els, o); print(f'  {o:25s}', score(P, T, e), ' ', n, flush=True)
def steps():
    T, e = reference('earth', E4, I3); base = [(2, *v, s) for s in E4 for v in VIEWS]; print('view steps: rms % against 4x finer steps, same tables (all views)'); F = probe('earth', base, ['order=2', 'delta=0.5', 'vq=2.4'])[0]
    for q in (.6, .3, .15, .08, .04): P = probe('earth', base, ['order=2', 'delta=0.5', f'vq={q}'])[0]; r = P / F - 1; print(f'  quality {q:4.2f}: rms {100 * np.sqrt((r**2).mean()):5.2f}  worst {100 * np.abs(r).max():5.1f}', flush=True)
def bands():
    """Few colour bands: which wavelengths, and one 3 x n matrix from band radiance to colour."""
    q = [(2, e, a, s) for s in (60, 30, 10, 5, 2, 0, -2, -4, -7) for e in (1, 4, 10, 25, 60) for a in (0.5, 20, 60, 110, 180)]; L = {}
    for n in ('earth', 'earth_hazy', 'mars', 'smoke', 'red_dwarf'):
        if not os.path.exists(f'{HERE}/out/{n}.air'): air.export(air.RECORDS[n](), f'{HERE}/out/{n}.air')
        L[n] = probe(n, q, ['order=2', 'delta=0.5'])[0]
    X = {n: O.to_xyz(l, LAM) for n, l in L.items()}; ref = X['earth'][:, 1:2]
    def fit(idx, names): A = np.concatenate([L[n][:, idx] / X[n][:, 1:2] for n in names]); B = np.concatenate([X[n] / X[n][:, 1:2] for n in names]); return np.linalg.lstsq(A, B, rcond=None)[0]
    def err(idx, M, n): Z = L[n][:, idx] @ M; a, b = G.uv(Z), G.uv(X[n]); d = 1000 * np.hypot(*(a - b).T); y = 100 * (Z[:, 1] / X[n][:, 1] - 1); return f'{np.sqrt((d**2).mean()):4.1f} (worst {d.max():4.1f}), light {np.sqrt((y**2).mean()):4.1f} %'
    print('colour error x1000 in uv (3 is just seen), fitted on the two Earths')
    for n in (3, 4, 5, 6):
        best = min(itertools.combinations(range(NL_), n), key=lambda i: cost(i, L, X, fit)); M = fit(list(best), ['earth', 'earth_hazy']); print(f'  {n} bands at', ' '.join(f'{1000 * LAM[i]:.0f}' for i in best), 'nm:', '; '.join(f'{w} {err(list(best), M, w)}' for w in L), flush=True)
        if n == 4: print('    matrix XYZ <- bands', np.round(M.T, 2).tolist())
    i = [int(np.argmin(abs(LAM - x))) for x in (.44, .55, .68)]; M = fit(i, ['earth', 'earth_hazy']); print('  shader habit 440 550 680 nm, fitted matrix:', '; '.join(f'{w} {err(i, M, w)}' for w in L))
NL_ = 16
def cost(i, L, X, fit): i = list(i); M = fit(i, ['earth', 'earth_hazy']); return sum((((L[n][:, i] @ M - X[n]) / X[n][:, 1:2])**2).sum() for n in ('earth', 'earth_hazy'))
if __name__ == '__main__':
    for a in sys.argv[1:]:
        if a == 'worlds': [methods(w, [40., 5.], False) for w in ('mars', 'titan', 'hydrogen')]
        elif a == 'venus': methods('venus', [40.], False)
        else: globals()[a]()
