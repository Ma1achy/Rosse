"""Picture sheets. python sheets.py render NAME [NAME ...] writes linear light to out/; python sheets.py sheets puts them together."""
import json, math, os, sys, time
import numpy as np
import spacetimes as S, orbits as O, trace as T, draw as D

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')
P = S.pd_record
# name: (metric, reference, title, note, disc options, view options)
CASES = {
    'kerr0': (S.schwarzschild(), None, 'Schwarzschild', 'reference for the non-spinning cases', {}, {}),
    'kerr6': (S.kerr(.6), None, 'Kerr a = 0.6', 'reference for the a = 0.6 cases', {}, {}),
    'kerr9': (S.kerr(.9), None, 'Kerr a = 0.9', 'reference for the over-spun case', {}, {}),
    'minkowski': (S.minkowski(), 'kerr0', 'Minkowski (no mass)', 'disc held at rest, inner edge 6; no bending', dict(still=True, rin=6.), {}),
    'halo': (S.halo_hole(10, 100), 'kerr0', 'Hole in a halo, 10 M inside 100 M', 'exaggerated; a real halo changes nothing visible', {}, {}),
    'kds': (P(1, .6, Lam=3e-4), 'kerr6', 'Kerr-de Sitter a = 0.6, Lambda = 3e-4', 'about 10^19 times too large for M87*, to be seen at all', {}, {}),
    'rn': (P(1, Q=.95), 'kerr0', 'Reissner-Nordstrom Q = 0.95', 'charge shrinks the shadow; not expected in nature', {}, {}),
    'kn': (P(1, .6, .7), 'kerr6', 'Kerr-Newman a = 0.6, Q = 0.7', 'not expected in nature', {}, {}),
    'nut': (P(1, .6, l=.5), 'kerr6', 'Kerr-NUT a = 0.6, l = 0.5', 'gravity with a magnetic part: sky and disc twist', {}, {}),
    'cmetric': (P(1, .6, acc=.012), 'kerr6', 'Accelerating hole, 0.012 c^2 per M', 'pulled by a cosmic string: the seam below the hole is the string', {}, {}),
    'melvin': (S.melvin(.015), 'kerr0', 'Hole in a magnetic universe B = 0.015', 'the field itself bends light; real fields are 10^-8 of this or less', {}, {}),
    'bardeen': (S.bardeen(.75), 'kerr0', 'HYPOTHETICAL Bardeen regular hole, g = 0.75', 'no singularity inside', {}, {}),
    'hayward': (S.hayward(.75), 'kerr0', 'HYPOTHETICAL Hayward regular hole, 0.75', 'nearly the same picture as Schwarzschild', {}, {}),
    'sen': (S.kerr_sen(.6, .8), 'kerr6', 'HYPOTHETICAL Kerr-Sen a = 0.6, Q = 0.8', 'string-theory charge', {}, {}),
    'johannsen': (S.johannsen(.6, a13=3.), 'kerr6', 'HYPOTHETICAL Johannsen a = 0.6, alpha13 = 3', 'test form, larger shadow', {}, {}),
    'jp': (S.johannsen_psaltis(.6, 2.), 'kerr6', 'HYPOTHETICAL Johannsen-Psaltis a = 0.6, eps3 = 2', 'does not separate: rays need the general tracer', {}, {}),
    'krz': (S.krz(.6, .6, 0., 0., .3, 0.), 'kerr6', 'HYPOTHETICAL KRZ (reduced) a = 0.6, d1 = 0.6, d4 = 0.3', 'test form', {}, {}),
    'rnnaked': (P(1, Q=1.04), 'kerr0', 'HYPOTHETICAL naked charge Q = 1.04', 'no horizon: the sky shows through the middle', {}, {}),
    'kerrnaked': (S.kerr(1.05).with_sheet(.25).with_chart(-1.), 'kerr9', 'HYPOTHETICAL over-spun Kerr a = 1.05', 'no horizon; most light that nears the ring turns back out', {}, {}),
    'jnw': (S.jnw(.45), 'kerr0', 'HYPOTHETICAL scalar-field naked singularity, 0.45', 'no light ring and no shadow edge', {}, {}),
    'boson': (None, 'kerr0', 'HYPOTHETICAL boson star (phi0 = 0.05)', 'solved numerically; no horizon, no light ring', dict(rin=3.), {}),
    'gravastar': (S.gravastar(2.1), 'kerr0', 'HYPOTHETICAL gravastar, shell at 2.1', 'light crosses the inside and leaves again', {}, {}),
    'teo': (S.wormhole(2., 1., .5), 'kerr0', 'HYPOTHETICAL turning wormhole, throat 2, m = 1, J = 0.5', 'the middle shows the sky of the far side', {}, {}),
    'ellis': (S.wormhole(3.), 'kerr0', 'HYPOTHETICAL Ellis wormhole, throat 3', 'no mass: disc held at rest', dict(still=True, rin=5.), {}),
}


def metric(n):
    m = CASES[n][0]; return m if m is not None else S.boson_star(.05)[0]


def render(n, sky, nx=1000, ny=600):
    m, (_, ref, title, note, dk, vk) = metric(n), CASES[n]; t = time.time(); disc = D.Disc(m, **dk); I, R = D.view(m, disc, sky, nx, ny, **vk)
    s = dict(name=n, rin=float(disc.rin), tmax=float(disc.T.max()), steps=float(R.steps.mean()), evals=float(R.evals.mean()), gaveup=int((R.status == 4).sum()), refined=float(R.refined), seconds=time.time() - t)
    np.save(f'{OUT}/{n}.npy', I.astype(np.float32)); json.dump(s, open(f'{OUT}/{n}.json', 'w')); print(s, flush=True)


def sheets():
    G = {'1-real-or-expected': ['minkowski', 'kerr0', 'kerr6', 'kerr9', 'halo', 'kds'], '2-allowed-not-expected': ['rn', 'kn', 'nut', 'cmetric', 'melvin'],
         '3-hypothetical-holes': ['bardeen', 'hayward', 'sen', 'johannsen', 'jp', 'krz'], '4-no-horizon': ['rnnaked', 'kerrnaked', 'jnw', 'boson', 'gravastar', 'teo', 'ellis']}
    for g, names in G.items():
        ims = []
        for n in names:
            I = np.load(f'{OUT}/{n}.npy'); r = CASES[n][1]; ims.append(D.label(D.tone(I), CASES[n][2], CASES[n][3]))
            ims.append(D.label(D.difference(I, np.load(f'{OUT}/{r}.npy')), f'minus {CASES[r][2]}', 'displayed brightness: orange brighter, blue darker, black equal') if r else D.label(D.tone(I, .12), CASES[n][2] + ', exposure x 0.12', 'the same light, darker, to show the disc'))
        D.grid(ims, 2).save(f'{OUT}/{g}.jpg', quality=90)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    if sys.argv[1] == 'render':
        sky = D.Sky()
        for n in (sys.argv[2:] or CASES): render(n, sky)
    else: sheets()
