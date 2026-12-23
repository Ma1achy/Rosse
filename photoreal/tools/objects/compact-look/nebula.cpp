// Shells round compact stars: a pulsar's nebula (threads that hang inward, a glowing filling, shock ring, torus, jets) and an old nova's shell of comet-like knots.
// Straight rays, thin gas (no absorption). Lengths in units of the outer radius. Light in units of the nebula's mean surface brightness.
#include "../stars-look/base.h"
#include <omp.h>
struct Cam2 { f32 eye[3], f[3], r[3], u[3], pix; int w, h, ss; };
static inline V vv(const f32 *a) { return {a[0], a[1], a[2]}; }
struct Neb { float kind, thread, fill, torus, ax, ay, az, t, seed, cells, shock; };
struct Three { f32 a, b, c; u32 id; };
static Three near3(V p, u32 s) { int i = floorf(p.x), j = floorf(p.y), k = floorf(p.z); f32 a = 9, b = 9, c = 9; u32 id = 0; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { u32 h = hash(i + x, j + y, k + z, s), g = h * 0x9e3779b1u ^ (h >> 13); V q = v3(i + x + h01(h) - p.x, j + y + h01(h * 0x2c1b3c6du) - p.y, k + z + h01(g * 0x297a2d39u) - p.z); f32 d = dot(q, q); if (d < a) { c = b; b = a; a = d; id = h; } else if (d < b) { c = b; b = d; } else if (d < c) c = d; } return {sqrtf(a), sqrtf(b), sqrtf(c), id}; }
// Threads: one net of cells. Dense gas collects on the walls between cells and, most of all, at the joints; the light fluid inside pushes up through the cells,
// so walls hang inward a little and joints hang inward a third of the radius, thinning as they go. Small cells ride inside the large ones.
static void threads(const Neb &N, int oct, V p, f32 r, V &light, f32 &skin) {
    V d = p * (1 / r); V w = noise3(d * 3.1f, 701) * .075f + noise3(d * 9.f, 702) * .024f + noise3(d * (4.5f + 4 * r), 703) * .075f + noise3(d * (12 + 6 * r), 709) * .024f; V e = unit(d + w); u32 sd = 710 + (u32)N.seed; f32 red = 0, teal = 0, deep = 0; f32 mj = dot(d, v3(.29f, -.55f, .78f)); f32 R = (1 + .035f * noise(d * 1.9f, 704) + .018f * noise(d * 4.3f, 708)) / sqrtf(mj * mj + (1 - mj * mj) * 1.56f) * 1.03f;      // the Crab's outline: 4.4 by about 3 pc skin = R;
    for (int l = 0; l < 2; l++) { f32 k = N.cells * (l ? 2.5f : 1.f); Three c = near3(e * k, sd + l * 17); f32 wl = c.b - c.a, jt = c.c - c.a, s = R + (l ? .010f : .028f) * min(wl * 2, .8f) - r; if (s < -.05f) continue; f32 rn = h01(c.id * 0x8da6b343u), sc = l ? .50f : 1.f; f32 Lw = .19f * sc, Lf = .43f * sc * (.55f + .45f * noise(e * (k * .6f), 705)); Lf = max(Lf, .05f); f32 am = l ? .55f : 1.f; (void)rn;
        f32 up = smooth(-.012f, .012f, s); f32 ww = .040f * (1.1f - .6f * sat(s / Lw)), wj = .115f * (1.08f - .80f * sat(s / Lf)); f32 fw = up * smooth(Lw, .2f * Lw, s), fj = up * smooth(Lf, .4f * Lf, s);
        red += am * (.30f * fw * expf(-sq(wl / ww)) + 1.25f * fj * expf(-sq(jt / wj))); teal += am * (.09f * fw * expf(-sq(wl / (1.7f * ww))) + .26f * fj * expf(-sq(jt / (1.5f * wj)))); deep += am * 1.4f * fj * expf(-sq(jt / (.55f * wj))); teal += .010f * expf(-sq(s / .02f)); }
    if (red + teal < 1e-4f) { light = v3(0, 0, 0); return; } f32 cl = expf(1.15f * fbm(d * (10 + 4.5f * r), 706, oct, .62f)      /* gas streams along the threads, so clumps are about twice longer along the radius */ - .55f), io = expf(.8f * noise(d * 2.3f, 707)); red *= cl; teal *= sqrtf(cl) * io; deep *= cl * cl;
    light = v3(1.f, .10f, .13f) * (red * 1.1f) + v3(.05f, .78f, .60f) * (teal * .95f) + v3(1.f, .05f, .02f) * (deep * .5f); 
}
// Knots of the shock ring: they flare up at random places, sizes and strengths, live a few months and drift a little. t in the wisps' units.
static f32 knots_on_ring(f32 ph, f32 t) { f32 o = 0; for (int i = 0; i < 15; i++) { f32 life = .8f + 1.6f * rnd(i, 1, 0, 771), a = t / life + rnd(i, 2, 0, 771), k = floorf(a), u = a - k; int g = (int)k; f32 at = 6.2832f * rnd(i, g, 3, 771) + .15f * u, w = .025f + .13f * sq(rnd(i, g, 4, 771)), b = .35f * powf(rnd(i, g, 5, 771) + .03f, -.8f); f32 d = ph - at; d -= 6.2832f * floorf(d / 6.2832f + .5f); o += min(b, 4.f) * sq(sinf(PI * u)) * expf(-sq(d / w)); } return o; }
static f32 filling(const Neb &N, V p, f32 r, V a, V k, bool still) {
    V e = unit(cross(a, v3(.3f, .2f, 1))), f = cross(a, e); f32 z = dot(p, a), x = dot(p, e), y = dot(p, f), rho = sqrtf(x * x + y * y) + 1e-6f, ph = atan2f(y, x); f32 out = 0;
    if (still && r < 1.02f) { f32 fib = fbm(v3(rho * 11 + 1.3f * noise(p * 4.f, 721), z * 15 + 1.3f * noise(p * 4.f, 722), 2.2f * cosf(ph)), 723, 5, .62f), big = noise(p * 2.6f, 724); f32 hole = smooth(N.shock * .8f, N.shock * 1.6f, r); out += .75f * (1 - smooth(.35f, 1.f, r)) * expf(.40f * fib + .30f * big) * powf(r + .12f, -.55f) * hole; }
    if (!still && r < .75f && N.torus > 0) {
        V rh = (e * x + f * y) * (1 / rho); f32 be = .50f * expf(-rho / .5f), D = sqrtf(1 - be * be) / (1 - be * dot(rh, k)), boost = D * D * sqrtf(D); f32 s = N.shock;
        // wisps leave the shock ring at half the speed of light, slow down and fade; seen as arcs, sharper and brighter where the gas comes toward us
        f32 bn = .06f * noise(v3(1.1f * cosf(ph), 1.1f * sinf(ph), N.t * .4f), 731), q = (sqrtf(rho * rho + z * z) / s - 1) * (1 + bn); f32 lat = expf(-sq(z / (.048f * rho + .015f * s)));
        f32 wi = 0; if (q > -.4f && q < 5) { f32 ph1 = q * 1.5f - N.t * 1.4f + bn * 1.1f + .07f * noise(v3(2 * cosf(ph), 2 * sinf(ph), 7), 732); f32 u = ph1 - floorf(ph1); u32 id = (int)floorf(ph1); f32 ww = .10f + .035f * q; wi = .13f / ww * expf(-sq((u - .5f) / ww)) * (.4f + 1.2f * rnd((int)id, 3, 1, 733)) * smooth(0, .3f, q) * expf(-q / 1.7f) * expf(.75f * noise(v3(1.2f * cosf(ph), 1.2f * sinf(ph), id * 3.7f), 734) - .2f); }      /* long arcs that fade along their length; short pieces used to read as letters */
        f32 ring = expf(-sq((rho - s) / (.10f * s))) * expf(-sq(z / (.09f * s))) * (.55f + .35f * noise(v3(1.5f * cosf(ph), 1.5f * sinf(ph), N.t * .5f), 735) + knots_on_ring(ph, N.t)); f32 tor = expf(-(sq((rho - 2.75f * s) / (1.0f * s)) + sq(z / (.62f * s)))) * expf(.7f * fbm(v3(rho / s * 4 + 2 * cosf(ph), z / s * 5, 2 * sinf(ph)), 736, 4, .6f)); out += N.torus * boost * (8.5f * ring + 7.5f * wi * lat + .75f * tor);
        f32 zz = fabsf(z) / s; f32 sg = z > 0 ? 1.f : -1.f; if (zz > .35f && zz < 9) { f32 bx = .055f * zz * zz * .35f * s * noise(v3(zz * .55f, sg * 5, N.t * .1f), 737) * 1.6f + .10f * s * noise(v3(zz * 1.7f - N.t, sg * 9, 0), 738), by = .055f * zz * zz * .35f * s * noise(v3(zz * .55f, sg * 5 + 40, 0), 739) * 1.6f; f32 wj = s * (.09f + .075f * zz), dj = (sq(x - bx) + sq(y - by)) / (wj * wj); f32 bj = .30f * sg * dot(a, k), Dj = sqrtf(1 - .09f) / (1 - bj); out += N.torus * powf(Dj, 2.5f) * 3.2f * expf(-dj) * smooth(.35f, .9f, zz) * expf(-zz / 3.2f) * expf(.7f * noise(v3(zz * 3 - 3 * N.t, x / wj, y / wj), 740)) * (1 / (.5f + .35f * zz)); }
        out += N.torus * 6 * expf(-(sq((z - .55f * s) / (.10f * s)) + sq(rho / (.07f * s))));      // the small knot just above the star
    }
    return out;
}
// Comet-like knots: a dense head and a wavy tail that points away from the star.
struct Knot { V c, u, t1; f32 sz, T, ph, br; }; static std::vector<Knot> kn; static std::vector<std::vector<int>> bin; static const int NB = 72; static const f32 HB = 1.45f;
static f32 boxy(V p) { return powf(sq(sq(hypotf(p.x, p.y))) + sq(sq(p.z * .82f)), .25f); }
static void place(const Neb &N) {      // all knots once, then a coarse grid that lists the knots touching each cell
    kn.clear(); bin.assign(NB * NB * NB, {}); for (int l = 0; l < 2; l++) { f32 k = l ? 17.f : 9.5f; int m = (int)(1.3f * k) + 1; for (int i = -m; i < m; i++) for (int j = -m; j < m; j++) for (int q = -m; q < m; q++) {
        u32 h = hash(i, j, q, 751 + l + (u32)N.seed), g = h * 0x9e3779b1u ^ (h >> 13), g2 = g * 0x2c1b3c6du ^ (g >> 11); V c = v3(i + h01(h), j + h01(h * 0x2c1b3c6du), q + h01(g * 0x297a2d39u)) * (1 / k); f32 cb = boxy(c), pr = expf(-sq((cb - .88f) / .11f)) * (.55f + .5f * noise(unit(c) * 2.3f, 752)) * (1 + .8f * expf(-sq(c.z / .16f))); if (h01(g2) > pr) continue;
        Knot K; K.c = c; K.u = unit(c); V t2; frame(K.u, K.t1, t2); K.t1 = rotaxis(K.t1, K.u, 6.3f * h01(g * 0xcb1ab31fu)); K.sz = (l ? .0050f : .0095f) * expf(1.2f * (h01(g2 * 0x8da6b343u) - .5f)); K.T = K.sz * (4 + 7 * h01(g2 * 0xcb1ab31fu)); K.ph = 6.3f * h01(g); K.br = expf(1.0f * (h01(g * 0xd8163841u) * 2 - 1)); int id = kn.size(); kn.push_back(K);
        int last = -1; for (f32 a = -4 * K.sz; a <= 3.2f * K.T; a += .010f) { V p = c + K.u * a; f32 R = 3.2f * K.sz * (1 + .1f * max(a, 0.f) / K.sz) + .012f; int lo[3], hi[3]; const f32 *P = &p.x; for (int e = 0; e < 3; e++) { lo[e] = clamp((P[e] - R + HB) / (2 * HB) * NB, 0, NB - 1); hi[e] = clamp((P[e] + R + HB) / (2 * HB) * NB, 0, NB - 1); } (void)last; for (int z = lo[2]; z <= hi[2]; z++) for (int y = lo[1]; y <= hi[1]; y++) for (int x = lo[0]; x <= hi[0]; x++) { auto &B = bin[(z * NB + y) * NB + x]; if (B.empty() || B.back() != id) B.push_back(id); } } } }
}
static V knots(const Neb &N, V p) {
    V o = {0, 0, 0}; f32 box = boxy(p); if (box > 1.3f || box < .45f) return o; int i = (p.x + HB) / (2 * HB) * NB, j = (p.y + HB) / (2 * HB) * NB, m = (p.z + HB) / (2 * HB) * NB; if (i < 0 || j < 0 || m < 0 || i >= NB || j >= NB || m >= NB) return o;
    for (int id : bin[(m * NB + j) * NB + i]) { const Knot &K = kn[id]; V e = p - K.c; f32 a = dot(e, K.u), sz = K.sz, T = K.T; if (a < -4 * sz || a > 3.2f * T) continue; f32 wv = a > 0 ? sz * 1.1f * sinf(a / T * 5 + K.ph) * min(a / (4 * sz), 1.6f) : 0; V s = e - K.u * a - K.t1 * wv; f32 w = sz * (a > 0 ? 1 + .045f * a / sz : 1), s2 = dot(s, s) / (w * w); if (s2 > 9) continue;
        f32 hd = expf(-s2 - sq(a / sz)), tl = a > 0 ? expf(-s2 - a / T) * smooth(0, sz, a) * .30f : 0, n = 1 + .5f * noise(p * (1.1f / sz), 753); o += (v3(1, .13f, .14f) * (hd * 5 + tl * 1.5f) + v3(.07f, .80f, .66f) * (tl * .55f + .20f * expf(-s2 * .35f - sq((a + .8f * sz) / (1.8f * sz))))) * (K.br * n); }
    f32 hz = expf(-sq((box - .92f) / .13f)); if (hz > .01f) { hz *= expf(1.0f * 1.4f * noise(p * 6.f, 754)) * .004f; o += v3(.75f, .28f, .26f) * hz + v3(.05f, .5f, .45f) * (hz * .8f); } return o;
}
// Everything that does not depend on the view or change in a human life goes into one volume, made once: red, green, blue of the threads and the even filling.
extern "C" void bake(const Neb *Np, int n, f32 half, f32 *v) {
    const Neb &N = *Np; V ax = unit(v3(N.ax, N.ay, N.az));
#pragma omp parallel for schedule(dynamic, 1)
    for (int k = 0; k < n; k++) for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { V p = v3((i + .5f) / n * 2 - 1, (j + .5f) / n * 2 - 1, (k + .5f) / n * 2 - 1) * half; f32 r = len(p) + 1e-6f, sk; V l = {0, 0, 0}; f32 *o = v + 4 * (((size_t)k * n + j) * n + i); o[3] = 0; if (r < half) { if (r > .42f) threads(N, max(1, (int)(log2f(n / half / 2 / 2.2f / 15) + 1.5f)), p, r, l, sk); o[3] = filling(N, p, r, ax, ax, true); } o[0] = l.x; o[1] = l.y; o[2] = l.z; }
}
static inline void tri(const f32 *v, int n, f32 half, V p, f32 *o) { f32 x = clamp((p.x / half * .5f + .5f) * n - .5f, 0, n - 1.01f), y = clamp((p.y / half * .5f + .5f) * n - .5f, 0, n - 1.01f), z = clamp((p.z / half * .5f + .5f) * n - .5f, 0, n - 1.01f); int i = x, j = y, k = z; x -= i; y -= j; z -= k; const f32 *a = v + 4 * (((size_t)k * n + j) * n + i); size_t Y = 4 * (size_t)n, Z = Y * n;
    for (int c = 0; c < 4; c++) o[c] = mix(mix(mix(a[c], a[c + 4], x), mix(a[Y + c], a[Y + 4 + c], x), y), mix(mix(a[Z + c], a[Z + 4 + c], x), mix(a[Z + Y + c], a[Z + Y + 4 + c], x), y), z); }
