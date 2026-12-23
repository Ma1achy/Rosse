"""The systems that are drawn. Everything is a parameter record; nothing is painted."""
import math
import numpy as np
from light import *

OCC = 0.02
JET = (1, {0.66: 2.2e-11, 0.55: 3e-12, 0.45: 5e-12, 1.65: 6e-12, 2.0: 5e-12, 12.8: 2e-13, '*': 0}, (1.4, 0.012, 24.0, 600.0))


def bodies(flow, rmap, rot=0.0, **k):
    """Planets at the places the flow map has them."""
    f = np.load(os.path.join(HERE, 'cache', f'flow-{flow}.npz'))['planets']
    return [dict(pos=(a * rmap * math.cos(p + rot), a * rmap * math.sin(p + rot), 0.0), disc=0.33 * a * rmap * (q / 3)**(1 / 3), **k) for a, q, p in f]


def main(shape=(NR, NT, NF), flow='trio', **k):
    p = dict(sig_s=3e-4, sig_m=3.5e-3, hm_ratio=0.85, corr=0.45, wind=1.2e-3, tail=3.0, inner_rag=0.6, rs=50, rd=105, h100=6.6, flare=0.24, hin=0.05, rmap=52, contrast=1.5, turb=0.40, cloud=3e-11, env=0.0, inner_tilt=0.07, inner_node=1.0, seed=3); p.update(k.pop('params', {}))
    k.setdefault('planets', bodies(flow, p['rmap'], p.get('rot', 0))); k.setdefault('glow', [JET])
    return Scene(p, flow=flow, shape=shape, lum=1.2, teff=4400, **k)


def over(s, w, h):
    return Camera((96, -30, 47), (-6, 10, -6), fov=58, w=w, h=h)


def heavy(shape=(NR, NT, NF), **k):
    """A massive disc with arms of its own gravity, round a small orange star."""
    p = dict(sig_s=9e-4, sig_m=3e-3, rs=60, rd=125, h100=8.0, rmap=62, contrast=1.1, turb=0.42, cloud=2.5e-10, inner_tilt=0.02, seed=21); p.update(k.pop('params', {}))
    return Scene(p, flow='heavy', shape=shape, lum=0.9, teff=3900, glow=[JET], **k)


def broken(shape=(NR, NT, NF), **k):
    """A cleared cavity with a tilted inner disc that throws two shadow lanes; hotter star."""
    p = dict(sig_s=9e-4, sig_m=3e-3, rs=60, rd=120, h100=8.0, rmap=85, contrast=1.0, gapmin=0.004, turb=0.36, cloud=1e-10, rbreak=36.0, tiltin=math.radians(74), tiltnode=0.5, inner_tilt=0.0, hin=0.05, tau_in=6e-4, seed=33); p.update(k.pop('params', {}))
    k.setdefault('planets', bodies('cavity', p['rmap'], p.get('rot', 0)))
    return Scene(p, flow='cavity', shape=shape, lum=9.0, teff=7600, rim=0.15, **k)


def young(shape=(NR, NT, NF), **k):
    """Still falling together: ragged envelope, cut cavity, streamers landing on a lumpy, fed disc."""
    p = dict(sig_s=2.5e-3, sig_m=5e-3, rs=70, rd=130, h100=9.5, rmap=70, contrast=1.0, turb=0.5, env=2.0e-8, cloud=1.6e-9, cavw=0.8, cavp=0.66, env_rag=1.0, fallr=220, inner_tilt=0.08, inner_node=2.0, inner_rag=0.6, warp=0.05, tiltnode=1.0, seed=44); p.update(k.pop('params', {}))
    st = [streamer(190, 0.6, 0.55, 0.050, 6e-6), streamer(150, 3.4, -0.75, 0.035, 5e-6), streamer(230, 4.9, 0.95, 0.045, 4e-6), streamer(300, 2.2, 0.35, 0.03, 5e-6)]
    k.setdefault('glow', [(1, {a: 3 * b for a, b in JET[1].items()}, (2.0, 0.014, 60.0, 1800.0)), WIND])
    return Scene(p, flow='fed', streams=st, shape=shape, lum=2.5, teff=4000, rim=0.25, **k)


