// Gas above the surface, all as functions of the field line through a point: hot loops, rain, spicules, prominences, flares.
#pragma once
#include "solar.h"
static f32 HAZE = 1;      // below 1: threads (threads.h) carry the strands, the march only the smooth gas between them, at this share
static int HAIR = 1;        // 0: H-alpha fibrils are threads, the surface keeps only what lies under them
static int PART = 0, AWAY = 0;
static int BLADES = 1;    // 0: spicules are threads, the march keeps the uneven layer they grow from
enum { B304, B171, B193, B211, B094, BHA, NB };
static const f32 RC[5] = {4.85f, 5.88f, 6.17f, 6.28f, 6.90f}, RW[5] = {.20f, .13f, .13f, .12f, .15f}, RA[5] = {2.2f, 3.0f, 1.0f, .6f, .055f};
static inline void respond(f32 T, f32 em, f32 *o) { f32 l = log10f(max(T, 1e4f)); for (int b = 0; b < 5; b++) o[b] += em * RA[b] * expf(-.5f * sq((l - RC[b]) / RW[b])); }

struct Prom { V mid, ax, up; f32 L, H, W, tilt, seed, phase; };          // spine along ax; lengths in radii; phase > 0: erupting
// Density of one prominence (1 = a dense thread). Curtains of falling threads, arches, feet, plumes; soft everywhere.
static f32 prom_density(const Star &S, const Prom &P, V p, f32 px, f32 &shade) {
    V side = cross(P.mid, P.ax); f32 z = len(p) - 1, x = dot(p, P.ax), y = dot(p, side); if (dot(p, P.mid) < 0 || z < -.001f || z > P.H * 1.7f || fabsf(x) > P.L * .62f) return 0;
    f32 mm = S.mm, X = x * mm, Z = z * mm, Hm = P.H * mm, Lm = P.L * mm, Wm = P.W * mm; u32 s = (u32)P.seed;
    f32 curve = .10f * Lm * sinf(2.6f * X / Lm + P.seed) + .035f * Lm * sinf(8.f * X / Lm + 2 * P.seed) + P.tilt * Z; f32 Y = y * mm - curve; if (fabsf(Y) > 5 * Wm) return 0;
    V q = v3(X, Y * 1.0f, Z); V w1 = noise3(q * (1 / (.62f * Hm)), s + 1) * (.10f * Hm), w2 = noise3(q * (1 / (.20f * Hm)), s + 2) * (.016f * Hm); w1.y *= .4f; w2.y *= .5f; q = q + w1 + w2;
    f32 u = 2 * X / Lm; f32 body = sqrtf(max(1 - u * u, 0.f)); f32 top = Hm * body * (.70f + .22f * noise(v3(X / (.6f * Hm), .5f, .5f), s + 3) + .12f * noise(v3(X / (.16f * Hm), .5f, 7.5f), s + 4));
    f32 zz = q.z / max(top, .1f); f32 env = smooth(1.12f, .55f, zz) * smooth(1.f, .8f, fabsf(u));
    f32 feet = smooth(.15f, .75f, noise(v3(q.x / (.40f * Hm), .3f, .4f), s + 5) + .55f); f32 low = smooth(.05f, .42f, zz); env *= mix(feet, 1.f, low);        // arches between legs
    f32 bub = noise(v3(q.x / (.30f * Hm), q.y / (.5f * Hm), q.z / (.42f * Hm)), s + 6); env *= smooth(-1.15f, -.1f, bub + .5f * zz);                            // rising dark plumes
    f32 th = Wm * (.35f + .25f * low); env *= expf(-sq(q.y / th)) ; if (env < .004f) return 0;
    f32 tw = max(.55f, .8f * px * mm); f32 fall = S.t * 40.f;                                                                                                 // 11 km/s drift, Mm per hour
    auto threads = [&](u32 sd) { V a = v3(q.x / tw, q.y / (2.2f * tw), (q.z + fall) / (13 * tw)); f32 lean = noise(v3(q.x / 14, 0, q.z / 11), s + 7); a.x += lean * 2.6f; return .75f * noise(a, sd + 11) + .6f * noise(a * v3(.37f, .5f, .55f), sd + 12) + .6f * noise(a * v3(.13f, .4f, .3f), sd + 13); };
    f32 n = threads(s); f32 fine = noise(v3(q.x / (tw * .5f), q.y / tw, q.z / (tw * 3)), s + 14); f32 d = expf(1.75f * n + .3f * fine - 1.35f); shade = zz; return env * d;
}
// Spicules: separate jets on a jittered lattice of feet, about one per square megametre. Heights are exponential, so the grass thins
// upward and single blades show at the top even though a tangent ray crosses 150 Mm of it. Each lives 7 minutes; bushes share a lean.
static f32 spicule_density(const Star &S, V p, f32 px, V lean) {
    f32 mm = S.mm, k = S.spic, h = (len(p) - 1) * mm / k; if (h < 0 || h > 14) return 0; V n = unit(p); V q = n * (mm / k);
    if (!BLADES) { f32 u = .5f + .5f * clamp(.8f * noise(q * .30f, S.seed + 57) + .5f * noise(q * .95f, S.seed + 58), -1, 1); return .65f * expf(-sq(h / (.40f + 2.0f * u * sat(.55f + .75f * sat(.5f + .5f * noise(q * .045f, S.seed + 52)))))); } V tilt = noise3(q * .22f, S.seed + 51) * .20f + lean * .22f; tilt = tilt - n * dot(tilt, n); V foot = q - tilt * h; f32 web = .55f + .75f * sat(.5f + .5f * noise(foot * .045f, S.seed + 52));
    f32 w = max(.13f, .55f * px * mm / k), o = .9f * expf(-sq(h / 1.5f)); if (h < .3f) return o; int X = (int)floorf(foot.x - .5f), Y = (int)floorf(foot.y - .5f), Z = (int)floorf(foot.z - .5f);
    for (int m = 0; m < 8; m++) { int a = X + (m & 1), b = Y + ((m >> 1) & 1), c = Z + (m >> 2); u32 h0 = hash(a, b, c, S.seed + 55); f32 u = S.t / .117f + h01(h0), g = floorf(u), f = u - g; u32 h1 = hash(a, b, c, S.seed + 56 + (u32)((int)g) * 977u);
        f32 top = (1.2f - 1.9f * logf(max(h01(h1), 1e-4f))) * web * 4 * f * (1 - f); if (h > top) continue; u32 h2 = h1 * 0x9e3779b1u ^ (h1 >> 13); V s = v3(a + h01(h2), b + h01(h2 * 0x2c1b3c6du), c + h01(h2 * 0x297a2d39u)); V d = foot - s; d = d - n * dot(d, n); V e = v3(h01(h2 * 0x8da6b343u) - .5f, h01(h2 * 0xd8163841u) - .5f, h01(h2 * 0xcb1ab31fu) - .5f); d = d - e * (h * .16f);
        f32 r2 = dot(d, d) / (w * w); if (r2 < 6) o += 5.f * expf(-r2) * smooth(top, .6f * top, h) * (.13f / w); }
    return o;
}
struct Hot { f32 em, T, hp; V foot; f32 fb; Line l; bool live; };
// State of the gas on one field line: heating follows the foot's field over the length; pressure and temperature by the loop scaling law.
static Hot loop_exact(const Star &S, V p) {
    Hot o; o.live = true; o.l = trace(S, p); V n = o.l.foot; f32 b = fabsf(dot(Bfield(S, n), n)); if (!o.l.open) b = sqrtf(b * (fabsf(dot(Bfield(S, o.l.other), o.l.other)) + 1)); o.fb = b; o.foot = n; return o;
}
// Connectivity boxes: for a grid over a patch of the shell, where the field line through each cell lands, how long it is and how
// far along we are. Smooth inside a flux system, so a coarse grid carries strands far thinner than its cells. Where neighbours
// land far apart (between flux systems) the line is followed afresh.
struct Box { V k, e, f; f32 half, top; int n, nh; std::vector<f32> v; };
static std::vector<Box> boxes; static int box_exact = 1;
static bool box_coord(const Box &B, V p, f32 &a, f32 &b, f32 &c) {
    f32 z = dot(p, B.k); if (z <= .05f) return false; a = dot(p, B.e) / z / B.half; b = dot(p, B.f) / z / B.half; f32 h = len(p) - 1; if (fabsf(a) >= .999f || fabsf(b) >= .999f || h >= B.top) return false;
    a = (a * .5f + .5f) * (B.n - 1); b = (b * .5f + .5f) * (B.n - 1); c = sqrtf(max(h, 0.f) / B.top) * (B.nh - 1); return true;
}
static Hot loop_state(const Star &S, V p) { TALLY(nL);
    for (const Box &B : boxes) {
        f32 a, b, c; if (!box_coord(B, p, a, b, c)) continue; int i = min((int)a, B.n - 2), j = min((int)b, B.n - 2), k = min((int)c, B.nh - 2); f32 x = a - i, y = b - j, z = c - k; f32 o[10] = {0}, near_ = -1; const f32 *q0 = 0; f32 spread = 0; bool mixd = false; const f32 *q[8]; f32 w[8];
        for (int m = 0; m < 8; m++) { q[m] = &B.v[10 * (((size_t)(k + (m >> 2)) * B.n + j + ((m >> 1) & 1)) * B.n + i + (m & 1))]; w[m] = ((m & 1) ? x : 1 - x) * ((m & 2) ? y : 1 - y) * ((m & 4) ? z : 1 - z); if (w[m] > near_) near_ = w[m], q0 = q[m]; }
        for (int m = 0; m < 8; m++) { if (w[m] < .02f) continue; mixd |= q[m][9] != q0[9]; spread = max(spread, fabsf(q[m][0] - q0[0]) + fabsf(q[m][1] - q0[1]) + fabsf(q[m][2] - q0[2])); }
        // The smooth haze has no strands to break, so it takes the plain average.
        if (HAZE >= 1 && (mixd || spread > 14 * B.half * 2 / B.n)) { if (box_exact && B.half < .6f) return loop_exact(S, p); for (int m = 0; m < 10; m++) o[m] = q0[m]; }
        else for (int m = 0; m < 8; m++) for (int l = 0; l < 10; l++) o[l] += w[m] * q[m][l];
        Hot H; H.live = true; H.l.foot = H.foot = unit(v3(o[0], o[1], o[2])); H.l.other = v3(o[3], o[4], o[5]); H.l.s = o[6]; H.l.L = o[7]; H.fb = o[8]; H.l.open = o[9] > .5f; H.l.apex = o[9]; return H;
    }
    return loop_exact(S, p);
}
static void hot_gas(const Star &S, const Hot &H, f32 h, f32 px, f32 along, f32 *o) {
    if (h * S.mm > 420 || (H.l.open && H.fb < 12 && h * S.mm > 160)) return; f32 mm = S.mm, w0 = .60f / mm; V f = H.foot; f32 L = max(H.l.L, .006f), b = H.fb;
    f32 spot = smooth(S.bpeak * .75f, S.bpeak * .4f, b);                                                                       // umbral feet stay dark
    f32 ar = smooth(12, 160, b) * mix(.15f, 1.f, spot);
    f32 w = max(w0, .45f * px);
    auto strands = [&](u32 s) { V q = f * (1 / w); if (HAZE < 1) return .45f * noise(q * .15f, s + 2) + .35f * noise(q * .06f, s + 3); return .55f * noise(q, s) + .75f * noise(q * .42f, s + 1) + .75f * noise(q * .15f, s + 2); };
    bool idle = Q < 1 && ar < .02f && !H.l.open; f32 sv = idle ? .6f * noise(f * (.3f / w), S.seed + 71) : slots(S.t, .9f, S.seed + 71, strands), tv = idle ? 0 : slots(S.t, 1.6f, S.seed + 75, [&](u32 s) { V q = f * (1 / w); return .8f * noise(q * .8f, s) + .6f * noise(q * .2f, s + 1); });
    f32 act = expf(1.35f * sv - .85f); f32 half = .5f * L * S.mm * 1e8f;
    if (!H.l.open) {
        f32 F = 1.25e7f * S.heat * powf(b / 300, .9f) * powf(.09f / max(L, .02f), .65f) * act; F *= ar; F += 2.2e5f * powf(S.heat, .5f) * (.6f + .8f * smooth(4, 40, b)) * expf(.5f * sv);
        f32 e = F / half, pr = powf(e * powf(half, .833f) / 9.8e4f, .857f), T = 1400 * cbrtf(pr * half) * expf(.42f * tv), ne = pr / (2 * 1.38e-16f * T); ne = min(ne, 6e10f);
        f32 Hp = 47.f * (T / 1e6f); f32 em = sq(ne / 1e9f) * expf(-2 * h * mm / Hp);
        if (HAZE < 1) { em *= HAZE * (1 - smooth(.02f, .45f, H.l.apex));     /* apex holds the open share of the box cell: fade, so no speckle where closed meets open */ em = em / (1 + em / 9.f); }
        respond(T, em, o);
        f32 foot = expf(-sq((h * mm - 2.2f) / 1.6f)) * smooth(1.6e6f, 3e6f, T);                                                 // moss: the thin cool feet of hot loops, spongy
        if (foot > .01f) { f32 sp = smooth(-.5f, 1.1f, noise(f * (mm / 1.6f), S.seed + 79)); respond(7.5e5f, em * foot * 1.3f * sp, o); respond(1.2e6f, em * foot * .6f * sp, o); }
        // Rain: some strands cool all the way and drop beads along the line.
        f32 wet = smooth(.75f, 1.5f, tv + .3f) * smooth(.05f, .14f, L) * smooth(.75f, .4f, L) * ar; if (wet > 0 && HAZE >= 1) { f32 x = (H.l.s * mm + S.t * 260) / 3.2f; f32 bead = smooth(.4f, 1.6f, noise(v3(x, f.x / w * .7f, f.y / w * .7f + f.z / w * .7f), S.seed + 81)); o[B304] += 6 * wet * bead * act; o[BHA] += .9f * wet * bead; }
    } else {
        f32 pl = fbm(f * (mm / 9.f), S.seed + 83, 3), ray = noise(f * (mm / 2.6f), S.seed + 84); f32 em = (HAZE < 1 ? .0011f * smooth(.4f, 1.f, H.l.apex) : .014f) * expf(1.1f * pl + .5f * ray) * expf(-2 * h * mm / 42.f); respond(8.5e5f, em, o);
        f32 fan = smooth(25, 260, b) * spot; f32 em2 = (HAZE < 1 ? 0.f : 1.f) * 26 * powf(S.heat, .25f) * fan * expf(1.5f * sv - .9f) * expf(-2 * h * mm / (34.f)); respond(7.2e5f * expf(.12f * tv), em2, o);          // cool fans at region edges
    }
}
// Flare: the lines that reconnect at time tr(L) have length L. Feet of lines reconnecting now are the ribbons; lines done earlier
// are filled with hot gas that cools through the bands. Everything follows from (line, time since onset).
static f32 flare_front(const Star &S, f32 dt) { return S.flare[4] * (.35f + 1.05f * (1 - expf(-dt / .35f)) + .10f * dt); }   // half-way out in 20 min, then slow
static bool flare_gas(const Star &S, const Hot &H, V p, f32 h, f32 px, f32 *o) {
    f32 st = S.flare[5], dt = S.t - S.flare[3]; if (st <= 0 || dt <= 0 || dt > 14) return false; V c = v3(S.flare[0], S.flare[1], S.flare[2]); if (H.l.open) return false;
    f32 dist = len(H.foot - c); if (dist > 2.2f * S.flare[4]) return false; if (dot(Bfield(S, H.foot), H.foot) * dot(Bfield(S, H.l.other), H.l.other) > 0) return false;
    f32 jit = 1 + .10f * noise(H.foot * (S.mm / 6.f), S.seed + 91) + .06f * noise(H.foot * (S.mm / 1.6f), S.seed + 92); f32 L = H.l.L * jit, Lf = flare_front(S, dt); if (L > Lf) return false;
    f32 a = S.flare[4]; f32 x = clamp((L / a - .35f) / 1.05f, 0.f, .985f); f32 tr = -.35f * logf(1 - x), age = max(dt - tr, 0.f) + .015f;            // hours since this line closed
    f32 w = max(.35f / S.mm, .45f * px); V q = H.foot * (1 / w); f32 sv = .8f * noise(q, S.seed + 93) + .8f * noise(q * .37f, S.seed + 94) + .5f * noise(q * .12f, S.seed + 95); f32 cool = expf(.30f * noise(q * .5f, S.seed + 96));
    f32 tc = .55f * cool * sqrtf(max(L / a, .2f)); f32 T = 2.2e7f / powf(1 + age / (.22f * tc), 1.75f); f32 em = 2600 * st * expf(1.0f * sv - .5f) * smooth(0, .05f, age) * expf(-age / (1.3f * tc)) * expf(-dt / 5);
    f32 Hp = 47.f * max(T, 2e6f) / 1e6f; f32 env = smooth(2.2f, 1.2f, dist / a); em *= env; respond(max(T, 5e4f), em * expf(-h * S.mm / Hp), o);
    if (T < 2.5e5f) { f32 bead = smooth(-.2f, 1.2f, noise(v3((H.l.s * S.mm + S.t * 260) / 4.f, q.x * .7f, q.y * .7f + q.z * .7f), S.seed + 97)); f32 f = expf(-sq((log10f(max(T, 1e3f)) - 4.6f) / .5f)); o[B304] += em * .02f * bead * f; o[BHA] += .0012f * em * bead * f; }
    return true;
}
// Ribbon light at a surface point: 1 on the front, with bright kernels.
static f32 ribbon(const Star &S, V n, f32 px, f32 &kernel) {
    kernel = 0; f32 st = S.flare[5], dt = S.t - S.flare[3]; if (st <= 0 || dt <= 0) return 0; V c = v3(S.flare[0], S.flare[1], S.flare[2]); if (len(n - c) > 2.1f * S.flare[4]) return 0;
    Line l = trace(S, n * 1.0018f); if (l.open) return 0; f32 b1 = dot(Bfield(S, l.foot), l.foot), b2 = dot(Bfield(S, l.other), l.other); if (b1 * b2 > 0) return 0;
    f32 jit = 1 + .10f * noise(l.foot * (S.mm / 6.f), S.seed + 91) + .06f * noise(l.foot * (S.mm / 1.6f), S.seed + 92); f32 L = l.L * jit, Lf = flare_front(S, dt), wd = .055f * S.flare[4];
    f32 u = (Lf - L) / wd; if (u < -.6f) return 0; f32 lead = expf(-sq(u / .35f)), trail = u > 0 ? expf(-u / 2.4f) * .5f : 0; f32 k = noise(l.foot * (S.mm / 1.1f), S.seed + 98 + (u32)(int)floorf(dt * 60)) ; f32 grain = expf(.7f * noise(n * (S.mm / .6f), S.seed + 99));
    f32 imp = expf(-dt / .5f) * smooth(0, .05f, dt) + .06f * expf(-dt / 3); kernel = lead * smooth(.7f, 1.9f, k) * imp * st; return st * imp * (lead + trail) * grain * smooth(2.0f, 1.3f, len(n - c) / S.flare[4]) * smooth(30, 200, fabsf(b1));
}
// ---- the quiet corona at 17.1 nm seen from far away ---------------------------------------------------------------------------------
// After a real frame (Solar Orbiter FSI 17.4 nm and AIA 17.1 nm, read from solar software packages): not a mottle but large areas of different
// brightness, wisps drawn out along a slowly turning direction, sinuous dark channels where the large-scale field changes sign, thin filaments in some of them, a few holes, and bright points.
static f32 large_field(const Star &S, V n) { V q = v3(n.x, n.y, n.z * 1.35f); q = q + noise3(q * 1.6f, S.seed + 301) * .16f; return noise(q * 2.1f, S.seed + 302) + .45f * noise(q * 4.3f, S.seed + 303) + .12f * noise(q * 11.f, S.seed + 304) + .9f * n.z * fabsf(n.z); }
struct Quiet { f32 light, hole, fil; };
static Quiet quiet_corona(const Star &S, V n, f32 px, f32 bz) {
    Quiet o; f32 mm = S.mm; V e, f; frame(n, e, f); const f32 h = .012f; f32 a = large_field(S, n), ax = (large_field(S, unit(n + e * h)) - a) / h, ay = (large_field(S, unit(n + f * h)) - a) / h; f32 g = sqrtf(ax * ax + ay * ay) + .8f; f32 dist = fabsf(a) / g;                 // distance to the line where the sign changes, in radii
    f32 ragged = 1 + .45f * noise(n * 9, S.seed + 311) + .3f * noise(n * 26, S.seed + 312); f32 seen = smooth(-.5f, .7f, noise(n * 3.1f, S.seed + 313)); f32 chan = expf(-sq(dist / (.030f * max(ragged, .35f)))) * seen;
    f32 along = noise(n * 5.2f, S.seed + 314) + .35f * noise(n * 31, S.seed + 315); f32 wf = max(.0062f * (1 + .5f * noise(n * 40, S.seed + 316) + .35f * noise(n * 90, S.seed + 317)), .5f * px); o.fil = expf(-sq((dist + .0025f * noise(n * 60, S.seed + 318)) / wf)) * smooth(.05f, .6f, along) * smooth(1.4f, .7f, fabsf(bz) / 90);
    // wisps: noise pulled out along the direction across the channels (arcades span them), torn by swirl
    V t = unit(e * ax + f * ay); V sw = noise3(n * 7, S.seed + 321) * .035f; auto wisp = [&](f32 k, u32 s, f32 pull) { V q = n + sw; f32 u = dot(q - n, t); (void)u; f32 sum = 0, ww = 0; for (int i = -3; i <= 3; i++) { f32 w = 1 - .12f * i * i * .5f; sum += w * noise((q + t * (i * pull / k)) * k, s); ww += w * w; } return sum / sqrtf(ww) * .8f; };
    f32 big = .62f * noise(n * 2.3f + v3(5, 0, 0), S.seed + 322) + .42f * noise(n * 5.1f, S.seed + 323); f32 m1 = wisp(15, S.seed + 324, .42f), m2 = px < .012f ? wisp(42, S.seed + 325, .40f) : 0, m3 = px < .005f ? wisp(105, S.seed + 326, .38f) : 0; f32 rough = smooth(-.8f, 1.2f, noise(n * 4.1f, S.seed + 327));      // texture is strong in some places, nearly absent in others
    f32 l = expf(.60f * big + (.15f + .30f * rough) * m1 + (.08f + .26f * rough) * m2 + (.04f + .20f * rough) * m3 - .22f);
    // bright points: small closed loops, clustered on the network
    V q = n * (mm / 60); int i = (int)floorf(q.x), j = (int)floorf(q.y), k = (int)floorf(q.z); f32 bp = 0; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { u32 hh = hash(i + x, j + y, k + z, S.seed + 331); f32 tt = S.t / 8 + h01(hh); hh = hash(i + x, j + y, k + z, S.seed + 332 + (u32)floorf(tt) * 31u); if (h01(hh) > .20f) continue; f32 life = sinf(PI * (tt - floorf(tt))); u32 h2 = hh * 0x9e3779b1u ^ (hh >> 13); V c = v3(i + x + h01(h2), j + y + h01(h2 * 0x2c1b3c6du), k + z + h01(h2 * 0x297a2d39u)); V d = q - c; d = d - n * dot(d, n); V dir = unit(cross(n, v3(h01(h2 * 0x8da6b343u) - .5f, h01(h2 * 0xd8163841u) - .5f, h01(h2 * 0xcb1ab31fu) - .5f))); f32 sz = .045f + .085f * sq(h01(h2 * 0x5bd1e995u)); f32 r2 = (sq(dot(d, dir)) + sq(dot(d, cross(n, dir)) * 1.9f)) / (sz * sz); if (r2 < 9) bp += expf(-r2 * max(.35f, 1 + .5f * noise(q * 14, S.seed + 333))) * life * (1.2f + 5.f * sq(h01(h2 * 0x1b873593u))); }
    f32 pole = smooth(.86f, .94f, fabsf(n.z) + .035f * noise(n * 6, S.seed + 341) + .012f * noise(n * 24, S.seed + 342)); f32 gap = smooth(.42f, .98f, .62f * noise(n * 1.55f + v3(0, 3, 0), S.seed + 343) + .17f * noise(n * 7, S.seed + 344) + .08f * noise(n * 24, S.seed + 345) - .0f) * smooth(50, 20, fabsf(bz)); o.hole = max(pole, gap);      // holes: placed by the large-scale pattern, not solved for
    l *= 1 - .50f * chan; l = mix(l, .12f + .24f * l, o.hole); l += bp * .75f; o.light = l; return o;
}
