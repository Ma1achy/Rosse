"""Saturn's rings as numbers for the Rust views, from the ring model of cloud/rings-ice (not a second one): python3 rings.py RINGED_GIANTS_DIR OUT.f32
Header n, r0, dr (km), wavelengths; then tau[n], albedo[n, 8]."""
import sys, os, numpy as np
sys.path.insert(0, os.path.abspath(sys.argv[1])); import ringmodel as R
s = R.saturn(); a = s.sheets[0]; print(a.tau.shape, a.w.shape, a.r0, a.dr, a.tau.max()); np.concatenate([[len(a.tau), a.r0 * s.R_km, a.dr * s.R_km, a.w.shape[-1]], a.tau.ravel(), np.broadcast_to(a.w, (len(a.tau), a.w.shape[-1])).ravel()]).astype('<f4').tofile(sys.argv[2])
