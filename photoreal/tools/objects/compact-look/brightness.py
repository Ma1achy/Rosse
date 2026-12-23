"""Where every strength in the pictures comes from. `python brightness.py` prints the ledger; the tests hold the scenes to it.
Each entry: what physics gives (cgs, closed formulas) beside the number the scene uses."""
import numpy as np
import units as U
MS, R, KT = U.MSUN, 1.2e6, U.KEV / U.KB
L_edd = lambda m, x=0.: 4 * np.pi * U.G * m * MS * U.C / (.2 * (1 + x))                      # electron scattering; x = hydrogen share by mass
t_of = lambda flux: (flux / U.SIGMA)**.25


def ledger():
    red = np.sqrt(1 - 2 * U.G * 1.4 * MS / (R * U.C**2)); out = {}
    # Burst: nuclear burning cannot shine steadily above the Eddington limit, so the flame's peak effective temperature is set by it (helium, local frame).
    out['burst flame peak (K)'] = (t_of(L_edd(1.4) / red / (4 * np.pi * R**2)), 2.35e7)
    # The swollen star shines at the same limit from 65 km.
    out['swollen photosphere at 66 km (K)'] = (t_of(L_edd(1.4) / (4 * np.pi * 6.6e6**2)), 8e6)
    # Fireball: photons of one polarisation leave a trapped pair plasma at a temperature pinned near 10 keV by the field's opacity; check against a tail of 3e41 erg/s.
    out['fireball surface (K)'] = (t_of(3e41 / (np.pi * (1.5 * R)**2 * 4) / .5), 1.15e8 * .72)
    # Column: a pole with 2e37 erg/s leaving through the sides of a wall of the drawn size (arc length 2 x 0.42 x 1.6 x 0.33 R, height 0.24 R, both faces).
    side = 2 * (2 * .75 * .33 * R) * (.24 * R); out['column wall (K)'] = (t_of(5e38 * .5 / side), 6.2e7 * .80)
    # Free-falling gas above it: Thomson depth across the curtain at 2 R for the mass that feeds 2e37 erg/s per pole.
    v = np.sqrt(2 * U.G * 1.4 * MS / (2 * R)); mdot = 5e38 * .5 * R / (U.G * 1.4 * MS); area = (2 * .75 * .33 * R * 2**1.5) * (.17 * R * .33 * 2**1.5); out['curtain depth at 2 R'] = (.34 * mdot / (area * v) * (.17 * R * .33 * 2**1.5), None)
    # Magnetic white dwarf: a tenth of the accretion power re-emitted by the curtain, spread over both of its faces.
    lacc = U.G * .75 * MS * 1e15 / 7.2e8; a = (U.G * MS * (3.1 * 3600)**2 / (4 * np.pi**2))**(1 / 3); out['polar curtain, black-body equivalent (K)'] = (t_of(.1 * lacc / (2 * np.pi * (.15 * a)**2)), None)
    # Pulsar wind and nebula: the light of the Crab pulsar and nebula, spread over the drawn emission (nebula.py scales itself to these).
    out['pulsar visible light (erg/s)'] = (6e33, 6e33); out['nebula visible light (erg/s)'] = (1.3e36, 1.3e36); return out


if __name__ == '__main__':
    for k, (want, used) in ledger().items(): print('%-44s physics %.3g   scene %s' % (k, want, '-' if used is None else '%.3g' % used))
