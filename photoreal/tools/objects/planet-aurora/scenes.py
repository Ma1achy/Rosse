"""The ground and orbit views. usage: python scenes.py name [width] [out]   (names: python scenes.py)"""
import sys, os, time, numpy as np
import foot, wind, render as R, develop as V, scene as G
def world(seed, minutes, y0=0., centre=(0., 0.), tilt=.21, near=.2, tab=None, expose=.8, ages=(0, 6, 15, 30, 55, 90), arcs=None, dif=None, size=1500, veil=.12, far=None):
    """Footprint around a place at a storm minute, exposed for some seconds."""
    p0 = wind.substorm(minutes * 60., 0.); arcs = arcs or (lambda t: foot.storm_arcs(wind.substorm(t, 0.), seed, y0)); d = dif or (.25 + .3 * p0['growth'] + 1.2 * p0['bright'], y0 - 85., 45., .55 * p0['end'] + .25)
    mk = lambda nx, ny, x, y, dx, t, sm: foot.fill(nx, ny, x, y, dx, arcs(t), t, d, (14. * p0['patches'], 8., 34., .3), veil, seed + 40, sm); cx, cy = centre; n = size; far = far or (-900., -500., 1800, 1300, 1.)
    e = [0.] if expose <= .3 else list(np.linspace(0, expose, max(2, int(expose / .6) + 1))); return R.Patch(mk, minutes * 60., [(cx - n*near/2, cy - n*near/2, n, n, near), far], tab or R.tables(), tilt, e, ages)
def crowd(seed, n=8):
    """Many rayed sheets close together, as at the poleward edge of a break-up: overhead they make a corona."""
    def f(t):
        A = foot.storm_arcs(wind.substorm(t, 0.), seed, 0., n); r = np.random.default_rng(seed); A[:, 0] = np.linspace(-62, 95, n) + r.uniform(-8, 8, n); A[:, 1] = r.uniform(1.5, 4., n); A[:, 2] = r.uniform(25, 90, n); A[:, 3] = r.uniform(2.5, 7, n); A[:, 5] *= .6; A[:, 6] *= .8; A[:, 8] = .97; A[:, 9] *= .5; return A
    return f
def standing(P, at, az, el, fov, w, h, kind=0, look=None, t=0., rough=.035, tree=190, ss=2, seed=7, keep=None):
    """Full scene from the ground at `at` (map km). Returns linear [h, w, 4]."""
    keep = {} if keep is None else keep; memo = lambda k, f: keep[k] if k in keep else keep.setdefault(k, f())      # the ground does not move: solve it once
    look = np.radians(az if look is None else look); O = (at[0], at[1], 0.); D, (F, Rr, U, f) = R.camera(w, h, fov, az, el); flat = lambda A: A.reshape(-1, A.shape[-1])
    # the sky frame at `at`: the patch is small enough that east and pole directions carry over; turn into the patch's own round-planet frame
    a, b = at[0] / 6371., at[1] / 6371.; M = np.array([[np.cos(a), -np.sin(a)*np.sin(b), np.sin(a)*np.cos(b)], [0, np.cos(b), np.sin(b)], [-np.sin(a), -np.cos(a)*np.sin(b), np.cos(a)*np.cos(b)]]); o = M @ np.array([0, 0, 6371.0003]) - np.array([0, 0, 6371.])
    raw = lambda d, px: R.sky(P, o, flat(d) @ M.T, t=t, pixel=px, step=.55) + G.SKYBG; pd, pe = G.pano_dirs(720, 200); pan = raw(pd, 6e-3); up = np.maximum(flat(pd)[:, 2], 0) * np.repeat(np.gradient(pe) * np.cos(pe), 720); mean = (pan * up[:, None]).sum(0) / up.sum()
    see = lambda d, px: G.extinct(raw(d, px), flat(d)[:, 2], mean)
    s = memo('far', lambda: G.hit(flat(pd), .0017, look, kind, 6e-3, 0.)); pan = G.extinct(pan, flat(pd)[:, 2], mean); pan[flat(pd)[:, 2] < 0] = 0; pan = pan.reshape(200, 720, 7); irr = G.irradiance(pan, pd, pe); hz = pan[(pe > .02) & (pe < .2)].mean((0, 1)) * .8
    land = G.shade(flat(pd), np.abs(s), look, kind, 6e-3, irr, hz, pan, pe[0], rough, t).reshape(pan.shape); pan = np.where((s < 1e8).reshape(200, 720, 1), land, pan)
    I = see(D, 1 / f).reshape(h, w, 7) + G.stars((h, w), F, Rr, U, f, seed); y = flat(D)[:, 2].reshape(h, w); rows = np.where(y.min(1) < .30)[0]
    if len(rows):
        r0 = rows[0]; Ds, _ = R.camera(w, h, fov, az, el, ss=ss); Ds = flat(Ds[r0*ss:]); s = memo('near', lambda: G.hit(Ds, .0017, look, kind, 1 / f / ss, 0.)); L = G.shade(Ds, s, look, kind, 1 / f / ss, irr, hz, pan, pe[0], rough, t); c = (s < 1e8).astype(float)[:, None]; q = lambda A: V.down(A.reshape(-1, w*ss, A.shape[-1]), ss)
        I[r0:] = I[r0:] * (1 - q(c)) + q(L * c)
        if tree: I = G.trees(I, F, Rr, U, f, look, kind, irr, n=tree, ss=3)
    return I
