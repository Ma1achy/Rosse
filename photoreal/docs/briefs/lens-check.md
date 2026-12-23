# lens-check: pictures in which wrong bending is obvious

Read `COMMON.md`, `../objects/lensing.md`, `../objects/black-holes.md`, and on their branches `cloud/lensing-system`, `cloud/metrics`, `cloud/compact-objects` (code and tests). Start from `origin/cloud/lensing-system`. Do not trust those jobs' own tests: write the reference separately, from published formulas, and share no code with them.

**Why.** The owner looked at our lensed pictures and could not tell whether the bending is right or the background is odd. A star field or galaxy hides errors. Build skies in which they show, and prove or fix each case.

**1. Test skies**, all with no lens beside them: latitude and longitude grid centred on the line behind the lens; black and white checker; four coloured quarters (shows mirror images and swaps); rings coloured by angle from the axis (shows image order); one bright dot dead behind the lens and one dead behind the camera; a sparse list of numbered dots, each matched to every one of its images; a photograph-like picture with letters, so that flips can be read.

**2. Cases.** One still hole at 1000, 100, 30, 10, 6, 3.01 and 2.1 GM/c^2, and falling in; spins 0.5, 0.9, 0.998 from the equator, 30 degrees and the pole; charged hole; two holes near and far apart; one star-like mass with a solid surface; galaxy and cluster lens; hole inside a galaxy inside a cluster; source close behind the lens, beside it, and in front (must not bend); a disc drawn as a numbered checker so the raised far side and the under-image can be read; moving hole and moving camera.

**3. Truth to compare with.** Exact elliptic-integral deflection; Einstein ring angles of order 1, 2, 3 at finite distance; shadow edge for a static and for a zero-angular-momentum viewer at finite radius (Synge, Bardeen, Grenzebach, Perlick); analytic Kerr rays (Gralla and Lupsasca, Dexter and Agol); disc transfer curves (Luminet, Beckwith and Done, Cunningham); point, isothermal and NFW lens images, magnification and parity; time symmetry of paths; uniform sky stays uniform; energy, angular momentum and Carter constant kept. For two uncharged holes the medium used is an approximation: measure how far it is from a proper superposed or puncture metric and from published pictures of binary holes, and say where it may and may not be used.

**4. Where separate methods join** (strong inside, weak outside, stored sky, thin plane): draw the direction error as a map with contours in pixels at 3024x1890, still and along an approach and an orbit. A step, seam or change of slope at a join must be under 0.1 pixel. Check every compression of the path into a table or fewer steps in 32-bit as well.

**5. Background checks.** Real sky quality matters too: pole pinch, stretched or repeated texture, seams, blurry or blocky stored sky where the lens magnifies, wrong brightness, stars drawn at one image but not the other, doubled dust. Say whether an odd look in the present sheets comes from bending, background or plotting, sheet by sheet.

**6. Give the engine a permanent switch design:** a test sky as a normal parameter of the one pipeline, plus a small set of reference numbers and pictures for the test suite.

**Hand over:** `photoreal/docs/objects/lens-check.md` with a pass or fail table (case, truth, ours, error in pixels), fixes with tests on `cloud/lens-check`, and sheets on `cloud/lens-check-images`: each case as no lens, lensed, exact lines drawn on top, error map. Full-colour PNG, at least 1000 px per view. State failures plainly.
