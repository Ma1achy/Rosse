"""Scenes. python3 draw.py ROUND SCALE [name ...] -> out/ROUND/name.{lin,png}. SCALE 1 = 1600 px wide."""
import os, subprocess, sys
import air, develop as D
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = HERE + '/target/release/planet-air'
COAST = 'land=1 x=11500 y=-7500 z=60 fov=65 el=9 az=38 saz=22'       # sea to the right, headland range to the left
INLAND = 'land=1 x=2000 y=1500 alt=120 fov=60 el=6 az=172 saz=8'     # the range opposite the sun
CI, AC = '9500:0.5:16000:0.5:1:5:11', '5200:3:2600:0.33:0:1.5:12'
S = {   # name: (record, view options, develop options)
 'noon': ('earth', f'{COAST} sun=55 saz=-60', {}),
 'golden': ('earth', f'{COAST} sun=7 sheets={CI}', {}),
 'sunset': ('earth', f'{COAST} sun=0.4 sheets={CI}', dict(ev=-.3)),
 'dusk2': ('earth', f'{COAST} sun=-2 sheets={CI}', {}),
 'dusk4': ('earth', f'{COAST} sun=-4 sheets={CI}', {}),
 'dusk6': ('earth', f'{COAST} sun=-6', dict(stars=1, ev=-.3)),
 'dusk10': ('earth', f'{COAST} sun=-10', dict(stars=1, ev=-.8)),
 'belt': ('earth', f'{INLAND} sun=-1.6', dict(ev=-.2)),
 'alpenglow': ('earth', f'{INLAND} sun=1.2', dict(ev=-.2)),
 'valley': ('earth_hazy', 'land=1 x=-9000 y=-3000 z=1500 fov=55 el=-3 az=35 sun=7 saz=30 fog=330 fogext=0.006', {}),
 'limb-day': ('earth', 'alt=410000 el=-15 fov=50 sun=38 saz=70 sheets=6000:3:400000:0.4:0:1.5:3', {}),
 'limb-dusk': ('earth', 'alt=410000 el=-18.4 fov=22 sun=-20.5 saz=6 shafts=0', {}),
 'terminator': ('earth', 'alt=410000 el=-24 fov=60 sun=2 saz=80 sheets=6000:3:400000:0.4:0:1.5:3', {}),
 'backlit': ('earth', 'z=30000000 el=-89.99 fov=26 sun=-83 shafts=0', {}),
 'mars-sunset': ('mars', 'land=2 height=2500 seed=8 kind=1 rough=0.7 x=3000 y=2000 alt=60 fov=50 el=7 sun=5', dict(wb=6500)),
}
def scene(rnd, name, scale=1., ss=2, extra=''):
    rec, v, d = S[name]; os.makedirs(f'{HERE}/out/{rnd}', exist_ok=True); a = f'{HERE}/out/{rec}.air'
    if not os.path.exists(a) or os.path.getmtime(a) < os.path.getmtime(HERE + '/air.py'): air.export(air.RECORDS[rec](), a)
    w, h = int(1600 * scale), int(900 * scale); p = f'{HERE}/out/{rnd}/{name}'; opt = dict(o.split('=', 1) for o in f'w={w} h={h} ss={ss} {v} {extra}'.split())
    r = subprocess.run([BIN, 'view', f'air={a}', f'out={p}.lin', *(f'{k}={x}' for k, x in opt.items())], capture_output=True, text=True); print(name, r.stderr.strip().replace('\n', ' | '), flush=True); finish(p, name, float(opt['fov']))
def finish(p, name, fov): d = dict(S[name][2]); d['star'] = d.pop('stars', 0); D.save(D.develop(D.load(p + '.lin'), fov=fov, **d), p + '.png')
def sheet(rnd, names, path, cols=3, w=640):
    from PIL import Image
    im = [Image.open(f'{HERE}/out/{rnd}/{n}.png').convert('RGB') for n in names]; h = w * 9 // 16; o = Image.new('RGB', (cols * w, -(-len(im) // cols) * h))
    for i, m in enumerate(im): o.paste(m.resize((w, h), Image.LANCZOS), (i % cols * w, i // cols * h))
    o.save(path)
if __name__ == '__main__':
    rnd, sc = sys.argv[1], float(sys.argv[2]); names = [a for a in sys.argv[3:] if '=' not in a] or list(S); ex = ' '.join(a for a in sys.argv[3:] if '=' in a)
    for n in names: scene(rnd, n, sc, extra=ex)
