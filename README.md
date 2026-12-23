# Lens check: pictures in which wrong bending is obvious

Made by `photoreal/tools/objects/lens-check/` on `cloud/lens-check`. Findings: `photoreal/docs/objects/lens-check.md` there. Code under test: `lensing-system` after the fixes made on that branch (CPU, double precision), except where a sheet says `cloud/metrics`.

**How to read a sheet.** Four parts: no lens, our lensed picture, the same with exact lines on top, and the error in pixels of a 3024-pixel, 60° picture. On the grid, right is red, left blue, above bright, below dark, and zero is dead behind the hole. Cyan lines must sit on the white ones and the magenta curve on the black edge. Contours: grey 0.001, white 0.01, yellow 0.1, red 1 pixel. Errors rise at the very edge of a shadow because the whole sky is squeezed there; on the screen they are tiny.

| Sheet | Shows |
|---|---|
| still-1 to still-7 | one hole, no spin, camera at r = 1000, 100, 30, 10, 6, 3.01, 2.1 GM/c². The last looks away from the hole |
| spin-A-where | spin 0.5, 0.9, 0.998 at r = 10, from the equator, 30° from the axis, the pole |
| skies-no-spin-a, -b; skies-spin-0.9-a, -b | coloured quarters, rings, checker, letters |
| dots | numbered points and all their images. Red circles: images our star solver does not find |
| charged-spin0, charged-spin0.6 | charged holes, traced by `cloud/metrics` |
| falling-in | falling from rest, r = 30 to 0.3, through the horizon, traced by `cloud/metrics` |
| hard-surface-R6, -R4 | a star-like body with numbered tiles |
| disc-spin0, disc-spin0.9 | a numbered disc: far side lifted, underside below |
| two-holes-10, two-holes-40 | static pair against the exact static pair |
| two-holes-orbiting-20 | static pair against an orbiting one: **does not match**, as the note explains. The reference is drawn at a quarter of the resolution |
| cluster, hole-in-galaxy-in-cluster | galaxy and cluster lenses; angles in arcseconds, pixels of 0.1 arcsec |
| joins-before-after | error maps before and after the repair of the joins |
