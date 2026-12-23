"""Where the blue is, for three ways to fall, and what happens at the inner horizon. python ring.py  -> results/ring.json"""
import json, math, os
import numpy as np
import hole as H
i = np.arange(600000) + .5; z = 1 - 2 * i / 6e5; D = np.stack([z, np.sqrt(1 - z * z) * np.cos(i * 2.399963229728653), np.sqrt(1 - z * z) * np.sin(i * 2.399963229728653)], -1); out = {}


def report(name, a, s0, rs):
    P = H.Path(s0, a, min(rs) * (1 if a == 0 else .99999)); rows = []
    for r in rs:
        s = P.at(P.time_of(r)); q, g, k, _ = H.look(s, D, a, 60); v = ~k; o = g[np.argmax(D[:, 0])]; b = v & (g > 1); j = np.argmax(np.where(v, g, 0)); ang = np.degrees(np.arccos(D[:, 0]))
        rows.append(dict(r=r, straight_out=float(o), blue_share_of_sky=float(b.mean()), dark_share=float(k.mean()), g_max=float(g[j]), max_at_deg_from_out=float(ang[j]), max_axis2=float(D[j, 2]), blue_from_deg=float(ang[b].min()) if b.any() else None, blue_to_deg=float(ang[b].max()) if b.any() else None, light_total=float((np.where(v, g, 0)**4).mean()), light_from_blue=float((np.where(b, g, 0)**4).sum() / (np.where(v, g, 0)**4).sum()), seconds_left_4e6_suns=float((P.t[-1] - P.time_of(r) + (math.sqrt(2) / 3 * min(rs)**1.5 if not a else 0)) * 21.2)))
        print('%-22s r %-7g out %.3f  blue %.3f of sky, %s to %s deg  max %.2f at %.1f  dark %.3f  light x%.2f, %.3f of it blue' % (name, r, o, b.mean(), *(('%.1f' % x) if x else '-' for x in (rows[-1]['blue_from_deg'], rows[-1]['blue_to_deg'])), g[j], ang[j], k.mean(), rows[-1]['light_total'], rows[-1]['light_from_blue']), flush=True)
    out[name] = rows


R = (20., 6., 3., 2., 1., .3, .1)
report('no spin, from far', 0., H.start(1000., math.pi / 2, 0.), R)
report('no spin, dropped at 6', 0., H.start(6., math.pi / 2, 0., E=math.sqrt(1 - 1 / 3)), R[2:])
E, L = H.orbit(6., 0.); report('no spin, orbit then plunge', 0., H.start(5.9, math.pi / 2, 0., E=E, L=L * .999), R[2:])
rm = H.rminus(.9); report('spin 0.9, from far', .9, H.start(1000., math.radians(80), .9), (6., 2., H.rplus(.9), 1., .7, rm + .03, rm + .01, rm + .003, rm + .001))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'ring.json'), 'w'), indent=1)