def allsky(P, at, n, t=0.):
    """Fisheye, poleward up, east left as an observer lying down sees it."""
    y, x = np.mgrid[0:n, 0:n]; x = -(2 * (x + .5) / n - 1); y = 1 - 2 * (y + .5) / n; r = np.hypot(x, y); z = np.minimum(r, 1) * np.pi / 2; k = np.sin(z) / np.maximum(r, 1e-6); d = np.stack([x*k, y*k, np.cos(z)], -1).reshape(-1, 3); o = np.array([at[0], at[1], -(at[0]**2 + at[1]**2) / 12742. + .01])
    I = G.extinct(R.sky(P, o, d, t=t, pixel=3.1 / n) + G.SKYBG, d[:, 2]).reshape(n, n, 7); I[r > 1] = 0; return I
def airborne(P, at, alt, az, el, fov, w, h, t=0., seed=7, roll=0.):
    """From a plane or a spacecraft: planet below is dark cloud and snow lit by the sky above it."""
    D, (F, Rr, U, f) = R.camera(w, h, fov, az, el, roll); d = D.reshape(-1, 3); a, b = at[0] / 6371., at[1] / 6371.; M = np.array([[np.cos(a), -np.sin(a)*np.sin(b), np.sin(a)*np.cos(b)], [0, np.cos(b), np.sin(b)], [-np.sin(a), -np.cos(a)*np.sin(b), np.cos(a)*np.cos(b)]]); o = M @ np.array([0, 0, 6371. + alt]) - np.array([0, 0, 6371.])
    W = d @ M.T; I = R.sky(P, o, W, t=t, pixel=1 / f, step=.6); oz = o + np.array([0, 0, 6371.]); B = W @ oz; q = B*B - oz @ oz + 6371.**2; hit = (q > 0) & (B < 0); s = -B - np.sqrt(np.maximum(q, 0)); per = np.sqrt(np.maximum(oz @ oz - B*B, 0)) - 6371.
    g_ = None
    if alt < 30: up = np.maximum(B / 6371., 0); g_ = I[up > .05].mean(0) * .8; m_ = np.minimum(1 / (up + .025 * np.exp(-11 * up)), 38)[:, None] * np.exp(-alt / 8.); t_ = np.exp(-np.array([.13, .14, .27, .19, .12, .15, .23]) * m_); I = np.where(hit[:, None], I, I * t_ + g_ * (1 - t_))
    # stars dim through the air at the edge
    T = np.where(hit, 0, 1 - np.exp(-np.maximum(per, 0) / 9.) if alt > 30 else 1.); T = np.where(B > 0, 1., T); I += (G.SKYBG * T[:, None]); I = I.reshape(h, w, 7) + G.stars((h, w), F, Rr, U, f, seed, updown=False) * T.reshape(h, w, 1)
    # ground light: one coarse map of what the sky sends down, by looking up from cloud height along 40 directions
    k = np.flatnonzero(hit)
    if len(k):
        p = oz + s[k, None] * W[k]; r = p / np.linalg.norm(p, axis=1)[:, None]; X = 6371 * np.arctan2(r[:, 0], r[:, 2]); Y = 6371 * np.arcsin(r[:, 1]); gx, gy = np.meshgrid(np.arange(-1600, 1601, 40.), np.arange(-1500, 1501, 40.)); a, b = gx / 6371, gy / 6371; n = np.stack([np.sin(a)*np.cos(b), np.sin(b), np.cos(a)*np.cos(b)], -1).reshape(-1, 3)
        rng = np.random.default_rng(1); acc = 0; e = np.cross(n, [0, 1., 0]); e /= np.linalg.norm(e, axis=1)[:, None]; g = np.cross(n, e); K = 40
        for i in range(K): u = ((i + .5) / K)**.5; c = i * 2.399963; dirs = u*np.cos(c)*e + u*np.sin(c)*g + (1 - u*u)**.5 * n; acc = acc + R.sky(P, n * 6374. - np.array([0, 0, 6371.]), dirs, t=t, pixel=.12, step=1.5) + G.SKYBG
        E = (acc / K).reshape(*gx.shape, 7); fx = np.clip((X + 1600) / 40, 0, gx.shape[1] - 1.01); fy = np.clip((Y + 1500) / 40, 0, gx.shape[0] - 1.01); i, j = fx.astype(int), fy.astype(int); a, b = (fx - i)[:, None], (fy - j)[:, None]; L = (E[j, i]*(1-a) + E[j, i+1]*a)*(1-b) + (E[j+1, i]*(1-a) + E[j+1, i+1]*a)*b
        c = clouds(X, Y, s[k] / f, 330. if alt > 30 else 14.); mu = np.abs((W[k] * r).sum(1)); air = np.exp(-.14 / np.maximum(mu, .03))[:, None]; J = I.reshape(-1, 7); T2 = np.exp(-s[k] / 210.)[:, None]; J[k] += L * c[:, None] * T2 + g_ * (1 - T2) if g_ is not None else L * (c[:, None] * air + (1 - air) * .5)
    return I
