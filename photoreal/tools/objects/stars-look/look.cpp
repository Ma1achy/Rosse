// Ray kernels. Each pixel is a sum over sub-rays; all light is linear and developed later in Python.
#include "corona.h"
#include "spots.h"
#include "more.h"
#include "threads.h"
#include <omp.h>
struct Cam { f32 eye[3], f[3], r[3], u[3]; f32 pix; int w, h, ss; };
static inline V vv(const f32 *a) { return {a[0], a[1], a[2]}; }
static inline V ray(const Cam &C, f32 x, f32 y) { return unit(vv(C.f) + vv(C.r) * ((x - C.w * .5f) * C.pix) - vv(C.u) * ((y - C.h * .5f) * C.pix)); }
static inline bool sphere(V o, V d, f32 R, f32 &t0, f32 &t1) { f32 b = dot(o, d); V c = o - d * b; f32 h2 = R * R - dot(c, c); if (h2 <= 0) return false; f32 s = sqrtf(h2); t0 = -b - s; t1 = -b + s; return t1 > 0; }
template <class F> static void pixels(const Cam &C, int nch, f32 *out, F fn) {
#pragma omp parallel for schedule(dynamic, 2)
    for (int j = 0; j < C.h; j++) for (int i = 0; i < C.w; i++) {
        f32 acc[16] = {0}; for (int a = 0; a < C.ss; a++) for (int b = 0; b < C.ss; b++) { f32 o[16] = {0}; f32 x = i + (a + .5f) / C.ss, y = j + (b + .5f) / C.ss; fn(vv(C.eye), ray(C, x, y), rnd(i * 4 + a, j * 4 + b, 0, 5), o); for (int c = 0; c < nch; c++) acc[c] += o[c]; }
        for (int c = 0; c < nch; c++) out[(j * C.w + i) * nch + c] = acc[c] / (C.ss * C.ss);
    }
}
extern "C" {
static int MAPN = 1024;      // texels along a cube face
void quality(f32 q) { Q = q; }
void fast(int on, int n) { if (on) make_tiles(); TILE = on & 1; MAPS = on >> 1; if (n) MAPN = n; }      // 1: the tile only, 3: tile and maps
void haze(f32 q) { HAZE = q; }
void part(int p) { PART = p; }      // 0: all, 1: gas only (coarse grid), 2: the star's own surface only (every pixel)
void away(int q) { AWAY = q; }      // 1: seen whole, 0: seen close
void blades(int q) { BLADES = q; }
void hair(int q) { HAIR = q; }
void canopy_at(const Star *S, int n, const f32 *p, f32 h, f32 *out) { Aside aside; 
#pragma omp parallel for schedule(dynamic, 64)
    for (int i = 0; i < n; i++) { V b = canopy(*S, unit(vv(p + 3 * i)), h); out[3 * i] = b.x; out[3 * i + 1] = b.y; out[3 * i + 2] = b.z; } }
// Photosphere in linear sRGB radiance, plus the flare's white-light kernels.
void photosphere(const Star *Sp, const Cam *C, f32 relief_mm, f32 *out) {
    const Star &S = *Sp; pixels(*C, 4, out, [&](V o, V d, f32 j, f32 *q) {
        f32 t0, t1; if (!sphere(o, d, 1, t0, t1) || t0 < 0) return; V n = unit(o + d * t0); f32 mu = -dot(n, d), foot = t0 * C->pix / C->ss; f32 rel = 0; V e = n; f32 wall = 0;
        if (relief_mm > 0 && foot < .3f * S.gran && mu < .92f) {   // hills and lanes: find where the ray meets the relief
            f32 H = relief_mm / S.mm; f32 a0, a1; if (sphere(o, d, 1 + H, a0, a1)) { const int N = 14; f32 span = t0 - a0; f32 ph = 1; for (int i = 0; i <= N; i++) { V p = o + d * (a0 + span * i / N); f32 alt = (len(p) - 1) / H, hz; granules(S, unit(p), foot, &hz); if (alt <= hz) { n = unit(p); wall = sat((ph - alt) * 3 ) * (1 - alt); break; } ph = alt; n = unit(p); } }
        }
        Surf s = surface(S, n, foot * powf(max(mu, .08f), -.5f), mu, &rel); f32 m = max(mu, .02f); f32 T = s.T * (1 + s.fac * (.004f + .050f * (1 - m) * smooth(.0f, .25f, m)) + .02f * wall * (1 - mu) * (1 - s.pen));
        V c = table(S, T, m); f32 k = 0, rb = 0; if (S.flare[5] > 0) { rb = ribbon(S, n, foot, k); V hot = table(S, 1e5f, .7f); c += hot * (min(k * .9f + rb * .035f, 1.2f)); } q[0] = c.x; q[1] = c.y; q[2] = c.z; q[3] = 1; });
}
// H-alpha line centre, in units of the disc-centre continuum. Fibrils over the cells; plage; filaments; spicules, prominences.
void halpha(const Star *Sp, const Cam *C, int nprom, const Prom *P, f32 *out) {
    const Star &S = *Sp; pixels(*C, 2, out, [&](V o, V d, f32 jit, f32 *q) {
        f32 t0, t1, a0, a1; bool on = sphere(o, d, 1, t0, t1) && t0 > 0; f32 I = 0, tr = 1, px = 0;
        f32 top = (BLADES ? 14.f : 5.5f) * S.spic / S.mm; bool sh = sphere(o, d, 1 + top, a0, a1); f32 end = on ? t0 : a1;
        // Prominences first need their own, higher shell.
        f32 Hm = 0; for (int i = 0; i < nprom; i++) Hm = max(Hm, P[i].H * 1.7f); f32 p0, p1; f32 base = 0;
        px = (on ? t0 : -dot(o, d)) * C->pix / C->ss;
        if (on) {
            V n = unit(o + d * t0); f32 mu = -dot(n, d); f32 foot = px; Surf s = surface(S, n, foot * powf(max(mu, .1f), -.5f), mu); f32 ab = fabsf(s.bz);
            auto dir = [&](V p) { return unit(canopy(S, p, .0045f * 696 / S.mm)); };
            f32 w = max(S.fib, 1.05f * foot); f32 f1 = HAIR ? comb(n, w, w * 16, S.seed + 41, S.t * 1.6f, dir) : 0, f2 = HAIR ? comb(n, w * 2.7f, w * 30, S.seed + 42, S.t * .8f, dir) : 0; f32 big = fbm(n * (1 / (.9f * S.super_)), S.seed + 43, 3); f32 web = network(S, n, .22f);
            f32 hair = .62f * f1 + .55f * f2; f32 str = 1 - .75f * s.um; f32 cell = clamp((sq(sq(s.T / S.t0)) - 1), -.8f, .4f);
            f32 plage = smooth(28, 330, ab) * (1 - s.pen) * sat(.62f + .4f * fbm(n * (1 / (.22f * S.super_)), S.seed + 44, 3));
            base = .165f * (.45f + .55f * mu) * expf(.36f * hair * str + .13f * big - .10f) * (1 + .22f * cell * mu); base *= (1 + 1.5f * plage * expf(.25f * hair)) * (1 + .38f * web); base *= 1 - .42f * s.pen - .30f * s.um;
            if (!HAIR) { // the floor between the fibrils (which are curves, chromo.py): soft mottles, bright grains gathered on the network, plage as a broken sponge
                f32 k = S.mm; f32 soft = fbm(n * (k / 7.f), S.seed + 141, 3, .6f), fine = noise(n * (k / max(1.1f, 3.f * foot * k)), S.seed + 142), gr = noise(n * (k / max(.55f, 3.f * foot * k)), S.seed + 143); f32 net = network(S, n, .13f); f32 clump = smooth(-.3f, 1.5f, fine + .6f * gr);
                f32 sponge = smooth(-.7f, 1.1f, fbm(n * (k / 3.2f), S.seed + 144, 4, .7f)); f32 pl = smooth(22, 210, ab) * (1 - s.pen) * (.25f + 1.1f * sponge); base = .168f * (.42f + .58f * mu) * expf(.13f * soft + .08f * fine + .16f * big * .6f) * (1 + .75f * net * clump) * (1 + 1.35f * pl) * (1 - .45f * s.pen - .30f * s.um); }
            if (S.flare[5] > 0) { f32 k; f32 r = ribbon(S, n, foot, k); base += .75f * r + 1.6f * k; }
        }
        if (nprom && sphere(o, d, 1 + Hm, p0, p1)) {
            f32 e = on ? t0 : p1; p0 = max(p0, 0.f); for (int i = 0; i < nprom; i++) {
                const Prom &R = P[i]; V c = R.mid * (1 + .4f * R.H); f32 rad = .62f * R.L + R.H, b0, b1; V oc = o - c; if (!sphere(oc, d, rad, b0, b1)) continue; b0 = max(b0, p0); b1 = min(b1, e); if (b1 <= b0) continue; if (dot(o + d * b0, R.mid) < 0 && dot(o + d * b1, R.mid) < 0) continue;
                f32 ds = clamp(R.W * .20f, .0004f, .01f); int N = min((int)((b1 - b0) / ds) + 1, 420); ds = (b1 - b0) / N;
                for (int k = 0; k < N; k++) { V p = o + d * (b0 + (k + jit) * ds); f32 sd = 0, den = prom_density(S, R, p, px, sd); if (den <= 0) continue; f32 dt = den * ds * S.mm * .16f; f32 r = len(p); f32 dil = .5f * (1 - sqrtf(max(1 - 1 / (r * r), 0.f))); f32 src = .20f * dil;                                                           /* scattered starlight: one value on and off the disc */ I += tr * (1 - expf(-dt)) * src; tr *= expf(-dt); if (tr < .01f) break; } }
        }
        if (sh) { // the thin hairy shell; only marched where the line of sight is slanted enough to see it
            f32 b = max(a0, 0.f); V nm = unit(o + d * (on ? end : -dot(o, d))); f32 mu = on ? -dot(nm, d) : 0; if (mu < .45f) {
                V ln = {0, 0, 0}; if (BLADES) { ln = canopy(S, nm, .006f * 696 / S.mm); f32 l = len(ln); ln = ln * (1 / (l + 12)); } f32 ds0 = max((BLADES ? .30f : 1.1f) * S.spic / S.mm, .8f * px) / Q; int N = clamp((end - b) / ds0, 8, TILE ? 40 : 620); f32 ds = (end - b) / N; f32 fade = smooth(.40f, .10f, mu);
                for (int k = 0; k < N; k++) { V p = o + d * (b + (k + jit) * ds); f32 den = spicule_density(S, p, px, ln); if (den <= 0) continue; f32 dt = den * ds * S.mm / S.spic * (on ? .030f : .16f) * fade; f32 h = (len(p) - 1) * S.mm; f32 src = .085f + .035f * expf(-h / (3 * S.spic)); I += tr * (1 - expf(-dt)) * src; tr *= expf(-dt); if (tr < .01f) break; } } }
        q[0] = I + tr * base; q[1] = on ? 1 : 0; });
}
// Extreme ultraviolet and X-ray bands (and cool rain): emission summed along the ray, through loops found by following field lines.
void euv(const Star *Sp, const Cam *C, f32 reach, int fine, int nprom, const Prom *P, f32 *out) {
    const Star &S = *Sp; if (MAPS) cubeA.bake(MAPN, 3, [&](V n, f32 *q) { Quiet a = quiet_corona(S, n, 1.6f / MAPN, fabsf(dot(Bfield(S, n), n))); q[0] = a.light; q[1] = a.hole; q[2] = a.fil; });
    pixels(*C, NB, out, [&](V o, V d, f32 jit, f32 *q) {
        f32 t0, t1, a0, a1; if (!sphere(o, d, reach, a0, a1)) return; bool on = sphere(o, d, 1.0006f, t0, t1) && t0 > 0; f32 end = on ? t0 : a1; a0 = max(a0, 0.f); f32 tc = -dot(o, d), px = max(on ? t0 : tc, a0) * C->pix / C->ss; f32 b0 = 1e9;
        // absorbing cool gas: prominences are dark in front of the disc in these bands
        f32 t = a0 + jit * clamp(.055f * (len(o + d * a0) - 1) + .0032f, .0032f, .05f) / Q; Hot prev; bool have = false; f32 tp = t; int guard = 0;
        while (PART != 2 && t < end && guard++ < 900) {
            V p = o + d * t; f32 h = max(len(p) - 1, 0.f); f32 ds = clamp(.055f * h + .0032f, .0032f, .05f) / Q; ds = min(ds, end - t + 1e-5f);
            Hot H = loop_state(S, p); f32 e[NB] = {0};
            bool near_ = have && len(H.foot - prev.foot) < .05f && H.l.open == prev.l.open; bool lively = near_ && (H.fb > 14 || prev.fb > 14); int K = lively ? clamp(max(len(H.foot - prev.foot) / (.55f / S.mm), (t - tp) / .0016f), 1, fine) : 1;
            if (have) for (int k = 0; k < K; k++) { f32 u = (k + jit) / K; Hot M = u > .5f ? H : prev; V pm = mix(o + d * tp, p, u); if (near_) { M.foot = unit(mix(prev.foot, H.foot, u)); M.l.other = unit(mix(prev.l.other, H.l.other, u)); M.fb = mix(prev.fb, H.fb, u); M.l.L = mix(prev.l.L, H.l.L, u); M.l.s = mix(prev.l.s, H.l.s, u); }
                f32 hm = max(len(pm) - 1, 0.f); f32 g[NB] = {0}; if (hm > .0012f) { hot_gas(S, M, hm, px, 0, g); flare_gas(S, M, pm, hm, px, g); if (HAZE < 1) { f32 e2 = smooth(reach - 1, .55f * (reach - 1), hm); for (int b = 0; b < NB; b++) g[b] *= e2; } } f32 w = (t - tp) / K; for (int b = 0; b < NB; b++) e[b] += g[b] * w; }
            if (have && HAZE < 1 && AWAY && h < .5f) { f32 rays = expf(.55f * noise(H.foot * 8, S.seed + 351) + .40f * noise(H.foot * 23, S.seed + 352) + .3f * noise(H.foot * 61, S.seed + 353) - .25f); f32 o = smooth(.5f, 1.f, H.l.apex); f32 c0 = .0080f * expf(-h / .052f) * rays * mix(1.f, .22f, o) * (t - tp); e[B171] += c0; e[B193] += .5f * c0; e[B211] += .25f * c0; }      /* the even quiet corona: scale height fitted to the fall-off beyond the limb in a real 17.1 nm frame */
            for (int b = 0; b < NB; b++) q[b] += e[b]; prev = H; have = true; tp = t; t += ds;
        }
        if (on && PART != 1) { // the chromosphere and low quiet corona, thinner than a step
            V n = unit(o + d * t0); f32 mu = max(-dot(n, d), .12f); auto dir = [&](V p) { return unit(canopy(S, p, .008f * 696 / S.mm)); }; f32 w = max(.9f / S.mm, 1.3f * px); bool away = HAZE < 1 && AWAY; f32 f1 = away ? 0 : comb(n, w, w * 9, S.seed + 61, S.t * .8f, dir), f2 = away ? 0 : comb(n, w * 3.2f, w * 22, S.seed + 62, S.t * .4f, dir); f32 big = fbm(n * (1 / (1.6f * S.super_)), S.seed + 63, 3);
            f32 web = network(S, n, .26f), bz = fabsf(dot(Bfield(S, n), n)); f32 pl = smooth(25, 300, bz) * smooth(S.bpeak * .8f, S.bpeak * .4f, bz); f32 hole; if (HAZE < 1 && !boxes.empty()) hole = mix(1.f, .24f, smooth(-.45f, .55f, loop_state(S, n * 1.02f).l.apex - .55f + .22f * fbm(n * (1 / (1.3f * S.super_)), S.seed + 66, 4, .6f))); else { Line l = trace(S, n * 1.004f); hole = l.open ? .30f : mix(1.f, .30f, smooth(.25f, 1.45f, l.apex)); }
            f32 absorb = 1; f32 g = expf(.55f * f1 + .55f * f2 + .50f * big - .45f); if (away) { Quiet Qc; if (MAPS) cubeA.read(n, &Qc.light); else Qc = quiet_corona(S, n, px, bz); g = .55f * Qc.light; hole = 1; web = 0; absorb = 1 - .72f * Qc.fil * (1 - Qc.hole); for (int b = 0; b < NB; b++) q[b] *= mix(1.f, absorb, .6f); }
            else if (HAZE < 1) { f32 sp = fbm(n * (S.mm / 5.f) + noise3(n * (S.mm / 11.f), S.seed + 65) * .5f, S.seed + 64, 4, .62f); g = .42f * expf(.62f * sp + .20f * f1 + .10f * f2 + .55f * big - .35f); } f32 lim = 1 / (mu + .15f);
            f32 fl = 0, k = 0; if (S.flare[5] > 0) fl = ribbon(S, n, px, k) + 2 * k;
            q[B304] += (.020f * g * (1 + 3.0f * web) + (HAZE < 1 ? .07f : .16f) * pl * expf(.5f * f1) + 9.f * fl) * (.5f + .5f * lim * .6f); q[B171] += .0062f * g * hole * absorb * (1 + .8f * web) * (away ? .55f + .16f * lim : lim * .7f) + 5 * fl; q[B193] += .0024f * g * hole * lim * .6f + 2.2f * fl; q[B211] += .0013f * g * hole * lim * .6f + 1.1f * fl; q[B094] += .5f * fl;
        }
    });
}
// Bake connectivity: spec has centre xyz, half-size (tangent), top per box; the finest boxes come first, six cube faces last.
void bake(const Star *S, int nb, const f32 *spec, int n, int nh, int ng, int ngh, int exact) {
    boxes.clear(); box_exact = exact; std::vector<Box> made;
    for (int i = 0; i < nb; i++) { Box B; B.k = unit(vv(spec + 5 * i)); frame(B.k, B.e, B.f); B.half = spec[5 * i + 3]; B.top = spec[5 * i + 4]; B.n = n; B.nh = nh; made.push_back(B); }
    if (ng) for (int i = 0; i < 6; i++) { Box B; f32 a[3] = {0, 0, 0}; a[i / 2] = (i & 1) ? -1 : 1; B.k = vv(a); frame(B.k, B.e, B.f); B.half = 1.02f; B.top = 1.48f; B.n = ng; B.nh = ngh; made.push_back(B); }
    for (Box &B : made) { B.v.resize((size_t)10 * B.n * B.n * B.nh);
#pragma omp parallel for schedule(dynamic, 4) collapse(2)
        for (int k = 0; k < B.nh; k++) for (int j = 0; j < B.n; j++) for (int i = 0; i < B.n; i++) { f32 a = (i * 2.f / (B.n - 1) - 1) * B.half, b = (j * 2.f / (B.n - 1) - 1) * B.half; V d = unit(B.k + B.e * a + B.f * b); f32 h = sq(k / (f32)(B.nh - 1)) * B.top; Hot H = loop_exact(*S, d * (1 + max(h, 4e-4f)));
            f32 *q = &B.v[10 * (((size_t)k * B.n + j) * B.n + i)]; q[0] = H.foot.x; q[1] = H.foot.y; q[2] = H.foot.z; q[3] = H.l.other.x; q[4] = H.l.other.y; q[5] = H.l.other.z; q[6] = H.l.s; q[7] = H.l.L; q[8] = H.fb; q[9] = H.l.open; } }
    boxes.swap(made);
}
#ifdef COUNT
void tally(long long *o) { o[0] = nN; o[1] = nC; o[2] = nF; o[3] = nL; o[4] = nD; o[5] = nW; o[6] = nT; o[7] = nM; o[8] = nBake; nBake = 0; nN = nC = nF = nL = nD = nW = nT = nM = 0; }
#endif
void sample_surface(const Star *S, int n, const f32 *p, f32 foot, f32 mu, f32 *out) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) { Surf s = surface(*S, unit(vv(p + 3 * i)), foot, mu); out[4 * i] = s.T; out[4 * i + 1] = s.fac; out[4 * i + 2] = s.bz; out[4 * i + 3] = s.um + 2 * s.pen; }
}
void threads(const Cam *C, int nl, const int *start, int nch, const f32 *v, f32 ball, const f32 *axes, f32 blur, f32 *out) { lay_threads(C->eye, C->f, C->r, C->u, C->pix, C->w, C->h, nl, start, nch, v, ball, axes, blur, out); }
void lines_at(const Star *S, int n, const f32 *p, int m, f32 *out, f32 *info) { Aside aside; 
#pragma omp parallel for schedule(dynamic, 8)
    for (int i = 0; i < n; i++) line_points(*S, vv(p + 3 * i), m, out + (size_t)3 * m * i, info + 4 * i); }
