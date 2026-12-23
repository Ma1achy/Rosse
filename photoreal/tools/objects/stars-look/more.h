// Brown dwarf with cloud bands and aurora, white dwarf with a ring of rubble, nebula round a Wolf-Rayet star.
#pragma once
#include "others.h"
// Flux of convection cells of width `cell` (radii): zero mean, unit variance, no outlines. Used by every cool star seen whole.
static const f32 CELL_MEAN = 0.5989f, CELL_RMS = 0.3122f;
static f32 cell_flux(V n, f32 cell, u32 s, f32 t, f32 foot) {   // as in a real surface frame (DKIST): even bright plateaus, thin dark lanes that open and close, brighter rims, a few old cells splitting
    f32 fade = expf(-sq(foot / (.50f * cell))); if (fade < .02f) return 0; V p = n * (1 / cell); V w = noise3(p * .5f, s + 1) * .16f; V q = p + w + noise3(p * 1.7f + w, s + 2) * .055f; if (foot < .12f * cell) q += noise3(p * 6.1f, s + 3) * .012f;
    Cell c = cells(q * .80f, s + 4, t * .5f); f32 lane = .115f + .13f * sq(.5f + .5f * clamp(noise(p * .8f, s + 5), -1, 1)); f32 e = max(c.e, 0.f); f32 up = 1 - expf(-sq(e / lane)); f32 old = smooth(.60f, .85f, c.phase) * (c.id > .5f) * expf(-sq(c.d / .13f)) * .45f;
    f32 v = up * (.78f + .24f * c.id - old + .10f * noise(p * 2.3f + w * 3, s + 6) + .07f * expf(-sq((e - 1.6f * lane) / (.7f * lane)))) + (1 - up) * (.16f + .10f * noise(p * 1.6f, s + 8)); return fade * ((v - CELL_MEAN) / CELL_RMS);
}
// ---- brown dwarf ----------------------------------------------------------------------------------------------------------------
struct Brown { f32 tdeep, ttop, bands, t, tilt, az, oval, glow; u32 seed; };
static void brown_map(const Brown &B, V n, f32 foot, f32 *out) {      // cloud deck height and aurora light at a direction
    u32 s = B.seed;
    // jets: winds of alternating sign shear the clouds; two lives of the pattern are cross-faded so nothing winds up
    auto jet = [&](f32 z) { return noise(v3(3.3f, 1.7f, z * B.bands * .5f), s + 1); }; f32 sum = 0, sw = 0, wv = 0, storm = 0;
    for (int m = 0; m < 2; m++) { f32 u = B.t / 30 + .5f * m, k = floorf(u); u -= k; f32 w = sinf(PI * u); if (w < .02f) continue; u32 sk = s + (u32)((int)k * 17 + m) * 91u; f32 a = .55f * jet(n.z) * (u + .6f); V p = rotz(n, a); V g = noise3(p * v3(4, 4, 7), sk + 2) * .055f + noise3(p * v3(11, 11, 20), sk + 3) * .022f; V e = p + g;
        f32 f = .62f * noise(v3(e.x * 3.2f, e.y * 3.2f, e.z * 13), sk + 4) + .50f * noise(v3(e.x * 8, e.y * 8, e.z * 31), sk + 5) + .34f * noise(v3(e.x * 19, e.y * 19, e.z * 64), sk + 6); if (foot < .02f) f += .24f * noise(v3(e.x * 46, e.y * 46, e.z * 130), sk + 7); if (foot < .008f) f += .16f * noise(v3(e.x * 105, e.y * 105, e.z * 260), sk + 8); f32 turb = noise(p * 15 + g * 60, sk + 9) * .5f + noise(p * 34 + g * 90, sk + 10) * .35f;
        sum += w * (f + .45f * turb * smooth(-.4f, 1.f, noise(p * 3, sk + 11))); sw += w * w; wv += w * (g.z * 3);
        for (int i = 0; i < 7; i++) { f32 z = 1.5f * (rnd(i, 1, 2, s) - .5f), lo = 6.283f * rnd(i, 3, 4, s + (u32)(int)k), r = .030f + .07f * sq(rnd(i, 5, 6, s)); V c = v3(sqrtf(1 - z * z) * cosf(lo), sqrtf(1 - z * z) * sinf(lo), z); V x = p - c; f32 along = dot(x, unit(cross(v3(0, 0, 1), c))); f32 r2 = (sq(along * .55f) + dot(x, x) - along * along) / (r * r); if (r2 < 5) storm += w * (expf(-r2) * 1.7f - .9f * expf(-sq(sqrtf(r2) - 1.25f) * 6)) * (rnd(i, 7, 8, s) < .65f ? 1 : -1); } }
    f32 lat = n.z + .05f * wv; f32 belt = .85f * noise(v3(7.1f, 2.2f, lat * B.bands * .55f), s + 21) + .55f * noise(v3(1.9f, 5.5f, lat * B.bands * 1.35f), s + 22); belt *= smooth(1.f, .72f, fabsf(n.z)); f32 deck = belt + .55f * sum / sqrtf(max(sw, .05f)) + storm * .8f;      // + thick cloud, - gaps that show the hot deep layers
    f32 gap = smooth(.55f, -1.5f, deck); out[0] = gap; out[1] = clamp(deck, 0, 2);
    // the oval: a folded thin arc round a tilted magnetic pole, brighter on one side, with a companion's spot and trail; hydrogen light
    V k = rotz(v3(sinf(B.tilt), 0, cosf(B.tilt)), B.az), e1, f1; frame(k, e1, f1); f32 th = acosf(clamp(dot(n, k), -1, 1)), ph = atan2f(dot(n, f1), dot(n, e1)); V u = v3(cosf(ph), sinf(ph), B.t * .4f); f32 r0 = B.oval * (1 + .10f * noise(u * 1.3f, s + 31) + .028f * noise(u * v3(6, 6, 1), s + 32) + .005f * noise(u * v3(23, 23, 1), s + 33)); f32 ray = expf(.8f * noise(u * v3(38, 38, 2), s + 34) + .7f * noise(u * v3(5, 5, 1), s + 35) + .4f * cosf(ph - 1.f) - .5f); f32 w1 = max(.0055f, .7f * foot), x = (th - r0) / w1;
    f32 a = expf(-sq(x)) * ray * (.0055f / w1) * 1.6f; f32 x2 = (th - r0 * (.84f + .05f * noise(u * 2.1f, s + 36))) / (.8f * w1); a += .35f * expf(-sq(x2)) * expf(noise(u * v3(16, 16, 1), s + 37)) * smooth(-.2f, .9f, noise(u * 1.9f, s + 38)); a += .022f * smooth(r0, .5f * r0, th) * expf(.8f * noise(n * 26, s + 39)) + .035f * (x < 0 ? expf(x / 5) : expf(-x / 2.5f)) * expf(.6f * noise(u * v3(9, 9, 1), s + 40)); f32 dp = ph - 2.2f; dp -= 6.283f * roundf(dp / 6.283f); a += 2.5f * expf(-sq((th - 1.22f * r0) / .012f)) * (expf(-sq(dp / .03f)) + .22f * expf(-max(dp, 0.f) / .35f) * (dp > 0));
    out[2] = a;
}
static void brown_ray(const Brown &B, const f32 *tab, V o, V d, f32 pix, f32 *q) {
    f32 s0, s1; if (!sphere_hit(o, d, 1, s0, s1) || s0 < 0) { q[4] = 1; return; } V n = unit(o + d * s0); f32 mu = sat(-dot(n, d)), foot = s0 * pix / max(mu, .15f), m[3]; if (MAPS) cubeA.read(n, m); else brown_map(B, n, foot, m); f32 gap = m[0], deck = m[1], a = m[2];
    f32 T4 = mix(sq(sq(B.ttop)), sq(sq(B.tdeep)), gap * (.35f + .65f * mu)) * (1 - .10f * clamp(deck, 0, 2)); f32 T = powf(T4, .25f); V c = bb(tab, T); c = limb_law(2600, mu, c);
    q[0] = c.x; q[1] = c.y; q[2] = c.z; q[3] = a * B.glow / (mu + .18f); q[4] = 0;
}
// ---- white dwarf with a flat ring of rubble: tidally torn asteroids, solid and opaque like planetary rings, evaporating at the inner edge ----------
struct Dead { f32 T, rin, rout, tau, t; u32 seed; };
static f32 ring_tau(const Dead &D, f32 R, f32 az, f32 foot) { f32 x = logf(R / D.rin) / logf(D.rout / D.rin); if (x < -.06f || x > 1.06f) return 0; f32 f = 0, a = 1, k = 9; for (int i = 0; i < 6; i++) { if (foot * k * 1.6f > R) break; f += a * noise(v3(R / D.rin * k * .5f, 4.4f * i, 1.1f), D.seed + 41 + i); a *= .74f; k *= 2.1f; } f32 az2 = az - D.t * powf(R / D.rin, -1.5f); f32 clump = .30f * noise(v3(cosf(az2) * 3, sinf(az2) * 3, R / D.rin * 6), D.seed + 51) + .2f * noise(v3(cosf(az2) * 9, sinf(az2) * 9, R / D.rin * 17), D.seed + 52);
    f32 g1 = expf(-sq((x - .37f) / .016f)), g2 = expf(-sq((x - .71f) / .028f)); return expf(.95f * f + clump) * smooth(-.03f, .05f, x + .012f * clump) * smooth(1.03f, .80f, x) * (1 - .97f * g1) * (1 - .92f * g2) * (.35f + .9f * smooth(.05f, .3f, x) * smooth(1.f, .5f, x)); }
