"""Proof sheet: one scene with each effect left out in turn, all at the exposure of the whole one. proof.py SHEET.png DIR scene [size spp]
Under each: how far the picture moves without it (mean and 99th hundredth of the change, in shares of the screen's scale). A change under .3 % on both is called unseen."""
import sys, os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
import develop as D
HERE = os.path.dirname(os.path.abspath(__file__)); LIVING = {1: 'no shadows in the air', 2: 'no cloud shade on the land', 3: 'no mirrors in water', 4: 'no net of light under water', 5: 'no light thrown from water', 6: 'sky light that ignores what blocks it', 7: 'no light through leaves', 8: 'no bounced light', 9: 'no mist'}; PHOTO = dict(b='no shadows in the air', c='no cloud shade on the land', h='no air between', m='no mirrors in water', n='no net of light under water', w='dry stone')
ONLY = {'dawn-meadow': (1, 6, 7, 8, 9), 'river-dusk': (3, 6, 7, 8, 9), 'shore': (1, 2, 3, 8), 'storm-lake': 'bcmh', 'wet-valley': 'bcwh', 'wood-shafts': 'bh', 'gap-in-cloud': (1, 2, 6, 7, 8), 'moon-bog': (1, 3, 6, 7, 8, 9), 'clear-shallows': (3, 4, 5, 6, 8)}
def sheet(out, d, name, w=960, spp=12):
    os.makedirs(d, exist_ok=True); photo = os.path.exists(f'{HERE}/../photo-real') and isinstance(ONLY[name], str); h = w * 5 // 8; todo = [(None, 'everything')] + [(k, (PHOTO if photo else LIVING)[k]) for k in ONLY[name]]; pics = []; keep = {}
    for k, label in todo:
        t = f'{name}-{k or "all"}'; raw = f'{d}/{t}.' + ('f32' if photo else 'raw')
        if not os.path.exists(raw):
            if photo: subprocess.run([HERE + '/photo.sh', name, d, str(w), str(spp)], check=True, env={**os.environ, 'TAG': '-' + (k or 'all'), 'OFF': k or ''}, stdout=subprocess.DEVNULL)
            else: subprocess.run(['node', HERE + '/shot.ts', d, name, f'size={w}x{h}', f'spp={spp}', 'keep=1', f'as={t}', f'off={k or 0}'], check=True, stdout=subprocess.DEVNULL)
        a, m = D.load(raw); pics.append((label, a, m))
    line = subprocess.run(['node', '--input-type=module', '-e', f"const {{SHOTS}}=await import('{HERE}/shots.ts');const s=SHOTS['{name}'];console.log(Object.entries({{lens:s?.lens??0,...(s?.film??{{}})}}).map(([a,b])=>a+'='+b).join(' '))"], capture_output=True, text=True).stdout.split() if not photo else [l for l in open(HERE + '/photo.sh') if l.strip().startswith(name + ')')][0].split('film="')[1].split('"')[0].split()
    k = D.options(line); k['white'] = pics[0][2]['white']; f = D.Film(**k); base = D.develop(pics[0][1], f); g = D.develop.gain; items = [('everything', base)]; f2 = D.Film(**{**k, 'gain': g})
    for l, a, m in pics[1:]: items.append((l, D.develop(a, f2)))
    items.append(('no glare or halation in the lens', D.develop(pics[0][1], D.Film(**{**k, 'gain': g, 'glare': 0, 'halation': 0})))); items.append(('with the old shadow setting', D.develop(pics[0][1], D.Film(**{**k, 'gain': g, 'lift': .22}))))
    W, H = 800, 500; c = 3; r = -(-len(items) // c); S = Image.new('RGB', (c * (W + 8), r * (H + 44)), (18, 18, 18)); q = ImageDraw.Draw(S); F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); s = lambda x: np.asarray(Image.fromarray(x).resize((W // 2, H // 2), Image.BOX)).astype(float) @ D.LUM / 255
    for i, (l, p) in enumerate(items): e = np.abs(s(p) - s(base)); note = '' if i == 0 else f'   {e.mean():.1%} / {np.percentile(e, 99):.1%}' + ('  unseen' if e.mean() < .003 and np.percentile(e, 99) < .02 else ''); x, y = i % c * (W + 8), i // c * (H + 44); S.paste(Image.fromarray(p).resize((W, H), Image.LANCZOS), (x, y)); q.text((x + 8, y + H + 9), l + note, font=F, fill=(230, 230, 230)); print(name, '|', l, '|', note.strip())
    S.save(out)
if __name__ == '__main__': sheet(sys.argv[1], sys.argv[2], sys.argv[3], *[int(v) for v in sys.argv[4:6]])