WIND = (2, { 2.2: 3e-14, 2.0: 3e-14, 12.8: 2e-13, 7.7: 1.5e-13, '*': 0}, (0.70, 25.0, 160.0, 0.0))


def seeded(key, shape=(600, 144, 512), **k):
    """One system from a 64-bit key. Draws are addressed (stream, index), so adding one never changes another."""
    from core import Rand, S
    R = Rand(key); u = lambda i: R.u(S.DISC, 100 + i); logu = lambda i, a, b: a * (b / a)**u(i)
    kinds = [('trio', .20), ('chain', .20), ('late', .12), ('arms', .10), ('cavity', .14), ('heavy', .10), ('fed', .14)]; x = u(0); kind = kinds[-1][0]
    for n, w in kinds:
        if x < w: kind = n; break
        x -= w
    young_ = kind == 'fed' or (kind == 'heavy' and u(1) < 0.6); mass = logu(2, 0.3, 2.2); teff = float(np.interp(mass, [.3, .6, 1, 1.5, 2.2], [3400, 3900, 4400, 5600, 9200])); lum = 1.4 * mass**1.9 * (2.0 if young_ else 1)
    rd = logu(3, 45, 170) * mass**0.2; h = 7.4 * (mass / 0.8)**-0.35 * (0.8 + 0.5 * u(4))
    p = dict(sig_s=logu(5, 1.2e-4, 1.6e-3), sig_m=logu(6, 1e-3, 4e-3), rs=0.5 * rd, rd=rd, h100=h, flare=0.08 + 0.17 * u(7), rmap=rd * (0.35 + 0.35 * u(8)), contrast=0.35 + 1.2 * u(9), turb=0.2 + 0.35 * u(10), corr=0.12 + 0.3 * u(11),
             cloud=logu(12, 1e-11, 1.6e-10), rot=6.283 * u(13), inner_tilt=0.12 * u(14)**2, inner_node=6.283 * u(15), inner_rag=0.2 + 0.6 * u(16), tau_in=logu(17, 6e-4, 1e-2), hin=0.05 + 0.06 * u(18), edgew=0.2 + 0.4 * u(19), seed=int(1 + 2000 * u(20)), halo=logu(21, 0.002, 0.02))
    st = []; glow = []
    if kind == 'cavity': p.update(gapmin=0.004, rbreak=0.43 * p['rmap'], tiltin=0.9 * u(22), tiltnode=6.283 * u(23), hin=0.05, tau_in=6e-4, rmap=0.7 * rd)
    if young_:
        p.update(env=logu(24, 6e-9, 4e-8), cloud=logu(25, 6e-10, 4e-9), cavw=0.5 + 0.6 * u(26), env_rag=0.7 + 0.5 * u(27), fallr=1.6 * rd, warp=0.1 * u(28), tiltnode=6.283 * u(29))
        st = [streamer(rd * (1 + u(40 + i)), 6.283 * u(44 + i), 2.2 * (u(48 + i) - 0.5), 0.03 + 0.03 * u(52 + i), logu(56 + i, 1.5e-6, 6e-6)) for i in range(1 + int(3 * u(30)))]; glow = [JET, WIND]
    elif u(31) < 0.45: glow = [(1, {a: b * logu(32, 0.2, 1.5) for a, b in JET[1].items()}, JET[2])]
    pl = [] if kind in ('heavy', 'fed', 'late') else bodies(kind, p['rmap'], p['rot'])
    s = Scene(p, flow=kind, streams=st, planets=pl, lum=lum, teff=teff, glow=glow, rim=0.05 + 0.15 * u(33), shape=shape, **k); s.kind = kind; s.incl = math.degrees(math.acos(u(34))); s.mass = mass
    return s
