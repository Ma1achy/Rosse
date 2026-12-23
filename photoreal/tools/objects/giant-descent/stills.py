"""The finished pictures. python3 stills.py OUTDIR name ...   Each entry: world, site (lon, lat), star (height, bearing), block set, camera, light level, flashes.
Linear light is kept beside every picture as half floats (cd/m2)."""
import os, sys, time
import numpy as np
import scene as SC
SITE = dict(wake=('jupiter', -92.55, -17.2), gold=('saturn', 20., 22.), blue=('neptune', -34., -29.), furnace=('hot', 100., 12.))
# name: site, star, blocks, camera x y z yaw pitch fov, level, flashes [(x, y, z, seed, strength)]
SHOTS = {
    'neptune-between': ('blue', (30, 60), 'NEAR', (0, 0, -24, 70, 10, 80), .24, []),
    'neptune-tops': ('blue', (30, 60), 'NEAR', (30, -30, 24, 55, -12, 70), .24, []),
}
def shoot(s, out, name, cam, level, flashes=(), W=1920, H=1080, spp=3, q=1.):
    t = time.time(); amp = []
    for x, y, z, seed, a in flashes: s.flash(x, y, z, seed=seed); amp.append(a)
    A = s.raw(W, H, *cam[:3], yaw=cam[3], pitch=cam[4], fov=cam[5], spp=spp, q=q, flash=[0.] * (s.nflash - len(amp)) + amp); X = s.light(A); e = SC.meter(X, level); SC.save(f'{out}/{name}.png', SC.develop(X, e)); os.makedirs(f'{out}/linear', exist_ok=True); np.savez_compressed(f'{out}/linear/{name}.npz', light=X[::2, ::2].astype(np.float16), exposure=e)
    c = s.count; print(f'{name}: {s.bar(cam[2]):.3g} bar, {s.kelvin(cam[2]):.0f} K, {time.time() - t:.0f} s; a ray: {c[1] / c[0]:.0f} steps, {c[2] / c[0]:.0f} in cloud, {c[4] / c[0]:.0f} shadow points, {c[3] / c[0]:.0f} block reads', flush=True)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); have = {}
    for n in sys.argv[2:] or SHOTS:
        site, sun, bl, cam, level, fl = SHOTS[n]; k = (site, sun, bl)
        if k not in have: have.clear(); have[k] = SC.Scene(*SITE[site], sun=sun, blocks=getattr(SC, bl))
        shoot(have[k], out, n, cam, level, fl)
