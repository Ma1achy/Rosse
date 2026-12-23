"""Worlds nobody has seen, inside published theory: python3 invented.py OUTDIR WIDTH wide wide-in young young-close"""
import sys, time, numpy as np, scene as S, ringmodel as RM, views as VW
from scene import Moon, View, sun_at
def ember(T, au_, star=1.):
    """Own light of a globe at T kelvin against a white surface in its star's light (star: its brightness at 1 au over the Sun's). XYZ. Molecules take out much of the visible: tenth (OURS)."""
    from globe import LAM, SUN, WY; from optics import to_xyz
    B = 1.191e8 / LAM**5 / np.expm1(14388 / (LAM * T)); return .1 * np.pi * to_xyz(B, LAM) / WY * au_**2 / star
W = {
 # a young giant 5 au out, still glowing from its birth; rings to 0.6 au
 'wide': dict(sys='wide', eye=np.array([2350., -900., 620.]), look=(-100, 0, 190), fov=56, sun=sun_at(6.5, 150), au=5., ev=5., star=(.55, .82, 1.1, 1.3), scatter=.004, flat=.05, warm=1400., gain=(1.02, .92, .70), moons=[Moon((855 * np.cos(.62), 855 * np.sin(.62), 0.), 1.6, (.3, .32, .34, .35), 5)], roll=-7),
 'wide-in': dict(sys='wide', eye=np.array([9.5, -4.2, 1.9]), look=(-1.5, 3.4, -.55), fov=66, sun=sun_at(17, 128), au=5., ev=3.4, flat=.05, warm=1400., gain=(1.02, .92, .70), moons=[Moon((-19.3, 11.9, 0.), .13, (.5, .52, .54, .55), 5)]),
 'young': dict(sys='young', eye=sun_at(27, 28) * 13.5, look=(0, 0, -.08), fov=28, sun=sun_at(25, 78), au=9.58, ev=1.7, flat=.09796, gain=(1.0, 1.02, .98), moons=[Moon((2.05 * np.cos(-.62), 2.05 * np.sin(-.62), 0.), .0045, VW.ICY, 5)], roll=-9),
 'young-close': dict(sys='young', eye=np.array([2.75, .75, .34]), look=(1.55, 1.75, -.02), fov=44, sun=sun_at(17, 62), au=9.58, ev=2.1, flat=.09796, gain=(1.0, 1.02, .98), moons=[Moon((2.02 * np.cos(.62), 2.02 * np.sin(.62), 0.), .0055, VW.ICY, 5)], roll=5),
}
def go(name, out, w):
    v = W[name]; t = time.time(); M, TB = VW.planet('saturn'); h = w * 5 // 8 // 2 * 2; c = View(eye=v['eye'], look=v['look'], fov=v['fov'], sun=v['sun'], theta=S.RS / v['au'], w=w, h=h, ss=3, roll=np.radians(v.get('roll', 0)))
    L, cov = S.render(c, M, TB, getattr(RM, v['sys'])(), v['flat'], 1e-3, moons=v['moons'], gain=v['gain'], warm=ember(v['warm'], v['au']) if 'warm' in v else (0, 0, 0)); VW.finish(name, out, L, cov, c, v['au'], v['ev'], v.get('scatter', .012), star=v.get('star')); print(name, f'{time.time() - t:.0f} s', flush=True)
if __name__ == '__main__':
    for n in sys.argv[3:]: go(n, sys.argv[1], int(sys.argv[2]))
