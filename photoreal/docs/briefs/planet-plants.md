# planet-plants: grass, trees and everything that grows

Read `PLANETS.md`. Branch from `origin/cloud/planet-surfaces`; fetch `origin/cloud/planet-land` (ground) and `origin/cloud/planet-ocean` (wind field) as they appear. Before then, use a plain height field and a simple wind behind the same interface.

**Fault to fix.** Plants are flat green paint on bumps.

**1. Research first:** at least 25 sources in `photoreal/docs/objects/plant-rendering-review.md`. Growth (space colonisation, self-organising trees by Palubicki, L-systems, Weber and Penn, Makowski on ecosystems, Deussen on plant communities), rendering (grass blades in Ghost of Tsushima, Horizon, Unreal Nanite foliage, SpeedTree, billboard clouds, Bruneton and Neyret on forests from ground to orbit, voxel and aggregate canopies, leaf light by PROSPECT and measured spectra), ecology (biomes by Whittaker, tree line, size and spacing laws, self-thinning). Looks, method, cost, faults, what we take; then a ranked choice.
**2. Where things grow.** From the climate, soil, water, slope and light maps: rainforest, broadleaf, conifer, savanna, steppe, tundra, desert scrub, marsh, mangrove, kelp. Communities with clearings, edges, river strips, tree lines, burn and wind damage, age and dead wood; seasons. Never even random scatter.
**3. The plants.** Grown from the seed by rules, each one different: trees by species rules shaped by light, wind and crowding; bushes, ferns, reeds, flowers, moss, lichen, fallen leaves, roots; grass as real blades with clumps, bend and mixed ages. Bark and leaves with measured colour, light through leaves, shine.
**4. Moving in the wind.** Trunk, branch, leaf and blade each move by their own stiffness in the shared wind field, so gusts can be seen crossing a field.
**5. Every distance.** Blades and leaves near, simpler shapes, then canopy volume, then reflectance statistics from orbit. Height, cover, colour and shadow conserved between levels; no pop, shimmer, visible card or repeat. This decides whether the job succeeds: plan it first. Portable WebGPU only: compute culling, indirect draws, no mesh shaders. Millions visible, a few built. Report triangles, samples, memory and passes for each level.
**6. Other worlds.** The record decides whether life exists. Where it does: gravity sets height, star spectrum sets leaf colour, air sets sway. Stay within published theory and label it theoretical. Off by default for worlds like Mars.

**Pictures:** a meadow at blade height with low sun; inside a forest; forest edge, hillside and valley from a plane; the same valley at five distances out to orbit; savanna; conifers at the snow line; one plant of ten species; a world under a red star. Clips: wind crossing grass, and a drop from orbit to the meadow.
