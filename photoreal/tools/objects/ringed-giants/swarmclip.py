"""Clips of the moving ring. python3 swarmclip.py FRAMEDIR WIDTH name part parts      then ffmpeg over the frames (see README). Time runs faster than life; the factor is in CLIP."""
import sys, os, numpy as np, swarmviews as V, ringmodel as RM, views as VW, scene as S, develop as DV
# speed: ring seconds per second of film
CLIP = {
 'drift': dict(ring='A', alt=9., heading=165., pitch=-9., ev=1.5, sun=(24, 74), lon=150., secs=7, speed=700., t0=52000.),
 'shear': dict(ring='A', alt=300., heading=100., pitch=-62., ev=2.0, sun=(24, 74), lon=150., secs=8, speed=3000., t0=40000., fade=(.2, .6)),
 'retro': dict(ring='A', alt=300., heading=100., pitch=-62., ev=2.0, sun=(24, 74), lon=150., secs=6, speed=3000., t0=40000., fade=(.2, .6), dirn=-1),
}
FPS = 24
def go(d, w, name, part, parts):
    c = CLIP[name]; s = RM.saturn(); n = int(c['secs'] * FPS); os.makedirs(d, exist_ok=True); p = bg = g = None
    for i in range(part, n, parts):
        fn = f'{d}/{i:03d}.png'
        if os.path.exists(fn): continue
        if g is None and os.path.exists(f'{d}/gain.txt'): g = float(open(f'{d}/gain.txt').read())
        L, cov, v, info, p, bg = V.shot(s, VW.planet('saturn'), V.AT[c['ring']], c['ring'], c['lon'], c['alt'], c['heading'], c['pitch'], S.sun_at(*c['sun']), w=w, ss=2, flat=VW.FLAT['saturn'], H=VW.HS['saturn'], gain=VW.GAIN['saturn'], theta=V.SUN, t=c['t0'] + c['speed'] * i / FPS, g=g, place=p, bg=bg, dirn=c.get('dirn', 1), fade=c.get('fade', (.25, .8)), smooth=3)
        if g is None: g = info['gain']; open(f'{d}/gain.txt', 'w').write(str(g))
        V.finish(fn, L, cov, v, c['ev'], .010); print(i, info['place_s'], info['rays_s'], flush=True)
if __name__ == '__main__': go(sys.argv[1], int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]))
