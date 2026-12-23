"""Curvature of any metric in spacetimes.py by eighth-order differences. This is how line elements written from
memory are proved: a wrong sign or factor fails the field equations at once. Accuracy about 1e-9."""
import numpy as np
import trace as T

W8 = {1: 4 / 5, 2: -1 / 5, 3: 4 / 105, 4: -1 / 280}


def gcov(m, X):
    return np.linalg.inv(T.inverse_at(m, X[1:], X[0]))


def christoffel(m, X, h):
    g = gcov(m, X); d = np.zeros((4, 4, 4))
    for c in range(4):
        for k, w in W8.items():
            e = np.zeros(4); e[c] = k * h; d[c] += w / h * (gcov(m, X + e) - gcov(m, X - e))
    low = .5 * (np.einsum('cab->abc', d) + np.einsum('bac->abc', d) - d)  # Gamma_{a bc}
    return np.einsum('ad,dbc->abc', np.linalg.inv(g), low), g


def ricci(m, X, h=None):
    """Mixed Ricci tensor R^a_b at the event X = (t, x, y, z)."""
    X = np.array(X, float); h = h or .02 * np.linalg.norm(X[1:]); G, g = christoffel(m, X, h); d = np.zeros((4, 4, 4, 4))
    for c in range(4):
        for k, w in W8.items():
            e = np.zeros(4); e[c] = k * h; d[c] += w / h * (christoffel(m, X + e, h)[0] - christoffel(m, X - e, h)[0])
    R = np.einsum('aabc->bc', d) - np.einsum('caba->bc', d) + np.einsum('aad,dbc->bc', G, G) - np.einsum('acd,dba->bc', G, G)
    return np.linalg.inv(g) @ R


def is_einstein(m, X, Lam=0.): return np.abs(ricci(m, X) - Lam * np.eye(4)).max()


def rainich(m, X, Lam=0.):
    """Electrovacuum test: R - 4 Lam = 0 and the traceless part squares to a multiple of one.
    Returns (trace error, square error, size of the field)."""
    R = ricci(m, X) - Lam * np.eye(4); S = R @ R; k = np.trace(S) / 4
    return abs(np.trace(R)), np.abs(S - k * np.eye(4)).max() / max(abs(k), 1e-300), np.sqrt(abs(k))
