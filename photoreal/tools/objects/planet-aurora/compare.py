"""Ways to draw one sky, checked against a dense march. usage: python compare.py outdir
radial(): straight field lines all meet at the magnetic zenith. So every view direction with one heading around that point reads the same straight line of the
footprint, only stretched: at log distance u, brightness(q) = sum F(u) P(u - q). One 1D convolution per heading draws the whole sky; a pixel is then one read.
Energy enters through a few products (singular value split of the height table)."""
import sys, time, numpy as np, render as R, scenes as C, develop as V
def split(tab, rank):
    """Height table [energy, height, 7] ~ sum a_k(energy) b_k(height, 7). Returns a, b and the rms error share."""
    E = tab.reshape(tab.shape[0], -1).astype(float); w = 1 / np.linalg.norm(E, axis=1, keepdims=True); U, S, Vt = np.linalg.svd(E * w, full_matrices=False); a = U[:, :rank] * S[:rank] / w; return a, Vt[:rank].reshape(rank, *tab.shape[1:]), float(np.sqrt((S[rank:]**2).sum() / (S**2).sum()))
def radial(P, at, na=2048, nr=1024, rank=8, r0=1.5, r1=1500.):
    """Table [heading, q, 7] for an observer on the ground at map point `at`. Thin light only."""
    lu = np.linspace(np.log(r0), np.log(r1), nr); du = lu[1] - lu[0]; th = np.arange(na) / na * 2*np.pi; r = np.exp(lu); X = at[0] + np.sin(th)[:, None] * r; Y = at[1] - R.H0 * P.tilt + np.cos(th)[:, None] * r; S = np.zeros((na, nr, 3))
    done = np.zeros((na, nr), bool)
    for x0, y0, dx, M in P.lv:
        fx, fy = (X - x0) / dx, (Y - y0) / dx; ok = ~done & (fx > 1) & (fy > 1) & (fx < M.shape[1] - 2) & (fy < M.shape[0] - 2); i, j = fx[ok].astype(int), fy[ok].astype(int); a, b = (fx[ok] - i)[:, None], (fy[ok] - j)[:, None]; S[ok] = (M[j, i, :3]*(1-a) + M[j, i+1, :3]*a)*(1-b) + (M[j+1, i, :3]*(1-a) + M[j+1, i+1, :3]*a)*b; done |= ok
    a, b, err = split(P.tab['arc'], rank); e = np.clip((S[..., 1] / np.maximum(S[..., 0], 1e-6) + 1) * 4, 0, 23.999); i = e.astype(int); f = (e - i)[..., None]; A = (a[i]*(1-f) + a[i+1]*f) * S[..., :1]; hs = R.hgrid()
    lh = np.arange(np.log(79.), np.log(600.), du); H = np.exp(lh); K = [np.stack([np.interp(H, hs, b[k][:, c]) for c in range(7)], -1) * H[:, None] * du for k in range(rank)] + [np.stack([np.interp(H, hs, P.tab['ray'][5][:, c]) for c in range(7)], -1) * H[:, None] * du]; A = np.concatenate([A, S[..., 2:3]], -1)
    n = nr + len(lh); FA = np.fft.rfft(A, 2*n, axis=1); out = 0
    for k in range(rank + 1): out = out + FA[..., k:k+1] * np.conj(np.fft.rfft(K[k], 2*n, axis=0))[None]
    G = np.fft.irfft(out, 2*n, axis=1); return dict(G=np.concatenate([G[:, -len(lh):], G[:, :nr]], 1).astype(np.float32), q0=lu[0] - lh[0] - len(lh) * du, du=du, tilt=P.tilt, err=err, taps=len(lh))
