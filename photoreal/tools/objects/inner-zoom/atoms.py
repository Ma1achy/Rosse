"""Atoms as electron density. Hydrogen exactly; the rest by the local density approximation (Kohn-Sham, exchange and Vosko-Wilk-Nusair correlation, round, no spin, no relativity), solved here.
Run it to write atoms.json: density by distance for the elements the ladders need. Units: bohr and hartree inside, angstrom at the door."""
import json, os, sys
import numpy as np
BOHR = 0.529177210903
SHELLS = {'H': (1, [(1, 0, 1)]), 'He': (2, [(1, 0, 2)]), 'C': (6, [(1, 0, 2), (2, 0, 2), (2, 1, 2)]), 'N': (7, [(1, 0, 2), (2, 0, 2), (2, 1, 3)]), 'O': (8, [(1, 0, 2), (2, 0, 2), (2, 1, 4)]),
          'Na': (11, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 1)]), 'Mg': (12, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 2)]), 'Si': (14, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 2), (3, 1, 2)]),
          'S': (16, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 2), (3, 1, 4)]), 'Cl': (17, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 2), (3, 1, 5)]), 'Fe': (26, [(1, 0, 2), (2, 0, 2), (2, 1, 6), (3, 0, 2), (3, 1, 6), (3, 2, 6), (4, 0, 2)])}
NIST = {'H': -0.445671, 'He': -2.834836, 'C': -37.425749, 'N': -54.025016, 'O': -74.473077, 'Na': -161.440060, 'Mg': -199.139406, 'Si': -288.198397, 'S': -396.716081, 'Cl': -458.664179}  # typed from memory of the NIST LDA tables (PRIOR)

def xc(n):
    """Energy a particle and potential of exchange and correlation (VWN, no spin)."""
    n = np.maximum(n, 1e-30); ex = -.75 * (3 / np.pi) ** (1 / 3) * n ** (1 / 3); vx = 4 / 3 * ex
    rs = (3 / (4 * np.pi * n)) ** (1 / 3); x = np.sqrt(rs); A, x0, b, c = .0310907, -.10498, 3.72744, 12.9352; X = x * x + b * x + c; X0 = x0 * x0 + b * x0 + c; Q = np.sqrt(4 * c - b * b); at = np.arctan(Q / (2 * x + b))
    ec = A * (np.log(x * x / X) + 2 * b / Q * at - b * x0 / X0 * (np.log((x - x0) ** 2 / X) + 2 * (b + 2 * x0) / Q * at))
    d = A * (2 / x - (2 * x + b) / X - 4 * b / (Q * Q + (2 * x + b) ** 2) - b * x0 / X0 * (2 / (x - x0) - (2 * x + b) / X - 4 * (b + 2 * x0) / (Q * Q + (2 * x + b) ** 2)))
    return ex + ec, vx + ec - x / 6 * d

