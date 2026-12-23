"""Counts per area from the light cone against the measured ones that
src/photometric/deep-field.ts is anchored to (Hubble F606W)."""
import numpy as np

d = np.load("out/cone_flux.npz")
area = 130 * 73.2 / 3600                       # arcmin^2
v = 31.4 - 2.5 * np.log10(np.maximum(d["f"][:, 4], 1e-9))
for m in np.arange(22, 29.6, 1):
    n = ((v >= m) & (v < m + 1)).sum() / area
    # deep-field.ts: `base` per 0.1 mag bin, 540 at 28.4 in its own census units
    M = m + (np.arange(10) + 0.5) / 10
    b = (540 * 10 ** (np.minimum(0, M - 28.4) * 0.27 + np.minimum(0, M - 23.5) * 0.5 + np.maximum(0, M - 28.4) * 0.21)).sum()
    M2 = np.arange(23.55, 28.5, 0.1)
    cen = (540 * 10 ** (np.minimum(0, M2 - 28.4) * 0.27 + np.maximum(0, M2 - 28.4) * 0.21)).sum()
    want = 1313400 * b / cen / 3600
    print(f"F606W {m:.0f}-{m + 1:.0f}: ours {n:7.1f}  measured {want:7.1f} per arcmin^2  ratio {n / want:.2f}")
h = np.histogram(d["z"][v < 28.5], [0, .5, 1, 1.5, 2, 3, 4, 5, 6, 20])[0]
print("redshifts of F606W < 28.5:", h / h.sum())
print("z>6 with F200W<29.5:", ((d["z"] > 6) & (d["f"][:, 2] > 5.8)).sum() / area, "per arcmin^2; red dots", int(d["red"].sum()), "of", len(v))
