"""Do the grains agree? Each kind drawn at the size it has on screen, once from the full body and once from the body its size asks for: cover, brightness, and what each costs.
python3 levels.py BINARY OUT.tsv"""
import subprocess, sys, numpy as np, os, re, json
B, out = sys.argv[1:3]; os.makedirs('out/lv', exist_ok=True); rows = ['kind\tpx\ttriangles\tstrands\tMB\tcover\tbrightness']
def draw(n, e, px, black):
    f = f'out/lv/{n}-{e:.4f}-{px}-{black}.raw'; w = max(24, int(px * 1.9)); q = subprocess.run([B, 'look', n, f, 'from=any', f'e={e}', f'w={w}', f'h={int(w * .8)}', f'spp={64 if px > 60 else 256}', 'wide=1.9'] + (['black=1'] if black else []), capture_output=True, text=True).stderr; t, r = map(int, re.search(r'(\d+) triangles, (\d+) rods', q).groups()); b = open(f, 'rb').read(); W, H = np.frombuffer(b[:8], '<u4'); return np.frombuffer(b[44:], '<f4').reshape(H, W, 4)[..., :3].astype(float), t, r
for n in ('bumblebee', 'peacock', 'rose-chafer', 'ant'):
    L = json.loads(re.sub('//.*', '', open(f'records/{n}.json').read()))['length']
    for px in (400, 120, 36, 10):
        e = L / px * .5; full = L / 900; a, _, _ = draw(n, full, px, 1); b, t, r = draw(n, e, px, 1); A, B2 = 1 - a / a.max(), 1 - b / b.max(); c, _, _ = draw(n, full, px, 0); d, _, _ = draw(n, e, px, 0); m = A[..., 0] > .5; rows.append(f'{n}\t{px}\t{t}\t{r}\t{(t * 12 + t * .5 * 16 + r * 16) / 1e6:.2f}\t{B2.mean() / A.mean():.3f}\t{d[m].mean() / c[m].mean():.3f}'); print(rows[-1], flush=True)
open(out, 'w').write('\n'.join(rows) + '\n')
