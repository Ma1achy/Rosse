"""Small reference set for the engine's test suite, from truth.py only. Writes reference/lens.json and four pictures."""
import json, math, os
import numpy as np
from PIL import Image
import skies as S, truth as T

r8 = lambda v: [round(float(x), 9) for x in np.ravel(v)]


def rays():
    out = []; rng = np.random.default_rng(12)
    for a, Q in ((0., 0.), (.5, 0.), (.9, 0.), (.998, 0.), (0., .9)):
        for r, th in ((1000., 1.5), (30., 1.2), (6., .5), (3.01, 1.5), (2.1, 1.5)):
            n = np.array([math.sin(th), 0, math.cos(th)]); F = S.basis(-n)
            for k in range(4):
                b = (6.5, 9., 20., 60.)[k]; ps = math.asin(min(b / r, .95)) if r > 20 else (2.0, 2.6, 2.9, 3.1)[k]; az = rng.uniform(0, 6.28); d = math.cos(ps) * F[0] + math.sin(ps) * (math.cos(az) * F[1] + math.sin(az) * F[2]); st, D, w = T.sky(r, th, d[None], a, Q)
                out.append(dict(spin=a, charge=Q, r=r, theta=th, view=r8(d), captured=bool(st[0]), sky=r8(D[0]) if st[0] == 0 else None, blueshift=round(float(w[0]), 9)))
    return out


def edges():
    out = []
    for a, Q in ((0., 0.), (.9, 0.), (.998, 0.), (0., .9)):
        for r, th in ((100., 1.5), (6., .5)):
            K = T.shadow_edge(r, th, a, Q, 4000) @ T.frame(th); out.append(dict(spin=a, charge=Q, r=r, theta=th, edge=[r8(v) for v in K[::len(K) // 8][:8]]))
    return out


def main():
    os.makedirs('reference', exist_ok=True)
    c, H, lam, w = T.planes(50., math.radians(75), np.array([[-math.sin(math.radians(75)), y, -math.cos(math.radians(75)) + z] / np.linalg.norm([math.sin(math.radians(75)), y, -math.cos(math.radians(75)) + z]) for y in (-.2, .05, .25) for z in (-.1, .12, .2)]), .9)
    dirs = [[-math.sin(math.radians(75)), y, -math.cos(math.radians(75)) + z] for y in (-.2, .05, .25) for z in (-.1, .12, .2)]
    json.dump(dict(units='GM/c^2, radians. Spin along +z, camera at phi = 0 at rest among zero-angular-momentum observers. r is areal (Boyer-Lindquist). view: Cartesian unit vector looked along. sky: Cartesian unit vector to the far source. blueshift: local over far frequency.',
                   tolerance=dict(sky_error_over_local_stretch_px=.1, edge_px=.1, pixel_rad=S.PIX), rays=rays(), shadow_edges=edges(),
                   rings=[dict(r=r, source_r=s, order_1_2_3=r8(T.ring_angles(r, s))) for r, s in ((30., 1e9), (100., 1e9), (1000., 1e9), (1000., 2000.))],
                   disc=dict(spin=.9, r=50., theta=math.radians(75), views=[r8(np.array(d) / np.linalg.norm(d)) for d in dirs], crossings=[[r8(H[i, k]) for k in range(min(c[i], 2))] for i in range(len(dirs))])), open('reference/lens.json', 'w'), indent=0)
    for nm, fn, r, a, th in (('grid-r30', S.grid, 30., 0., 90.), ('grid-spin-r10', S.grid, 10., .998, 90.), ('quarters-r30', S.quarters, 30., 0., 90.), ('rings-r30', S.rings, 30., 0., 90.)):
        t = math.radians(th); n = np.array([math.sin(t), 0, math.cos(t)]); B = S.basis(-n); d = S.view(B, 80 if r == 30 else 115, 320, 200, 4); st, D, _ = T.sky(r, t, d, a); Image.fromarray((np.clip(S.paint(fn, D, st, B, 4), 0, 1) * 255 + .5).astype(np.uint8)).save('reference/%s.png' % nm)


if __name__ == '__main__': main()
