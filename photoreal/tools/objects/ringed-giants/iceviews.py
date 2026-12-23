"""The pictures of rings-ice: python3 iceviews.py OUTDIR WIDTH name [name ...]   (names: keys of FAR, MID, NEAR). Linear light beside each PNG with ROSSE_NPY=1.
Exposure `ev`: how a sunlit white card would be exposed (1 = just white). Pictures of rings are exposed for the ring, as Cassini's are."""
import sys, os, time, numpy as np, scene as S, ringmodel as RM, views as VW, develop as DV, nearby as N
from scene import Moon, View, sun_at
s1 = sun_at(24, 72); K = 60268.
RMN = VW.ring_moon
FAR = {
 'system-lit': dict(eye=(19, 42, 15.), fov=19.5, sun=s1, look=(0, 0, -.06), ev=1.9, moons=[RMN(4.89, 2, .0088, VW.ICY, 3), RMN(3.08, 100, .0033, VW.ICY, 4)]),
 'system-unlit': dict(eye=(-17, 25, 14.), fov=20.5, sun=sun_at(16, 78), look=(0, 0, .1), ev=3.2, moons=[RMN(3.95, -4, .0042, VW.ICY, 5)]),
 'system-backlit': dict(eye=(-11.8, 180.7, 34.), fov=14.5, sun=sun_at(11, 0), look=(0, 0, 0), ev=8., ss=4, scatter=.02, moons=[RMN(3.95, 116, .0042, VW.ICY, 5)]),
 'rings-close': dict(eye=(28, -20, 5.2), fov=13, sun=sun_at(24, 30), look=(1.3, 1.42, 0), ev=3.6, roll=-24),
 'rings-skim': dict(eye=(1.6, 28, 3.4), fov=34, sun=sun_at(12, 74), look=(.75, 1.15, .02), ev=1.7, roll=4),
}
def mid(r, phi, dist, elev, az, **k):
    """Camera `dist` km from a place on the ring (r km, phi rad), `elev` degrees over the plane, seen from azimuth az (0: from outside, 90: from ahead)."""
    p = np.array([r * np.cos(phi), r * np.sin(phi), 0.]) / K; a = np.degrees(phi) + az; return dict(at=p + sun_at(elev, a) * dist / K, look=tuple(p), **k)
MID = {
 'spokes': mid(106000, .80, 52000, 62, 20, fov=46, sun=sun_at(5, 74), ev=5.5),
 'spokes-bright': mid(106000, .80, 52000, 28, 205, fov=46, sun=sun_at(5, 74), ev=11.),
 'edge-waves': mid(136505, .8998, 1250, 38, 62, fov=44, sun=sun_at(4, 80), ev=9., moons=[Moon((136505 / K * np.cos(.90), 136505 / K * np.sin(.90), 0.), 3.9 / K, VW.ICY, 8)]),
 'tall-clumps': mid(117490, .752, 900, 44, 70, fov=36, sun=sun_at(1.1, 62), ev=14.),
 'propeller': mid(134912, .93, 260, 50, 40, fov=34, sun=sun_at(12, 74), ev=5.),
 'bending-wave': mid(131860, 1.1, 2600, 40, 20, fov=24, sun=sun_at(8, 74), ev=6.),
 'straw': mid(125420, 1.0, 900, 48, 30, fov=30, sun=sun_at(18, 74), ev=5.),
 'pan-wakes': mid(133560, 1.015, 9000, 45, 60, fov=26, sun=sun_at(8, 74), ev=6.),
}
def finish(name, out, L, cov, v, ev, scatter=.010, stars=8., star=False, knee=.45, au=9.58):
    if star: L = L + DV.star_disc(v, v.sun, v.theta) * cov[..., None] * N.xyz(np.ones(8))
    if os.environ.get('ROSSE_NPY'): np.save(f'{out}/{name}.npy', L.astype(np.float32))
    DV.save(f'{out}/{name}.png', DV.picture(L, cov, v, au, ev, scatter, sky=False, extra=DV.stars(v) * cov[..., None] * stars, knee=knee)[0])
