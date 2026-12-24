"""Light bent by drops and crystals: tables for rainbows, glories and halos. 4 pi p(angle, wavelength), smeared by the star's own width.
Drops: Lorentz-Mie (EXACT for spheres). Ice: rays traced through hexagonal prisms (geometric optics; diffraction left out).
python3 phases.py -> out/{rain,droplet,ice}.ph ; python3 phases.py plate STAR_EL -> out/plate-EL.ph"""
import sys, os, numpy as np, air
from air import O, LAM, THETA, NT, NL
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__))
def smear(P, w=np.radians(.267)):
    """Average over the star's disc."""
    out = np.zeros_like(P); q = (np.arange(9) + .5) / 4.5 - 1; k = np.sqrt(1 - q * q); k /= k.sum()
    for a, b in zip(q, k): t = np.abs(THETA + a * w); t = np.where(t > np.pi, 2 * np.pi - t, t); out += b * np.stack([np.interp(t, THETA, P[:, i]) for i in range(P.shape[1])], 1)
    return out
@njit(parallel=True, cache=True)
def _drops(xs, w, m, mu):
    out = np.zeros((xs.size, mu.size))
    for i in prange(xs.size): out[i] = O._mie(xs[i], m, mu)[3] * w[i]
    s = np.zeros(mu.size)
    for i in range(xs.size): s += out[i]
    return s
def water_n(l): return 1.3199 + .00653 / l**2 - .0001 / l**4            # fits 1.343 at 0.40, 1.333 at 0.59, 1.331 at 0.70 um (PRIOR)
def drops(r_eff, v, n):
    r = r_eff * np.linspace(max(.3, 1 - 2.2 * np.sqrt(v)), 1 + 2.8 * np.sqrt(v), n); w = r**((1 - 3 * v) / v) * np.exp(-(r - r_eff) / (r_eff * v)); w /= w.max(); mu = np.cos(THETA); P = np.zeros((NT, NL))
    for i, l in enumerate(LAM): I = _drops(2 * np.pi * r / l, w, complex(water_n(l), 0), mu); P[:, i] = I / (-np.trapezoid(I, mu) / 2)
    return smear(P)
