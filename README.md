# Planet air, clouds and weather: pictures

Made by `photoreal/tools/objects/planet-atmospheres/sheets.py` on `cloud/planet-atmospheres`; the design is `photoreal/docs/objects/planet-atmospheres.md` there. No photograph is used anywhere. Light is computed in ten wavelengths, white-balanced to daylight, exposed, and passed through a film curve; no glow is painted on. Land and sea are stand-ins for the `planet-surfaces` job.

**Whole planets (far and middle)**
- `earth-globe`, `earth-crescent`: an Earth-like world, day 20 and 23 of one seed. Fronts, comma clouds, tropical clusters, sheets of low cloud, hurricanes, sun glint.
- `approach`: the same world at one exposure from 512 pixels to a dot. Each size is drawn on its own; total light stays within 0.5 %.
- `jupiter-globe`, `jupiter-spot`: bands, festoons, the Great Red Spot and its wake. The bright band layout is from known jets; the eddies are not drawn, they come from tracing the wind.
- `jupiter-bands`: one weather field in visible, ultraviolet, a methane band and 5 um heat (false colour for the last three; the 5 um panel is a simple cloud-gap model).
- `saturn-hexagon`, `neptune-globe`.
- `family`: eight planets from gas, haze and ground alone, without weather. Haze colours were adjusted to measured albedos. Titan's haze reaches past its frame.

**Middle and near**
- `hurricane-orbit`: marched 3D cloud from 410 km up.
- `cumulus-ground`, `cloud-edge`, `clouds-low-star`, `thunderstorm`, `lightning`: marched voxel clouds.
- `skies`: eight skies from the ground, tables only. `mars-low-star`: where the tables are weakest.
- `low-star`: refraction, mirage, green flash. `rings`: the red ring of a lunar eclipse, and a transit limb.
- `aurora-orbit`, `aurora-ground`: real line colours over an airglow layer.

**Checks**
- `sky-errors`: the cheap sky and Hillaire's closure against Monte Carlo.
- `clouds-cheap-and-truth`: the cheap cloud light above, path tracing below, same voxels.
- `motion`: the same places through time: Earth-like days 20 to 60, Jupiter days 40 to 400.

**Known faults:** dark rims on some thin cloud edges; far cloud in shadow shows only as an outline in `thunderstorm`; cheap Mars sunset too white; no shadow shafts in the air; cloud edges in `clouds-low-star` lack light from neighbouring cloud; Saturn has no rings here.
