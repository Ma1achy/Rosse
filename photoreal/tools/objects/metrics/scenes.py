"""Special scenes: an approach, a wormhole crossing, a horizon crossing with the inner horizon, a neutron star,
several masses, a binary merging, and a hole changing mass. python scenes.py NAME writes out/NAME.jpg"""
import math, os, sys
import numpy as np
import spacetimes as S, orbits as O, trace as T, draw as D
from sheets import OUT

W, H = 1000, 600


def forward(fov=100., yaw=0.):
    """Wide lens looking in (yaw 0) or out (yaw 180), equal-area so a whole hemisphere fits."""
    def f(w, h):
        s = 2 * math.sin(math.radians(fov) / 4); y, x = np.mgrid[0:h, 0:w]; a = ((x + .5) / w * 2 - 1) * s; b = (h / 2 - y - .5) / w * 2 * s; r2 = a * a + b * b
        k = np.sqrt(np.maximum(1 - r2 / 4, 0)); d = np.stack([-(1 - r2 / 2), -b * k, a * k], -1)
        if yaw: c, q = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = np.stack([c * d[..., 0] - q * d[..., 2], d[..., 1], q * d[..., 0] + c * d[..., 2]], -1)
        return d / np.linalg.norm(d, axis=-1, keepdims=True)
    return f


def save(name, ims, cols=2): D.grid(ims, cols).save(f'{OUT}/{name}.jpg', quality=90); print(name, flush=True)


def approach(sky):
    m = S.kerr(.9); disc = D.Disc(m); ims = []
    for r in (1000., 200., 60., 25., 10., 4.):
        fov = min(100., 2 * math.degrees(math.atan(26 / r))) if r > 25 else 100.; kw = dict(frame='zamo') if r < 12 else {}
        I, R = D.view(m, disc, sky, W, H, r=r, inc=80 if r > 12 else 70, dirs=forward(fov) if r <= 25 else None, half=26., **kw)
        ims.append(D.label(D.tone(I, 1. if r > 12 else .5), f'Kerr a = 0.9 from {r:g} M', f'{fov:.1f} degrees wide' + (', camera carried round by the turning space' if kw else ', camera at rest')))
    save('5-approach', ims)


def wormhole(sky):
    m = S.wormhole(1.); ims = []; c = m.P[0]
    for l, yaw in ((12., 0), (4., 0), (1., 0), (0., 0), (-1., 180), (-4., 180)):
        rho = (l + math.sqrt(l * l + 4 * c)) / 2; x = rho * np.array([math.sin(1.35), 0, math.cos(1.35)])
        I, R = D.view(m, None, sky, W, H, x=x, dirs=forward(120., yaw)); ims.append(D.label(D.tone(I, 1.6), f'Ellis wormhole, throat 1: camera at l = {l:g}', ('through the mouth, looking back at it' if yaw else 'looking the way it travels') + '; warm = our sky, blue = the far sky'))
    save('6-wormhole-crossing', ims)


def horizon(sky, a=.6, Q=.0, name='7-horizon-crossing'):
    m = S.pd_record(1., a, Q, chart=-1., name='Kerr'); h = m.horizons(); ims = []
    for r in (6., 3., h[0] * 1.001, 1.2, .6, h[1] * 1.05):
        x = T.place(m, r, 1.25)
        for yaw, t in ((0, 'looking in'), (180, 'looking back out')):
            I, R = D.view(m, None, sky, W, H, x=x, dirs=forward(140., yaw), frame='fall', ss=2); w = 'outside' if r > h[0] * 1.01 else 'at the horizon' if r > h[0] else 'inside'
            ims.append(D.label(D.tone(I, 1.6), f'Falling into Kerr a = {a:g}: r = {r:.3g} M, {w}', t + ('' if r > h[1] * 1.2 else f'. Inner horizon at {h[1]:.3g}: the sky brightens without limit; real holes differ here')))
    save(name, ims)


