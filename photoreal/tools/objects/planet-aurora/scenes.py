"""The ground and orbit views. usage: python scenes.py name [width] [out]   (names: python scenes.py)"""
import sys, os, time, numpy as np
import foot, wind, render as R, develop as V, scene as G
def world(seed, minutes, y0=0., centre=(0., 0.), tilt=.21, near=.2, tab=None, expose=1.5, arcs=None, dif=None, size=1500, veil=.12, far=None):
    """Footprint around a place at a storm minute, exposed for some seconds."""
    p0 = wind.substorm(minutes * 60., 0.); arcs = arcs or (lambda t: foot.storm_arcs(wind.substorm(t, 0.), seed, y0)); d = dif or (.5 + .5 * p0['growth'] + 1.2 * p0['bright'], y0 - 85., 45., .55 * p0['end'] + .25)
    mk = lambda nx, ny, x, y, dx, t, sm: foot.fill(nx, ny, x, y, dx, arcs(t), t, d, (14. * p0['patches'], 8., 34., .3), veil, seed + 40, sm); cx, cy = centre; n = size; far = far or (-900., -500., 1800, 1300, 1.)
    e = [0.] if expose <= .3 else list(np.linspace(0, expose, max(2, int(expose / .5) + 1))); return R.Patch(mk, minutes * 60., [(cx - n*near/2, cy - n*near/2, n, n, near), far], tab or R.tables(), tilt, e)
def standing(P, at, az, el, fov, w, h, kind=0, look=None, t=0., rough=.035, tree=130, ss=2, seed=7):
    """Full scene from the ground at `at` (map km). Returns linear [h, w, 4]."""
    look = np.radians(az if look is None else look); O = (at[0], at[1], 0.); D, (F, Rr, U, f) = R.camera(w, h, fov, az, el); flat = lambda A: A.reshape(-1, A.shape[-1])
    # the sky frame at `at`: the patch is small enough that east and pole directions carry over; turn into the patch's own round-planet frame
    a, b = at[0] / 6371., at[1] / 6371.; M = np.array([[np.cos(a), -np.sin(a)*np.sin(b), np.sin(a)*np.cos(b)], [0, np.cos(b), np.sin(b)], [-np.sin(a), -np.cos(a)*np.sin(b), np.cos(a)*np.cos(b)]]); o = M @ np.array([0, 0, 6371.0003]) - np.array([0, 0, 6371.])
    raw = lambda d, px: R.sky(P, o, flat(d) @ M.T, t=t, pixel=px, step=.8) + G.SKYBG; pd, pe = G.pano_dirs(720, 200); pan = raw(pd, 6e-3); up = np.maximum(flat(pd)[:, 2], 0) * np.repeat(np.gradient(pe) * np.cos(pe), 720); mean = (pan * up[:, None]).sum(0) / up.sum()
    see = lambda d, px: G.extinct(raw(d, px), flat(d)[:, 2], mean)
    s = G.hit(flat(pd), .0017, look, kind, 6e-3, 0.); pan = G.extinct(pan, flat(pd)[:, 2], mean); pan[flat(pd)[:, 2] < 0] = 0; pan = pan.reshape(200, 720, 7); irr = G.irradiance(pan, pd, pe); hz = pan[(pe > .02) & (pe < .2)].mean((0, 1)) * .8
    land = G.shade(flat(pd), np.abs(s), look, kind, 6e-3, irr, hz, pan, pe[0], rough, t).reshape(pan.shape); pan = np.where((s < 1e8).reshape(200, 720, 1), land, pan)
    I = see(D, 1 / f).reshape(h, w, 7) + G.stars((h, w), F, Rr, U, f, seed); y = flat(D)[:, 2].reshape(h, w); rows = np.where(y.min(1) < .30)[0]
    if len(rows):
        r0 = rows[0]; Ds, _ = R.camera(w, h, fov, az, el, ss=ss); Ds = flat(Ds[r0*ss:]); s = G.hit(Ds, .0017, look, kind, 1 / f / ss, 0.); L = G.shade(Ds, s, look, kind, 1 / f / ss, irr, hz, pan, pe[0], rough, t); c = (s < 1e8).astype(float)[:, None]; q = lambda A: V.down(A.reshape(-1, w*ss, A.shape[-1]), ss)
        I[r0:] = I[r0:] * (1 - q(c)) + q(L * c)
        if tree: I = G.trees(I, F, Rr, U, f, look, kind, irr, n=tree)
    return I
def allsky(P, at, n, t=0.):
    """Fisheye, poleward up, east left as an observer lying down sees it."""
    y, x = np.mgrid[0:n, 0:n]; x = -(2 * (x + .5) / n - 1); y = 1 - 2 * (y + .5) / n; r = np.hypot(x, y); z = np.minimum(r, 1) * np.pi / 2; k = np.sin(z) / np.maximum(r, 1e-6); d = np.stack([x*k, y*k, np.cos(z)], -1).reshape(-1, 3); o = np.array([at[0], at[1], -(at[0]**2 + at[1]**2) / 12742. + .01])
    I = G.extinct(R.sky(P, o, d, t=t, pixel=3.1 / n) + G.SKYBG, d[:, 2]).reshape(n, n, 7); I[r > 1] = 0; return I
VIEWS = {
 'quiet': lambda w: (standing(world(5, -12, 0., (0, 0)), (20, -250), 8, 13, 84, w, w * 9 // 16), 260.),
 'breakup': lambda w: (standing(world(2, 4, 0., (0, 0)), (0, -92), 12, 34, 104, w, w * 9 // 16, t=240.), 55.),
 'corona': lambda w: (standing(world(5, 10, 0., (0, 0), near=.12, size=1800), (0, -12), 180, 74, 104, w, w * 9 // 16, tree=0, kind=1), 50.),
}
if __name__ == '__main__':
    n = sys.argv[1:] or [print(list(VIEWS))] and []; t0 = time.time()
    if n:
        w = int(n[1]) if len(n) > 1 else 960; o = n[2] if len(n) > 2 else '.'; I, ex = VIEWS[n[0]](w); np.savez_compressed(f'{o}/{n[0]}.npz', I=I.astype(np.float16) if I.max() < 0 else I.astype(np.float32)); V.save(f'{o}/{n[0]}.png', V.camera(I, ex)); print(n[0], round(time.time() - t0, 1), 's; Y percentiles', np.percentile(I[..., 1], [5, 50, 90, 99, 100]))
