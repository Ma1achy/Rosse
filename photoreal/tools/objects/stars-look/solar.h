// The magnetic star: field, photosphere, hair-like chromosphere, corona. Lengths in stellar radii, field in gauss, time in hours.
#pragma once
#include "base.h"
struct Star {
    // Field: a dipole, buried poles (with images on the source surface) and divergence-free twists.
    int np; const f32 *px, *py, *pz, *pq; V m; f32 rss;
    int nt; const f32 *tw;                 // twists: axis xyz, angle, radius, height (6 each)
    u32 seed; f32 t;                       // hours
    f32 mm;                                // radius in Mm
    f32 gran, gran_rms, gran_life;         // granule size (radii), rms flux contrast, life (hours)
    f32 super_, fib;                       // supergranule size, fibril width (radii)
    f32 t0, tu, tp, bpeak, qnet;           // K: quiet, umbra, penumbra; spot peak field; quiet network field
    const f32 *tab; int nT, nM; f32 x0, dx; // rgb table [T][mu][3], 1/T spacing
    f32 heat, tcor;                        // coronal heating scale, quiet corona temperature
    f32 spic;                              // spicule scale against the Sun
    f32 flare[8];                          // position xyz (unit), start time (h), size (radii), strength, -, -
};
static inline V table(const Star &S, f32 T, f32 mu) {
    f32 u = clamp((1 / T - S.x0) / S.dx, 0, S.nT - 1.001f), w = clamp(mu, 0.f, 1.f) * (S.nM - 1); w = min(w, S.nM - 1.001f); int i = (int)u, j = (int)w; f32 a = u - i, b = w - j; V o; f32 *q = &o.x;
    for (int c = 0; c < 3; c++) { const f32 *r = S.tab + c; int n = S.nM * 3; q[c] = expf(mix(mix(r[i * n + j * 3], r[i * n + j * 3 + 3], b), mix(r[(i + 1) * n + j * 3], r[(i + 1) * n + j * 3 + 3], b), a)); }
    return o;
}
static V Bfield(const Star &S, V p) { TALLY(nF);
    f32 r2 = dot(p, p), r = sqrtf(r2); V b = p * (3 * dot(p, S.m) / (r2 * r2 * r)) - S.m * (1 / (r2 * r) - 1 / (S.rss * S.rss * S.rss));
    f32 bx = 0, by = 0, bz = 0; const f32 *X = S.px, *Y = S.py, *Z = S.pz, *Q = S.pq;
#pragma omp simd reduction(+ : bx, by, bz)
    for (int i = 0; i < S.np; i++) { f32 x = p.x - X[i], y = p.y - Y[i], z = p.z - Z[i], d = x * x + y * y + z * z, k = Q[i] / (d * sqrtf(d)); bx += k * x; by += k * y; bz += k * z; }
    return b + v3(bx, by, bz);
}
// Twist: turn the space about each axis by an angle that depends only on the distance from the axis and the height. The turned
// field is still exactly divergence-free, because the turn keeps volumes. The angle vanishes at the surface, so spots stay put.
static V untwist(const Star &S, V p, f32 sgn) {
    f32 r = len(p);
    for (int a = 0; a < S.nt; a++) {
        int i = sgn < 0 ? a : S.nt - 1 - a; const f32 *w = S.tw + 6 * i; V k = v3(w[0], w[1], w[2]); f32 c = dot(p, k); if (c <= 0) continue;
        f32 rho2 = max(dot(p, p) - c * c, 0.f), h = c - 1; if (rho2 > 9 * w[4] * w[4]) continue; f32 u = max(h, 0.f) / w[5]; f32 ang = w[3] * expf(-rho2 / (w[4] * w[4])) * u / (1 + u * u);
        if (fabsf(ang) > 1e-4f) p = rotaxis(p, k, sgn * ang);
    }
    return p;
}
struct Line { V foot, other; f32 s, L, apex; bool open; };   // foot: the + end (or the solar end of an open line); s: arc length to foot
static bool walk(const Star &S, V p, f32 dir, V &end, f32 &L, f32 &apex) {
    L = 0; apex = 0;
    for (int n = 0; n < 160; n++) {
        f32 r = len(p), h = r - 1; apex = max(apex, h); if (h <= 0) { end = p * (1 / r); return true; } if (r > S.rss) { end = p; return false; }
        f32 ds = clamp(.22f * h + .0016f, .0016f, .12f); V k = unit(Bfield(S, p)); V q = p + k * (.5f * dir * ds); k = unit(Bfield(S, q)); V z = p + k * (dir * ds); f32 rz = len(z);
        if (rz < 1) { f32 f = h / max(h - (rz - 1), 1e-9f); end = unit(mix(p, z, f)); L += ds * f; return true; }
        p = z; L += ds;
    }
    end = unit(p); return false;
}
static Line trace(const Star &S, V p) {
    Line l; V q = untwist(S, p, -1); f32 r = len(q); if (r > S.rss) { q = q * (S.rss * .999f / r); }
    V a, b; f32 la, lb, ha, hb; bool ca = walk(S, q, -1, a, la, ha), cb = walk(S, q, 1, b, lb, hb);
    l.open = !(ca && cb); l.apex = max(ha, hb); l.L = la + lb;
    if (ca) { l.foot = a; l.other = b; l.s = la; } else { l.foot = b; l.other = a; l.s = lb; }
    if (!ca && !cb) l.foot = unit(q);
    return l;
}
// ---- surface patterns ------------------------------------------------------------------------------------------------------
// Horizontal field of the low canopy: the regions' own field plus the quiet network, whose potential is a smooth noise.
static V canopy(const Star &S, V n, f32 h) {
    V b = Bfield(S, n * (1 + h)); f32 k = 1 / (S.super_ * 1.15f); f32 e = .06f / k; V a, c; frame(n, a, c); u32 s = S.seed + 211; V N = n * k + noise3(n * (k * .45f), s + 9) * .35f;
    f32 f0 = fbm(N, s, 2, .3f), fa = fbm(N + a * (e * k), s, 2, .3f), fc = fbm(N + c * (e * k), s, 2, .3f); V g = (a * (fa - f0) + c * (fc - f0)) * (1 / (e * k));
    return b - n * dot(b, n) - g * (S.qnet);
}
// Threads combed along a tangent field: average isotropic noise along the stream line (line integral convolution). Unit variance.
template <class D> static f32 comb(V n, f32 w, f32 L, u32 s, f32 shift, D dir) {
    int N = (int)clamp(L / (w * .75f), 3, TILE ? 7 : 22); f32 ds = L / N, sum = 0, ww = 0; f32 k = 1 / w;
    for (int sg = -1; sg <= 1; sg += 2) {
        V p = n, d = dir(p) * (f32)sg;
        for (int i = (sg < 0); i <= N; i++) {
            f32 u = i / (f32)(N + 1), g = 1 - u * u; f32 q = noise(p * k + v3(shift, 0, 0), s); sum += g * q; ww += g * g;
            if (i % 3 == 2) { V e = dir(p) * (f32)sg; if (dot(e, d) < -.3f) break; d = e; } p = unit(p + d * ds);
        }
    }
    return sum / sqrtf(ww) * .82f;
}
struct Surf { f32 T, fac, um, pen, bz; };
// Granules: rounded bright cells, soft lanes of uneven width, some splitting, torn at the edges by small turbulence.
static f32 granules(const Star &S, V n, f32 foot, f32 *height = 0) {
    f32 g = S.gran, fade = expf(-sq(foot / (.55f * g))); if (fade < .01f) { if (height) *height = 0; return 0; }
    V p = n * (1 / g); u32 s = S.seed + 11; V w = noise3(p * .55f, s + 1) * .20f; V q = p + w + noise3(p * 2.1f + w, s + 2) * .085f;
    f32 fine = expf(-sq(foot / (.12f * g))); if (fine > .02f) q += noise3(p * 6.3f, s + 3) * (.022f * fine);
    Cell c = cells(q * .80f, s + 4, S.t / S.gran_life * .5f);
    f32 lane = .20f + .20f * (.5f + .5f * clamp(noise(p * .7f, s + 5), -1, 1));                              // lanes open and close
    f32 up = 1 - expf(-sq(max(c.e, 0.f) / lane)); f32 split = smooth(.55f, .85f, c.phase) * (c.id > .45f) * expf(-sq(c.d / .17f)) * .75f;   // old large cells darken in the middle and break
    f32 body = .70f + .62f * c.id + .16f * noise(p * 2.7f + w * 3, s + 6) + .06f * fine * noise(p * 7.1f, s + 7); f32 rim = .10f * expf(-sq((c.e - 1.7f * lane) / (.8f * lane)));
    f32 v = up * (body - split + rim) + (1 - up) * (.12f + .16f * noise(p * 1.7f, s + 8)); f32 meso = .10f * noise(p * .23f, s + 9);
    if (height) *height = up * (1 - split); return fade * ((v - 0.4651f) / 0.3673f + meso);
}
static f32 network(const Star &S, V n, f32 sharp) {   // bright web where supergranules meet; broken into clumps
    V p = n * (1 / S.super_); V q = p + noise3(p * 1.3f, S.seed + 21) * .22f + noise3(p * 4.1f, S.seed + 22) * .07f; Cell c = cells(q * .8f, S.seed + 23, S.t / 30.f);
    return expf(-sq(max(c.e, 0.f) / sharp)) * sat(.55f + .55f * noise(p * 3.f, S.seed + 24));
}
static Surf surface(const Star &S, V n, f32 foot, f32 mu, f32 *relief = 0) {
    Surf o; f32 hz = 0, g = granules(S, n, foot, &hz); V b = Bfield(S, n); f32 bz = dot(b, n), ab = fabsf(bz) / S.bpeak; V bh = b - n * bz; f32 inc = len(bh) / (fabsf(bz) + 1.f);
    f32 pen = 0, um = 0, fil = 0; f32 lump = 0;
    if (ab > .06f) {
        // The outline: broad lobes from noise, then fringes that follow the filaments, so nothing is a saw-tooth.
        f32 kd = 1 / (.010f * 696.f / S.mm * max(S.bpeak / 3000, .5f)); lump = fbm(n * kd, S.seed + 31, 4, .6f); f32 w = max(.00026f * 696 / S.mm, .85f * foot);
        auto dir = [&](V p) { V q = Bfield(S, p); return unit(q - p * dot(q, p)); };
        fil = comb(n, w, w * 13, S.seed + 33, S.t * .22f, dir); f32 fil2 = comb(n, w * 2.6f, w * 26, S.seed + 34, 0, dir);
        f32 e = ab * (1 + .20f * lump) + .016f * fil + .028f * fil2; pen = smooth(.215f, .275f, e);
        f32 bridge = ridge(n * (kd * .62f), S.seed + 36, 2, .5f, 1.0f); f32 u = ab * (1 + .16f * lump) - .34f * smooth(.60f, .88f, bridge) + .03f * fil + .025f * fil2; um = smooth(.50f, .66f, u);
        fil = .72f * fil + .5f * fil2;
    }
    f32 quiet = 1 - pen; f32 T4 = sq(sq(S.t0)) * max(1 + S.gran_rms * g * quiet, .25f);
    f32 inner = smooth(.28f, .6f, ab); f32 tp4 = sq(sq(S.tp)) * max(.92f + .30f * clamp(fil, -1.6f, 1.6f) * (.8f + .5f * inner), .30f);
    f32 dots = max(0.f, noise(n * (1 / (.00055f * 696 / S.mm)), S.seed + 37) - 1.2f); f32 tu4 = sq(sq(S.tu)) * (1 + .55f * dots + .22f * lump);
    T4 = T4 * (1 - pen) + pen * (tp4 * (1 - um) + um * max(tu4, .3f * sq(sq(S.tu)))); o.T = powf(T4, .25f);
    // Faculae: small flux tubes in the lanes around spots and along the network, bright toward the limb.
    f32 web = network(S, n, .16f); f32 plage = smooth(.006f, .10f, ab) * (1 - pen); f32 clump = sat(.5f + .5f * fbm(n * (1 / (.35f * S.super_)), S.seed + 38, 3));
    f32 thread = sat(.35f + .65f * (1 - hz) + .3f * noise(n * (1 / max(.5f * S.gran, 1.5f * foot)), S.seed + 39)); o.fac = sat(plage * clump * 1.5f + .22f * web * (S.qnet > 0)) * thread; o.um = um; o.pen = pen; o.bz = bz;
    if (relief) *relief = hz; return o;
}
