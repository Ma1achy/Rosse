# Jets that flow (jets-2)

Second job on jets. The first one (`jets-nuclei.md`) drew them by recipe: noise wrapped on tubes and cones. The owner's verdict was that nothing looked as if it moved there. Here the shape comes from solved gas flow. Reading: `jet-rendering-review.md`. Labels as in the common rules. No paper could be opened from this machine; all outside facts are SECONDHAND or PRIOR.

## 1. The idea

1. **Solve** the gas: 3D, compressible, with cooling (young stars) or with a magnetic field and electron ageing (radio sources). Our own solver, one code for every kind.
2. **Light from what the flow did.** Young stars: line light is *the heat each cell really lost in that step*, split by the temperature at which it left. Radio: pressure of the jet's own gas times field across the line of sight, aged by the history each cell carries, and only from gas that has met a shock.
3. **March and photograph** linear light: absorption, starlight on dust, glare, exposure, film curve. No survey stretch.
4. **Detail finer than the grid** hangs on the gas: three labels say where each bit of gas began, and noise is read at the labels, so flow draws the pattern out by itself.

Nothing in the picture is drawn by hand: no cones, no arrowheads, no lobe outline.

## 2. What the solver taught us

| Seen in the runs | Consequence for drawing |
|---|---|
| Fronts differ because each is a different sum of merged pulses. Small ones near the star catch up, merge, and grow into the few wide ones far out | a list of equal arrowheads can never look right |
| The bright cap (sulphur) sits **inside** the bow (hydrogen): it is the jet's own gas piling up, the bow is outer gas pushed aside. They are two surfaces, and they part company on the wings | one skin with two colours is wrong |
| The pushed-aside sheath of earlier fronts overlaps the next: dim, wide, always there | "gas between the fronts" comes free |
| The jet touches its bowl on one side when the axis wanders; that side lights up | one-sided gaps and spurs |
| Light doubles hold a fat cocoon only if the two lobes push on each other at the middle; with an open middle the lobe drains and thins | mirror at the source plane |
| A beam that wanders makes a lobe on one side of itself, with the hot spot on its rim | lopsided lobes, not balloons |
| Threads are field drawn out by backflow round the head; they curl, and are few | no combing |
| A wind faster than sound outside bends both jets in a few jet radii; the tails then tear into separate strands | the two tails join only far down |
| If all jet gas shines, the beam outshines the lobe; if only shocked gas shines, hot spots and lobes win, as seen | carry one more number: share of shining gas |

## 3. The solver (`flow.cpp`, `flow.py`)

| Part | How | Exact or approximate |
|---|---|---|
| Equations | ideal gas with magnetic field, Newtonian | beams move near light speed: **approximate**; the inlet speed stands for momentum, beaming is applied afterwards |
| Scheme | uniform grid, slopes limited, half step, HLLD fluxes, one direction at a time in six orders | second order in smooth flow; tested against Sod's exact solution (mean density error under 0.004 at 256 cells) and the Brio–Wu tube |
| Strong shocks | beside a cell where pressure jumps more than twofold the two-wave flux is used | needed: HLLD alone grows a ripple along shocks |
| Divergence of the field | carried away at the fastest speed and damped | approximate, small (tested) |
| Cooling | exponential step per cell towards a floor, usual solar curve as a fit | the curve is a fit (PRIOR, ~30%); **cooling layers are kept at least ~1 cell thick**, so real layers of 2–20 au are drawn 15–50 au thick |
| Ageing | integral of B² + microwave field along the gas's path; halved at shocks | adiabatic losses left out |
| Shining gas | starts at 6%, moves half way to all of the jet's gas at each strong shock step | recipe (PRIOR) |
| Quiet gas | blocks of 16³ that do not move are skipped, exactly | exact |
| Late refinement | twice the cells for the last part of the run | small eddies need about one turnover to appear |

Two mistakes worth remembering. (1) The field-cleaning pair must get the same half step as the rest, or it grows into a zigzag that heats the gas. (2) A pressure floor given as a temperature must lie below the coldest dense clump, or the clump explodes.

**Speed (measured here, 4 server CPU cores):** 19–21 million cell-steps a second with a field and two scalars.