@njit(parallel=True, cache=True)
def _ice(N, n_ice, ratio, plate, sun_el, tilt, nb, nel, naz):
    """One wavelength. Returns histogram by angle (random turns) or by look direction (plates lying flat)."""
    T = 16; ang = np.zeros((T, nb)); sky = np.zeros((T, nel, naz)); hits = np.zeros(T)
    P = np.zeros((8, 3)); D = np.zeros(8)
    for k in range(6): P[k, 0] = np.cos(k * np.pi / 3); P[k, 1] = np.sin(k * np.pi / 3); D[k] = 1.
    P[6, 2] = 1.; P[7, 2] = -1.; D[6] = D[7] = ratio; big = np.sqrt(4 / 3 + ratio**2)
    for t in prange(T):
        np.random.seed(77 + t)
        for q in range(N // T):
            e = sun_el + np.radians(.267) * (2 * np.random.random() - 1) * .8; d0 = np.array([np.cos(e), 0., -np.sin(e)]); 
            if plate: a, b = np.random.normal() * tilt, np.random.normal() * tilt; z = np.array([a, b, 1.]); z /= np.sqrt((z * z).sum()); f = 2 * np.pi * np.random.random(); x = np.array([np.cos(f), np.sin(f), 0.])
            else:
                c = 2 * np.random.random() - 1; f = 2 * np.pi * np.random.random(); s = np.sqrt(1 - c * c); z = np.array([s * np.cos(f), s * np.sin(f), c]); x = np.random.normal(0., 1., 3)
            x = x - z * (x * z).sum(); x /= np.sqrt((x * x).sum()); y = np.cross(z, x); d = np.array([(d0 * x).sum(), (d0 * y).sum(), (d0 * z).sum()])
            u = np.array([0., 0., 1.]) if abs(d[2]) < .9 else np.array([1., 0., 0.]); u = np.cross(d, u); u /= np.sqrt((u * u).sum()); v = np.cross(d, u); r = big * np.sqrt(np.random.random()); f = 2 * np.pi * np.random.random(); o = u * r * np.cos(f) + v * r * np.sin(f) - d * 3 * big
            lo, hi, face = -1e9, 1e9, -1
            for k in range(8):
                den = (P[k] * d).sum(); num = D[k] - (P[k] * o).sum()
                if abs(den) < 1e-12:
                    if num < 0: hi = -1e9
                    continue
                s = num / den
                if den < 0:
                    if s > lo: lo = s; face = k
                elif s < hi: hi = s
            if lo >= hi or face < 0: continue
            hits[t] += 1; o = o + d * lo; inside = False; nrm = P[face]; out = False
            for bounce in range(20):
                ci = abs((d * nrm).sum()); eta = n_ice if inside else 1 / n_ice; s2 = eta * eta * (1 - ci * ci); R = 1.; ct = 0.
                if s2 < 1: ct = np.sqrt(1 - s2); a = (eta * ci - ct) / (eta * ci + ct); b = (ci - eta * ct) / (ci + eta * ct); R = .5 * (a * a + b * b)
                sg = 1. if (d * nrm).sum() > 0 else -1.; m = nrm * sg
                if np.random.random() < R: d = d - 2 * ci * m; 
                else: d = eta * d + (ct - eta * ci) * m; inside = not inside
                d /= np.sqrt((d * d).sum())
                if not inside: out = True; break
                best = 1e9; bf = face
                for k in range(8):
                    den = (P[k] * d).sum()
                    if den > 1e-12:
                        s = (D[k] - (P[k] * o).sum()) / den
                        if s < best and k != face: best = s; bf = k
                if best > 1e8: break
                o = o + d * max(best, 0.); face = bf; nrm = P[face]
            if not out: continue
            w = x * d[0] + y * d[1] + z * d[2]; th = np.arccos(min(max((w * d0).sum(), -1.), 1.)); ang[t, min(int(np.sqrt(th / np.pi) * nb), nb - 1)] += 1
            if plate: el = np.arcsin(min(max(-w[2], -1.), 1.)); az = np.arctan2(w[1], w[0]); sky[t, min(int((el / np.pi + .5) * nel), nel - 1), min(int((az / (2 * np.pi) + .5) * naz), naz - 1)] += 1
    return ang.sum(0), sky.sum(0), hits.sum()
def ice(N=6000000):
    """Randomly turned crystals: a mix of stubby columns and plates."""
    P = np.zeros((NT, NL)); nb = 700; e = np.pi * (np.arange(nb + 1) / nb)**2; mid = .5 * (e[1:] + e[:-1])
    for i, l in enumerate(LAM):
        H = 0
        for ratio in (.5, 1.6): a, _, h = _ice(N, 1.3031 + .00257 / l**2, ratio, False, 0., 0., nb, 2, 2); H = H + a / h
        p = H / 2 * 4 * np.pi / (2 * np.pi * (np.cos(e[:-1]) - np.cos(e[1:]))); p[mid < np.radians(.6)] = p[mid > np.radians(.6)][0]; P[:, i] = np.interp(THETA, mid, p)
    return P
def plate(el, N=12000000, nel=360, naz=720):
    S = np.zeros((nel, naz, NL)); ed = np.linspace(-np.pi / 2, np.pi / 2, nel + 1); om = (np.sin(ed[1:]) - np.sin(ed[:-1])) * 2 * np.pi / naz
    for i, l in enumerate(LAM): _, s, h = _ice(N, 1.3031 + .00257 / l**2, .18, True, np.radians(el), np.radians(1.1), 8, nel, naz); s = .5 * (s + s[:, ::-1]); S[..., i] = s / h * 4 * np.pi / om[:, None]
    i0 = int((el / 180 + .5) * nel); S[i0 - 1:i0 + 2, naz // 2 - 2:naz // 2 + 2] = 0           # light passing straight through belongs to the star itself
    return S
if __name__ == '__main__':
    if sys.argv[1:2] == ['plate']: plate(float(sys.argv[2])).astype('<f4').tofile(f'{HERE}/out/plate-{sys.argv[2]}.ph')
    else:
        which = sys.argv[1:] or ['droplet', 'rain', 'ice']
        for w in which: P = dict(droplet=lambda: drops(8., .015, 50), rain=lambda: drops(320., .02, 64), ice=ice)[w](); P.astype('<f4').tofile(f'{HERE}/out/{w}.ph'); print(w, 'peak angles', [round(float(np.degrees(THETA[(THETA > a) & (THETA < b)][np.argmax(P[(THETA > a) & (THETA < b), 12])])), 2) for a, b in ((.3, .5), (2.2, 2.45), (2.9, 3.13))], flush=True)
