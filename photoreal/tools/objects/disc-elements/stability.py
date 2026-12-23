"""Where a disc flips between neutral and ionised: the cause of outbursts. One-zone thermal balance with our own opacity.
APPROXIMATE: one zone, no convection, no molecules or grains below ~4500 K; critical temperatures good to ~20-30%."""
import numpy as np
import feeds as F, plasma as P

G, MSUN, SIG = 6.6743e-8, 1.98841e33, P.SB


def curve(name, r=1e10, m=1., alpha=.1, tc=np.geomspace(3e3, 3e5, 90)):
    """Equilibria for each midplane temperature: returns Tc, surface density, Teff. Heating 9/8 alpha Sigma cs^2 Omega = sigma Teff^4,
    with Teff^4 = Tc^4 / (3 tau/8 + sqrt(3)/4 + 1/(4 tau_abs))."""
    x = F.mass_fractions(name); om = np.sqrt(G * MSUN * m / r**3); s = np.geomspace(.03, 3e5, 120); tab = P.OpacityTable(x, e=np.geomspace(.05, 600, 260), lt=(3.3, 5.7, 73), lp=(-2., 9., 23)); T, S, TE = [], [], []
    e = tab.e
    for t in tc:
        mu = 1.3; cs2 = P.KB * t / 1.6726e-24
        # mean weight from the solved ionisation at a typical density
        w = 1 / (F.per_gram(x) / 6.022e23).sum(); eos = P.saha(x, np.array([t]), rho=np.array([1e-8])); cs2 = P.KB * t / 1.6605e-24 * (1 / w + eos['ye'][0] / 6.022e23)
        h = np.sqrt(cs2) / om; rho = s / (2.5 * h); ka, sc = tab(np.full(s.size, t), np.maximum(rho * cs2, .011)); wt = P.dbdt(e, t); kr = np.trapezoid(wt, e) / np.trapezoid(wt / (ka + sc), e, axis=1)
        b = e**3 / np.expm1(np.minimum(e / (P.KB * t / P.EV), 500)); kp = np.trapezoid(ka * b, e, axis=1) / np.trapezoid(b, e)
        cool = SIG * t**4 / (3 / 16 * kr * s + np.sqrt(3) / 4 + 1 / (4 * np.maximum(kp * s / 2, 1e-9))); heat = 9 / 8 * alpha * s * cs2 * om; d = np.log(cool / heat)
        for k in np.nonzero(d[:-1] * d[1:] < 0)[0]:
            q = d[k] / (d[k] - d[k + 1]); lo = np.exp(np.log(s[k]) * (1 - q) + np.log(s[k + 1]) * q); 
            T.append(t); S.append(lo); TE.append((9 / 8 * alpha * lo * cs2 * om / SIG)**.25)
    return np.array(T), np.array(S), np.array(TE)


def critical(name, **kw):
    """(lower, upper) critical effective temperature: ends of the unstable stretch where surface density falls as it heats."""
    t, s, te = curve(name, **kw); k = np.argsort(t); s, te = s[k], te[k]; w = np.array([.25, .5, .25]); ls = np.convolve(np.pad(np.log(s), 1, 'edge'), w, 'valid'); fall = np.diff(ls) < 0
    best = (0, 0, 0); i = 0
    while i < fall.size:
        if fall[i]:
            j = i
            while j < fall.size and fall[j]: j += 1
            if te[i] < 3e4: best = max(best, (ls[i] - ls[j], i, j))
            i = j
        i += 1
    return te[best[1]], te[best[2]], np.exp(best[0])


# Published critical temperature of the hot state, T+ in K at alpha 0.1, 1e10 cm, 1 solar mass (SECONDHAND / PRIOR, see document).
PUBLISHED_HOT = {'he_wd': 13100., 'solar': 6900.}
if __name__ == '__main__':
    for n in F.FEEDS: print(n, *np.round(critical(n), 2))