def neutron(sky):
    ims = []
    for R, a, eps, ob, w in ((3.6, 0, 0, 0, 0), (4.5, .25, .4, -.1, .025), (6., .25, 3., -.12, .02), (4.5, 0, 0, 0, 0)):
        m = S.quasi_kerr(a, eps) if (a or eps) else S.schwarzschild(); m.surface_omega = w
        if (R, a) == (4.5, 0): m = S.minkowski()
        I, r = D.view(m, None, sky, W, H, r=60., inc=75., half=14., surface=(R, ob))
        t = f'Star radius {R:g} M, a = {a:g}, quadrupole {eps:g}' if m.name != 'Minkowski' else 'The same star, 4.5 M, without gravity'
        ims.append(D.label(D.tone(I, .35), t, 'grid every 15 degrees; more than half the surface shows' + (', turning side blue' if w else '') if m.name != 'Minkowski' else 'grid every 15 degrees; exactly half shows'))
    save('8-neutron-star', ims)


def masses(sky):
    ims = []
    for m, t, n, k in ((S.weak([[0, 0, 0, 1.]]), 'One mass (isotropic form)', 'exact Schwarzschild', {}),
                       (S.weak([[-6, 0, 0, .5], [6, 0, 0, .5]]), 'Two masses at rest, 12 M apart, weak-field sum', 'errors of second order near each hole', dict(phi=1.2)),
                       (S.majumdar_papapetrou([[-6, 0, 0, .5], [6, 0, 0, .5]]), 'Two extremal charged holes, 12 M apart', 'exact, static: charge balances gravity', dict(phi=1.2)),
                       (S.binary(d=12., phase=-1.2), 'Two orbiting holes, 12 M apart, superposed', 'approximate; light sees them move while it passes', {})):
        I, R = D.view(m, None, sky, W, H, r=50., inc=80., half=16., **k); ims.append(D.label(D.tone(I, 1.6), t, n)); print(np.bincount(R.status), R.steps.mean(), flush=True)
    save('9-several-masses', ims)


TM = 5 / 256 * 10.**4 / .25
MERGER = [0., .9 * TM, .985 * TM, 1.2 * TM]


def merger_frame(sky, k):
    """One frame; slow (about 25 minutes on one core), so run the frames side by side: scenes.py merger_frame K"""
    t = MERGER[k]; m = S.binary(d=10., mf=.952, af=.686, tmerge=TM, phase=.4); I, R = D.view(m, None, sky, W, H, r=50., inc=60., half=13., t=t + 50., tol=1e-5, ss=2)
    np.save(f'{OUT}/merger{k}.npy', I.astype(np.float32)); print('merger', k, np.bincount(R.status), flush=True)


def merger(sky):
    ims = []
    for k, t in enumerate(MERGER):
        I = np.load(f'{OUT}/merger{k}.npy'); d = S.binary_orbit(S.binary(d=10., tmerge=TM).P, t)[0]
        ims.append(D.label(D.tone(I, 1.6), f'Equal holes merging, t = {t:.0f} M, separation {d:.1f} M' if t < TM else f'Remnant, t = {t:.0f} M: Kerr a = 0.69', ('superposed holes' if d > 8 else 'superposed holes, closer than 8 M: only a sketch') if t < TM else 'the brief ringing after merger is left out'))
    save('10-merger', ims)


def changing(sky):
    ims = []
    for m, t in ((S.vaidya(1., 1., 0, 1), 'Steady mass 1'), (S.vaidya(1., 1.6, 15., 4.), 'Growing 1 to 1.6 while the light passes'), (S.vaidya(1.6, 1.6, 0, 1), 'Steady mass 1.6'), (S.vaidya(1.6, .8, 8., 4., -1.), 'Shrinking 1.6 to 0.8 (evaporating form)')):
        I, R = D.view(m, None, sky, W, H, r=50., inc=80., half=16., t=60.); ims.append(D.label(D.tone(I, 1.6), 'Vaidya: ' + t, 'units of the first mass; exact, camera at t = 60')); print(np.bincount(R.status), flush=True)
    save('11-changing-mass', ims)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); s = D.Sky()
    if sys.argv[1] == 'merger_frame': merger_frame(s, int(sys.argv[2])); sys.exit()
    if len(sys.argv) > 2: W = int(sys.argv[2]); H = W * 3 // 5; OUT += '/small'; os.makedirs(OUT, exist_ok=True)
    globals()[sys.argv[1]](s)
