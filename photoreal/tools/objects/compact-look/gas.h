// The one density function for feeding discs, with the stream, splash and wind. Used by feed2.cpp (whole binaries, near a hole) and star2.cpp (round a star).
// Inputs are the fields of Sys (one binary), the flow maps of flow.cpp, a temperature table T(r) and, for the stream, its path.
#pragma once
#include "../stars-look/solar.h"
#include "../stars-look/donor.h"
#include <omp.h>
#include <cstring>
struct Sys { // read by name from feed2.py: keep one `float` list
    float q, t, rd, hr, tau, tex, heat, shock, bulge, phi_i, r_i, spot_T, spray, warp, warp_ph, wind, wL0, wL1, wL2, st_w, st_tau, st_T, over, rin, rwd, Twd, pot0, xl1, lit, t2, M, grav, shutter, dtex, levels, prom, bh, gm, line, mag, mag_x, mag_y, mag_z, mag_w, mag_a, mag_T, mag_s, mag_i0, mag_i1, step_k, soft, wave, skin, st_lit, fine;
};
struct Maps { const uint8_t *flow; int nf, nu, np; float span; const float *Tr; int nr; const float *path; int npath; const float *near_; int ng; const float *tab; int nt; float lt0, lt1; const float *heat; int hv, hu; const Star *star; const float *gal; float sky; int seed; float star_unit; const SpotMap *spots; const float *skin_map; int sv, su; };      // skin_map: own flux, mottle, spot share, on latitude and longitude
struct Cam2 { f32 eye[3], f[3], r[3], u[3], pix; int w, h, ss; };
static inline V vv(const f32 *a) { return {a[0], a[1], a[2]}; }
static inline V light(const Maps &m, f32 T) { f32 l = (log10f(max(T, 502.f)) - m.lt0) * ((m.nt - 1) / (m.lt1 - m.lt0)); int i = clamp(floorf(l), 0, m.nt - 2); f32 f = min(l - i, 1.f); const f32 *a = m.tab + 3 * i; return {expf(a[0] * (1 - f) + a[3] * f), expf(a[1] * (1 - f) + a[4] * f), expf(a[2] * (1 - f) + a[5] * f)}; }
static inline f32 wrap(f32 a) { return a - 2 * PI * floorf(a / (2 * PI) + .5f); }

