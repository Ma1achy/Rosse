# Star-forming regions with and without crafted gas

CPU renders of Rosse's own galaxy (photoreal/tools/nebular/craft on branch cloud/pillars). Every pair is the same region, seed and view: `a` natural, `b` with crafted pieces. Regions are taken by a fixed stride through the scene's list, not picked by looks.

- `01-first-regions.png`: first four pairs, early version, 500 pixels each.
- `02-regions-*.png`: twelve pairs at 1000 x 1000 each, left natural, right with crafted pieces, regions 00 to 11.
- `03-close-views.png`: crafted trunks and globules (top two rows), jets, teardrop discs.
- `04-real-renderer.png`: one region in the real renderer without and with crafted pieces, then the CPU picture. Drawn in a scratch copy with `photoreal/docs/objects/birth-shear.patch` applied; the branch as it stands does not show this.
