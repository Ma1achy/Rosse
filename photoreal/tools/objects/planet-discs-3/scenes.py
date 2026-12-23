"""The systems, each with its own cause. Everything is a record; nothing is painted."""
import math
import numpy as np
from light import *

EDGE = dict(sig_s=4e-3, sig_m=1.2e-2, rs=50, rd=105, h100=4.9, flare=0.24, hin=0.05, corr=0.12)


def bodies(flow, rmap, rot=0.0, disc=0.33, keep=None, **k):
    f = np.load(os.path.join(CACHE, f'flow-{flow}.npz'))['planets']; f = f if keep is None else f[keep]
    return [dict(pos=(a * rmap * math.cos(p + rot), a * rmap * math.sin(p + rot), 0.0), disc=disc * a * rmap * (q / 3)**(1 / 3), hill=a * rmap * (q / 3)**(1 / 3), **k) for a, q, p in f]


def make(kind, jets=None, **over):
    """Scene of a kind. jets: (volume, numbers) from light.jet, or None."""
    kw = {k: over.pop(k) for k in ('shape', 'octaves', 'verbose') if k in over}; j = dict(jet=jets) if jets is not None else {}
    if kind == 'main':                                               # three planets of unequal mass: two gaps that differ, one wake that carries
        p = {**EDGE, **dict(rmap=52, contrast=2.2, billow=0.20, seed=3, inner_tilt=0.05, inner_node=1.0), **over}; return Scene(p, flow='trio', blur=4.5, planets=bodies('trio', p['rmap'], p.get('rot', 0)), lum=1.2, teff=4400, **j, **kw)
    if kind == 'giants':                                             # two heavy planets share one wide gap
        p = {**dict(sig_s=4e-3, sig_m=1.2e-2, rs=60, rd=120, h100=5.4, flare=0.2, rmap=64, contrast=3.2, gapmin=0.05, hin=0.05, tau_in=3e-5, dcrop=34.0, rag=0.9, billow=0.36, seed=33), **over}; return Scene(p, flow='giants', planets=bodies('giants', p['rmap'], p.get('rot', 0)), lum=1.0, teff=4300, **j, **kw)
    if kind == 'vortex':                                             # an edge that rolled up: sand in one crescent
        p = {**dict(sig_s=5e-3, sig_m=1.2e-2, rs=70, rd=130, h100=6.0, rmap=78, contrast=1.0, gapmin=0.003, billow=0.17, seed=12, hin=0.05, tau_in=8e-4), **over}; return Scene(p, flow='vortex', planets=[], lum=14.0, teff=8800, rim=0.15, **j, **kw)
    if kind == 'snow':                                               # a calm old disc: water, CO and N2 fronts
        p = {**dict(sig_s=1.6e-3, sig_m=6e-3, rs=50, rd=75, h100=4.2, flare=0.12, contrast=0, snow1=17.0, snow2=42.0, snow3=68.0, snowd=0.97, billow=0.22, corr=0.08, seed=8, inner_tilt=0.05, inner_node=2.2, hin=0.07, tau_in=3e-3, inner_rag=0.15, edgew=0.08, turb=0.4), **over}; return Scene(p, lum=0.6, teff=4000, **j, **kw)
    if kind == 'companion':                                          # a second star pulls two arms and cuts the edge
        p = {**dict(sig_s=6e-3, sig_m=1.2e-2, rs=40, rd=95, h100=6.0, rmap=46, contrast=2.0, gapmin=0.05, seed=17, hin=0.05, corr=0.05, cutr=88.0, cutw=0.10, tau_in=8e-4), **over}; pos = bodies('companion', p['rmap'], p.get('rot', 0))[0]['pos']; return Scene(p, flow='companion', others=[dict(pos=pos, flux=star(0.05, 3300.))], lum=8.0, teff=7200, rim=0.15, **j, **kw)
    if kind == 'infall':                                             # tails of gas land on it and stir it
        p = {**dict(sig_s=8e-3, sig_m=1.5e-2, rs=70, rd=135, h100=6.6, rmap=66, contrast=1.2, cloud=1.5e-10, env=1.5e-9, cavw=1.1, seed=44, inner_tilt=0.06, hin=0.05, edgew=0.4), **over}
        st = [streamer(170, 0.6, 0.45, 0.055, 6e-6), streamer(140, 3.6, -0.55, 0.040, 4e-6), streamer(240, 4.9, 0.75, 0.035, 3e-6)]; return Scene(p, flow='fed', streams=st, lum=6.0, teff=6200, rim=0.2, **j, **kw)
    if kind == 'heavy':                                              # its own weight breaks it into arms
        p = {**dict(sig_s=8e-3, sig_m=1.5e-2, rs=60, rd=125, h100=5.9, rmap=62, contrast=1.3, seed=21, hin=0.05), **over}; return Scene(p, flow='heavy', lum=0.9, teff=3900, **j, **kw)
    if kind == 'broken':                                             # the inner disc has tipped over: two shadows
        p = {**dict(sig_s=6e-3, sig_m=1.2e-2, rs=60, rd=125, h100=5.8, rmap=80, contrast=1.0, gapmin=0.004, hin=0.05, tau_in=6e-4, rbreak=36.0, tiltin=math.radians(68), tiltnode=0.5, seed=34, corr=0.12), **over}; return Scene(p, flow='cavity', planets=bodies('cavity', p['rmap']), lum=9.0, teff=7600, rim=0.15, **j, **kw)
    if kind == 'young':                                              # still falling together
        p = {**dict(sig_s=2.5e-3, sig_m=5e-3, rs=70, rd=130, h100=9.5, rmap=70, contrast=1.0, turb=0.35, env=2.2e-8, cloud=1.6e-9, cavw=0.75, cavp=0.66, env_rag=1.0, fallr=220, inner_tilt=0.08, inner_node=2.0, inner_rag=0.6, seed=44), **over}
        st = [streamer(190, 0.6, 0.55, 0.050, 6e-6), streamer(230, 4.9, 0.95, 0.045, 4e-6), streamer(300, 2.2, 0.35, 0.03, 5e-6)]; return Scene(p, flow='fed', streams=st, lum=2.5, teff=4000, rim=0.25, rmax=9000.0, **j, **kw)
    raise KeyError(kind)
