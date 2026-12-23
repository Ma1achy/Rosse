"""Carbon monoxide J = 2-1 (230.538 GHz) from a turning disc: velocity channels. EXACT: level populations in LTE, line transfer
with dust. APPROXIMATE: CO is frozen below 20 K, destroyed by light above a fixed column, abundance 1e-4 of H2 (all PRIOR)."""
import math
import numpy as np
from numba import njit, prange
from core import G, MSUN, AU, KB, MU
from field import dens, step_size, AUCM, ROUT, RHOENV
from transfer import _lookup, planck

NU0, A21, E1, E2, BROT = 230.538e9, 6.910e-7, 5.53, 16.60, 2.766              # Hz, 1/s, K, K, K


@njit(cache=True, parallel=True)
def channels(P, GAP, SPI, ARC, CPD, eye, dirs, mstar, opt, tr, tth, T, ctop, crt, ctt, vels, turb, fine, g2d, chan):
    """Brightness temperature-like I_nu in each velocity channel (km/s, positive receding), continuum and optical depth.
    ctop: H2 column to the star (per cm2) as log, for the photodissociation edge."""
    n, nv = dirs.shape[0], len(vels); I = np.zeros((n, nv)); Icont = np.zeros(n); nu = NU0
    for q in prange(n):
        dx, dy, dz = dirs[q]; b = eye[0]*dx + eye[1]*dy + eye[2]*dz; D = b*b - (eye[0]**2 + eye[1]**2 + eye[2]**2 - P[ROUT]**2)
        if D <= 0: continue
        D = math.sqrt(D); t = max(-b - D, 0.0); end = -b + D; tau = np.zeros(nv); tc = 0.0; tt = np.zeros(1); cc = np.zeros(2); ns = 0
        while t < end and ns < 5000:
            px, py, pz = eye[0] + t*dx, eye[1] + t*dy, eye[2] + t*dz
            ds = min(step_size(P, GAP, CPD, px, py, pz, fine, True), end - t); t += ds; ns += 1
            px += .5*ds*dx; py += .5*ds*dy; pz += .5*ds*dz
            s, l = dens(P, GAP, SPI, ARC, CPD, px, py, pz)
            if s + l <= 1e-32: continue
            r = math.sqrt(px*px + py*py + pz*pz); R = math.sqrt(px*px + py*py) + 1e-9
            _lookup(T, tr, tth, tr, px, py, pz, tt); te = tt[0]
            kd = (s * opt[0, 0] + l * opt[1, 0]) * ds * AUCM
            nh2 = s * g2d / 3.9e-24                                            # small grains follow the gas
            _lookup(ctop, crt, ctt, crt, px, py, pz, cc)
            col = math.exp(cc[0]) * g2d / 3.9e-24
            x = 1e-4 / (1 + math.exp(-(te - 20.0) / 0.8)) / (1 + (3e21 / max(col, 1.0))**2)
            B = planck(nu, te); path = ds * AUCM
            # Keplerian speed with height, projected: the line of sight is along d.
            v = 29.785 * math.sqrt(mstar / r) * (R / r)
            vl = v * (-py * dx + px * dy) / R
            w = math.sqrt(2 * KB * te / (28 * 1.6605e-27) + (turb * 1000)**2) / 1000    # km/s
            z = te / BROT + 1 / 3; n2 = nh2 * x * 5 * math.exp(-E2 / te) / z
            a0 = 2.998e10**2 * A21 * n2 / (8 * math.pi * nu * nu) * (math.exp((E2 - E1) / te) - 1) * 2.998e5 / (nu * w * 1.77245) * path
            # A step can span several line widths of velocity: average the profile over it.
            r2 = math.sqrt((px + .5*ds*dx)**2 + (py + .5*ds*dy)**2) + 1e-9; qx, qy = px + .5*ds*dx, py + .5*ds*dy
            v2 = 29.785 * math.sqrt(mstar / math.sqrt(r2*r2 + (pz + .5*ds*dz)**2)) * (-qy * dx + qx * dy) / r2; dv = 2 * abs(v2 - vl) + chan
            Icont[q] += math.exp(-tc) * B * -math.expm1(-kd); tc += kd
            for k in range(nv):
                if dv < 0.5 * w: p = math.exp(-((vels[k] - vl) / w)**2)
                else: p = 0.886227 * w / dv * (math.erf((vels[k] - vl + .5*dv) / w) - math.erf((vels[k] - vl - .5*dv) / w))
                kt = kd + a0 * p
                I[q, k] += math.exp(-tau[k]) * B * -math.expm1(-kt); tau[k] += kt
    return I, Icont


def cube(scene, cam, mstar, vels, turb=0.05, fine=0.3, g2d=10000.0):
    """[h, w, channel] and the continuum. g2d: gas over small-grain mass (100 over their 1 % share)."""
    import dust
    ref = scene.col + 0.0                                                     # log g/cm2 of (small, large) from the star
    I, c = channels(*scene.F, cam.eye, cam.dirs(), mstar, dust.optics(1300.4), scene.tr, scene.tt, scene.T, ref, scene.cr, scene.cth, np.array(vels, float), turb, fine, g2d, abs(vels[1] - vels[0]))
    return cam.down(I), cam.down(c[:, None])[..., 0]


def kelvin(i): return i * 2.998e10**2 / (2 * NU0**2 * 1.380649e-16)
