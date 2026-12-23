"""HH 30: separation of the two bright cups by wavelength, against 0.88 / 0.57 / 0.42 arcsec at 0.6 / 1.6 / 4.4 um and a millimetre
line 0.22 arcsec thick (READ in the notes, 27). Structure from the same source: H = 15 au at 100 au, r^1.3. Distance 141 pc, PRIOR."""
import math
import numpy as np
from transfer import Scene, Camera
from field import disc_params

PC = 141.0


def run(dust=60, f_large=0.99, h100=15.0, inc=84.0, rc=70, small=None):
    F = disc_params(dust, rc, 0.07, h100=h100, flare=1.25, h_mm=4.7 / h100, r_mm=rc, noise_amp=0, f_large=f_large)
    a = math.radians(inc); c = Camera((0, -20000 * math.sin(a), 20000 * math.cos(a)), fov=1.8, width=90, height=200); out = {}
    for um in (0.6, 1.6, 4.4):
        S = Scene(F, 0.4, 3700, (um,), packets=250000, t_packets=30000, thermal=um > 3); I = S.render(c, 0.35)[0][..., 0][:, 25:65].mean(1)
        z = -(np.arange(200) - 99.5) * c.scale * 20000 / PC; up, dn = z > 0.02, z < -0.02
        out[um] = float(z[up][np.argmax(I[up])] - z[dn][np.argmax(I[dn])])
    M = Scene(F, 0.4, 3700, (1300.0,), scat=False, t_packets=60000); I = M.render(c, 0.5)[0][..., 0][:, 25:65].mean(1); out['mm'] = float(np.sum(I > I.max() / 2) * c.scale * 20000 / PC)
    return out


if __name__ == '__main__':
    for d, f, rc in ((60, 0.99, 70), (100, 0.95, 130), (150, 0.90, 150), (250, 0.90, 180)):
        o = run(d, f, rc=rc); print(f'{d} Mearth, {100 * (1 - f):.0f} % small, rc {rc} au', {k: round(v, 2) for k, v in o.items()})
    print('measured', {0.6: .88, 1.6: .57, 4.4: .42, 'mm': .22})
