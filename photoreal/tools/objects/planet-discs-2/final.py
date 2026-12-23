"""Final sheets. python final.py bands|kinds|gap|seeds|approach|speed ... Each builds its scenes once."""
import sys; from sheets import *; import scenes, sand
W, H = 1600, 1000


def pic(s, name, c, um=EAGLE, dist=None, text='', sub='', passes=2, detail=0, q=1.0, **k):
    o = k.pop('occult', scenes.OCC); a = s.image(c, um, passes=passes, detail=detail, q=q)
    return finish(name, a, s.points, c, occult=o, text=text, sub=sub, dist=dist, **k)


def bands():
    s = scenes.main(glow=[scenes.JET, scenes.WIND]); cols = []
    for inc in (8, 50, 87.5):
        c = Camera.orbit(20000, inc, 20, 480, w=W, h=H); row = []
        row.append(pic(s, f'visible-{inc}', c, EAGLE, 20000, f'visible, {inc} degrees', '0.66 / 0.55 / 0.45 um, star dimmed 50 times', occult=0.02)); row[-1].save(f'out/visible-{inc}.png')
        row.append(pic(s, f'nir-{inc}', c, NIR, 20000, f'near infrared, {inc} degrees', '2.2 / 1.65 / 1.22 um, star dimmed 200 times', occult=0.005, wb=(1.35, 1.0, 0.8))); row[-1].save(f'out/nir-{inc}.png')
        row.append(pic(s, f'mir-{inc}', c, MIR, 20000, f'middle infrared, {inc} degrees', '21 / 12.8 / 7.7 um, each band balanced, star dimmed 200 times', occult=0.005, wb='auto', sat=1.0)); row[-1].save(f'out/mir-{inc}.png')
        T = sand.view(s, c, beam_au=3.0, dist=20000); hi = {8: 11, 50: 11, 87.5: 7}[inc]
        row.append(label(Image.fromarray((sand.heat(T, hi) * 255).astype('u1')), f'1.25 mm, {inc} degrees', f'false colour: 0 to {hi} K, 3 au beam', c, 20000)); row[-1].save(f'out/mm-{inc}.png')
        cols.append(row)
    save(tile([r[b] for b in range(4) for r in cols], 3), 'bands.png')


def mm():
    """Only the millimetre row again (needs no grid), and the sheet of all bands rebuilt from the single pictures."""
    s = scenes.main(shape=(60, 24, 32), octaves=1)
    for inc, hi in ((8, 11), (50, 11), (87.5, 7)):
        c = Camera.orbit(20000, inc, 20, 480, w=W, h=H); T = sand.view(s, c, beam_au=3.0, dist=20000, ss=3)
        label(Image.fromarray((sand.heat(T, hi) * 255).astype('u1')), f'1.25 mm, {inc} degrees', f'false colour: 0 to {hi} K, 3 au beam', c, 20000).save(f'out/mm-{inc}.png')
    save(tile([Image.open(f'out/{b}-{i}.png') for b in ('visible', 'nir', 'mir', 'mm') for i in (8, 50, 87.5)], 3), 'bands.png')


def gap(w=W, shape=None, passes=3, detail=3):
    """Two close views: a planet in a gap it has cleared, with the lit wall behind; and low over the surface toward the star."""
    k = dict(shape=shape) if shape else {}; h = w * 5 // 8
    s = scenes.broken(params=dict(tiltin=0.06, cloud=3e-11, turb=0.42, corr=0.4), **k); p = np.array(s.planets[0]['pos']); a = math.atan2(p[1], p[0]); e = lambda r, da, z: np.array([r * math.cos(a + da), r * math.sin(a + da), z])
    c = Camera(e(68, 0.17, 10), e(38, -0.03, 4), fov=64, w=w, h=h); pic(s, 'gap-edge', c, detail=detail, passes=passes, q=0.7, gain=1.5, text='a young planet with its own disc, in the gap it cleared; the inner disc and star beyond', occult=0.02).save('out/gap-edge.png')
    c = Camera(e(26, -0.9, 15), e(60, 0.12, 2), fov=66, w=w, h=h); pic(s, 'gap-over', c, detail=detail, passes=passes, q=0.7, text='inside the gap, looking outward: the planet before the lit wall', occult=0.02).save('out/gap-over.png')
    s = scenes.main(params=dict(cloud=2e-11, wind=6e-4), **k)
    c = Camera((84, -20, 27), (0, 3, -1), fov=66, w=w, h=h); pic(s, 'over-surface', c, detail=detail, passes=passes, q=0.7, text='low over the surface, looking at the star', occult=0.02).save('out/over-surface.png')


def kind(k):
    s = getattr(scenes, k)()
    V_ = dict(young=[(66, 30, 5200), (72, 200, 1300), (84, 300, 2600)], heavy=[(25, 0, 460), (62, 60, 460)], broken=[(18, 0, 520), (52, 100, 520)])[k]
    for n, (inc, az, wd) in enumerate(V_):
        d = max(20000, 5 * wd); c = Camera.orbit(d, inc, az, wd, w=W, h=H); um = EAGLE
        pic(s, f'{k}-{n}', c, um, d, f'{k}, {inc} degrees').save(f'out/{k}-{n}.png')
        if n == 0 and k == 'young': pic(s, f'{k}-nir', c, JW, d, f'{k}, {inc} degrees', '4.4 / 3.0 / 2.0 um', wb='auto', sat=1.1).save(f'out/{k}-nir.png')
    if k != 'young':
        c = Camera.orbit(20000, V_[0][0], V_[0][1], 460, w=W, h=H); T = sand.view(s, c, beam_au=3.0, dist=20000); hi = float(np.percentile(T, 99.3)); label(Image.fromarray((sand.heat(T, hi) * 255).astype('u1')), f'{k}, 1.25 mm', f'false colour: 0 to {hi:.0f} K', c, 20000).save(f'out/{k}-mm.png')


def seeds(keys=range(1, 11)):
    for key in keys:
        if os.path.exists(f'out/seed-{key}.png'): continue
        s = scenes.seeded(0x9E3779B97F4A7C15 * key & 0xFFFFFFFFFFFFFFFF); y = s.kind == 'fed' or s.base['env'] > 0 if 'env' in s.base else False; wd = (9 if y else 4.6) * s.base['rd']; d = 40 * wd
        c = Camera.orbit(d, s.incl, 40 * key, wd, w=1000, h=625, roll=(key * 77) % 50 - 25); im = pic(s, f'seed-{key}', c, dist=d, text=f'seed {key}: {s.mass:.2f} Msun, {s.teff:.0f} K, flow {s.kind}, {s.incl:.0f} degrees', passes=2); im.save(f'out/seed-{key}.png')
    save(tile([Image.open(f'out/seed-{k}.png') for k in range(1, 11)], 2), 'seeds.png')


def approach():
    s = scenes.young(); ims = []
    for d, fv, t in ((60000, 14, 'far: 60,000 au'), (9000, 34, 'middle: 9,000 au'), (900, 48, 'near: 900 au')):
        i = math.radians(70); c = Camera((d * math.sin(i) * math.cos(.5), d * math.sin(i) * math.sin(.5), d * math.cos(i)), fov=fv, w=W, h=H); ims.append(pic(s, 'approach-' + t.split(':')[0], c, dist=d, text=t)); ims[-1].save(f'out/approach-{t.split(":")[0]}.png')


if __name__ == '__main__':
    for a in sys.argv[1:]: kind(a) if a in ('young', 'heavy', 'broken') else globals()[a]()
