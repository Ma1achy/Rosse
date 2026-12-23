// Spots for any surface that can be named by a direction: the sphere, a flattened star, a Roche lobe. The same field model as the Sun's
// (buried poles) decides everything: where |Br| is strong is umbra, around it threads combed along the horizontal field, outside it plage.
#pragma once
#include "solar.h"
struct SpotMap { int np; const f32 *px, *py, *pz, *pq; f32 bpeak, tu, tp, width; u32 seed; const f32 *bmap = 0; int bv = 0, bu = 0; };                // tu, tp: umbra and penumbra over the quiet temperature; width: penumbral thread in radii
struct Spot { f32 T4, um, pen, plage, bz; };                                                                 // T4: flux over the quiet surface's
static V pole_field(const SpotMap &M, V p) {
    if (M.bmap) { V n = unit(p); f32 v = clamp((asinf(clamp(n.z, -1, 1)) / PI + .5f) * M.bv - .5f, 0, M.bv - 1.001f), u = (atan2f(n.y, n.x) / (2 * PI) + .5f) * M.bu - .5f; if (u < 0) u += M.bu; int i = v, j = min((int)u, M.bu - 1), k = (j + 1) % M.bu; f32 a = u - j, b = v - i; const f32 *q = M.bmap + (size_t)3 * i * M.bu, *w = q + 3 * M.bu; j *= 3; k *= 3; f32 o[3]; for (int c = 0; c < 3; c++) o[c] = (q[j + c] * (1 - a) + q[k + c] * a) * (1 - b) + (w[j + c] * (1 - a) + w[k + c] * a) * b; return v3(o[0], o[1], o[2]); }      // field on a latitude-longitude map, made by the caller
    f32 bx = 0, by = 0, bz = 0; 
#pragma omp simd reduction(+ : bx, by, bz)
    for (int i = 0; i < M.np; i++) { f32 x = p.x - M.px[i], y = p.y - M.py[i], z = p.z - M.pz[i], d = x * x + y * y + z * z, k = M.pq[i] / (d * sqrtf(d)); bx += k * x; by += k * y; bz += k * z; } return v3(bx, by, bz); }
static Spot spot_at(const SpotMap &M, V n, f32 foot) {   // n: direction from the star's centre, turning with it; foot: pixel size in radii
    Spot o = {1, 0, 0, 0, 0}; if (!M.np) return o; V B = pole_field(M, n); o.bz = dot(B, n); f32 ab = fabsf(o.bz) / M.bpeak; if (ab < .012f) return o; f32 k = 1 / (12 * M.width);
    f32 lump = fbm(n * k, M.seed + 31, 4, .6f); o.plage = smooth(.012f, .10f, ab) * sat(.45f + .55f * lump);
    if (ab > .10f) {
        auto dir = [&](V p) { V q = pole_field(M, p); return unit(q - p * dot(q, p)); }; f32 w = max(M.width, .85f * foot), seen = smooth(1.6f * M.width * 6, M.width * 1.5f, foot); f32 f1 = 0, f2 = 0;
        if (seen > .01f) { f1 = comb(n, w, w * 11, M.seed + 33, 0, dir) * seen; f2 = comb(n, w * 2.4f, w * 22, M.seed + 34, 0, dir) * seen; }
        f32 fil = .72f * f1 + .5f * f2; o.pen = smooth(.17f, .27f, ab * (1 + .18f * lump) + .005f * f1 + .010f * f2); f32 br = ridge(n * (k * .62f), M.seed + 36, 2, .5f, 1.f) * smooth(4 * M.width * 6, M.width * 4, foot); o.um = smooth(.54f, .72f, ab * (1 + .15f * lump) - .25f * smooth(.6f, .88f, br) + .028f * f1 + .024f * f2);
        f32 dots = max(0.f, noise(n * (.5f / M.width), M.seed + 37) - 1.2f) * seen; f32 p4 = sq(sq(M.tp)) * max(1 + .15f * clamp(fil, -1.6f, 1.6f), .4f), u4 = sq(sq(M.tu)) * (1 + .5f * dots + .2f * lump); o.T4 = mix(mix(1.f, p4, o.pen), max(u4, .02f), o.um);
    }
    o.plage *= 1 - o.pen; return o;
}

// A plain star: a sphere or a flattened one, cells, spots, hot patches where gas lands, and an optional flat disc of dust round it.
struct Ball { f32 T, cell, rms, life, t, dark; int hazy; const SpotMap *spots; int nhot; const f32 *hot; f32 rin, rout, tdust, taudisc; u32 seed; };      // hot rows: direction, 1/e radius, temperature, flattening, 0, 0