extern "C" void nebula(const Neb *Np, const Cam2 *C, const f32 *vol, int nv, f32 half, f32 *img, double *count) {
    const Neb &N = *Np; V ax = unit(v3(N.ax, N.ay, N.az)); double ns = 0; if (N.kind > .5f) place(N);
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : ns)
    for (int iy = 0; iy < C->h; iy++) for (int ix = 0; ix < C->w; ix++) { V sum = {0, 0, 0}; int n = C->ss * C->ss; for (int sp = 0; sp < n; sp++) {
        f32 a = (ix + (sp % C->ss + rnd(ix, iy, sp, 1)) / C->ss - C->w * .5f) * C->pix, b = (C->h * .5f - iy - (sp / C->ss + rnd(ix, iy, sp, 2)) / C->ss) * C->pix; V d = unit(vv(C->f) + vv(C->r) * a + vv(C->u) * b), o = vv(C->eye); V sq_ = N.kind > .5f ? v3(1, 1, 1) : v3(1, 1, 1); (void)sq_;
        f32 B = dot(o, d); V e = o - d * B; f32 R = N.kind > .5f ? 1.55f : 1.3f, D = R * R - dot(e, e); if (D <= 0) continue; f32 t = max(-B - sqrtf(D), 0.f), t1 = -B + sqrtf(D); if (t1 <= 0) continue; f32 j = rnd(ix, iy, sp, 3);
        for (int k = 0; k < 900 && t < t1; k++) { V p = o + d * t; f32 r = len(p); f32 h = N.kind > .5f ? .0052f : clamp(.030f * r, .0011f, r > .55f ? .0075f : .013f); if (N.kind > .5f) { if (r < .42f) h = .03f; else { int i = (p.x + HB) / (2 * HB) * NB, j = (p.y + HB) / (2 * HB) * NB, q = (p.z + HB) / (2 * HB) * NB; if (i < 0 || j < 0 || q < 0 || i >= NB || j >= NB || q >= NB || bin[(q * NB + j) * NB + i].empty()) h = .02f; } } h = max(h, .5f * t * C->pix); V x = o + d * (t + h * j); r = len(x) + 1e-7f; V l = {0, 0, 0}; ns++;
            if (N.kind > .5f) l = knots(N, x); else { f32 sk; f32 q[4] = {0, 0, 0, 0}; (void)sk; if (r < half) tri(vol, nv, half, x, q); l = v3(q[0], q[1], q[2]) * N.thread; f32 g = q[3] + filling(N, x, r, ax, d * -1.f, false); l += v3(.78f, .92f, 1.30f) * (g * N.fill); }
            sum += l * h; t += h; j = rnd(ix, iy, sp, 10 + k); } }
        f32 *q = img + 3 * ((size_t)iy * C->w + ix); f32 m = 1.f / n; q[0] = sum.x * m; q[1] = sum.y * m; q[2] = sum.z * m; }
    count[0] = ns / ((double)C->w * C->h * C->ss * C->ss);
}
