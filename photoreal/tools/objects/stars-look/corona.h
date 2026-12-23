// Gas above the surface, all as functions of the field line through a point: hot loops, rain, spicules, prominences, flares.
#pragma once
#include "solar.h"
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
// Spicules and fibrils standing in the low shell. Threads start at the network, lean with the canopy field and thin out with height.
static f32 spicule_density(const Star &S, V p, f32 px, V lean) {
    f32 h = (len(p) - 1) * S.mm; if (h < 0 || h > 14) return 0; V n = unit(p);
    f32 k = h / S.mm; V foot = unit(n - lean * (k * (.55f + .05f * h))); f32 w = max(.26f, .7f * px * S.mm) / S.mm;
    f32 web = sat(.5f + .5f * noise(foot * (1.6f / S.super_), S.seed + 52)); f32 bush = .5f * noise(foot * (1 / (.0032f * 696 / S.mm)), S.seed + 53);
    f32 top = 3.6f + 5.0f * web + 2.2f * bush; f32 base = expf(-sq(h / 1.3f)) * .9f; f32 tm = S.t;
    f32 v = slots(tm, .14f, S.seed + 51, [&](u32 s) { return noise(foot * (1 / w), s) + .5f * noise(foot * (.41f / w), s + 3); }); f32 rise = slots(tm, .14f, S.seed + 57, [&](u32 s) { return noise(foot * (.6f / w), s); });
    f32 t = smooth(1.0f, 1.9f, v) * 3.2f; f32 ht = top * (.75f + .45f * rise); return base + 1.15f * t * smooth(ht, .35f * ht, h) * expf(-h / 6.5f);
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
static Hot loop_state(const Star &S, V p) {
    for (const Box &B : boxes) {
        f32 a, b, c; if (!box_coord(B, p, a, b, c)) continue; int i = min((int)a, B.n - 2), j = min((int)b, B.n - 2), k = min((int)c, B.nh - 2); f32 x = a - i, y = b - j, z = c - k; f32 o[10] = {0}, near_ = -1; const f32 *q0 = 0; f32 spread = 0; bool mixd = false; const f32 *q[8]; f32 w[8];
        for (int m = 0; m < 8; m++) { q[m] = &B.v[10 * (((size_t)(k + (m >> 2)) * B.n + j + ((m >> 1) & 1)) * B.n + i + (m & 1))]; w[m] = ((m & 1) ? x : 1 - x) * ((m & 2) ? y : 1 - y) * ((m & 4) ? z : 1 - z); if (w[m] > near_) near_ = w[m], q0 = q[m]; }
        for (int m = 0; m < 8; m++) { if (w[m] < .02f) continue; mixd |= q[m][9] != q0[9]; spread = max(spread, fabsf(q[m][0] - q0[0]) + fabsf(q[m][1] - q0[1]) + fabsf(q[m][2] - q0[2])); }
        if (mixd || spread > 14 * B.half * 2 / B.n) { if (box_exact && B.half < .6f) return loop_exact(S, p); for (int m = 0; m < 10; m++) o[m] = q0[m]; }
        else for (int m = 0; m < 8; m++) for (int l = 0; l < 10; l++) o[l] += w[m] * q[m][l];
        Hot H; H.live = true; H.l.foot = H.foot = unit(v3(o[0], o[1], o[2])); H.l.other = v3(o[3], o[4], o[5]); H.l.s = o[6]; H.l.L = o[7]; H.fb = o[8]; H.l.open = o[9] > .5f; H.l.apex = 0; return H;
    }
    return loop_exact(S, p);
}
static void hot_gas(const Star &S, const Hot &H, f32 h, f32 px, f32 along, f32 *o) {
    if (h * S.mm > 420 || (H.l.open && H.fb < 12 && h * S.mm > 160)) return; f32 mm = S.mm, w0 = .60f / mm; V f = H.foot; f32 L = max(H.l.L, .006f), b = H.fb;
    f32 spot = smooth(S.bpeak * .75f, S.bpeak * .4f, b);                                                                       // umbral feet stay dark
    f32 ar = smooth(12, 160, b) * mix(.15f, 1.f, spot);
    f32 w = max(w0, .45f * px);
    auto strands = [&](u32 s) { V q = f * (1 / w); return .55f * noise(q, s) + .75f * noise(q * .42f, s + 1) + .75f * noise(q * .15f, s + 2); };
    f32 sv = slots(S.t, .9f, S.seed + 71, strands), tv = slots(S.t, 1.6f, S.seed + 75, [&](u32 s) { V q = f * (1 / w); return .8f * noise(q * .8f, s) + .6f * noise(q * .2f, s + 1); });
    f32 act = expf(1.35f * sv - .85f); f32 half = .5f * L * S.mm * 1e8f;
    if (!H.l.open) {
        f32 F = 1.25e7f * S.heat * powf(b / 300, .9f) * powf(.09f / max(L, .02f), .65f) * act; F *= ar; F += 2.2e5f * powf(S.heat, .5f) * (.6f + .8f * smooth(4, 40, b)) * expf(.5f * sv);
        f32 e = F / half, pr = powf(e * powf(half, .833f) / 9.8e4f, .857f), T = 1400 * cbrtf(pr * half) * expf(.42f * tv), ne = pr / (2 * 1.38e-16f * T); ne = min(ne, 6e10f);
        f32 Hp = 47.f * (T / 1e6f); f32 em = sq(ne / 1e9f) * expf(-2 * h * mm / Hp);
        respond(T, em, o);
        f32 foot = expf(-sq((h * mm - 2.2f) / 1.6f)) * smooth(1.6e6f, 3e6f, T);                                                 // moss: the thin cool feet of hot loops, spongy
        if (foot > .01f) { f32 sp = smooth(-.5f, 1.1f, noise(f * (mm / 1.6f), S.seed + 79)); respond(7.5e5f, em * foot * 1.3f * sp, o); respond(1.2e6f, em * foot * .6f * sp, o); }
        // Rain: some strands cool all the way and drop beads along the line.
        f32 wet = smooth(.75f, 1.5f, tv + .3f) * smooth(.05f, .14f, L) * ar; if (wet > 0) { f32 x = (H.l.s * mm + S.t * 260) / 3.2f; f32 bead = smooth(.4f, 1.6f, noise(v3(x, f.x / w * .7f, f.y / w * .7f + f.z / w * .7f), S.seed + 81)); o[B304] += 26 * wet * bead * act; o[BHA] += .9f * wet * bead; }
    } else {
        f32 pl = fbm(f * (mm / 9.f), S.seed + 83, 3), ray = noise(f * (mm / 2.6f), S.seed + 84); f32 em = .014f * expf(1.1f * pl + .5f * ray) * expf(-2 * h * mm / 42.f); respond(8.5e5f, em, o);
        f32 fan = smooth(25, 260, b) * spot; f32 em2 = 26 * powf(S.heat, .6f) * fan * expf(1.5f * sv - .9f) * expf(-2 * h * mm / (34.f)); respond(7.2e5f * expf(.12f * tv), em2, o);          // cool fans at region edges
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
