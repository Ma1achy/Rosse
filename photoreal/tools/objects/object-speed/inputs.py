"""Inputs and truth pictures for the shared object march, made by the branches that own the looks. Nothing of theirs is copied here:
each branch is read at a pinned commit into .cache/src and run there.

    python inputs.py disc|hole|lit [W]     truth picture of a feeding disc by compact-look-2's own marcher, and its record
    python inputs.py jet SEED N            solve both sides of a young star's jet (jets-2), about ten minutes at N = 320
    python inputs.py jetvol                light it and keep the dense volume
    python inputs.py shell N               four remnant maps from the renderer's own shaders (variety), software WebGPU
"""
import base64, ctypes as ct, io, json, os, subprocess, sys, tarfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, '.cache'); ROOT = subprocess.run(['git', '-C', HERE, 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
PIN = {'compact-look-2': '167fa9f7c338', 'jets-2': 'abfe30a86e49', 'variety': '77936980e386'}


def branch(name):
    d = os.path.join(C, 'src', name)
    if not os.path.exists(d):
        t = subprocess.run(['git', '-C', ROOT, 'archive', PIN[name], 'photoreal'], capture_output=True, check=True).stdout; os.makedirs(d + '.tmp'); tarfile.open(fileobj=io.BytesIO(t)).extractall(d + '.tmp', filter='data'); os.rename(d + '.tmp', d)
    return os.path.join(d, 'photoreal')


def cam_dict(c): return dict(eye=[float(x) for x in c.eye], f=[float(x) for x in c.f], r=[float(x) for x in c.r], u=[float(x) for x in c.u], pix=float(c.pix), w=c.w, h=c.h)


def disc(kind, w=1600, spp=3):
    """The disc alone: no stream, splash, wind, companion or white dwarf, so that one kernel is checked at a time."""
    p = os.path.join(branch('compact-look-2'), 'tools/objects/compact-look'); os.chdir(p); sys.path.insert(0, p); os.environ['W'] = str(w); os.environ['SPP'] = str(spp); keep, sys.argv = sys.argv, ['x']
    import scenes2 as S, feed2 as F
    off = dict(spray=0., st_tau=0., wind=0., shutter=0.); tab = S.EYE; stops, wb = 3., 9500
    if kind == 'disc': s = S.nova(); cam = S.view(3.0, 66, -62, 38); wt = 9000
    elif kind == 'lit': s = S.hole(); cam = S.view(3.2, 66, -118, 36); wt, stops, wb = 17000, 1., 9000
    else:
        s = S.near_hole(); M = s.P.M; s.set(t=0., levels=3, hr=.07); r, inc, fov, wt, stops, tab, up = 46., 80, 50, 4.6e6, 2.0, S.XB, 0; a = np.radians(inc); wb = 0
        cam = S.Camera(np.array([-r * np.sin(a) * np.cos(.5), -r * np.sin(a) * np.sin(.5), r * np.cos(a)]) * M, (0, 0, 0), fov, w, w * 9 // 16)
    s.set(**off, rwd=0., xl1=1.); im = s.render(cam, spp, None, tab=tab); fl = S.flow_maps(s.seed); o = os.path.join(C, 'in'); os.makedirs(o, exist_ok=True); wl = F.light(tab, wt)[1]
    rec = dict(P={n: float(getattr(s.P, n)) for n in F.NAMES}, cam=cam_dict(cam), seed=s.seed, span=fl.span, lt=[S.LT0, S.LT1], white=float(wl), stops=stops, wb=[float(x) for x in F.light(tab, wb)] if wb else [1., 1., 1.], steps=list(s.steps))
    json.dump(rec, open('%s/%s.json' % (o, kind), 'w')); np.savez(o + '/' + kind, truth=im.astype(np.float32), Tr=s.Tr, tab=tab); np.save(o + '/flow', fl.maps); print(kind, 'steps a ray', s.steps, 'white', wl); sys.argv = keep


def jet(seed, n):
    p = os.path.join(branch('jets-2'), 'tools/objects/jets-2'); o = os.path.join(C, 'in'); os.makedirs(o, exist_ok=True)
    for side, f in ((0, 'a'), (1, 'b')): subprocess.run([sys.executable, 'run.py', 'YoungStar', str(seed), str(n), '%s/yso_%s.npz' % (o, f), 'side=%d' % side], cwd=p, check=True)


def jetvol():
    p = os.path.join(branch('jets-2'), 'tools/objects/jets-2'); sys.path.insert(0, p); import yso; o = os.path.join(C, 'in')
    v = yso.volume(yso.two_sides(yso.load(o + '/yso_a.npz'), yso.load(o + '/yso_b.npz'))); np.save(o + '/jet', v.astype(np.float16) if v.max() < 6e4 else v); print(v.shape, v.max((0, 1, 2)))


def shell(n):
    """Reads the finished map out of the variety branch's gallery page instead of a picture."""
    b = branch('variety'); s = open(b + '/tools/variety/gallery.mjs').read()
    s = s.replace("const st = [...await read(state, 48)];", "const st = [...await read(state, 48)]; { const c = await read(cells, 8 * width * (j.n + 8)), b = new Uint8Array(c.buffer); let q = ''; for (let i = 0; i < b.length; i += 32768) q += String.fromCharCode(...b.subarray(i, i + 32768)); window.dumped = { map: btoa(q), width, n: j.n, st, slope: j.mapSlope, light: j.light, kind: j.kind, R: j.radiusPc }; }")
    s = s.replace("for (let k = 0, m =", "for (let k = 0, m = await page.evaluate(() => window.count); k < m; k++) { await page.evaluate(k => window.draw(k, 64, 1.25).then(() => 0), k); fs.writeFileSync(`${out}shell${k}.json`, JSON.stringify(await page.evaluate(() => window.dumped))); }\nawait browser.close(); server.close(); process.exit(0);\nfor (let k = 0, m =", 1)
    open(b + '/tools/variety/dump.mjs', 'w').write(s); nm = b + '/node_modules'; os.path.exists(nm) or os.symlink(os.path.join(ROOT, 'photoreal/node_modules'), nm); o = os.path.join(C, 'in') + '/'
    g = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip(); subprocess.run(['node', 'tools/variety/dump.mjs', o, '64', json.dumps({'class': 'remnants', 'from': 0, 'count': 4, 'n': n, 'alone': True})], cwd=b, check=True, env={**os.environ, 'NODE_PATH': g})


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] in ('disc', 'hole', 'lit'): disc(a[0], *map(int, a[1:]))
    elif a[0] == 'jet': jet(int(a[1]), int(a[2]))
    elif a[0] == 'jetvol': jetvol()
    else: shell(int(a[1]))
