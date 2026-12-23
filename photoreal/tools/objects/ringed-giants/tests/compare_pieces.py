"""Hand-over from single pieces to the sheet: mean light of the same view drawn all as pieces and all as sheet, and as shown.
python3 tests/compare_pieces.py [ring ...]   (about 10 s a ring after the first)"""
import os, sys, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import nearby as N, scene as S, ringmodel as RM
HEIGHTS = (30., 100., 400., 1500., 6e3); WHERE = dict(A=128e6, B=107e6, C=83e6, CD=119.5e6)
def table(kind, sun=(24, 74), pitch=-55., heading=150., w=160, ss=3, quiet=False):
    s = RM.saturn(); P = N.dummy(); out = []; pl = None
    for alt in HEIGHTS:
        n = int(np.clip(400 / alt, 1, 5)); a = b = m = 0.          # low down one view holds few pieces: average several places
        for i in range(n):
            f = lambda near, far: N.shot(s, P, WHERE[kind], kind, 40., alt, heading, pitch, S.sun_at(*sun), w=w if n == 1 else 96, h=(w if n == 1 else 96) * 5 // 8, ss=ss, fov=40, near=near, far=far, place=pl, drift=(37. * i, 211. * i))
            L, c, v, pl = f(1e8, 2e8); a += L[..., 1].mean() / n; b += f(1e-3, 2e-3)[0][..., 1].mean() / n
            m += (f(800., 3000.)[0][..., 1].mean() if 250 < alt < 4e3 else L[..., 1].mean() if alt < 250 else b * n) / n
        out.append((alt, a, b, m))
        if not quiet: print(f'{kind:3s}{alt:8.0f} m  pieces {a:.4f}  sheet {b:.4f}  ratio {a / b:.3f}  as shown over sheet {m / b:.3f}', flush=True)
    return np.array(out)
if __name__ == '__main__':
    for k in sys.argv[1:] or ('A', 'B', 'C', 'CD'): table(k)