void sample_cells(int n, const f32 *p, f32 cell, u32 seed, f32 *out) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) out[i] = cell_flux(unit(vv(p + 3 * i)), cell, seed, 1.3f, 0); }
void sample_network(const Star *S, int n, const f32 *p, f32 sharp, f32 *out) { Aside aside;  for (int i = 0; i < n; i++) out[i] = network(*S, unit(vv(p + 3 * i)), sharp); }
void sample_spots(const SpotMap *M, int n, const f32 *p, f32 foot, f32 *out) {
#pragma omp parallel for schedule(dynamic, 64)
    for (int i = 0; i < n; i++) { Spot s = spot_at(*M, unit(vv(p + 3 * i)), foot); f32 *q = out + 5 * i; q[0] = s.T4; q[1] = s.um; q[2] = s.pen; q[3] = s.plage; q[4] = s.bz; } }
#include "others_api.h"
void field_at(const Star *S, int n, const f32 *p, f32 *out) { Aside aside;  for (int i = 0; i < n; i++) { V b = Bfield(*S, vv(p + 3 * i)); out[3 * i] = b.x; out[3 * i + 1] = b.y; out[3 * i + 2] = b.z; } }
void trace_at(const Star *S, int n, const f32 *p, f32 *out) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) { Line l = trace(*S, vv(p + 3 * i)); f32 *q = out + 10 * i; q[0] = l.foot.x; q[1] = l.foot.y; q[2] = l.foot.z; q[3] = l.other.x; q[4] = l.other.y; q[5] = l.other.z; q[6] = l.s; q[7] = l.L; q[8] = l.apex; q[9] = l.open; } }
}
