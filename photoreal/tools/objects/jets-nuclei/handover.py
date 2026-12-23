"""From a marched tube to a line to a point without losing light. `line_light` integrates the emissivity over each node's cross-section
once per view direction (or per jet, as beaming depends on it), giving light per length. A tube thinner than a pixel is then drawn as a
line of that light through the star pass's PSF; a line shorter than a pixel is its sum, one point. python3 handover.py prints the errors."""
import numpy as np
from numba import njit
import field as F, sources as S
from noise import FM


@njit(**FM)
def line_light(T, n, P, H, at, v, nus, nr=14, nf=20, sub=3):
    """Light per length (per steradian, kernel units) at `sub` places inside every segment, summed to (n-1, bands)."""
    nb = nus.shape[0]; out = np.zeros((n - 1, nb)); buf = np.zeros(nb + 9); buf[nb + 3] = 1.; buf[nb + 7] = 1.
    for i in range(n - 1):
        for m in range(sub):
            f = (m + .5) / sub; g = 1 - f; p = g * T[i, F.PX:F.PZ + 1] + f * T[i + 1, F.PX:F.PZ + 1]; t = g * T[i, F.TX:F.TZ + 1] + f * T[i + 1, F.TX:F.TZ + 1]; a = T[i, F.NX:F.NZ + 1]; b = np.array([t[1] * a[2] - t[2] * a[1], t[2] * a[0] - t[0] * a[2], t[0] * a[1] - t[1] * a[0]]); R = g * T[i, F.R] + f * T[i + 1, F.R]; ds = T[i + 1, F.S] - T[i, F.S]
            for j in range(nr):
                r = (j + .5) / nr * 1.4 * R
                for k in range(nf):
                    q = (k + .5 * (j % 2)) / nf * 2 * np.pi; buf[:nb + 3] = 0.; x = p + r * (np.cos(q) * a + np.sin(q) * b); F.sample(T, n, P, H, at, x[0], x[1], x[2], v[0], v[1], v[2], 0., nus, buf, -1)
                    for c in range(nb): out[i, c] += buf[c] * r * 1.4 * R / nr * 2 * np.pi / nf * ds / sub
    return out


if __name__ == '__main__':
    tb = S.stream(2, .02); T, N, P, H = F.pack(tb); at = F.table(2.24); nus = np.array([1.]); eye = np.array([1., 0, .3]); eye /= np.linalg.norm(eye); L = line_light(T[0], N[0], P[0], H[0], at, eye, nus).sum(); R = T[0, :N[0], F.R].mean()
    print('light of a kiloparsec jet: line table %.4g' % L)
    for w in (1600, 800, 400, 200, 100, 50, 25):
        im = F.render(tb, w, w // 2, eye * 50 + np.array([0, 0, 1.2]), (0, 0, 1.2), half=1.5, up=(0, 1, 0), nus=nus, ss=1, p=2.24); px = 3. / w; print('pixel = %.2f local radii: marched light / line light = %.3f' % (px / R, im[..., 0].sum() * px * px / L))
