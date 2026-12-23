# Compact look: neutron stars and feeding binaries

Drawn on the CPU by `photoreal/tools/objects/compact-look/` on branch `cloud/compact-look`. Every single view is 1600 x 900, 4 rays a pixel. Light is linear until a telescope-like glare and a film curve are applied. "By eye" means colours from real spectra. X-ray views show three bands as red, green and blue.

**The sky is always shown about 10^11 to 10^12 times too bright.** Behind surfaces this bright no star would show. Close to the star it is raised a further 7 times.

| File | Shows |
|---|---|
| `before-after-*.png` | the rejected pictures beside the new ones |
| `crust_near`, `crust_mid`, `crust_far` | neutron star from 13, 60 and 400 km, soft X-rays: field-shaped heat, small hot spot, crescent coming round the edge, bent sky |
| `crust_eye` | the same star by eye: blue-white and mild |
| `burst_1`, `burst_2` | X-ray burst 0.55 and 1.35 s after ignition |
| `swell` | burst that lifts the photosphere to about 65 km |
| `flare` | magnetar giant flare: fireball held by field lines, cracks in the crust |
| `feeding` | accreting pulsar: cut-off disc, curtains of gas, hot arcs |
| `magneto` | young pulsar, near: open and closed field lines. Drawn as if light left in all directions; strength chosen |
| `pulsar_mid`, `pulsar_far` | the same out to its light cylinder and beyond: folded current sheet. Strength chosen |
| `nova_mid`, `nova_near`, `quiet_mid` | white dwarf system in outburst, close to the rim, and quiet |
| `hole_mid`, `hole_near`, `hole_far`, `hole_dim` | black hole system in outburst from three distances, and quiet |
| `nstar_mid` | neutron star system near its disc plane |
| `clips/burst.mp4` | 2.4 s of a burst at true speed; only the front moves, the 300 Hz spin is averaged out |
| `clips/pulsar.mp4` | one turn of a 33 ms pulsar, slowed 145 times, from 15 light cylinders. The sheet crosses the line of sight twice: those are its two pulses |
| `clips/binary.mp4` | half an orbit (4 hours) of the black hole system, camera at rest |
| `rounds/` | small sheets of each round, faults included |
| `linear/` | linear light before glare and film, float16: `rgb * scale`, 1 = white level |

Known limits: strengths of the magnetosphere, funnel, fireball and wind are chosen so that they show. Turbulence is shearing noise, not a simulation. Companion spots come from the `stars-close` generator.
