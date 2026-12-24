"""The pictures. python3 draw.py ROUND SCALE [name ...] [key=value ...] -> $W/pics/ROUND/name.{lin,png}. SCALE 1 = 1600 px wide."""
import os, subprocess, sys, film, develop as D
from shots import S
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.environ['W']; BIN = os.environ.get('EDGE', HERE + '/target/release/edge')
def one(rnd, name, scale, extra, redo=False):
    rec, opt, dev = S[name]; os.makedirs(f'{W}/pics/{rnd}', exist_ok=True); p = f'{W}/pics/{rnd}/{name}'; kv = dict(a.split('=', 1) for a in (opt + ' ' + extra).split())
    if not redo:
        r = subprocess.run([BIN, 'draw', f'{HERE}/shots/{rec}.rec', f'out={p}.lin', f'scale={scale}', *(f'{k}={v}' for k, v in kv.items())], capture_output=True, text=True); print(name, ' | '.join(r.stderr.strip().split('\n')[-2:]), flush=True)
        if r.returncode: print(r.stderr[-1500:]); return
    D.save(film.picture(D.load(p + '.lin'), film.key(p + '.lin'), fov=float(kv.get('fov', 60)), **dev), p + '.png')
if __name__ == '__main__':
    a = sys.argv[1:]; redo = a[0] == 'redo'; a = a[redo:]; names = [n for n in a[2:] if '=' not in n] or list(S); ex = ' '.join(x for x in a[2:] if '=' in x)
    for n in names:
        for m in ([k for k in S if k.startswith(n[:-1])] if n.endswith('*') else [n]): one(a[0], m, float(a[1]), ex, redo)