static void dead_ray(const Dead &D, const f32 *tab, V o, V d, f32 pix, f32 *q) {
    f32 s0, s1; bool on = sphere_hit(o, d, 1, s0, s1) && s0 > 0; V I = {0, 0, 0}; f32 tr = 1; V Js = bb(tab, D.T); f32 td = fabsf(d.z) > 1e-4f ? -o.z / d.z : -1; bool front = td > 0 && (!on || td < s0); f32 gas = 0;
    if (td > 0 && (front || !on)) { V p = o + d * td; f32 R = sqrtf(p.x * p.x + p.y * p.y), az = atan2f(p.y, p.x); f32 foot = td * pix / fabsf(d.z); f32 tau = ring_tau(D, R, az, foot) * D.tau; if (tau > 0) { f32 a = 1 - expf(-tau / max(fabsf(d.z), .05f)); f32 graze = .42f / R; V lit = Js * v3(.62f, .47f, .34f) * (.5f * .25f / (R * R) * graze * (1 + .25f * noise(v3(R * 1.7f, 2, 3), D.seed + 61)) * .9f);      /* a flat ring sees the star's disc at a low angle: 4/(3 pi) of star radius over distance */ V th = bb(tab, max(501.f, D.T * powf(2 / (3 * PI), .25f) * powf(R, -.75f))); I = (lit + th * .85f) * a; tr = 1 - a; }
        f32 x = R / D.rin; gas = expf(-sq((x - 1.02f) / .10f)) * max(0.f, 1 + .5f * cosf(az - D.t * .3f) + .4f * noise(v3(cosf(az) * 5, sinf(az) * 5, x * 9), D.seed + 71)) * .5f; }
    if (on) { V n = unit(o + d * s0); f32 mu = sat(-dot(n, d)); f32 g = .5f * noise(n * 2.1f, D.seed + 81) + .3f * noise(n * 5, D.seed + 82); f32 belt = expf(-sq(n.z / .12f)); I += limb_law(D.T, mu, bb(tab, D.T * (1 + .006f * g + .035f * belt * (1 + .4f * g)))) * tr; tr = 0; }      /* the falling rock lands on a faint warm belt */
    q[0] = I.x; q[1] = I.y; q[2] = I.z; q[3] = gas; q[4] = tr;
}
// ---- nebula thrown off by a Wolf-Rayet star: lumps with tails, broken arcs, a bright bow side; density squared gives the lines ---------------------------
struct Neb { f32 star, tau, t; u32 seed; };
static f32 neb_density(const Neb &N, V p, f32 &ion) {
    f32 r = len(p); if (r > 1.25f || r < .02f) return 0; V n = p * (1 / r); f32 R0 = .80f + .085f * noise(n * 1.15f + v3(.37f, 5.2f, 8.6f), N.seed + 1) + .075f * noise(n * 2.9f + v3(.2f, .6f, .4f), N.seed + 2) + .035f * noise(n * 7.3f, N.seed + 12); f32 x = r / R0; f32 env = smooth(1.16f, .90f, x) * (.16f + .84f * smooth(.22f, .86f, x)); if (env <= .001f) return 0;
    f32 side = 1 + .55f * dot(n, unit(v3(.75f, .2f, .62f))); V w = noise3(p * 2.1f, N.seed + 3) * .09f + noise3(p * 5.5f, N.seed + 4) * .010f + noise3(p * 17, N.seed + 15) * .004f; V q = p + w; f32 rad = logf(r + .15f);
    V t = n * (6.5f) + v3(rad * 2.6f, 0, 0) + w * 9; V qs = q * (1 / (r + .25f)) * 3.4f + v3(rad * 1.6f, 0, 0); f32 fil = ridge(qs, N.seed + 5, 4, .60f, 1.0f), fan = fbm(t, N.seed + 6, 4, .6f), arc = expf(-sq((noise(q * 2.3f, N.seed + 7) + .16f * noise(q * 13, N.seed + 13)) / .085f)) * smooth(-.1f, 1.f, noise(q * 1.7f, N.seed + 8)) * smooth(.35f, .62f, r) * expf(.7f * noise(q * 19, N.seed + 14) - .2f), arc2 = expf(-sq(noise(q * 5.1f, N.seed + 9) / .16f)) * smooth(0, 1.f, noise(q * 3.1f, N.seed + 10));
    // knots: compact heads, each with a tail pointing away from the star
    f32 kn = 0; for (int L = 0; L < 2; L++) { f32 g = L ? 25.f : 12.f; V c = q * g; int i = (int)floorf(c.x), j = (int)floorf(c.y), k = (int)floorf(c.z); for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) for (int e = -1; e <= 1; e++) { u32 h = hash(i + a, j + b, k + e, N.seed + 20 + L); if (h01(h) > .34f) continue; u32 h2 = h * 0x9e3779b1u ^ (h >> 13); V s = v3(i + a + h01(h2), j + b + h01(h2 * 0x2c1b3c6du), k + e + h01(h2 * 0x297a2d39u)), y = c - s; f32 al = dot(y, n), pe = max(dot(y, y) - al * al, 0.f); f32 wd = .10f + .16f * h01(h2 * 0x8da6b343u); wd *= 1 + .5f * max(al, 0.f); f32 z = al > 0 ? expf(-al / .30f) : expf(-sq(al / (.5f * wd))); kn += expf(-pe / (wd * wd)) * z * (L ? 1.0f : 1.6f) * (.4f + h01(h2 * 0x1b873593u)); } }
    f32 dn = env * side * (.10f + .42f * sq(fil) * (.25f + .75f * smooth(.2f, .55f, r)) + .42f * arc + .16f * arc2 + 1.7f * min(kn, 1.6f) * smooth(-.9f, .5f, fan) * smooth(.28f, .55f, r)) * expf(.62f * fan - .15f); ion = smooth(.75f, .2f, x); return dn / (1 + .30f * dn);
}
static void neb_ray(const Neb &N, V o, V d, f32 jit, f32 *q) {
    f32 a0, a1; q[4] = 1; if (!sphere_hit(o, d, 1.25f, a0, a1)) return; int K = (int)(Q * 130); f32 ds = (a1 - a0) / K, tr = 1, li = 0, hi = 0, sc = 0; for (int i = 0; i < K; i++) { V p = o + d * (a0 + (i + jit) * ds); f32 ion = 0, n = neb_density(N, p, ion); if (n <= 0) continue; f32 e = n * n * ds; li += tr * e; hi += tr * e * ion + tr * .015f * n * ion * ds; f32 r2 = dot(p, p) + .004f; f32 cs = dot(p, d) / sqrtf(r2); sc += tr * n * ds / r2 * (.6f + .4f * cs); tr *= expf(-n * N.tau * ds); } q[0] = li; q[1] = hi; q[2] = sc; q[4] = tr;
}
