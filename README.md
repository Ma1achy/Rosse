# H II regions on the CPU renderer, before and after

Own renders only (tools/nebula-shapes on cloud/nebula-shapes): before = bb115620, after = 7684edf3. Same 72 regions, view, starlight and
exposure rule; 1000 x 1000, 4 samples a pixel. `sheet-*.png` hold all pairs at 400 px, `full-*.png` four pairs at full size.
Faults were judged by eye, one viewer, not blind.

| Fault | before | after |
|---|---|---|
| S: staircase edges | 43 | 0 |
| C: circle or ellipse outline | 28 | 5 |
| F: flat, featureless | 27 | 4 |
| K: straight cones, spokes or edges | 38 | 4 |
| B: smooth ball at the star | 62 | 0 |
| E: clean boundary | 27 | 8 |
| none of these | 0 | 54 |

| Region | Cluster | Ionising light, 1e49/s | Age, Myr | Birth density, cm^-3 | before | after |
|---|---|---|---|---|---|---|
| 0 | spiral.1.13.0.0 | 1.4 | 6.93 | 101 | B | - |
| 1 | flocculent.11.133.0.0 | 2980.7 | 2.67 | 3637 | SCKEB | CE |
| 2 | spiral.77.1034.0.4 | 1.0 | 0.20 | 4605 | BF | - |
| 3 | spiral.77.276.0.0 | 60.1 | 0.28 | 69 | SCKBEF | - |
| 4 | dwarf_irr.8.934.0.0 | 1.1 | 7.17 | 3571 | SBEK | K |
| 5 | dwarf_irr.8.362.0.21 | 1.1 | 2.51 | 194 | B | F |
| 6 | spiral.1.452.0.0 | 42.4 | 5.14 | 1273 | CFB | - |
| 7 | clumpy_vdi.3.821.0.2 | 106.3 | 5.38 | 66 | BSK | - |
| 8 | dwarf_irr.8.936.0.0 | 50.8 | 0.33 | 1099 | SKBEF | - |
| 9 | dwarf_irr.8.21.0.0 | 2.4 | 10.41 | 207 | SB | - |
| 10 | spiral.1.65.0.0 | 899.4 | 1.75 | 413 | SCKEFB | - |
| 11 | spiral.1.692.0.2 | 3.0 | 0.19 | 413 | BF | - |
| 12 | spiral.1.131.0.0 | 158.8 | 0.31 | 4605 | SCKEFB | - |
| 13 | clumpy_vdi.3.763.0.5 | 8.7 | 3.76 | 4329 | SK | - |
| 14 | spiral.1.121.0.83 | 2.2 | 2.82 | 66 | B | - |
| 15 | spiral.1.588.0.0 | 1.0 | 7.37 | 1113 | SKC | - |
| 16 | dwarf_irr.8.1002.0.2 | 129.3 | 4.41 | 782 | CKSBE | - |
| 17 | dwarf_irr.8.227.0.0 | 4.0 | 6.14 | 147 | CBF | C |
| 18 | spiral.77.610.0.7 | 1.9 | 3.79 | 647 | SB | - |
| 19 | clumpy_vdi.3.458.0.0 | 732.0 | 2.17 | 92 | CKEFB | E |
| 20 | dwarf_irr.8.568.0.23 | 1.0 | 0.19 | 1120 | SKB | - |
| 21 | dwarf_irr.8.670.0.4 | 6.1 | 0.52 | 66 | CFEB | - |
| 22 | barred.5.785.0.17 | 46.3 | 2.82 | 330 | SK | - |
| 23 | spiral.1.986.0.1 | 40.4 | 5.93 | 187 | CK | - |
| 24 | dwarf_irr.8.278.0.0 | 5.3 | 4.27 | 746 | BF | F |
| 25 | spiral.77.794.0.3 | 18.5 | 1.20 | 1525 | SB | - |
| 26 | dwarf_irr.8.881.0.0 | 6.2 | 7.68 | 793 | BF | - |
| 27 | spiral.77.671.0.0 | 8.6 | 6.49 | 4605 | CFKBE | - |
| 28 | dwarf_irr.8.884.0.0 | 76.8 | 0.70 | 192 | SCKFBE | - |
| 29 | spiral.77.969.0.10 | 1.1 | 4.15 | 4605 | SB | - |
| 30 | dwarf_irr.8.381.0.0 | 180.0 | 2.41 | 3107 | CKFBE | - |
| 31 | clumpy_vdi.3.88.0.2 | 2207.9 | 2.27 | 483 | SBE | CE |
| 32 | dwarf_irr.8.356.0.58 | 18.5 | 3.52 | 112 | KB | K |
| 33 | spiral.77.303.0.0 | 17.1 | 7.84 | 647 | S | - |
| 34 | barred.5.54.0.4 | 1.2 | 0.31 | 115 | SCBE | - |
| 35 | flocculent.11.76.0.0 | 587.1 | 0.20 | 1020 | SKE | E |
| 36 | flocculent.11.1122.0.1 | 1.1 | 4.73 | 66 | SCFB | - |
| 37 | dwarf_irr.8.108.0.4 | 4.9 | 0.21 | 4468 | SCKFB | - |
| 38 | clumpy_vdi.3.440.0.3 | 8.2 | 0.97 | 352 | CKFBE | - |
| 39 | spiral.1.80.0.0 | 153.9 | 3.54 | 4080 | SCKFBE | C |
| 40 | clumpy_vdi.3.1032.0.2 | 1.0 | 2.45 | 4605 | BF | F |
| 41 | spiral.77.549.0.0 | 82.0 | 3.56 | 67 | SCKBE | KE |
| 42 | spiral.1.123.0.3 | 68.3 | 0.35 | 335 | SBE | - |
| 43 | spiral.1.121.0.11 | 13.9 | 3.10 | 4605 | CKFBE | - |
| 44 | clumpy_vdi.3.821.0.56 | 1.1 | 5.97 | 913 | SE | - |
| 45 | flocculent.11.790.0.0 | 19.2 | 1.50 | 4605 | SKBC | - |
| 46 | barred.5.423.0.0 | 7.6 | 2.14 | 144 | B | E |
| 47 | clumpy_vdi.3.50.0.4 | 22.7 | 5.46 | 363 | SKB | - |
| 48 | spiral.1.415.0.29 | 1.0 | 1.49 | 1205 | SKB | - |
| 49 | spiral.77.303.0.11 | 1.3 | 7.72 | 4143 | SBE | - |
| 50 | flocculent.11.315.0.1 | 20.7 | 5.45 | 1567 | CFKB | - |
| 51 | clumpy_vdi.3.543.0.26 | 1.3 | 2.76 | 1171 | SB | - |
| 52 | spiral.1.986.0.76 | 1.0 | 6.12 | 366 | B | - |
| 53 | barred.5.73.0.0 | 5.0 | 5.65 | 547 | CKBE | - |
| 54 | dwarf_irr.8.13.0.5 | 24.9 | 2.80 | 938 | SCKBE | - |
| 55 | spiral.77.1052.0.0 | 157.2 | 3.26 | 880 | SCKFBE | C |
| 56 | spiral.77.851.0.5 | 4.2 | 4.46 | 174 | CKB | - |
| 57 | spiral.1.487.0.1 | 1.3 | 9.06 | 142 | SB | - |
| 58 | dwarf_irr.8.356.0.16 | 366.4 | 2.94 | 396 | SKBE | E |
| 59 | clumpy_vdi.3.21.0.5 | 6.8 | 0.67 | 1206 | SKB | - |
| 60 | spiral.1.24.0.0 | 13.6 | 3.65 | 389 | B | - |
| 61 | spiral.1.423.0.0 | 3.6 | 4.91 | 1518 | BF | F |
| 62 | dwarf_irr.8.426.0.22 | 1.3 | 0.43 | 244 | SKB | - |
| 63 | barred.5.406.0.0 | 4.8 | 2.64 | 2173 | S | - |
| 64 | flocculent.11.822.0.1 | 97.8 | 1.18 | 633 | SKFBE | E |
| 65 | barred.5.655.0.4 | 1.2 | 1.91 | 328 | B | - |
| 66 | dwarf_irr.8.427.0.3 | 1.5 | 4.82 | 2748 | BC | - |
| 67 | flocculent.11.788.0.1 | 1.6 | 8.09 | 426 | SB | - |
| 68 | flocculent.11.593.0.0 | 135.6 | 4.21 | 3273 | S | - |
| 69 | clumpy_vdi.3.855.0.3 | 1.5 | 9.06 | 1868 | SBK | - |
| 70 | barred.5.500.0.4 | 1.1 | 0.17 | 1584 | BF | K |
| 71 | barred.5.837.0.0 | 547.2 | 0.46 | 220 | KF | - |
