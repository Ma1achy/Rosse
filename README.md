# Planetary nebulae: picture sheets

Our own renders only, from `photoreal/tools/planetary` on branch `cloud/planetary`. Objects are seeds 1, 2, 3, ... in order, not picked.
`scene` uses the renderer's true-colour filters (F625W, F555W, F435W); `narrow` puts [N II] in red, H-alpha in green, [O III] and He II in blue, as most press pictures do.

- `1-first`: first version, before looking for faults.
- `2-better`: rims, layers, waists and threads corrected; 24 objects at 1000 x 1000 (`narrow`) and both sheets.
- `3-renderer`: frames from the WebGPU renderer itself (software graphics, 256 x 256), ideal camera, F625W, F555W, F435W.
