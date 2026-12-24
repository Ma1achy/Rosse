"""Do the levels agree? python3 levels.py WORKDIR ANIMALS DRAW FLOOR.scene FLAT.ground FLAT.view
Draws one animal at one place with growing error allowed (e = 1, 3, 10), and sums the light it takes from or gives to the empty picture, body and shadow apart."""
import subprocess, sys, numpy as np
W, A, D, S, G, V = sys.argv[1:7]
def raw(p):
    b = open(p, 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[44:], '<f4').reshape(h, w, 4)
out = {}
for who in ['doe', 'ox']:
    open(f'{W}/lv.txt', 'w').write(f'{who} look 0 6 20 4\n'); base = None
    for e in [0, 1, 3, 10]:
        n = f'{W}/lv{e}'; subprocess.run([A, 'cast', G, V, f'{W}/lv.txt', n + '.ani', 'size=420', 'near=34', 'rise=3', 'aim=0.5', 'fov=5', f'e={max(e, 1)}'], check=True, capture_output=True)
        open(n + '.view', 'w').write('size 420 300\nfov 5\nspp 24\nbounces 4\nclean 0\ncloud 0\nsun 250 40\nseed 3\n' + open(n + '.ani.aim').read()); subprocess.run([D, S, n + '.view', n + '.raw'] + ([n + '.ani'] if e else []), check=True, capture_output=True); a = raw(n + '.raw')
        if e == 0: base = a; continue
        d = a[..., :3] - base[..., :3]; body = np.abs(a[..., 3] / base[..., 3] - 1) > 0.002; t = d.sum((0, 1)); print(who, 'e', e, 'pixels of body', int(body.sum()), 'mean light of body', np.round(a[body][:, :3].mean(0), 3), 'light taken from the picture', np.round(t, 1)); out[who, e] = (body.sum(), t.sum(), a[body][:, :3].mean())
    for e in (3, 10): r = out[who, e]; o = out[who, 1]; print(who, f'e {e} against 1: cover {r[0] / o[0]:.3f}, brightness {r[2] / o[2]:.3f}, total {r[1] / o[1]:.3f}')
