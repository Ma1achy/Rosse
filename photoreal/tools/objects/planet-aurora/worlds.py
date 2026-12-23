"""Globe pictures. usage: python worlds.py name [width] [out]"""
import sys, time, numpy as np, field as F, wind as W, globe as Q, develop as V
def B(name, R, **k): g, h = F.PRESETS[name]; return dict(g=g, h=h, R=R, **k)
def unit(*v): v = np.array(v, float); return v / np.linalg.norm(v)
def sph(lat, lon, r=1.): a, o = np.radians(lat), np.radians(lon); return r * np.array([np.cos(a)*np.cos(o), np.cos(a)*np.sin(o), np.sin(a)])
def behind(cam, deg, about):
    """Star direction nearly behind the planet as seen from cam, `deg` off, turned toward `about`."""
    c = unit(*cam); p = np.array(about, float); p -= c * (p @ c); p /= np.linalg.norm(p); a = np.radians(deg); return -np.cos(a) * c + np.sin(a) * p
def earth_oval(w):
    b = B('earth', 6371.); star = sph(-23.4, 72); wd = dict(v=620., n=9., B=14., clock=2.6, pdyn=5.8); rmp = W.magnetopause(np.linalg.norm(F.dipole(b['g'], b['h'])), wd); kp = W.storm_index(W.coupling(wd)); a, e = W.oval(rmp, min(kp, 7.)); p = W.substorm(1500., 0.); M, _, _ = Q.oval_map(b, star, p, 7, colat=.55*a + .45*e, width=(e - a) * .8, flux=70., energy=10., t=1500.); print('rmp', rmp, 'kp', kp, 'oval', a, e)
    return Q.view(b, star, M, Q.earth_tables(), sph(38, -104, 3.4), sph(66, -95, .50), 33, w, w * 10 // 16, up=(0, 0, 1)), 30.
def jupiter(w, uv):
    b = B('jupiter', 71492.); p = W.substorm(700., 0.); t = 700.; star = sph(3, 150) if uv else behind(sph(52, 172), 14, sph(0, 260)); inv = Q.invariant(b['g'], b['h'], F.NOCR, .004); M, mlt, Vv = Q.oval_map(b, star, p, 3, h0=.004, colat=15.8, width=3.2, flux=130., energy=25., t=t, noon=.55, inv=inv, broad=1.7); P = Q.equirect(M.shape[0])
    n1 = Q_noise(P, 11, 4); n2 = Q_noise(P + .035 * n1[..., None], 24, 14); fil = (np.exp(-(n2 / .13)**2) * np.clip(.35 + 1.1 * n1, 0, 1.6) + .18 * np.clip(.6 + n1, 0, 2)) * np.clip(.5 + .9 * Q_noise(P, 5, 24), .05, 2)
    for col, wd, f in ((11.5, 1.8, 15.), (8., 2.8, 11.)): x = np.cos(mlt) * 9 + Vv; M[..., 0] += f * np.exp(-((Vv - col) / wd)**2) * fil                       # patchy light inside the oval
    lon = 140.
    for r, l, power in ((5.90, lon, 1.), (9.40, lon + 60, .14), (14.97, lon + 20, .24)):                                                                                             # Io, Europa, Ganymede
        for s, c in Q.moon_feet(b, r, np.radians(l), .004, 110 if r < 6 else 12, .4).items():
            d = [np.exp(-(np.arccos(np.clip(P[..., :] @ c[i], -1, 1)) * b['R'] / (520 if i == 0 else 330))**2) * q for i, q in [(0, 260. * power)] + ([(12, 75.), (24, 40.)] if r < 6 else [])]; M[..., 0] += sum(d)
            tail = np.zeros(M.shape[:2]); q = 2 / (700. / b['R'])**2
            for k in range(0, len(c), 2): tail = np.maximum(tail, np.exp(-q * (1 - P @ c[k]) - k * .4 / 38.))
            M[..., 0] += tail * 34 * power
    if uv: return Q.view(b, star, M, Q.giant_tables(True, 350., (90., 260.)), sph(48, 172, 9.), sph(66, 166, .80), 10.5, w, w * 10 // 16, kind=1, air=False, dayside=np.array([.05, .05, .02, .05, .034, .016, .010])), 2.0
    return Q.view(b, star, M, Q.giant_tables(False, 250., (60., 180.)), sph(52, 172, 3.4), sph(76, 168, .78), 32, w, w * 10 // 16, kind=1, sunscale=1 / 27., tint=(1.05, 1, .8)), 22.
def Q_noise(P, f, s):
    from foot import gn
    return _n(P.reshape(-1, 3), f, s, ).reshape(P.shape[:2])
@Q.njit(cache=True, parallel=True)
def _n(P, f, s):
    out = np.empty(P.shape[0])
    for i in Q.prange(P.shape[0]): x, y, z = P[i] * f; x += .8 * Q.gn(y * .5, z * .5, s + 9); out[i] = Q.gn(x + 3.1, y + .6*z, s) + .5 * Q.gn(2.1*x + .7*z, 2.1*y, s + 1) + .28 * Q.gn(4.3*x, 4.3*y + 3*z, s + 2)
    return out
def uranus(w, pole=0):
    b = B('uranus', 25559.); star = sph(35, 0); p = W.substorm(500., 0.); ax = F.dipole(b['g'], b['h']); c = -unit(*ax) * 1.0; P_ = Q.equirect(90); v_ = Q.invariant(b['g'], b['h'], F.NOCR, .03, 90); s_ = P_ @ ax > 0; p1 = P_[s_][np.argmin(v_[s_])]; p2 = P_[~s_][np.argmin(v_[~s_])]; near = (p1, p2)[pole]; a_ = np.radians(36); q_ = unit(*(np.array([0, 0, 1.]) - near * near[2])); cam = 4.8 * (np.cos(a_) * near - np.sin(a_) * q_ * np.sign(near[2])); star = behind(cam, 13, np.cross(cam, near)); print('poles', *[np.degrees(np.arcsin(p[2])).round(1) for p in (p1, p2)]); print('dipole poles', np.degrees(np.arcsin(ax[2] / np.linalg.norm(ax))))
    M, _, _ = Q.oval_map(b, star, p, 9, h0=.03, colat=15., width=3.4, flux=60., energy=8., t=500., noon=.5, broad=2.)
    return Q.view(b, star, M, Q.giant_tables(False, 700., (160., 420.)), cam, (0, 0, 0), 41, w, w * 10 // 16, up=(0, 0, 1), kind=3, sunscale=1 / 368., tint=(.7, 1., 1.15)), 120.
def mars(w):
    cr = F.crust(4); b = dict(g=np.zeros((2, 2)), h=np.zeros((2, 2)), cr=cr, R=3390.); star = behind(sph(-38, -112), 7, sph(0, 0)); n = 180; P = Q.equirect(n).reshape(-1, 3) * 1.038; r = F.reach(P, b['g'], b['h'], cr, F.NOIMG, 1.03, 4., .03, 400).reshape(n, 2*n); Bv = F.b_many(P, b['g'], b['h'], cr, F.NOIMG); Br = np.abs((Bv * P).sum(1) / 1.038).reshape(n, 2*n); Bt = np.linalg.norm(Bv, axis=1).reshape(n, 2*n)
    n2 = 1400; G = Q.equirect(n2); lon, lat = np.arctan2(G[..., 1], G[..., 0]) % (2*np.pi), np.arcsin(G[..., 2]); steep = Q.bil(Br / Bt, lon, lat); far = Q.bil(np.clip((np.log(r) - np.log(1.14)) / .2, 0, 1), lon, lat); st = Q.bil(np.clip(Bt / 60. - .3, 0, 1), lon, lat); night = np.clip(.25 - G @ star, 0, 1)**.5; f = np.clip((steep - .80) / .15, 0, 1) * far * st * night * np.clip(.5 + 1.3 * Q_noise(G, 9, 3), 0, 2) * (1 + .5 * Q_noise(G, 40, 8)); M = np.stack([np.maximum(f, 0) * 24. + .025, np.ones_like(f)], -1); print('surface field max nT at 130 km', Bt.max())
    return Q.view(b, star, M, Q.mars_tables(), sph(-38, -112, 4.2), (0, 0, 0), 44, w, w * 10 // 16, kind=2, air=11 / 3390., sunscale=.43, tint=(1.3, 1., .6)), 170.
def flare(w):
    """An Earth twin close to a flaring red dwarf: wind 2000 times ours, magnetopause under 3 radii, ovals pushed to middle latitudes. Theoretical."""
    b = B('earth', 6371.); star = behind(sph(24, 28), 16, sph(0, -60)); wd = dict(v=900., n=2500., B=180., clock=2.9, pdyn=3400.); rmp = W.magnetopause(np.linalg.norm(F.dipole(b['g'], b['h'])), wd); a, e = W.oval(rmp, 9.); p = W.substorm(900., 0.); M, _, _ = Q.oval_map(b, star, p, 12, colat=a, width=9., flux=900., energy=9., t=900., noon=.35, broad=1.3); M[..., 0] += 2.; print('rmp', rmp, 'edge', a)
    return Q.view(b, star, M, Q.earth_tables(), sph(24, 28, 4.4), (0, 0, 0), 42, w, w * 10 // 16, kind=0, sunscale=.65, startemp=3000., tint=(1., 1, 1)), 5.
VIEWS = dict(earth=earth_oval, jupiter_uv=lambda w: jupiter(w, True), jupiter=lambda w: jupiter(w, False), uranus_north=uranus, uranus_south=lambda w: uranus(w, 1), mars=mars, flare=flare)
if __name__ == '__main__':
    n = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 960; o = sys.argv[3] if len(sys.argv) > 3 else '.'; t = time.time(); I, ex = VIEWS[n](w); np.savez_compressed(f'{o}/{n}.npz', I=I.astype(np.float32)); V.save(f'{o}/{n}.png', V.camera(I, ex)); n == 'jupiter' and V.save(f'{o}/{n}_eye.png', V.eye(I)); print(n, round(time.time() - t, 1), 's', np.percentile(I[..., 5], [5, 50, 90, 99, 100]))
