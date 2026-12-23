# Galaxy census, second pass: pictures

Code and document: branch `cloud/galaxy-census-2`, `photoreal/docs/galaxy-census.md` (sections 7, 9 and 10).

- `live/before_after.png`: eight kinds of galaxy in the live renderer, 512 px, software WebGPU, same camera and instrument. Single frames in `live/before` and `live/after`.
- `sheets/`: painted from the record on the CPU. 48 random galaxies today and 3, 7 and 10 billion years back (one scale, one exposure); one life; cluster and empty region; showcase; a group at true distances; pairs about to join. `*_linear.npz` hold the linear light at half size.
- `rounds/`: how it got there, steps back included (`paint_3_worse.png`, `live_6_spiral.png`).

Still giving it away: painted galaxies are a little misty and dusty early ones tan rather than red; live dust lanes are faint, and very thick dust leaves a straight-edged dark patch.