class Atom:
    """Grid r = exp(s): u = r R, y = u / sqrt(r) obeys y'' = [(l + 1/2)^2 + 2 r^2 (V - E)] y, stepped by Numerov's rule."""
    def __init__(s, name, N=4000, rmax=40.):
        s.name = name; s.Z, s.sh = SHELLS[name]; Z = s.Z; s.s = np.linspace(np.log(1e-6 / Z), np.log(rmax), N); s.h = s.s[1] - s.s[0]; s.r = np.exp(s.s); s.solve()
    def integ(s, f):
        """Integral of f dr, by Simpson-like end-corrected sums on the smooth grid."""
        return float(np.sum(f * s.r) * s.h)
    def level(s, V, n, l):
        r, h = s.r, s.h; k0 = (l + .5) ** 2; w = 2 * r * r; lo, hi = -s.Z ** 2 / (2 * n * n) * 1.2 - 1, 0.; E = (lo + hi) / 2; want = n - l - 1; u2 = np.zeros_like(r); N = 1.
        for _ in range(200):
            g = k0 + w * (V - E); q = 1 - h * h / 12 * g; turn = np.nonzero(g < 0)[0]
            if len(turn) == 0: lo = E; E = (lo + hi) / 2; continue
            m = min(int(turn[-1]) + 1, len(r) - 20); G = (12 - 10 * q); y = np.zeros_like(r); gl, ql, Gl = g.tolist(), q.tolist(), G.tolist()
            a, b = r[0] ** (l + .5), r[1] ** (l + .5); out = [a, b]; nodes = 0
            for i in range(1, m): c = (Gl[i] * b - ql[i - 1] * a) / ql[i + 1]; nodes += (c < 0) != (b < 0); out.append(c); a, b = b, c
            if nodes > want: hi = E; E = (lo + hi) / 2; continue
            if nodes < want: lo = E; E = (lo + hi) / 2; continue
            far = np.nonzero(np.cumsum(np.sqrt(np.maximum(g[m:], 0))) * h > 38)[0]; e = min(len(r) - 1, m + (int(far[0]) if len(far) else len(r)))
            a, b = 1e-30, 1e-30 * np.exp(np.sqrt(max(gl[e], 0)) * h); inn = [a, b]
            for i in range(e - 1, m, -1): c = (Gl[i] * b - ql[i + 1] * a) / ql[i - 1]; inn.append(c); a, b = b, c
            inn = np.array(inn[::-1]); out = np.array(out); inn *= out[m] / inn[0]; y[:m + 1] = out; y[m:e + 1] = inn; u2 = y * y * r; N = s.integ(u2)
            kink = (y[m - 1] * q[m - 1] + y[m + 1] * q[m + 1] - G[m] * y[m]) / h                       # what Numerov's rule misses at the join: the jump in slope
            dE = -kink * y[m] / (2 * N); 
            if dE > 0: lo = E
            else: hi = E
            E2 = E + dE; E2 = E2 if lo < E2 < hi else (lo + hi) / 2
            if abs(E2 - E) < 1e-11 * (1 + abs(E)): return E2, u2 / N
            E = E2
        return E, u2 / N
    def hartree(s, n):
        q = 4 * np.pi * n * s.r ** 3 * s.h; inside = np.cumsum(q) - q / 2; p = 4 * np.pi * n * s.r ** 2 * s.h; return inside / s.r + (np.cumsum(p[::-1])[::-1] - p / 2)
    def solve(s):
        r, Z = s.r, s.Z
        if s.name == 'H': s.n = np.exp(-2 * r) / np.pi; s.E = -.5; s.levels = {(1, 0): -.5}; s.exact = True; return
        s.exact = False; V = -(1 + (Z - 1) / (1 + r * Z ** (1 / 3) * 1.13) ** 2) / r; n = None
        for it in range(90):
            new = 0; Es = {}
            for (a, l, o) in s.sh: E, u2 = s.level(V, a, l); Es[(a, l)] = E; new = new + o * u2 / (4 * np.pi * r * r)
            n = new if n is None else n + .35 * (new - n); vh = s.hartree(n); ex, vx = xc(n); V2 = -Z / r + vh + vx; e = sum(o * Es[(a, l)] for a, l, o in s.sh); w = 4 * np.pi * r * r
            tot = e - s.integ(w * new * V) + s.integ(w * new * (-Z / r)) + .5 * s.integ(w * new * s.hartree(new)) + s.integ(w * new * xc(new)[0]); done = it > 5 and abs(tot - s.E) < 2e-8 * Z; s.E = tot; V = V2
            if done: break
        s.n = n; s.levels = Es
    def scatter(s, q):
        """X-ray scattering factor at q = 4 pi sin(theta) / lambda, 1/bohr."""
        return s.integ(4 * np.pi * s.r ** 2 * s.n * np.sinc(q * s.r / np.pi))

if __name__ == '__main__':
    R = np.exp(np.linspace(np.log(1e-4), np.log(12.), 160)); out = {'unit': 'electrons per cubic angstrom by distance in angstrom', 'r': [round(float(x) * BOHR, 9) for x in R]}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor() as ex:
        for a in ex.map(Atom, SHELLS):
            print(a.name, round(a.E, 6), None if a.exact else NIST.get(a.name), 'count', round(a.integ(4 * np.pi * a.r ** 2 * a.n), 7), flush=True); out[a.name] = {'Z': a.Z, 'E': round(a.E, 6), 'n': [float('%.6g' % x) for x in np.interp(np.log(R), a.s, a.n) / BOHR ** 3]}
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'atoms.json'), 'w'))