def look(T, D, Re=6371.):
    """Read the table for view directions. The planet's curve is put in at one height, 108 km: wrong by tens of percent below about 12 degrees."""
    dz = np.maximum(D[:, 2], 1e-3); h = 108.; s = -Re*dz + np.sqrt((Re*dz)**2 + 2*Re*h + h*h); z = Re + s*dz; c = np.hypot(D[:, 0], D[:, 1]); g = Re * np.arctan2(s*c, z); vx, vy = D[:, 0] / np.maximum(c, 1e-9) * g / h, D[:, 1] / np.maximum(c, 1e-9) * g / h + T['tilt']; slope = 1 / np.sqrt(np.maximum(1 - (Re * c / (Re + h))**2, 1e-6))
    q = (np.log(np.maximum(np.hypot(vx, vy), 1e-4)) - T['q0']) / T['du']; G = T['G']; na, nq = G.shape[:2]; a = (np.arctan2(vx, vy) / (2*np.pi) % 1) * na; q = np.clip(q, 0, nq - 1.001); i, j = a.astype(int) % na, q.astype(int); f, e = (a - np.floor(a))[:, None], (q - j)[:, None]; i1 = (i + 1) % na
    return ((G[i, j]*(1-f) + G[i1, j]*f)*(1-e) + (G[i, j+1]*(1-f) + G[i1, j+1]*f)*e) * slope[:, None]
def thin(P):
    """The same patch without its smooth light, so only the hard part is compared."""
    import copy
    Q = copy.copy(P); Q.sm = [*P.sm[:3], P.sm[3] * 0]; Q.tab = {**P.tab, 'glow': P.tab['glow'] * 0}; return Q
if __name__ == '__main__':
    o = sys.argv[1]; P = thin(C.world(2, 4, near=.25, size=1100, expose=.2)); w, h = 640, 360; at = (0, -128); D, _ = R.camera(w, h, 100, 10, 40); d = D.reshape(-1, 3); org = np.array([0, at[1], -at[1]**2 / 12742.]); S0 = P.skip; b = -at[1] / 6371.; M = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); up = d[:, 2] > .02; res = {}
    ways = dict(dense=(dict(pixel=1e-9, step=.35), True), march=(dict(pixel=2.6e-3, step=.7), False), cheap=(dict(pixel=2.6e-3, step=1.8), False))
    for k, (a, full) in ways.items():
        P.skip = [np.zeros_like(q) for q in S0] if full else S0; t = time.time(); I, n = R.sky(P, org, d @ M.T, counts=True, **a); res[k] = I; print(f'{k:7s} map reads a pixel: mean {n[up].mean():.0f}, worst {n.max():.0f}; {time.time() - t:.1f} s here')
    t = time.time(); T = radial(P, at); print(f'radial  table 2048 x {T["G"].shape[1]}, {T["taps"]} taps full, energy split error {T["err"]:.3f}; {time.time() - t:.1f} s here'); res['radial'] = look(T, d); el = np.degrees(np.arcsin(d[:, 2])); ref = res['dense'][:, 5]
    for k in ('march', 'cheap', 'radial'):
        for lo, hi in ((3, 12), (12, 30), (30, 90)): m = (el > lo) & (el < hi) & up; e = res[k][m, 5] - ref[m]; print(f'{k:7s} {lo}-{hi} deg: total {res[k][m, 5].sum() / ref[m].sum() - 1:+.3f}, rms error / mean {np.sqrt((e**2).mean()) / ref[m].mean():.3f}')
    f = lambda I: I * up[:, None]; pic = lambda I: V.camera(f(I).reshape(h, w, 7), 50, share=1e-6); dif = lambda k: np.clip(128 + 30 * (V.camera(f(res[k]).reshape(h, w, 7), 50, share=1e-6).astype(float) - pic(res['dense'])), 0, 255).astype(np.uint8)
    V.save(f'{o}/methods.png', np.vstack([np.hstack([pic(res['dense']), pic(res['march'])]), np.hstack([pic(res['radial']), pic(res['cheap'])]), np.hstack([dif('march'), dif('radial')])]))
