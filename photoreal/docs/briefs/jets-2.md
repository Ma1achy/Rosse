# jets-2: jets that look like flowing gas

Read `COMMON.md` and `LOOK.md`. Branch from `origin/cloud/jets-nuclei`. The owner has seen its second round and says jets still need a lot of work. Treat that as the verdict: do not polish the recipe, change what makes the shape.

**Faults seen.**
- Young star jet: fronts are a row of identical arrowheads on a straight stick; sponge-like noise on a cone; torn cut-out edges; no gas between fronts, no cooling tail, no cavity wall touched by the flow; the disc shadow is two hard black wedges.
- Radio lobes: flaky, torn rims and loose specks outside the lobe; an even orange fill with brush strokes; the young inner pair is a white sausage with no hot spot; no shocked shell, no backflow, no mixing at the edge.
- Bent tail: best of the set, but combed like hair, with a clipped end and gashes.
- Lit cones: straight knife edges from the centre, and blotches cut by them.
- All: texture is noise wrapped on a shape, so nothing looks as if it moved there.

**1. Research, wide, before code:** at least 40 sources in `photoreal/docs/objects/jet-rendering-review.md`. Pictures studied closely: HH 34, 46/47, 47, 111, 211, 212, 1/2 (Hubble, Webb); M87, Cygnus A, Hercules A, 3C 31, Centaurus A, Fornax A, NGC 1265, MeerKAT and LOFAR lobes. Simulations: pulsed and precessing protostellar jets with cooling, relativistic MHD jets, backflow, kink and Kelvin-Helmholtz growth, recollimation shocks. How films and other renderers do fast gas. For each: what the eye sees, which physics makes it.
**2. Let flow make the shape.** Write your own small solvers and run them offline: axisymmetric and coarse 3D hydrodynamics with cooling, pulses, wander and a clumpy outer medium. Learn from them: front shapes, spacing, how fronts merge, sheets breaking into knots, cocoon and backflow, edge mixing. Then compare at least three ways to draw it at run time, in the same views: (a) a coarse flow solved once per object on the CPU in the background (allowed, like planet maps) with fine detail carried along its velocity; (b) a library of solved pieces, varied by seed; (c) improved closed forms. Choose by pictures and cost.
**3. Detail that belongs to the flow:** thin bright cooling sheets seen edge-on, broken unevenly; knots of very different sizes; bends and one-sided gaps; older fronts wide, faint and shredded; ambient gas swept up; threads only as wide and as many as maps show; soft outer edges that fade, never cut out.
**4. Light:** line colours by shock speed, each line at its own place behind the front; light from the star on the cavity walls with soft penumbra; beaming and ageing in radio; glow from the camera on linear light.
**5. Variety:** ten seeds side by side of each kind must look like ten objects.

**Test:** beside each real photograph, at the same size and blur, would a person pick ours as the fake at once? Say honestly, list why, and repeat. At least eight rounds. **Pictures:** young star jet far, middle, near; one front filling the frame; powerful double; plumes; bent tail; M87-like jet by eye and radio; lit cones; ten seeds; a clip in which gas visibly flows.
