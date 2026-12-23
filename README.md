# Lens check: pictures in which wrong bending is obvious

Made by `photoreal/tools/objects/lens-check/` on `cloud/lens-check`. Findings: `photoreal/docs/objects/lens-check.md` there. Code under test: `lensing-system`, CPU reference in double precision.

Every sheet has four parts: the sky with no lens, our lensed picture, the same with exact lines on top, and the direction error in pixels of a 3024-pixel, 60° picture. The right half of the sky is red, the left blue, above is bright, below dark, so mirrored and swapped images show at once. Grid zero is dead behind the hole.

| Sheet | Shows |
|---|---|
| still-1 to still-7 | one hole without spin, camera at r = 1000, 100, 30, 10, 6, 3.01, 2.1 GM/c² (areal radius) |
| spin-A-where | spin 0.5, 0.9, 0.998 at r = 10, from the equator, 30° from the spin axis, and the pole |