@R.njit(cache=True, parallel=True)
def clouds(X, Y, px, top=330.):
    """Reflectance from above: broken cloud over dark sea and snow (a stand-in for the weather maps)."""
    out = np.empty(X.shape[0])
    for q in R.prange(X.shape[0]):
        x, y = X[q], Y[q]; x, y = x + 60 * R.gn(x / 210., y / 210., 61), y + 60 * R.gn(x / 210., y / 210., 62); v = 0.; a = 1.; L = top
        for k in range(13):
            if L < 1.6 * px[q]: break
            v += a * R.gn(x / L, y / L, 63 + k); a *= .56; L *= .47
        c = min(1., max(0., .5 + 1.1 * v)); out[q] = .05 + .62 * c * c * (3 - 2*c) * (.8 + .4 * min(1., max(-1., v)))
    return out
VIEWS = {
 'plane': lambda w: (airborne(world(5, 6, 0., (0, 0)), (0, -190), 11., 25, 9, 78, w, w * 9 // 16, t=360.), 26.),
 'orbit': lambda w: (airborne(world(2, 9, 0., (0, 0), near=.45, size=2000, far=(-1500, -700, 1900, 1100, 1.6), expose=.2), (-420, -900), 415., 24, -15.5, 62, w, w * 9 // 16, t=540., roll=0), 45.),
 'quiet': lambda w: (standing(world(5, -12, 0., (20, -30)), (20, -340), 4, 7, 72, w, w * 9 // 16, rough=.022, kind=2, tree=120), 215.),
 'breakup': lambda w: (standing(world(2, 4, 0., (0, 0)), (0, -128), 10, 29, 100, w, w * 9 // 16, t=240.), 75.),
 'ribbon': lambda w: (standing(world(5, 10, 0., (0, 0), near=.12, size=1800), (0, -12), 180, 74, 104, w, w * 9 // 16, tree=0, kind=1), 60.),
 'corona': lambda w: (standing(world(11, 12, 0., (0, 0), near=.12, size=1800, arcs=crowd(11), dif=(1.2, -20., 90., 0.)), (0, 0), 180, 77, 112, w, w * 9 // 16, tree=0, kind=1), 42.),
}
def clip(out, t0=75., t1=315., n=100, w=720, h=406):
    """Frames of a break-up from one spot, 2.4 s of storm a frame. Red uses three past moments."""
    T, keep = R.tables(), {}
    for i in range(n):
        if os.path.exists(f'{out}/{i:04d}.png'): continue
        t = t0 + (t1 - t0) * i / (n - 1); I = standing(world(2, t / 60., centre=(0, -10), near=.4, size=650, expose=1.2, tab=T, ages=(0, 15, 45), far=(-900., -400., 900, 600, 2.)), (0, -128), 10, 29, 100, w, h, t=t, keep=keep); V.save(f'{out}/{i:04d}.png', V.camera(I, 60.)); print(i, flush=True)
if __name__ == '__main__' and sys.argv[1:2] == ['clip']: clip(sys.argv[2])
elif __name__ == '__main__':
    n = sys.argv[1:] or [print(list(VIEWS))] and []; t0 = time.time()
    if n:
        w = int(n[1]) if len(n) > 1 else 960; o = n[2] if len(n) > 2 else '.'; I, ex = VIEWS[n[0]](w); np.savez_compressed(f'{o}/{n[0]}.npz', I=I.astype(np.float16) if I.max() < 0 else I.astype(np.float32)); V.save(f'{o}/{n[0]}.png', V.camera(I, ex)); n[0] in ('quiet', 'breakup') and V.save(f'{o}/{n[0]}_eye.png', V.eye(I)); print(n[0], round(time.time() - t0, 1), 's; Y percentiles', np.percentile(I[..., 1], [5, 50, 90, 99, 100]))
