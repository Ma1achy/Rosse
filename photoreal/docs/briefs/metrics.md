# metrics: every spacetime a black hole might have, in one ray tracer

Read `COMMON.md`, then `../objects/black-holes.md` section 3 (a tested Kerr integrator, its traps, and how a bent ray joins the march) and `photoreal/src/photometric/physics/lensing/`. The owner wants different black hole metrics supported. Discs, spectra and object counts belong to `cloud/compact-objects`; you own the spacetime and the ray.

**One system.** One integrator and one interface; the metric is a parameter of the object, never a separate renderer. Decide by test between (a) one general Hamiltonian form that needs only the inverse metric and its derivatives, and (b) fast separable forms sharing the same interface, with the general form as truth. Say which metrics each can carry.

**Metrics**
1. *Real or expected:* Minkowski, weak field (a point mass, and several together), Schwarzschild, Kerr, Kerr in an expanding universe (de Sitter), and matter around a hole (halo or disc mass) where it changes light.
2. *Allowed but not expected:* Reissner-Nordstrom, Kerr-Newman, their de Sitter versions, Taub-NUT and the Plebanski-Demianski family that contains most of these, magnetised holes (Ernst, Melvin).
3. *Hypothetical, labelled so in the interface:* regular holes (Bardeen, Hayward), Kerr-Sen and dilaton holes, parametrised deviations (Johannsen, Johannsen-Psaltis, KRZ), naked singularities, boson stars and gravastars, wormholes (Ellis, Morris-Thorne, Teo) with a second sky on the far side.
4. *Changing in time:* Vaidya (growing or evaporating, so useful for primordial black holes), binary holes by superposed metrics (state the error), and merger with ringdown.
5. *Neutron stars:* Hartle-Thorne with a surface.
6. *Interior views:* falling through a horizon, inner horizons, and what is physical there.
Say what is worth building, what is a small addition, and what should wait.

**For each:** line element with source; units and allowed parameter ranges (for example a squared plus Q squared no more than M squared); horizons; photon orbits; innermost stable orbit; ergosphere; conserved quantities and whether the rays separate; gas four-velocity for circular orbits and infall (for redshift); exact or published values to check against; how it looks different from Kerr, and whether any present telescope could tell.

**Coordinates:** horizon-crossing forms where needed; no pole or horizon singularities along the ray; a far-field limit that hands over smoothly to the bending used in the galaxy, with matching asymptotic flatness or its lack.

**Cost:** steps and operations per ray per metric at a stated pixel error, 32-bit against 64-bit behaviour, step control, and how much a general form costs over the Kerr-only one. A real hole in view should fit a few milliseconds; say how (coarse direction map refined at the shadow edge, tables for one- or two-parameter families, and so on). Parameters must be able to change live, so state the rebuild cost of any table.

**Deliver**
- `photoreal/docs/objects/metrics.md`, including the "what we must build" table: data layout for a metric record, WGSL outline, interface controls (metric, mass, spin, charge, cosmological constant, deviation parameters) with ranges.
- Reference implementation in 64-bit under `photoreal/tools/objects/metrics/`, with tests: conserved energy, angular momentum, null condition and Carter constant where it exists; shadow edges; light deflection; every family returning to Schwarzschild or Kerr when its extra parameters go to zero; two independent coordinate systems agreeing.
- Picture sheets on `cloud/metrics-images`: the same camera, sky and simple thin disc for every metric, side by side with difference images against Kerr, plus an approach, a wormhole crossing and a horizon crossing.
