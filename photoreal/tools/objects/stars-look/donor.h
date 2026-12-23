// The one surface of a companion that fills its Roche lobe, and the gas that leaves it. Used by others.h (feeding pair) and compact-look/feed2.cpp (white dwarfs, neutron stars, holes).
// Frame-free: the caller gives a direction from the star's centre, its own gravity and the heat that arrives, so both can keep their own frame, light and units.
#pragma once
#include "spots.h"
struct DonorSkin { f32 F, tb, gr, pen; };                     // F: own flux over the mean quiet flux; tb, gr: slow and cellular relief, which also mottle the heat taken in
static DonorSkin donor_skin(V u, f32 grav, const SpotMap *spots, f32 foot, f32 t, u32 seed) {      // grav: local gravity over its mean; foot: pixel size in radii
    Cell c = cells(u * 26 + noise3(u * 14, seed + 1) * .3f, seed + 2, t * .3f); f32 gr = (1 - expf(-sq(max(c.e, 0.f) / .62f))) * (.55f + .8f * c.id) - .50f + .22f * noise(u * 41, seed + 4), tb = fbm(u * 7, seed + 3, 4, .6f), pen = 0;
    f32 F = powf(grav, .32f) * (1 + .20f * gr + .07f * tb); if (spots) { Spot sp = spot_at(*spots, u, foot); F *= sp.T4 * (1 + .05f * sp.plage); pen = max(sp.pen, sp.um); } return {F, tb, gr, pen};
}
static inline f32 donor_mottle(const DonorSkin &s) { return 1 + .35f * s.tb + .30f * s.gr; }
// Gas of the stream at (side, z) off its axis; fl: place along it that rides with the gas; u: 0 at the star, 1 at the disc; scale: width over that of the first pair.
static f32 stream_gas(f32 fl, f32 side, f32 z, f32 u, f32 scale, u32 seed, f32 &tn, f32 &sheath) {
    f32 k = 1 / scale, cy = side * k, pz = z * k; tn = fbm(v3(fl * 16, cy * 42, pz * 42), seed + 301, 5, .62f); f32 tb = noise(v3(fl * 7, .5f, .5f), seed + 302), tm = noise(v3(fl * 20, cy * 30, pz * 30), seed + 304), wv = .010f * u * noise(v3(fl * 9, 3.5f, .5f), seed + 303);
    f32 w = mix(.036f, .017f, smooth(0, .6f, u)) * max(1 + .30f * tb * u + .22f * tm, .3f), rr = sqrtf(sq(cy - wv) + pz * pz * 1.2f) / w, core = expf(-rr * rr * 1.4f); sheath = .0035f * expf(-rr * 1.0f); return core * expf(1.1f * tn - .5f) + sheath * expf(.8f * tn);
}
