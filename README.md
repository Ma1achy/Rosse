# Metrics: picture sheets

Made by `photoreal/tools/objects/metrics` on branch `cloud/metrics` (`sheets.py`, `scenes.py`). Design: `photoreal/docs/objects/metrics.md`. Every panel is 1000 x 600, ray traced in 64-bit.

In sheets 1 to 4 the camera (50 M away, 80 degrees from the spin axis, at rest), the sky, the exposure and the disc rule are the same for every metric. The disc is a steady thin disc in the metric's own orbits at one fixed accretion rate, with a faint spiral texture so the mapping can be read. The right-hand column is the difference from the Kerr hole of the same spin (Schwarzschild when there is none). The sky haze is decoration; the stars are points.

| File | Shows |
|---|---|
| 1-real-or-expected | no mass, Schwarzschild, Kerr 0.6 and 0.9, a hole in a halo, Kerr-de Sitter (Lambda hugely exaggerated) |
| 2-allowed-not-expected | charge, Kerr-Newman, NUT, accelerating hole, magnetic universe |
| 3-hypothetical-holes | Bardeen, Hayward, Kerr-Sen, Johannsen, Johannsen-Psaltis, KRZ |
| 4-no-horizon | naked charge, over-spun Kerr, scalar-field singularity, boson star, gravastar, two wormholes |
| 5-approach | Kerr 0.9 from 1000 M to 4 M (far, middle, near) |
| 6-wormhole-crossing | through an Ellis wormhole into the second sky, then looking back |
| 7-horizon-crossing | free fall into Kerr 0.6, from 6 M to just above the inner horizon, looking in and out |
| 8-neutron-star | a gridded star with and without gravity, turning, flattened (the quadrupole of 3 is exaggerated) |
| 9-several-masses | one mass, two weak masses, two charged holes (exact), an orbiting pair (approximate) |
| 10-merger | an equal pair spiralling in: a sketch once closer than about 8 M, and without the final ringing |
| 11-changing-mass | a hole that grows or shrinks while the light passes |

Known limits: in sheet 7 each frame is a separate camera, so the sky turns between frames by an arbitrary azimuth; some stars vanish where the sky is squeezed most (their light is not added back); pixels whose light winds for thousands of steps are black. Sheets missing from the folder are still being drawn.
