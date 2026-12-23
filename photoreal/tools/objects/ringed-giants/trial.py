"""Quick check of the scene with a plain globe, before the weather is baked."""
import sys, time, numpy as np, scene as S, ringmodel as RM, develop as DV, globe as GL, columns as C
ny = 256; M = np.zeros((ny + 2, 2 * ny + 2, 4), np.float32); u = np.sin(np.linspace(-np.pi / 2, np.pi / 2, GL.NU)); TB = np.ones((15, 2, 2, GL.NV, GL.NU, 3), np.float32) * np.array([.42, .42, .28], np.float32)
def go(name, sysm, out, **k):
    v = S.View(ss=2, w=1200, h=750, **k); t = time.time(); im, cov = S.render(v, M, TB, sysm, .098, 1e-3, moons=[S.Moon((2.9, .4, 0.), .02, (.6, .7, .8, .85))]); print(name, 'render', time.time() - t, im.max(), flush=True); DV.save(out, DV.picture(im, cov, v, 9.58, 1.6)[0])
if __name__ == '__main__':
    o = sys.argv[1]; t = time.time(); s = RM.saturn(); print('model', time.time() - t)
    go('lit', s, o + '/t-lit.png', eye=S.sun_at(20, 25) * 14, look=(0, 0, 0), fov=21, sun=S.sun_at(24, 70), theta=S.RS / 9.58)
    go('unlit', s, o + '/t-unlit.png', eye=S.sun_at(-18, 25) * 14, look=(0, 0, 0), fov=21, sun=S.sun_at(14, 80), theta=S.RS / 9.58)
    go('young', RM.young(), o + '/t-young.png', eye=S.sun_at(30, 25) * 14, look=(0, 0, 0), fov=26, sun=S.sun_at(24, 60), theta=S.RS / 9.58)
