# Planet weather: reference implementation

Second pass. Design, sources, costs and faults: `photoreal/docs/objects/planet-weather-2.md` (first pass: `planet-weather.md`). Pictures and clips: branch `cloud/planet-weather-2-images`.

Weather as fields of properties, put on the places of `../ground-close` with the plants of `../living-ground` and the clouds of `../planet-clouds`. Needs Rust, Node 22 and Python with NumPy and Pillow; ffmpeg for clips. No packages are fetched. Commands and the list of files are in section 11 of the document.

`bow.py` and `shots/*.rec` belong to the first pass and its host `one-world/world`, which no longer builds against this folder; they stay as a record.
