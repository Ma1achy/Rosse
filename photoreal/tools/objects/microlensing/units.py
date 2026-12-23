"""Units: AU, days, solar masses, kpc along the sight line, mas on the sky. Constants are exact to the digits given."""
import numpy as np
AU_KM = 1.495978707e8; PC_AU = 206264.80624709636; KPC_AU = 1e3 * PC_AU
DAY = 86400.; YR = 365.25; C_KMS = 299792.458
RG_KM = 1.476625038                      # G Msun / c^2
RG = RG_KM / AU_KM                       # the same in AU
RSUN = 695700. / AU_KM
KMS = DAY / AU_KM                        # AU per day for 1 km/s
MAS = np.pi / 180 / 3600e3
MEARTH = 3.0034896e-6; MJUP = 9.5479e-4
KAPPA = 4 * RG / MAS                     # mas per Msun: theta_E^2 = KAPPA M pi_rel


def einstein(m, dl, ds):
    """(theta_E in mas, R_E at the lens in AU). dl, ds in kpc from the observer."""
    m, dl, ds = np.broadcast_arrays(*(np.asarray(v, float) for v in (m, dl, ds)))
    pi_rel = np.maximum(1 / dl - 1 / ds, 0)  # mas, as 1 AU at 1 kpc is 1 mas
    t = np.sqrt(KAPPA * m * pi_rel)
    return t, t * dl
