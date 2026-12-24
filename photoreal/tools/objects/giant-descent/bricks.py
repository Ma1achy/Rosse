"""How many 16-cubed bricks the engine's octree would hold for a view: a brick is as fine as 8 pixels of a 3024-wide screen (read-time detail does the rest),
is kept if it holds cloud and lies in the view with a 15 degree margin. Counted on the blocks of a loaded scene by probing 4 x 4 x 4 points a brick."""
import numpy as np
def count(s, x, y, z, yaw, pitch, fov, width=3024, px=8., c0=.1, levels=11):
    u = s.u; f = np.radians(fov / 2 + 15); ya, pi = np.radians([yaw, pitch]); d = np.array([np.cos(pi) * np.sin(ya), np.cos(pi) * np.cos(ya), np.sin(pi)]); per = px * 2 * np.tan(np.radians(fov / 2)) / width; out = []; E = np.array([x, y, z], float)
    for k in range(levels):
        c = c0 * 2**k; b = 16 * c; near, far = (0 if k == 0 else c / per), 2 * c / per; n = int(np.ceil(far / b)) + 1; tot = 0; full = 0; base = np.floor(E / b)
        kz0, kz1 = int(np.floor(s.zb / b)), int(np.ceil(s.zt / b)); ij = np.arange(-n, n + 1); I, J, K = np.meshgrid(ij + base[0], ij + base[1], np.arange(kz0, kz1 + 1), indexing='ij'); C = (np.stack([I, J, K], -1).reshape(-1, 3) + .5) * b; V = C - E; r = np.linalg.norm(V, axis=1); ok = (r + .87 * b > near) & (r - .87 * b < far) & (((V @ d) / np.maximum(r, 1e-9) > np.cos(min(f * 1.15, 3.1))) | (r < 1.5 * b)); C = C[ok]; tot = len(C)
        if tot > 1500: g = np.random.default_rng(0).choice(tot, 1500, replace=False)
        else: g = np.arange(tot)
        o = (np.arange(4) + .5) / 4 * b - b / 2
        for q in C[g]:
            l = next((i for i, bl in enumerate(s.blocks) if max(abs(q[0]), abs(q[1])) < .45 * bl[0] * bl[1] * u), len(s.blocks) - 1)
            full += any(s.probe(l, q[0] + a, q[1] + e, q[2] + o)[:, 16:].max() > 2e-4 for a in o for e in o)
        out.append((round(c, 2), tot, int(full * tot / max(len(g), 1))))
    return out
