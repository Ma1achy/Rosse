"""Makes the three jobs, runs them, holds the atom against the reference and writes a sheet. check.py <out> [w h]"""
import base64, json, math, os, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import dense, label, matter
from quartz import ink
from scope import u01
b64 = lambda a: base64.b64encode(np.asarray(a).tobytes() if not isinstance(a, bytes) else a).decode()
def curves(kind):
    if kind == 'line': lo, hi = math.log(3e-5), math.log(5.5); q = np.exp(np.linspace(lo, hi, 64)); return np.concatenate([np.log(np.maximum(dense.line(e, q), 1e-20)) for e in matter.EL]).astype('f4'), lo, hi
    J = json.load(open(dense.HERE + '/atoms.json')); r = np.array(J['r']); lo, hi = math.log(.01), math.log(.01) + 6.10926; q = np.exp(np.linspace(lo, hi, 64)); return np.concatenate([np.interp(np.log(q), np.log(r), np.log(np.maximum(J[e]['n'], 1e-20))) for e in matter.EL]).astype('f4'), lo, hi
def main(out, W=640, H=480):
    os.makedirs(out, exist_ok=True); jobs = []; g = lambda n: math.ceil(n / 8); C, lo, hi = curves('line')
    E, P = matter.fill(matter.quartz(), [-9, -8, -7], [9, 8, 0]); a = np.zeros(len(E), dtype=[('p', '3f4'), ('e', 'u4')]); a['p'] = P; a['e'] = E; f = 9.; jobs.append(dict(name='atom', file='atom.wgsl', passes=[['main', g(W), g(H)]], buffers={0: b64(struct.pack('<4I8f', W, H, len(E), 11, f, 26., .10, 1, lo, hi, 0, 0)), 1: b64(a), 2: b64(C), 3: W * H * 4}, read=[3, W * H * 4]))
    A, base = matter.halite(); L, l0, l1 = curves('point'); inv = np.linalg.inv(A).T; at = np.array([list(p @ A) + [matter.IX[e]] for e, p in base], 'f4'); n = 40; v4 = lambda v: list(v) + [0.]; ti = math.radians(40); az = .5; fx, rx = np.array([math.sin(az), math.cos(az), 0]), np.array([math.cos(az), -math.sin(az), 0]); ah = fx * math.sin(ti) + [0, 0, -math.cos(ti)]; up = fx * math.cos(ti) + [0, 0, math.sin(ti)]; u = struct.pack('<4I2f2I', W, H, len(base), n, 58., math.log(.33), 300, 1) + np.array(sum([v4(v) for v in (*A, *inv, [0, 0, 24.], rx, up, ah)], []), 'f4').tobytes()
    jobs.append(dict(name='lattice', file='lattice.wgsl', passes=[['bake', 10, 10, 10], ['main', g(W), g(H)]], uses={'bake': [0, 1, 2, 4], 'main': [0, 3, 4]}, buffers={0: b64(u), 1: b64(at), 2: b64(L), 3: W * H * 4, 4: n ** 3 * 4}, read=[3, W * H * 4]))
    R = []; f = 420.; seat = [(-85, 45, .5, 150, 0, 3), (95, -40, 2.7, 130, 0, 4), (40, 85, 0, 62, 0, 2), (-120, -95, 0, 48, 9, 2)]
    for x, y, t, L_, z, k in seat: R.append([x, y, t, L_, z, k, len(R) + 1, .3])
    for i in range(46): R.append([(u01(3, i, 1) - .5) * f, (u01(3, i, 2) - .5) * f * .75, 6.28 * u01(3, i, 3), 7 + 6 * u01(3, i, 4), (u01(3, i, 5) - .5) * 60, 1, i, u01(3, i, 6)])
    for i in range(170): R.append([(u01(4, i, 1) - .5) * f, (u01(4, i, 2) - .5) * f * .75, 6.28 * u01(4, i, 3), 2 + 2 * u01(4, i, 4), (u01(4, i, 5) - .5) * 60, 0, i, 0])
    jobs.append(dict(name='pond', file='pond.wgsl', passes=[['main', g(W), g(H)]], buffers={0: b64(struct.pack('<4I4f', W, H, len(R), 0, f, 0, .65, 0)), 1: b64(np.array(R, 'f4')), 3: W * H * 12}, read=[3, W * H * 12]))
    json.dump(jobs, open(out + '/jobs.json', 'w')); r = subprocess.run(['node', os.path.join(HERE, 'run.cjs'), out + '/jobs.json', out], capture_output=True, text=True); print(r.stdout[-1500:], r.stderr[-800:]); os.remove(out + '/jobs.json')
    if r.returncode: return 1
    rd = lambda n: np.fromfile(f'{out}/{n}.f32', 'f4').astype(float); a = rd('atom').reshape(H, W); ref = dense.project(E, P, 9., W, H, eye=26, fade=.10); err = np.abs(a / ref - 1); print('atom against the reference: mean %.4f, 99th of 100 %.4f' % (err.mean(), np.percentile(err, 99)))
    l = rd('lattice').reshape(H, W); q = rd('pond').reshape(H, W, 3); t = np.log1p(a / 1.2); label.grid([label.label(ink(t, np.percentile(t, 99.7)), 9e-10, 'WGSL sketch: atoms', 'quartz, one curve read an atom'), label.label(np.clip(l / np.percentile(l, 99.5), 0, 1)[..., None] ** .7 * np.array([.98, .95, .88]), 62e-10, 'WGSL sketch: lattice, drawn', 'rock salt: chlorine large, sodium small; steps one sheet high'), label.label(q ** .85, 420e-6, 'WGSL sketch: pond, dark field', 'one record a creature')], 3).save(out + '/gpu.png'); return 0 if err.mean() < .02 else 1
if __name__ == '__main__': sys.exit(main(sys.argv[1], *[int(v) for v in sys.argv[2:4]]))
