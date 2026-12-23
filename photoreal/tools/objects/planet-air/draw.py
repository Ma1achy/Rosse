"""Scenes. python3 draw.py ROUND SCALE [name ...] -> out/ROUND/name.{lin,png}. SCALE 1 = 1600 px wide."""
import os, subprocess, sys
import air, develop as D
HERE = os.path.dirname(os.path.abspath(__file__)); BIN = HERE + '/target/release/planet-air'
COAST = 'land=1 x=11500 y=-7500 z=60 fov=65 el=9 az=56 saz=38'       # sea to the right, headland range to the left
INLAND = 'land=1 x=2000 y=1500 alt=120 fov=60 el=6 az=172 saz=8'     # the range opposite the sun
CI, AC = '9500:0.35:14000:0.40:1:6:21', '5200:3:2600:0.33:0:1.5:12'
W = f'weather={HERE}/out/w20.map sheets=3500:1:0:0:0:1:0,10500:1:0:0:1:1:0'
S = {   # name: (record, view options, develop options)
 'noon': ('earth', f'{COAST} sun=55 saz=-50', dict(ev=-0.2)),
 'golden': ('earth', f'{COAST} sun=7 sheets={CI}', dict(ev=-0.3)),
 'sunset': ('earth', f'{COAST} sun=0.4 sheets={CI}', dict(ev=-.3)),
 'dusk2': ('earth', f'{COAST} sun=-2 sheets={CI}', {}),
 'dusk4': ('earth', f'{COAST} sun=-4 sheets={CI}', {}),
 'dusk6': ('earth', f'{COAST} sun=-6', dict(stars=1, ev=-.3)),
 'dusk10': ('earth', f'{COAST} sun=-10', dict(stars=1, ev=-.8)),
 'belt': ('earth', f'{INLAND} sun=-1.6', dict(ev=-0.5)),
 'alpenglow': ('earth', f'{INLAND} sun=1.2', dict(ev=-0.5)),
 'valley': ('earth', 'land=1 x=-9000 y=-3000 z=1300 fov=50 el=-3 az=-60 sun=7 saz=-25 fog=520 fogext=0.012', dict(ev=0.25)),
 'limb-day': ('earth', f'alt=410000 el=-21 fov=50 sun=38 saz=70 spin=50 lon=30 {W}', dict(ev=-0.35)),
 'limb-dusk': ('earth', 'alt=410000 el=-18.6 fov=14 sun=-21.5 saz=4 shafts=0', dict(ev=-2.2, stars=1)),
 'terminator': ('earth', f'alt=410000 el=-27 fov=70 sun=2 saz=118 spin=48 lon=100 {W}', dict(ev=-0.6)),
 'backlit': ('earth', 'z=30000000 el=-89.99 fov=34 sun=-86 shafts=0', dict(key=.9, stars=1)),
 'globe': ('earth', f'z=17000000 el=-89.99 fov=40 sun=35 saz=200 spin=62 lon=30 {W}', dict(ev=-0.2)),
 'mars-noon': ('mars', 'land=2 kind=1 height=2500 seed=8 rough=0.7 x=3000 y=2000 alt=40 fov=60 el=5 sun=50 saz=70', dict(wb=6000)),
 'mars-sunset': ('mars', 'land=2 kind=1 height=2500 seed=8 rough=0.7 x=3000 y=2000 alt=40 fov=40 el=6 sun=3', dict(wb=6000, ev=-1.6)),
 'mars-orbit': ('mars', 'alt=320000 el=-18 fov=45 sun=12 saz=50 kind=1', dict(wb=6000)),
 'titan-ground': ('titan', 'land=2 kind=1 height=2500 seed=8 rough=0.4 x=3000 y=2000 alt=30 fov=65 el=6 sun=35', dict(wb=6000)),
 'titan-orbit': ('titan', 'z=1500000 el=-46 fov=50 sun=5 saz=60 kind=1', dict(wb=6000, ev=-0.9)),
 'venus-ground': ('venus', 'land=2 kind=1 order=2 delta=0.5 height=2500 seed=8 rough=0.6 x=3000 y=2000 alt=30 fov=65 el=2 sun=50', dict(wb=6000)),
 'venus-above': ('venus', 'z=74000 el=-6 fov=60 sun=6 saz=25 kind=1 order=2 delta=0.5', dict(wb=6000, ev=-1.3)),
 'hydrogen': ('hydrogen', 'land=2 kind=1 height=2500 seed=8 rough=0.8 x=3000 y=2000 alt=200 fov=60 el=6 sun=10 saz=20', dict(wb=6000)),
 'hydrogen-orbit': ('hydrogen', 'z=1100000 el=-30 fov=50 sun=4 saz=50 kind=1', dict(wb=6000, ev=-0.7)),
 'red-dwarf': ('red_dwarf', 'land=1 x=11500 y=-7500 z=60 fov=65 el=9 az=56 saz=38 sun=16', dict(wb=5500)),
 'red-dwarf-adapted': ('red_dwarf', 'land=1 x=11500 y=-7500 z=60 fov=65 el=9 az=56 saz=38 sun=16', dict(wb=3000)),
 'smoke': ('smoke', 'land=1 x=2000 y=1500 alt=120 fov=60 el=6 az=172 saz=140 sun=14', dict(ev=-0.4)),
 'dust': ('dust', 'land=1 x=2000 y=1500 alt=120 fov=60 el=6 az=172 saz=140 sun=25', dict(ev=-0.5)),
 'comet': ('comet', 'z=26000 el=-86 az=20 fov=60 sun=-25 saz=20 kind=1 detail=0.12', dict(stars=1, ev=-1.2)),
 'halo': ('earth_clean', f'land=1 x=2000 y=1500 alt=120 fov=88 el=20 az=0 sun=20 saz=0 ice={HERE}/out/ice.ph plate={HERE}/out/plate-20.ph sheets=9000:0.55:60000:0.95:1:2:31', dict(ev=-.6)),
 'glory': ('earth', f'z=9500 fov=16 el=-30 az=180 sun=30 saz=0 drop={HERE}/out/droplet.ph sheets=2500:4:9000:0.95:0:1.2:5', dict(ev=-0.6)),
 'rainbow': ('earth', f'land=1 x=2000 y=1500 alt=120 fov=88 el=14 az=172 saz=-8 sun=14 rain={HERE}/out/rain.ph shower=-9000:3000:7000:0.00016:2400 shafts=1', dict(ev=-.2)),
 'flash': ('earth_clean', 'z=25 fov=1.5 el=0.18 sun=-0.52 mu=40 shafts=0', dict(key=1.45e-07)),
 'low-sun': ('earth', 'z=25 fov=3 el=0.75 sun=0.35 shafts=0', dict(key=1.34e-07)),
 'night': ('earth_clean', 'land=1 x=2000 y=1500 alt=120 fov=70 el=16 az=172 sun=-19', dict(stars=1, key=250.)),
 'volcanic': ('earth_volcanic', f'{COAST} sun=-4', {}),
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
    if sys.argv[1] == 'redo':       # develop kept light again: redo ROUND name ...
        for n in sys.argv[3:]: finish(f'{HERE}/out/{sys.argv[2]}/{n}', n, float(dict(o.split('=', 1) for o in S[n][1].split()).get('fov', 70)))
        sys.exit()
    rnd, sc = sys.argv[1], float(sys.argv[2]); names = [a for a in sys.argv[3:] if '=' not in a] or list(S); ex = ' '.join(a for a in sys.argv[3:] if '=' in a)
    for n in names: scene(rnd, n, sc, extra=ex)