// ---- the flow -------------------------------------------------------------------------------------------------------------
// One level: rings of width w in ln r, each running the stored loop on its own clock. Two rings overlap; sine and cosine weights keep the variance.
static inline void read(const Maps &m, int k, f32 y, f32 x, f32 &d, f32 &s) {
    x -= floorf(x); f32 X = x * m.np, Y = clamp(y * m.nu - .5f, 0, m.nu - 1.001f); int i = (int)X, j = (int)Y; f32 a = X - i, b = Y - j; i %= m.np; int i2 = i + 1 == m.np ? 0 : i + 1; const uint8_t *q = m.flow + ((size_t)k * m.nu + j) * m.np * 2, *p = q + m.np * 2;
    d = (q[2 * i] * (1 - a) + q[2 * i2] * a) * (1 - b) + (p[2 * i] * (1 - a) + p[2 * i2] * a) * b; s = (q[2 * i + 1] * (1 - a) + q[2 * i2 + 1] * a) * (1 - b) + (p[2 * i + 1] * (1 - a) + p[2 * i2 + 1] * a) * b;
}
static void ring(const Maps &m, f32 lr, f32 ph, double t, f32 om1, int mul, int sd, f32 &D, f32 &S) {
    f32 w = .5f / mul, q = lr / w; int i = (int)floorf(q); f32 fr = q - i; D = S = 0;
    for (int a = 0; a < 2; a++) {
        f32 wr = a ? sinf(fr * PI / 2) : cosf(fr * PI / 2); if (wr < .01f) continue; int id = i + a; f32 uc = id * w, u = (lr - uc) * mul; double oc = om1 * exp(-1.5 * uc);     // u: place in the stored patch
        double turns = oc * t / (2 * M_PI) + 32 * rnd(id, mul, 7, m.seed + sd), cyc = turns / m.span; cyc -= floor(cyc); f32 F = (f32)cyc * m.nf; int k = min((int)F, m.nf - 1), k1 = k + 1 == m.nf ? 0 : k + 1; f32 f = F - k, step = m.span / m.nf;       // orbits per frame
        // Maps are at rest in space. A pattern seen `mul` times finer round the circle must also pass `mul` times faster; the map itself supplies one turn and all the shear.
        f32 x = ph / (2 * PI) * mul + rnd(id, mul, 9, m.seed + sd) - (f32)fmod((mul - 1) * turns, 1.0), o = expf(-1.5f * u) * step, y = u + .5f, d0, s0, d1, s1;
        read(m, k, y, x - o * f, d0, s0); read(m, k1, y, x + o * (1 - f), d1, s1);                                    // the earlier frame carried forward, the later one back: eddies move, they never double
        D += wr * (d0 * (1 - f) + d1 * f - 112) / 28; S += wr * (s0 * (1 - f) + s1 * f - 112) / 28;
    }
}
struct Eddy { f32 d, s, fine; };
static Eddy eddies(const Sys &P, const Maps &m, f32 lr, f32 ph, double t, int lev) {
    f32 om = P.gm * powf(P.rd, -1.5f); f32 d, s, D, S; if (P.fine > 0) {      // a thin disc's eddies are no wider than it is thick: start finer and let the small ones carry as much as the large, so no size stands out
        ring(m, lr, ph, t, om, 2, 0, D, S); f32 f = 0; D *= .50f; S *= .50f; if (lev > 1) { ring(m, lr, ph, t, om, 7, 50, d, s); D += .56f * d; S += .56f * s; f = d; } if (lev > 2) { ring(m, lr, ph, t, om, 29, 90, d, s); D += .42f * d; S += .42f * s; f += .6f * d; }
        f32 sk = lev > 2 ? 1.06f : 1.2f; return {D * sk, S * sk, f}; }
    ring(m, lr, ph, t, om, 1, 0, D, S); f32 fine = 0; if (lev > 1) { ring(m, lr, ph, t, om, 4, 50, d, s); D += .30f * d; S += .34f * s; fine = d; } if (lev > 2) { ring(m, lr, ph, t, om, 17, 90, d, s); D += .17f * d; S += .20f * s; fine += .55f * d; }
    f32 n = lev > 2 ? .94f : lev > 1 ? .955f : 1.f; return {D * n, S * n, fine};
}
// ---- the binary's shape ----------------------------------------------------------------------------------------------------
static inline f32 pot(V p, f32 q) { f32 m2 = q / (1 + q); return -(1 - m2) / len(p) - m2 / len(p - v3(1, 0, 0)) - .5f * (sq(p.x - m2) + sq(p.y)); }
static inline V grad(V p, f32 q) { f32 m2 = q / (1 + q); f32 r = len(p), s = len(p - v3(1, 0, 0)); f32 a = (1 - m2) / (r * r * r), b = m2 / (s * s * s); return {a * p.x + b * (p.x - 1) - (p.x - m2), (a + b - 1) * p.y, (a + b) * p.z}; }
static f32 donor_hit(const Sys &P, V o, V d) {
    f32 R = 1.02f * (1 - P.xl1); V c = o - v3(1, 0, 0); f32 b = dot(c, d); V e = c - d * b; f32 D = R * R - dot(e, e); if (D <= 0) return 1e9f; f32 s = sqrtf(D), t0 = max(-b - s, 0.f), t1 = -b + s; if (t1 <= 0) return 1e9f; f32 lo = t0; const int n = 40;
    for (int k = 1; k <= n; k++) { f32 t = t0 + (t1 - t0) * k / n; V p = o + d * t; if (p.x > P.xl1 && pot(p, P.q) < P.pot0) { f32 hi = t; for (int i = 0; i < 18; i++) { f32 m = .5f * (lo + hi); p = o + d * m; if (p.x > P.xl1 && pot(p, P.q) < P.pot0) hi = m; else lo = m; } return hi; } lo = t; }
    return 1e9f;
}
struct Shape { f32 z0, H, sh, d; };
static Shape shape(const Sys &P, f32 r, f32 ph) {
    f32 x = r / P.rd; f32 H = P.hr * r * powf(x, .125f); f32 u = 2 * (ph - .9f + 3.1f * logf(x) + (P.wave > 0 ? .11f : .30f) * noise(v3(3.1f * cosf(ph), 3.1f * sinf(ph), 5 * x), 301)) / (2 * PI); u -= floorf(u);        // two trailing arms raised by the companion's tide: sharp front, slow fall
    f32 sh = P.shock * smooth(.16f, .8f, x) * (expf(-u / .16f) * smooth(0, .07f, u) + .10f * expf(-(1 - u) / .03f)); if (P.wave > 0) { f32 fr = 1.35f * smooth(0, .20f, u) * expf(-max(u - .10f, 0.f) / .24f); sh = P.shock * smooth(.10f, .55f, x) * smooth(1.12f, .85f, x) * fr * (1 + .22f * noise(v3(1.5f * cosf(ph), 1.5f * sinf(ph), 3 * x), 302)); } f32 d = wrap(ph - P.phi_i), g = P.bulge * .75f * (d > 0 ? expf(-sq(d / 1.25f)) : expf(-sq(d / .55f))) * smooth(.60f, .97f, x), m = P.bulge * .35f * expf(-sq(wrap(d - 3.3f) / .7f)) * smooth(.7f, 1, x);
    return {r * P.warp * powf(x, 1.5f) * sinf(ph - P.warp_ph), max(H * (1 + (P.wave > 0 ? .16f : .45f) * sh + g + m) * sqrtf(max(1 - smooth(.90f, 1.15f, x) * (P.soft > 0 ? .75f : 1.f), .06f)), 2e-7f), sh, d};
}
// A magnetic white dwarf: the field (a dipole that turns with the orbit) takes the stream over along a stretch of its path. Each point of that
// stretch feeds the field line through it, so the falling gas is a curtain: a curve in the plane of (line size L, magnetic longitude), swept along the lines.
static f32 curtain(const Sys &P, const Maps &m, V p, double t, f32 r, f32 &near_) {
    V a = v3(P.mag_x, P.mag_y, P.mag_z); f32 mu = dot(p, a) / r, s2 = max(1 - mu * mu, 1e-6f), L = r / s2; near_ = 9; if (L > 1.7f * P.mag || L < .25f * P.mag) return 0; V e = unit(cross(v3(0, 0, 1), a)), f = cross(a, e); f32 ph = atan2f(dot(p, f), dot(p, e)), best = 1e9f, at = 0; int i0 = P.mag_i0, i1 = P.mag_i1;
    for (int i = i0; i <= i1; i += 3) { const f32 *q = m.path + 6 * i; V s = v3(q[0], q[1], 0); f32 rs = len(s), ms = dot(s, a) / rs, Ls = rs / max(1 - ms * ms, 1e-6f), ps = atan2f(dot(s, f), dot(s, e)); f32 u = (L - Ls) / P.mag, v = wrap(ph - ps) * .8f, D = u * u + v * v; if (D < best) { best = D; at = (i - i0) / (f32)(i1 - i0); } }
    f32 w = P.mag_w * (1 + .5f * at); near_ = sqrtf(best) / w; if (near_ > 3.5f) return 0; f32 T = (f32)fmod(t, 4000.0), lr = logf(r / P.mag);
    f32 thread = fbm(v3(at * 11, L / P.mag * 9, 2.2f), 661, 5, .66f), knot = fbm(v3(at * 14, lr * 3.f + T * 5, ph * 4), 662, 4, .6f); f32 pole = mix(P.mag_s, 1.f, smooth(-.55f, .45f, mu));
    return pole * expf(-sq(near_ * (1 + .3f * noise(v3(at * 5, ph * 3, .5f), 663)))) * expf(1.0f * thread + (.35f + .5f * smooth(-2.5f, 0, lr)) * knot - .6f) * (.35f + 1.1f * sinf(PI * clamp(at * .9f + .08f, 0, 1)));
}
struct Gas { f32 a; V s; V j; f32 e; };                                             // opacity, opacity-weighted source, scattered light, last eddy value
static void add(Gas &g, f32 a, V c) { g.a += a; g.s += c * a; }
// Thin gas also shines in the hydrogen lines, which an opaque surface does not show: red H-alpha with some H-beta and H-gamma. f: line light over continuum light.
static inline V balmer(V c, f32 f) { f32 y = .2126f * c.x + .7152f * c.y + .0722f * c.z; return c + v3(2.9f, .30f, .75f) * (y * f); }
static Gas gas(const Sys &P, const Maps &m, V p, double t, V k, f32 px) {
    Gas g = {0, {0, 0, 0}, {0, 0, 0}, 0}; f32 r = sqrtf(p.x * p.x + p.y * p.y), rd = P.rd, ph = atan2f(p.y, p.x), x = r / rd; f32 spin = P.bh > 0 ? 0 : 1; (void)spin;
    if (P.tau > 0 && x < 1.32f && r > P.rin * .8f) {
        Shape S = shape(P, r, ph); f32 zz = (p.z - S.z0) / S.H; if (fabsf(zz) < 6.2f) {
            f32 lr = logf(x), pi = ph + (f32)fmod(t, 2 * M_PI); int lev = P.levels; f32 hz = zz * S.H / r; Eddy e = eddies(P, m, lr - 1.1f * fabsf(hz), pi - .25f * fabsf(hz) + (hz < 0 ? 1.7f : 0.f) * smooth(.6f, 1, x), t, lev); f32 rim = smooth(.70f, 1.f, x);
            f32 imp = expf(-sq(S.d / .34f) * (S.d < 0 ? 9.f : .45f) - sq((r - P.r_i) / (.085f * rd)) - .16f * zz * zz);                                              // where the stream lands
            f32 lump = clamp(e.d, -2.6f, 3.f); f32 Hl = 1 + P.tex * (.20f * lump) * (1 - .3f * rim) + .35f * imp * (1 + .5f * lump); zz /= max(Hl, .3f);
            f32 edge = 1 - smooth(.90f, 1.10f, x * (1 - .050f * lump) - .08f * imp + .012f * zz * zz), inner = smooth(P.rin * .97f, P.rin * 1.12f, r); if (P.soft > 0) edge = expf(-powf(max(x * (1 - .022f * lump) - .05f * imp - .74f, 0.f) / .165f, 2.f)) * smooth(1.31f, 1.16f, x);      // the rim thins out over a sixth of the radius; nothing tears it
            f32 body = expf(-.5f * zz * zz) + .010f * P.dtex * expf(-fabsf(zz) * 1.35f + 1.1f * e.fine) * smooth(6.2f, 4.f, fabsf(zz));                                             // gas, and a thin torn atmosphere held up by field
            f32 rho = body * edge * inner * expf(P.tex * 1.0f * lump); if (rho > 1e-6f) {
                f32 tau = P.tau * min(powf(x, -.75f), 12.f), al = 2 * tau / (2.5066f * S.H) * rho; f32 az = fabsf(zz), up = tau * edge * expf(-.5f * zz * zz) / (az * .7f + sqrtf(.12f * zz * zz + .64f)) * .8f * expf(.5f * P.tex * lump);
                f32 f = -lr * ((m.nr - 1) / 13.8155f); int i = clamp(floorf(f), 0, m.nr - 2); f = clamp(f - i, 0, 1); f32 Te = m.Tr[i] * (1 - f) + m.Tr[i + 1] * f;
                f32 T = Te * powf(.75f * (min(up, 2.2f) + .6667f), .25f) * max(1 + P.heat * clamp(e.s, -2.2f, 3.2f) + (P.wave > 0 ? P.wave : .26f) * S.sh, .35f);
                if (P.lit > 0) { const f32 b = .965f; Eddy q = eddies(P, m, lr + logf(b), pi, t, min(lev, 2)); Shape S1 = shape(P, r * b, ph); f32 rel = 1.25f * P.tex * (lump - clamp(q.d, -2.6f, 3.f)) + 7 * clamp(S.H / S1.H - 1 - .045f, -.1f, .12f), away = 1 - .90f * smooth(.74f, 1.02f, x);
                    T *= powf(max(clamp(1 + P.lit * rel * away, .08f, 2.f) * (1 - P.lit * (1 - away)), .035f), .25f); }                                         // slopes that face the centre catch its light; past the thickest ring none do
                if (imp > .002f) T = powf(sq(sq(T)) + sq(sq(P.spot_T * (1 + .10f * lump + .06f * e.fine))) * imp * sqrtf(imp), .25f);
                f32 gf = 1; if (P.bh > 0 && P.M > 0) { f32 R = len(p), M = P.M, F = max(1 - 2 * M / R, .02f), be = sqrtf(M / max(r - 2 * M, M)); V er = p * (1 / R); f32 kr = dot(k, er); V kt = (k - er * kr) * sqrtf(F); f32 n = 1 / sqrtf(kr * kr + dot(kt, kt)); V kl = (kt + er * kr) * n; f32 c = (-p.y * kl.x + p.x * kl.y) / r; gf = sqrtf(F) * sqrtf(max(1 - be * be, .05f)) / (1 - be * c); }
                V col = light(m, T * gf); if (P.line > 0) col = balmer(col, P.line * smooth(.40f, .03f, up)); add(g, al, col); g.e = e.d; } }
        }
    if (P.mag > 0) { f32 R = len(p), nr; if (R < 1.8f * P.mag && R > P.rwd * .98f) { f32 c = curtain(P, m, p, t, R, nr); if (c > .002f) { f32 y = R / P.mag, a = P.mag_a / P.mag * c * powf(y, -1.7f) / (1 + sq(sq(P.rwd / R)) * 3), T = P.mag_T * powf(y, -.30f); add(g, a, balmer(light(m, T), .8f * P.line * smooth(.10f, .5f, y))); } } }
    // Splash. Gas thrown up at the rim is on tilted orbits, so its height is A sin(angle since impact): arcs that rise, thin out and rain back half a turn on.
    if (P.spray > 0) {
        f32 d = wrap(ph - P.phi_i); if (d > -.10f && d < 1.9f && fabsf(p.z) < .40f * r) { f32 sd = sinf(max(d, .0f) + .16f), A = fabsf(p.z) / (r * sd), reach = .075f; f32 k0 = expf(-A / reach - d * 1.05f - sq((r - P.r_i * (1 - .05f * d)) / (.075f * rd * (1 + .7f * d)))) * smooth(-.07f, .01f, d); if (k0 > .003f) {
                f32 om = P.gm * powf(r, -1.5f) - 1; f32 born = (f32)fmod(t * om, 4000.0) - d; V c = v3(born * 6, p.z / rd * 15 + born * 1.7f, r / rd * 13); V cw = c + noise3(c * .6f, 433) * .55f; f32 n = fbm(cw, 431, 4, .66f), big = noise(v3(born * 2.2f, p.z / rd * 5, 3.3f), 436); f32 a = P.spray * k0 * expf(1.5f * n + .8f * big - .9f); f32 T = P.spot_T * (.80f + .07f * n) * expf(-.42f * d - .5f * A); add(g, a, balmer(light(m, T), 1.6f * P.line)); } } }
    // The stream: strands and beads are functions of (flight time - t), so they ride along with no stored history.
    if (P.st_tau > 0 && P.skin > 0 && fabsf(p.z) < .16f && p.x > -.3f && p.x < 1.02f && p.y > -.4f && p.y < .3f) {      // the shared stream (donor.h): one torn body in a thin haze, wide where it lifts off the star
        int i = clamp((p.x + .3f) / 1.3f * m.ng, 0, m.ng - 1), j = clamp((p.y + .4f) / .7f * m.ng, 0, m.ng - 1); int n = (int)m.near_[j * m.ng + i]; if (n >= 0) { f32 best = 1e9f; int kb = n; for (int q = max(n - 5, 0); q <= min(n + 5, m.npath - 1); q++) { const f32 *a = m.path + 6 * q; f32 D = sq(p.x - a[0]) + sq(p.y - a[1]); if (D < best) { best = D; kb = q; } }
            const f32 *a = m.path + 6 * kb; f32 v = hypotf(a[2], a[3]) + 1e-6f, side = ((p.x - a[0]) * -a[3] + (p.y - a[1]) * a[2]) / v, along = ((p.x - a[0]) * a[2] + (p.y - a[1]) * a[3]) / v; if (kb > 0 && kb < m.npath - 1) {
                f32 L = kb / (f32)(m.npath - 1), tf = a[4] + along / max(v, .25f) - (f32)fmod(t, 4000.0), amp = P.mag > 0 ? smooth(.52f * P.mag, 1.05f * P.mag, r) : smooth(.70f, .93f, x), zc = 0;      /* it ploughs into the rim and is lost there */
                f32 tn, sh, sc = P.st_w / .036f; f32 d = amp > 0 ? stream_gas(tf * .55f / sc, side, p.z - zc, min(L * 1.15f, 1.f), sc, m.seed, tn, sh) : 0; f32 al = amp * P.st_tau / P.st_w * d * mix(1.5f, .75f, L) * min(1.4f, .3f / v + .3f); if (al > 1e-4f) { f32 T = mix(P.t2 * 1.02f, P.st_T, smooth(.05f, .9f, L)) * (1 + .05f * tn); T = powf(sq(sq(T)) + P.st_lit / (r * r) * expf(-1.4f * max(1 + .5f * tn, 0.f)), .25f);      /* the disc's light, deeper in the lumps weaker */ add(g, al, balmer(light(m, T), 1.2f * P.line * smooth(.0f, .4f, L))); } } }
    } else if (P.st_tau > 0 && fabsf(p.z) < .10f && p.x > -.3f && p.x < 1 && p.y > -.4f && p.y < .3f) {
        int i = clamp((p.x + .3f) / 1.3f * m.ng, 0, m.ng - 1), j = clamp((p.y + .4f) / .7f * m.ng, 0, m.ng - 1); int n = (int)m.near_[j * m.ng + i]; if (n >= 0) { f32 best = 1e9f; int kb = n; for (int q = max(n - 5, 0); q <= min(n + 5, m.npath - 1); q++) { const f32 *a = m.path + 6 * q; f32 D = sq(p.x - a[0]) + sq(p.y - a[1]); if (D < best) { best = D; kb = q; } }
            const f32 *a = m.path + 6 * kb; f32 v = hypotf(a[2], a[3]) + 1e-6f, side = ((p.x - a[0]) * -a[3] + (p.y - a[1]) * a[2]) / v, along = ((p.x - a[0]) * a[2] + (p.y - a[1]) * a[3]) / v, w = P.st_w * a[5]; if (best < 26 * w * w && fabsf(along) < 1.2f * w && kb > 0 && kb < m.npath - 1) {
                f32 L = kb / (f32)(m.npath - 1), tf = a[4] + along / max(v, .25f) - (f32)fmod(t, 4000.0); f32 brk = smooth(.12f, .75f, L); f32 zc = 0, amp = 1; if (r < P.r_i * .98f) { Shape S = shape(P, r, ph); zc = (p.z > 0 ? 2.9f : -2.9f) * S.H; amp = P.over * smooth(.10f, .40f, x); } if (P.mag > 0) amp = smooth(.52f * P.mag, 1.05f * P.mag, r), zc = 0;
                f32 dens = 0; for (int q = 0; q < 4; q++) { f32 cy = .75f * noise(v3(tf * 9, q * 7.3f, .3f), 445) * (.15f + .85f * smooth(0, .5f, L)), cz = .55f * noise(v3(tf * 9, q * 7.3f, 5.3f), 446) * (.15f + .85f * smooth(0, .5f, L)), wd = (q ? .28f : .46f) * (1 + .35f * noise(v3(tf * 15, q * 3.1f, 1.f), 447)); f32 u = sq((side / w - cy) / wd) + sq(((p.z - zc) / w - cz) / wd); if (u < 14) dens += (q ? .6f : 1.f) * expf(-.5f * u + (.20f + 1.65f * brk) * noise(v3(tf * 13, q * 5.7f, 2.f), 448) + (.2f + .8f * brk) * noise(v3(tf * 41, q * 5.7f, side / w), 449) - brk * .7f); }
                dens += .05f * expf(-.5f * (sq(side / w) + sq((p.z - zc) / w)) / 2.2f); f32 al = amp * P.st_tau / w * dens * min(1.4f, .3f / v + .3f); if (al > 1e-4f) { f32 T = mix(P.t2 * .93f, P.st_T, smooth(.05f, .8f, L)); add(g, al, balmer(light(m, T), 1.2f * P.line * smooth(.0f, .4f, L))); } } }
    }
    // Wind: hot gas lifted off the disc, seen by the inner disc's light that it scatters.
    if (P.wind > 0) { f32 R = sqrtf(dot(p, p) + 4e-4f), mu = fabsf(p.z) / R, op = r / (fabsf(p.z) + .06f * rd), q = smooth(.10f, .4f, mu) * smooth(.12f, .55f, op); if (q > 1e-3f && R < 1.6f) { f32 pw = ph + (f32)fmod(t, 2 * M_PI) - 1.2f * logf(R); f32 n = fbm(v3(cosf(pw) * op * 2.2f, sinf(pw) * op * 2.2f, 1.2f * logf(R) - (f32)fmod(6 * t, 4000.0)), 451, 3, .62f); f32 a = P.wind * q * expf(.95f * n) * sq(.12f / (R + .05f)) * 6, c = a * 2 * mu / (R * R) * .0063326f; g.a += a; g.j += v3(P.wL0, P.wL1, P.wL2) * c; } }
    return g;
}
static f32 step_length(const Sys &P, V p, V d) {
    f32 r = sqrtf(p.x * p.x + p.y * p.y), rd = P.rd, x = r / rd; f32 H = P.hr * max(r, P.rin) * powf(min(max(x, 1e-7f), 1.2f), .125f), top = 5.2f * H * (1 + 1.1f * P.bulge * smooth(.6f, .95f, x)) + fabsf(P.warp) * r * powf(min(x, 1.3f), 1.5f), h = .2f, az = fabsf(p.z), dz = fabsf(d.z);
    if (x > 1.32f) h = min(h, max(.6f * (r - 1.31f * rd), .010f)); else if (P.tau > 0 && r > P.rin * .8f) { if (az > top) h = min(h, max((az - top) / (dz + .12f), .4f * H)); else h = min(h, .26f * P.step_k * H * (1 - .55f * smooth(.78f, .98f, x)) / (dz + .20f)); } else h = min(h, max(.35f * P.rin, .5f * az));
    if (P.skin > 0 && P.st_tau > 0 && p.x > -.25f && p.x < 1 && p.y > -.35f && p.y < .3f) h = min(h, az > 3.2f * P.st_w ? max((az - 3.f * P.st_w) / (dz + .1f), .008f) : max(.13f * P.st_w, .0022f) + (x < .8f ? .006f : 0));
    else if (P.st_tau > 0 && p.x > -.25f && p.x < 1 && p.y > -.35f && p.y < .3f && az < .13f) h = min(h, az > 5 * P.st_w ? max((az - 4.5f * P.st_w) / (dz + .1f), .006f) : .45f * P.st_w + (x < .8f ? .01f : 0));
    if (P.mag > 0) { f32 R = len(p); if (R < 1.8f * P.mag) h = min(h, max(.045f * R, .10f * P.rwd)); else h = min(h, .6f * (R - 1.75f * P.mag)); }
    if (P.wind > 0) h = min(h, .03f + .08f * len(p)); if (P.spray > 0 && x > .7f && x < 1.35f && az < .3f && fabsf(wrap(atan2f(p.y, p.x) - P.phi_i) - .8f) < 1.15f) h = min(h, .013f);
    return h;
}
static V milky(const f32 *g, V d) {
    f32 x = dot(vv(g), d), y = dot(vv(g + 3), d), z = dot(vv(g + 6), d), w = z + .035f * noise(v3(x, y, z) * 2.1f, 71), co = max(x, 0.f); f32 disc = expf(-fabsf(w) / (.085f + .10f * powf(co, 6))) * (.45f + .9f * co * co + 2.4f * expf(-(1 - x) * 9)), cl = expf(.55f * fbm(v3(x * 5, y * 5, z * 8), 72, 5, .6f)), du = max(0.f, fbm(v3(x * 4.2f + 3, y * 4.2f, z * 9), 73, 6, .6f) + 1.15f - fabsf(z + .012f) * 17), a = 1.5f * du * expf(-fabsf(z) * 9), v = 150 * (disc * cl + .035f);
    return {v * 1.1f * expf(-a * .78f), v * expf(-a), v * .92f * expf(-a * 1.28f)};
}
