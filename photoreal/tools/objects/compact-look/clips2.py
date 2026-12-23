"""Ten-second clips: `python clips2.py OUT NAME [part parts]`, then `python clips2.py OUT NAME join`. Every frame is a function of its time alone.
hole: gas orbiting close to a black hole, slowed; disc: a white dwarf's disc over a fifth of an orbit; dive: from outside a pulsar's nebula to its light cylinder."""
import os, subprocess, sys
os.environ.setdefault('W', '960'); os.environ.setdefault('SPP', '2')
from nebula import *
FPS, N = 24, 240; _s = {}


def frame(name, i):
    if name == 'hole':      # 420 GM/c3 (17 ms) in 10 s: two and a half turns at 9 GM/c2; the shutter is open for the whole frame
        s, c, im, w, stops = hole_view('hole_ring', t=420. * i / N, shutter=0.); return show(im, w, stops, None, c)
    if name == 'disc':
        s = _s.setdefault('d', None) or nova(); _s['d'] = s; t = 1.25 * i / N; s.set(t=t, shutter=.6 * 1.25 / N); c = view(2.7, 62, -62 - np.degrees(t), 34, (0, 0, 0)); w = light(EYE, 9000)[1]; im = s.render(c, SPP, sky().turned(t), w * 2e-4); return show(im, w, 2.8, 9500, c)
    # dive: distance falls by ten decades; the empty wind between the shock ring and the light cylinder is crossed fastest
    u = i / (N - 1); k = np.interp(u, [0, .52, .66, 1.], [np.log10(9 * PC), np.log10(.30 * PC), np.log10(300 * R_LC), np.log10(5.5 * R_LC)]); e = lambda j: np.interp((i + j) / (N - 1), [0, .52, .66, 1.], [np.log10(9 * PC), np.log10(.30 * PC), np.log10(300 * R_LC), np.log10(5.5 * R_LC)]); k = np.mean([e(j) for j in range(-10, 11)])
    im, c, _ = scene(10**k, 50., spp=1 if 10**k < 900 * R_LC else None, turn=.7 * u, wind_t=2 * np.pi * 1.6 * max(i / N - .6, 0)); y = im @ D.LUM; far = 10**k / R_LC
    if 'w' not in _s: q, _, _ = scene(40 * R_LC, 50., spp=1); _s['w'] = float(np.quantile(q @ D.LUM, .97))      # white level for the light cylinder
    x = np.clip((np.log10(3e8) - np.log10(far)) / (np.log10(3e8) - np.log10(60.)), 0, 1); x = x * x * (3 - 2 * x); w = SB_NEB * (_s['w'] / SB_NEB)**x; st = .3 + 1.7 * x      # the exposure closes over many decades while the star grows
    if far > 60: im = np.minimum(im, w * 2e3)                                                                    # a detector's full well: without it one pixel's glare whitens the frame
    return show(im, w, st, None, c)


if __name__ == '__main__':
    o, name = sys.argv[1:3]; d = '%s/%s' % (o, name); os.makedirs(d, exist_ok=True)
    if sys.argv[3:] == ['join']: subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', d + '/%03d.png', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '%s/%s.mp4' % (o, name)]); sys.exit()
    k, n = (int(v) for v in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1)
    for i in range(k, N, n):
        f = '%s/%03d.png' % (d, i)
        if not os.path.exists(f): D.save(f, frame(name, i))