AT = dict(A=128e6, B=107e6, C=83.2e6, CD=119.5e6)
def plain(s): s.kind = 0; return s
def near_(ring, alt, heading, pitch, ev, sun=(24, 74), **k): return dict(ring=ring, alt=alt, heading=heading, pitch=pitch, ev=ev, sun=sun, **k)
# heading 34: straight at the Sun's side; 214: away from it; 180: the planet
NEAR = {
 'h10km': near_('A', 1e4, 150, -52, 2.8, lon=150.), 'h1km': near_('A', 1e3, 150, -42, 2.8, lon=150.), 'h100m': near_('A', 100, 158, -24, 2.6, lon=150.), 'h100m-b': near_('B', 100, 158, -24, 2.2, lon=150.), 'h10m': near_('A', 13, 165, -9, 2.4, lon=150.), 'h10m-b': near_('B', 14, 165, -9, 2.1, lon=150.),
 'sun-behind': near_('B', 10, 205, -9, 1.7), 'sun-side': near_('A', 7, 118, -4, 3.2, roll=5, drift=(140., -75.)), 'sun-ahead': near_('A', 6, 30, 4, 6., star=True, fov=66, scatter=.0022, drift=(140., -75.)),
 'planet-from-among': near_('A', 5, 172, 6, 2.0, fov=72, drift=(140., -75.)), 'c-ring': near_('C', 5, 160, -7, 1.8), 'division': near_('CD', 6, 130, -10, 7.), 'a-unlit': near_('A', -11, 140, 8, 6., drift=(140., -75.)),
 'close-frost': near_('B', 9.5, 130, -30, 3.0, fov=40), 'c-wide': near_('C', 60, 165, -20, 1.8),
 'uranus-among': near_('uranus', 8, 165, -8, 8., sun=(31, 74), sys='uranus', r=51149e3, planet='uranus', au=19.2),
 'rock-among': near_('rock', 7, 160, -7, 2.3, sun=(22, 74), sys='rock', r=6900e3 * 1.74, au=.06, gain=(.24, .27, .38), star_size=.0040),
 'young-among': near_('young', 9, 150, -8, 2.5, sun=(27, 74), sys='young', r=60268e3 * 2.02),
}
def near(name, out, w, cheap=False, tag=''):
    v = NEAR[name]; pk = v.get('planet', 'saturn'); sysm = getattr(RM, v.get('sys', 'saturn'))(); sysm = sysm if sysm.kind == 1 else plain(sysm); au = v.get('au', 9.58); kw = {}
    if 'warm' in v: from invented import ember; kw['warm'] = ember(v['warm'], au)
    r = v.get('r') or AT[v['ring']]; L, cov, c, p = N.shot(sysm, VW.planet(pk), r, v['ring'], v.get('lon', 40.), v['alt'], v['heading'], v['pitch'], sun_at(*v['sun']), w=w, h=w * 5 // 8 // 2 * 2, ss=v.get('ss', 3), fov=v.get('fov', 60.), theta=v.get('star_size', S.RS / au), flat=VW.FLAT[pk], H=VW.HS[pk], gain=v.get('gain', VW.GAIN[pk]), roll=v.get('roll', 0.), cheap=cheap, drift=v.get('drift', (0., 0.)), **kw)
    finish(name + tag, out, L, cov, c, v['ev'], v.get('scatter', .010), 40., star=v.get('star', False), au=au); print('  cells, balls, skins, shades a pixel:', p.ctr.mean((0, 1)).round(1)); return L, p
def far(name, out, w):
    v = {**FAR, **MID}[name]; kind = v.get('kind', 'saturn'); M, TB = VW.planet(kind); la = v.get('eye', (0, 0, 0)); h = w * 5 // 8 // 2 * 2; c = View(eye=v['at'] if 'at' in v else sun_at(la[0], la[1]) * la[2], look=v['look'], fov=v['fov'], sun=v['sun'], theta=S.RS / VW.AU[kind], w=w, h=h, ss=v.get('ss', 3), roll=np.radians(v.get('roll', 0)))
    L, cov = S.render(c, M, TB, getattr(RM, kind)(), VW.FLAT[kind], VW.HS[kind], moons=v.get('moons', ()), gain=VW.GAIN[kind], relief=.8); finish(name, out, L, cov, c, v['ev'], v.get('scatter', .010), 40., au=VW.AU[kind])
if __name__ == '__main__':
    o, w = sys.argv[1], int(sys.argv[2])
    for n in sys.argv[3:]: t = time.time(); (far if n in FAR or n in MID else near)(n, o, w); print(n, f'{time.time() - t:.0f} s', flush=True)
