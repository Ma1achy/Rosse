// The mat: black cells that hang over a star. A single number field f(place, time) says how good a place is and what the flow has made of it; the cover asked for
// decides how much of f shows, so a growing bloom only ever spreads from where it already is. Nothing here has a colour: the mat takes the same share of every wave.
#pragma once
#include "../stars-look/solar.h"
struct Mat { f32 cut, soft, thick;       // f above `cut` is covered; `soft` is how fast it thickens; `thick`: optical depth of a full mat
    f32 stir, days, h, H; u32 seed;      // turns of stirring, time (days), height of the layer and its depth (radii)
    f32 rot; };                          // 0 whole .. 1 foundering: holes open where the mat grew too thick to float, and run together
// Stream function of the large slow flow over the surface: giant cells, eddies thrown off the active belts, supergranules at the small end.
static f32 psi(V n, u32 s, f32 t) { V p = n + v3(.31f, .17f, -.23f) * (t * .010f); return .30f * noise(p * 2.6f, s) + .095f * noise(p * 6.3f + v3(0, 0, t * .021f), s + 1) + .018f * noise(p * 15.f + v3(t * .05f, 0, 0), s + 2); }
static V flow(V n, u32 s, f32 t) { V a, b; frame(n, a, b); const f32 e = .004f; f32 c = psi(n, s, t), x = (psi(unit(n + a * e), s, t) - c) / e, y = (psi(unit(n + b * e), s, t) - c) / e;
    f32 z = n.z, zonal = .55f * (z * z - .22f); return a * (y + zonal * sqrtf(max(1 - z * z, 0.f))) - b * x; }       // the equator runs ahead of the poles, as on the Sun
static f32 mat_field(const Star &S, const Mat &M, V n, f32 foot) {
    // Follow the flow back: what is here now was drawn out from there. Stirring makes long threads and curls out of round patches, as it does with algae.
    V p = n; const int N = 26; f32 dt = M.stir / N; for (int i = 0; i < N; i++) { f32 t = M.days - i * dt * 6; V v = flow(p, M.seed, t); V m = unit(p - v * (.5f * dt)); p = unit(p - flow(m, M.seed, t) * dt); }
    f32 big = fbm(p * 2.3f, M.seed + 11, 3, .62f), mid = fbm(p * 9.f, M.seed + 14, 3, .66f), f = .74f * big + .46f * mid;
    f32 k = S.super_; if (foot < .3f * k) f += .15f * fbm(p * 46.f, M.seed + 17, 3, .7f) * smooth(.3f * k, .1f * k, foot);
    // Small scale: drawn along the flow, gathered where the surface flow meets (the edges of supergranules).
    V q = n * (1 / k); Cell c = cells((q + noise3(q * 1.3f, S.seed + 21) * .22f) * .8f, S.seed + 23, S.t / 30.f); f32 web = expf(-sq(max(c.e, 0.f) / .34f)); f += .20f * (web - .35f) * smooth(1.2f * k, .4f * k, foot);
    // The field: loaded cells are charged and hang where it runs level (between the poles of a region); where it stands upright they slide out along it, and over dark spots there is too little light to float on.
    V b = Bfield(S, n); f32 bz = dot(b, n), bt = len(b - n * bz), a = fabsf(bz); f += .30f * smooth(12, 90, bt) * bt / (bt + 1.5f * a + 1) - 1.5f * smooth(120, 700, a);
    if (M.rot > 0) { V h = p + noise3(p * 21.f, M.seed + 31) * .018f; Cell a1 = cells(h * 13.f, M.seed + 32, 0), a2 = cells(h * 34.f, M.seed + 33, 0); f32 r1 = .50f * a1.id * M.rot, r2 = .62f * a2.id * M.rot;
        f32 hole = max(smooth(r1 + .10f, r1 - .06f, a1.d) * (a1.id > .25f), .85f * smooth(r2 + .12f, r2 - .08f, a2.d) * (a2.id > .4f)); f += M.rot * (.32f * expf(-sq((a1.d - r1 - .07f) / .06f)) * (a1.id > .25f) - 1.7f * hole); }      // what sank leaves a gap with a raised, crowded rim
    f -= .10f * fbm(n * 5.f, M.seed + 19, 2, .6f) * 1.f; return f;
}
// Depth of the mat where f passes the cut: dense threads, and a thin veil of scattered cells that reaches well beyond them.
static inline f32 mat_depth(const Mat &M, f32 f) { f32 x = max((f - M.cut) / M.soft, 0.f), v = max((f - M.cut) / M.soft + .9f, 0.f); return M.thick * .55f * x * x / (1 + x * x * .55f) + .055f * M.thick * v * v / (1 + v * v); }
// A thin layer of stacked black grains, seen at a slant: the way through is longer, but it is broken, so gaps stay (clumps of depth `q` each).
static inline f32 slant(f32 tau, f32 mu) { return tau / max(mu, .16f); }
