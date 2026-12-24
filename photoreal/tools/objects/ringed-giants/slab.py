"""Light in a flat layer that scatters evenly in all directions: the many-times-scattered part of ring light.
EXACT for that layer up to quadrature: the integral equation for the source function is solved directly."""
import numpy as np

def e1(x):
    """Exponential integral E1 for x > 0."""
    from scipy.special import exp1
    return exp1(x)
def solve(tau, mu0, w, mus, n=48):
    """Radiance over (flux through a face square to the star / pi) leaving both faces, all orders minus the first.
    Returns lit[w, mu], dark[w, mu]. Layer lit from t = 0 with cosine mu0."""
    from scipy.special import expn
    # nodes crowded to both faces; cell averages of the E1 kernel are exact
    s = .5 * (1 - np.cos(np.linspace(0, np.pi, n + 1))); e = s * tau; m = .5 * (e[1:] + e[:-1]); h = np.diff(e)
    a, b = np.abs(m[:, None] - e[None, :-1]), np.abs(e[None, 1:] - m[:, None]); E2 = lambda x: expn(2, x)
    K = np.where(np.eye(n, dtype=bool), 2 - E2(a) - E2(b), np.abs(E2(a) - E2(b))) / 2
    S1 = np.exp(-m / mu0) / 4; out = np.zeros((2, len(w), len(mus)))
    for i, wi in enumerate(w):
        J = np.linalg.solve(np.eye(n) - wi * K, wi * S1) - wi * S1          # source beyond first order, star flux pi -> F = pi
        for j, mu in enumerate(mus):
            top = np.exp(-e[:-1] / mu) - np.exp(-e[1:] / mu); bot = np.exp(-(tau - e[1:]) / mu) - np.exp(-(tau - e[:-1]) / mu); out[0, i, j] = J @ top; out[1, i, j] = J @ bot
    return out
def first(tau, mu0, mu, same):
    """First-order factor G: radiance / (F / pi) = w P / 4 * G."""
    if same: return mu0 / (mu + mu0) * -np.expm1(-tau * (1 / mu + 1 / mu0))
    d = 1 / mu0 - 1 / mu; x = tau * d; return tau / mu * np.exp(-np.minimum(tau / mu, 600)) * np.where(np.abs(x) < 1e-6, 1 - x / 2, -np.expm1(-np.maximum(x, -600)) / np.where(np.abs(x) < 1e-6, 1, x))
TAUS = np.array([1e-4, .02, .05, .1, .2, .35, .5, .75, 1., 1.4, 2., 3., 4.5, 7., 12.]); WS = np.array([0., .1, .25, .4, .55, .7, .82, .92])
def table(mu0, mus):
    """[face, tau, w, mu] for one star height."""
    return np.stack([solve(t, mu0, WS, mus) for t in TAUS], 1)
