"""Rays through the renderer's own march (replay/, built from dust-volume-march.wgsl), and the dense sets the study uses. PS_DATA holds everything."""
import numpy as np, json, os, subprocess, glob, tempfile, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.environ.get('PS_DATA', H + '/out'); SC = D + '/scene'; W, HH = 1280, 800
def texts():
    for f in glob.glob(SC + '/*.meta.json'):
        m = json.load(open(f)); open(f[:-10] + '.txt', 'w').write(''.join(f"{n} {x['format']} {len(x['dims'])} " + ' '.join(' '.join(map(str, q)) for q in x['dims']) + '\n' for n, x in m['tex'].items()))
def rays(view, X, Y, p, **o):
    """light of rays at screen places X, Y with step phase p: (..., 5) dust depth, r, g, b, distance. Neighbours are sent together, as the shader's 16 x 2 groups are."""
    sh = np.shape(X); r = np.stack([np.ravel(X), np.ravel(Y), np.ravel(np.broadcast_to(p, sh))], -1).astype('f4'); q = np.lexsort((r[:, 0], r[:, 0] // 32, r[:, 1] // 4))
    with tempfile.TemporaryDirectory(dir=D) as d:
        r[q].tofile(d + '/i'); e = subprocess.run([H + '/replay/build/rays', SC, view, '0', str(W), str(HH), d + '/i', d + '/o', *[f'{k}={v}' for k, v in o.items()]], check=True, capture_output=True, text=True).stderr; a = np.fromfile(d + '/o', 'f4').reshape(-1, 5)
    print(e.strip()[-150:], file=sys.stderr, flush=True); z = np.empty_like(a); z[q] = a; return z.reshape(*sh, 5)
WIN = dict(sun=(300, 180), edge=(380, 250), disc=(560, 330), face=(380, 250))   # corner of the window in the 1280 x 800 frame
N = (240, 384); MAR = 48                                                        # window, and a margin the wide spreads look into
KINDS = dict(true=dict(fp=.5, x=.03, y=1 / 16), march=dict(fp=2, x=.12, y=1), quarter=dict(fp=2, x=.12, y=.25), blurred=dict(fp=4, x=.12, y=1), blurquarter=dict(fp=4, x=.12, y=.25))
def dense(view, kind):
    """a ray every half pixel, step phase at random: (rows, cols, 5), first ray at window corner - margin + .25 px"""
    f = f'{D}/dense/{view}-{kind}.npy'
    if not os.path.exists(f):
        os.makedirs(D + '/dense', exist_ok=True); x0, y0 = WIN[view]; h, w = [2 * (n + 2 * MAR) for n in N]; y, x = np.mgrid[:h, :w]; a = rays(view, x0 - MAR + .25 + .5 * x, y0 - MAR + .25 + .5 * y, np.random.default_rng(1).random((h, w)), **KINDS[kind]); np.save(f, a)
    return np.load(f)
if __name__ == '__main__':
    texts()
    for v in sys.argv[2:]: a = dense(v, sys.argv[1]); print(v, sys.argv[1], a.shape, a.mean((0, 1)))
