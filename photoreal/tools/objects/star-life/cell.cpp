// Path tracer for single cells and crowds. Lengths in micrometres. A cell is a few star-shaped leaves r = R(direction) about its middle, stored as cube maps, so one step of a ray costs one map read.
// A leaf is 25 nm of graphite: it sends back a little (more at a glancing angle), lets some light through, and keeps the rest. Four leaves together let almost nothing through.
#include "../stars-look/base.h"
#include <omp.h>
#include <cstring>
struct Rng { u32 s; f32 u() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (s >> 8) * (1.f / 16777216.f); } };
struct Hit { f32 t; V n; int cell, leaf; f32 edge, face; };
struct Body { V c; f32 r; f32 m[9]; int kind; f32 dim; };                 // place, scale (5 = 1), turn, which shape, spare
struct Node { V lo, hi; int a, b, first, n; };
enum { LEAVES = 4, NK = 12, CN = 384 };
struct Kind { Cube m; int leaves; f32 top; bool open; f32 core; };         // map channels per leaf: radius, there (1) or torn away (<.5); then: drive face
static Kind K[NK]; static std::vector<Body> B; static std::vector<Node> T; static std::vector<int> ord;
static f32 GX = 1;
// What a shell is like. style: 0 whole, 1 young (just divided: smooth, thin places), 2 old and cracked, 3 burst, 4 one half of a dividing pair (partner on +x), 5 daughter with half a coat, 6 plate-like, 7 predator's meal: emptied
static void shape(int k, int style, u32 s) {
    Kind &Q = K[k]; Q.leaves = LEAVES; Q.open = style == 3 || style == 7; Q.core = style == 3 ? 1.f : style == 7 ? 0 : 0; Q.top = 0;
    V pl[60]; f32 pd[60]; int np = style == 1 ? 26 : 44; for (int i = 0; i < np; i++) { f32 z = 1 - 2 * (i + .5f) / np, a = i * 2.39996f + s; V d = unit(v3(sqrtf(1 - z * z) * cosf(a), sqrtf(1 - z * z) * sinf(a), z) + v3(rnd(i, 1, 0, s) - .5f, rnd(i, 2, 0, s) - .5f, rnd(i, 3, 0, s) - .5f) * .42f); pl[i] = d; pd[i] = .968f + .045f * rnd(i, 4, 0, s); }
    V tear[5]; f32 tr[5]; int nt = style == 3 ? 2 : style == 7 ? 3 : style == 2 ? 3 : 0; for (int i = 0; i < nt; i++) { tear[i] = unit(v3(rnd(i, 5, 0, s) - .5f, rnd(i, 6, 0, s) - .9f, rnd(i, 7, 0, s) - .5f)); tr[i] = (style == 3 ? .92f : style == 7 ? .8f : .30f) * (.55f + .6f * rnd(i, 8, 0, s)); } if (style == 3) { tear[0] = unit(v3(.25f, -1, .35f)); tr[0] = .95f; }
    Q.m.bake(CN, LEAVES * 2 + 1, [&](V n, f32 *o) {
        // onion facets: flat plates that meet in soft ridges, as rolled carbon does; softened toward a ball
        f32 r = 9, r2 = 9; for (int i = 0; i < np; i++) { f32 c = dot(n, pl[i]); if (c < .5f) continue; f32 q = pd[i] / c; if (q < r) { r2 = r; r = q; } else r2 = min(r2, q); } f32 soft = .020f, hh = sat(.5f + .5f * (r2 - r) / soft); r = r2 + (r - r2) * hh - soft * hh * (1 - hh); f32 flat = style == 1 || style == 4 ? .30f : style == 6 ? .95f : .62f; f32 R0 = mix(1.f, r, flat);
        f32 swell = .030f * fbm(n * 1.7f, s + 1, 3), wr = ridge(n * 4.2f + noise3(n * 2.f, s + 3) * .4f, s + 2, 3, .55f, 1.3f), fine = fbm(n * 15.f, s + 4, 4, .62f); f32 smoothen = style == 1 ? .4f : 1.f;
        f32 face = smooth(.80f, .87f, n.x); f32 rim = expf(-sq((n.x - .815f) / .022f)); if (style == 4 || style == 5) { face = rim = 0; }
        f32 base = R0 + swell + smoothen * (.0085f * wr + .0011f * fine) * (1 - face);  base += .020f * rim - .055f * face * smooth(.80f, 1.f, n.x); if (face > 0) { f32 az = atan2f(n.y, n.z), rr = acosf(clamp(n.x, -1, 1)) / .62f; base += face * .0042f * sinf(az * 34 + 3 * noise(n * 4.f, s + 9)) * smooth(.08f, .5f, rr) + face * .003f * sinf(rr * 44); }
        if (style == 4) { f32 c = n.x; base *= mix(1.f, .86f, smooth(.0f, .75f, c)); base += .30f * smooth(.80f, 1.f, c); f32 az = atan2f(n.y, n.z); base += .020f * sinf(az * 17 + 4 * noise(n * 3.f, s + 8)) * smooth(.45f, .75f, c) * smooth(1.f, .9f, c); }
        for (int l = 0; l < LEAVES; l++) { // leaf 0 is outermost
            f32 there = 1, Rl = base - l * .055f, e = fbm(n * 2.6f + v3(l * 3.1f, 0, 0), s + 20 + l, 4, .58f), q = 1e3f;
            if (l == 0 && style != 1) { q = e + (style == 2 ? .35f : .85f); there = q; }                                  // the newest leaf never quite closes: its edge is a terrace
            if (l == 1 && (style == 2 || style == 5)) there = min(there, e + (style == 5 ? .5f : 1.0f));
            if (style == 5 && l == 0) there = min(there, e - .1f);
            for (int i = 0; i < nt; i++) { f32 a = acosf(clamp(dot(n, tear[i]), -1, 1)); f32 zig = .15f * fbm(n * 2.2f, s + 60 + i + l, 3, .5f) + .07f * fabsf(noise(n * 7.3f, s + 70 + l)); f32 d = (a - tr[i] * (1 - .13f * l)) + zig; there = min(there, d * 6); f32 da = a - tr[i] * (1 - .13f * l) + .10f * fbm(n * 1.9f, s + 60 + i + l, 2); f32 near = sq(smooth(.42f, -.06f, da)); Rl += near * (.15f + .09f * noise(n * 2.2f, s + 80 + l)) * (style == 2 ? .22f : 1.f) * (1 + .5f * (LEAVES - 1 - l) * .4f); }
            f32 lift = expf(-max(there, 0.f) / .10f); if (l == 0) Rl += .022f * lift * (there < 90); o[2 * l] = Rl * 5; o[2 * l + 1] = there; }
        o[LEAVES * 2] = face; });
    for (size_t i = 0; i < Q.m.v.size(); i += Q.m.ch) for (int l = 0; l < LEAVES; l++) Q.top = max(Q.top, Q.m.v[i + 2 * l]); if (style != 3 && style != 7) Q.leaves = style == 1 ? 1 : 2;      // what lies under two whole leaves is never seen
}
static inline V turn(const f32 *m, V p) { return {m[0] * p.x + m[1] * p.y + m[2] * p.z, m[3] * p.x + m[4] * p.y + m[5] * p.z, m[6] * p.x + m[7] * p.y + m[8] * p.z}; }
static inline V back(const f32 *m, V p) { return {m[0] * p.x + m[3] * p.y + m[6] * p.z, m[1] * p.x + m[4] * p.y + m[7] * p.z, m[2] * p.x + m[5] * p.y + m[8] * p.z}; }
static bool cast(int id, V o, V d, f32 tmin, f32 &best, Hit &H, f32 cone) {
    const Body &b = B[id]; const Kind &k = K[b.kind]; f32 sc = b.r / 5; V O = turn(b.m, (o - b.c) * (1 / sc)), D = turn(b.m, d); f32 bb = dot(O, D), cc = dot(O, O) - sq(k.top * 1.002f), h = bb * bb - cc; if (h <= 0) return false; h = sqrtf(h); f32 t = max(-bb - h, tmin / sc), t1 = min(-bb + h, best / sc); if (t >= t1) return false;
    f32 a[LEAVES * 2 + 1], pv[LEAVES], pt = t; bool first = true; f32 w[LEAVES * 2 + 1];
    for (int n = 0; n < 220 && t < t1; n++) { V p = O + D * t; f32 r = len(p); k.m.read(p, a); f32 gap = 1e9; for (int l = 0; l < k.leaves; l++) { f32 q = r - a[2 * l]; if (!first && q * pv[l] <= 0 && (q != 0 || pv[l] != 0)) { // crossed leaf l between pt and t
                f32 ta = pt, tb = t, qa = pv[l]; for (int i = 0; i < 9; i++) { f32 m = .5f * (ta + tb); V z = O + D * m; k.m.read(z, w); f32 qm = len(z) - w[2 * l]; if (qm * qa > 0) ta = m; else tb = m; } V z = O + D * tb; k.m.read(z, w); if (w[2 * l + 1] > 0 && tb * sc > tmin && tb * sc < best) { best = tb * sc; H.t = best; H.cell = id; H.leaf = l; H.edge = w[2 * l + 1]; H.face = w[LEAVES * 2];
                    f32 rr = len(z), e = max(.018f, cone * best / sc * .7f); V u, v; V m0 = z * (1 / rr); frame(m0, u, v); f32 w1[LEAVES * 2 + 1], w2[LEAVES * 2 + 1], w3[LEAVES * 2 + 1], w4[LEAVES * 2 + 1]; f32 ee = e / rr; k.m.read(unit(m0 + u * ee), w1); k.m.read(unit(m0 - u * ee), w2); k.m.read(unit(m0 + v * ee), w3); k.m.read(unit(m0 - v * ee), w4);
                    V nn = unit(m0 - u * ((w1[2 * l] - w2[2 * l]) / (2 * e)) - v * ((w3[2 * l] - w4[2 * l]) / (2 * e))); H.n = back(b.m, nn); t1 = tb; } } pv[l] = q; gap = min(gap, fabsf(q)); }
        first = false; pt = t; t += clamp(gap * .55f, .022f, .8f); }
    return H.cell == id && H.t == best; }
static bool boxhit(const Node &n, V o, V i, f32 best) { f32 a = (n.lo.x - o.x) * i.x, b = (n.hi.x - o.x) * i.x, lo = min(a, b), hi = max(a, b); a = (n.lo.y - o.y) * i.y; b = (n.hi.y - o.y) * i.y; lo = max(lo, min(a, b)); hi = min(hi, max(a, b)); a = (n.lo.z - o.z) * i.z; b = (n.hi.z - o.z) * i.z; lo = max(lo, min(a, b)); hi = min(hi, max(a, b)); return hi >= max(lo, 0.f) && lo < best; }
static bool trace(V o, V d, f32 tmin, Hit &H, f32 cone) { f32 best = 1e9; H.cell = -1; H.t = 1e9; if (T.empty()) return false; V i = v3(1 / (fabsf(d.x) < 1e-9f ? 1e-9f : d.x), 1 / (fabsf(d.y) < 1e-9f ? 1e-9f : d.y), 1 / (fabsf(d.z) < 1e-9f ? 1e-9f : d.z)); int st[64], n = 0; st[n++] = 0; while (n) { const Node &q = T[st[--n]]; if (!boxhit(q, o, i, best)) continue; if (q.n) for (int k = 0; k < q.n; k++) cast(ord[q.first + k], o, d, tmin, best, H, cone); else { st[n++] = q.a; st[n++] = q.b; } } return H.cell >= 0; }
static int grow(int a, int b) { Node q; q.lo = v3(1e9, 1e9, 1e9); q.hi = v3(-1e9, -1e9, -1e9); for (int i = a; i < b; i++) { const Body &c = B[ord[i]]; f32 r = c.r / 5 * K[c.kind].top * 1.01f; q.lo = v3(min(q.lo.x, c.c.x - r), min(q.lo.y, c.c.y - r), min(q.lo.z, c.c.z - r)); q.hi = v3(max(q.hi.x, c.c.x + r), max(q.hi.y, c.c.y + r), max(q.hi.z, c.c.z + r)); } int me = T.size(); q.first = a; q.n = b - a; q.a = q.b = 0; T.push_back(q); if (b - a <= 2) return me; V s = q.hi - q.lo; int ax = s.x > s.y && s.x > s.z ? 0 : s.y > s.z ? 1 : 2; std::nth_element(ord.begin() + a, ord.begin() + (a + b) / 2, ord.begin() + b, [&](int i, int j) { const f32 *p = &B[i].c.x, *q = &B[j].c.x; return p[ax] < q[ax]; }); int l = grow(a, (a + b) / 2), r = grow((a + b) / 2, b); T[me].a = l; T[me].b = r; T[me].n = 0; return me; }
struct World { f32 down[3], star, sky[3], heat, line, core[3]; f32 sun[3], sunrad, sunI; f32 fog; u32 seed; int mode; };      // star: light of the surface below (1 = its own, neutral white is the camera's); a second small sun for flight; mode 0 light, 1 shell heat, 2 drive line
static V env(const World &W, V d) { f32 c = d.x * W.down[0] + d.y * W.down[1] + d.z * W.down[2]; V o = v3(W.sky[0], W.sky[1], W.sky[2]); if (W.star > 0) { f32 m = smooth(-.012f, .012f, c - .035f); if (m > 0) { f32 mu = sqrtf(max(c, 0.f)); V k = v3(.42f + .58f * mu, .34f + .66f * mu, .24f + .76f * mu); V q = d * (1 / max(c, .05f)); f32 g = 1 + .10f * fbm(q * 3.f, W.seed, 3) * smooth(.06f, .3f, c); o += k * (W.star * m * g); } f32 gl = expf(-max(.035f - c, 0.f) / .05f); o += v3(1, .62f, .52f) * (W.star * .0016f * gl * (1 - m)); } if (W.sunI > 0) { f32 s = dot(d, v3(W.sun[0], W.sun[1], W.sun[2])); if (s > cosf(W.sunrad)) o += v3(1, 1, 1) * W.sunI; } return o; }
extern "C" {
void cell_kind(int k, int style, u32 seed) { shape(k, style, seed); }
void cell_scene(int n, const f32 *p) { B.clear(); T.clear(); for (int i = 0; i < n; i++, p += 15) { Body b; b.c = v3(p[0], p[1], p[2]); b.r = p[3]; memcpy(b.m, p + 4, 36); b.kind = (int)p[13]; b.dim = p[14]; B.push_back(b); } ord.resize(n); for (int i = 0; i < n; i++) ord[i] = i; if (n) grow(0, n); }
// cam: eye, forward, right, up (12), pixel size, lens half width, focus distance. out: r g b, alpha
void cell_draw(const f32 *cam, int w, int h, int spp, const World *Wp, int depth, f32 *out) {
    const World &W = *Wp; V E = v3(cam[0], cam[1], cam[2]), F = v3(cam[3], cam[4], cam[5]), Rr = v3(cam[6], cam[7], cam[8]), U = v3(cam[9], cam[10], cam[11]); f32 pix = cam[12], lens = cam[13], foc = cam[14];
#pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < h; j++) for (int i = 0; i < w; i++) { V sum = v3(0, 0, 0); f32 al = 0; Rng g = {hash(i, j, 77, W.seed) | 1}; for (int s = 0; s < 4; s++) g.u(); f32 r0 = g.u(), r1 = g.u();
        for (int s = 0; s < spp; s++) { f32 a = fmodf(r0 + s * .7548777f, 1), b = fmodf(r1 + s * .5698403f, 1); V d = F + Rr * ((i + a - w * .5f) * pix) - U * ((j + b - h * .5f) * pix); V o = E; if (lens > 0) { f32 q = sqrtf(g.u()) * lens, z = 6.2831853f * g.u(); V at = E + d * foc; o = E + Rr * (q * cosf(z)) + U * (q * sinf(z)); d = at - o; } d = unit(d); V thr = v3(1, 1, 1), L = v3(0, 0, 0); f32 cone = pix;
            for (int k = 0; k <= depth; k++) { Hit H; if (!trace(o, d, k ? .012f : 0, H, cone)) { V e = env(W, d); if (k == 0) { L += e; } else L += thr * e; break; } if (k == 0) al += 1; if (k == depth) break;
                const Body &b = B[H.cell]; V n = H.n; bool in = dot(n, d) > 0; if (in) n = n * -1; V p = o + d * H.t; f32 c = max(-dot(n, d), .001f); const Kind &kk = K[b.kind];
                if (kk.core > 0 && in) { V m = (p - b.c) * (1 / b.r); }
                f32 fa = H.face * (H.leaf == 0 || H.edge > 50);
                if (W.mode == 1) { f32 em = 1 - (.03f + .97f * powf(1 - c, 5)); L += thr * (W.heat * em); } if (W.mode == 2 && !in) { L += thr * (W.line * H.face * sq(1 + c) * .25f * c / max(c, .2f)); L += thr * (W.heat); }
                // light: gloss off a graded black skin; roughness changes from leaf to leaf and place to place
                V q = turn(b.m, (p - b.c) * (5 / b.r)); f32 wear = noise(q * .55f, 91 + b.kind) , al2 = clamp(.17f + .07f * wear + .10f * (H.leaf == 0) - .09f * fa, .05f, .5f); f32 a4 = al2 * al2, u1 = g.u(), u2 = g.u(); f32 ct = sqrtf((1 - u1) / (1 + (a4 - 1) * u1)), st = sqrtf(max(1 - ct * ct, 0.f)), ph = 6.2831853f * u2; V tx, ty; frame(n, tx, ty); V m = unit(tx * (st * cosf(ph)) + ty * (st * sinf(ph)) + n * ct); f32 cm = max(-dot(m, d), 0.f);
                bool lone = kk.open; f32 rim = lone ? smooth(.0f, .10f, H.edge) : 1; f32 R0 = lone && in ? .10f : .030f, Fr = R0 + (1 - R0) * powf(1 - cm, 5) * (1 - .55f * al2); f32 through = lone ? expf(-.76f / max(c, .15f)) * .92f : 0; f32 sg = g.u();
                f32 pt = through > 0 ? clamp((1 - Fr) * through / ((1 - Fr) * through + Fr + .02f), .15f, .85f) : 0, pr = 1 - pt; if (k > 0 && Fr < .25f && through == 0) pr = .25f; if (sg < pr) { V r = d + m * (2 * cm); if (dot(r, n) <= 0) break; f32 sh = min(1.f, 2 * dot(m, n) * min(c, dot(r, n)) / max(cm, 1e-3f)); thr = thr * (Fr / pr * sh); o = p + n * .012f; d = unit(r); } else if (pt > 0 && sg < pr + pt) { thr = thr * v3(1.06f, 1.f, .90f) * ((1 - Fr) * through / pt); o = p - n * .012f; } else break;      /* graphite this thin passes slightly more red than blue */
                if (kk.core > 0 && lone) { f32 q2 = len(o - b.c); if (q2 < 4.6f * b.r / 5) { V oc = o - b.c; f32 bb = dot(oc, d), cm2 = dot(oc, oc) - bb * bb; f32 R2 = sq(2.1f * b.r / 5); L += thr * v3(W.core[0], W.core[1], W.core[2]) * (b.dim * expf(-cm2 / R2) * (bb < 0 ? 1 : .2f)); } }
                cone += .02f; }
            if (!(L.x + L.y + L.z < 1e9f)) L = v3(0, 0, 0); f32 cl = 40; L = v3(min(L.x, cl), min(L.y, cl), min(L.z, cl)); sum += L; }
        f32 *q = out + ((size_t)j * w + i) * 4; q[0] = sum.x / spp; q[1] = sum.y / spp; q[2] = sum.z / spp; q[3] = al / spp; } }
}
