// Thin glowing gas made of curves: every thread is a row of soft points, so it is sharp at any distance and stays connected.
// The picture is built in depth slices from back to front. Each slice holds the light and dust of the points in it and the marched glow of the pulsar wind, so near threads
// cross in front of the glow, far threads shine through it, and dusty cores darken only what lies behind them.
// EXACT: light per point falls as distance squared, totals conserved whatever the pixel size; order in depth to one slice. APPROXIMATE: within a slice gas and glow are mixed.
#include "nebula.cpp"
struct Glow { f32 fill, torus, ax, ay, az, t, shock, skin, major, lump, seed, xray; };
static const V MJ = {.29f, -.55f, .78f};      // long axis on the sky
static f32 outline(const Glow &G, V d) { f32 m = dot(d, unit(MJ)); u32 s = 740 + (u32)G.seed; return (1 + G.lump * (noise(d * 1.6f, s) + .55f * noise(d * 3.7f, s + 1))) / sqrtf(m * m + (1 - m * m) * G.major * G.major); }
extern "C" void outline_at(const Glow *G, int n, const f32 *p, f32 *o) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) o[i] = outline(*G, unit(vv(p + 3 * i))); }
extern "C" void noise_at(int n, const f32 *p, f32 freq, int seed, int oct, f32 gain, f32 *o) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) o[i] = fbm(vv(p + 3 * i) * freq, seed, oct, gain); }
// The wind's glow: fills the cage, brightest in the middle, brushed into fibres by its field, dented where threads push in. xray > 0: only young electrons shine, near the ring.
static void glow(const Glow &G, const Neb &N, V p, V k, V &o) {
    f32 r = len(p) + 1e-6f; V d = p * (1 / r); f32 R = outline(G, d), q = r / R; o = {0, 0, 0}; if (q > 1.12f) return; V a = v3(G.ax, G.ay, G.az);
    if (G.fill > 0 && q < 1.02f) { V e = unit(cross(a, v3(.3f, .2f, 1))), f = cross(a, e); f32 z = dot(p, a), x = dot(p, e), y = dot(p, f), rho = sqrtf(x * x + y * y), ph = atan2f(y, x); V w = noise3(p * 3.1f, 751) * .22f;
        f32 fib = fbm(v3(rho * 9 + 2.2f * w.x, z * 13 + 2.2f * w.y, 1.6f * ph + 2 * w.z), 752, 6, .66f), fib2 = ridge(v3(rho * 7 + 3 * w.y, z * 8 + 3 * w.x, 1.3f * ph), 753, 4, .6f, .8f), big = noise(p * 2.3f, 754), bay = .90f + .07f * noise(d * 4.2f, 755) + .035f * noise(d * 9.f, 756);
        f32 g = (1 - smooth(bay - .22f, bay + .03f, q)) * (.30f + 1.0f * expf(-sq(q / .50f))) * expf(.42f * fib + .30f * big) * (.80f + .9f * fib2) * smooth(N.shock * .7f, N.shock * 2.2f, r); f32 old = smooth(.15f, .95f, q); o += mix(v3(.80f, .93f, 1.30f), v3(1.02f, .96f, .98f), old) * (g * G.fill); }      // electrons age on the way out, so the glow turns from blue to white
    if (G.torus > 0 && r < .75f) o += v3(.78f, .92f, 1.32f) * filling(N, p, r, a, k, false);
    if (G.skin > 0) { f32 h = expf(-sq((q - 1.0f - .016f * noise(d * 9.f, 757) - .008f * noise(d * 23.f, 759)) / .009f)); if (h > .01f) o += v3(.05f, .80f, .62f) * (G.skin * h * expf(1.1f * fbm(d * 5.5f, 758, 5, .62f)) * (.06f + 1.5f * smooth(-.35f, .95f, noise(d * 1.9f, 761) + .45f * noise(d * 5.1f, 762)) * (.35f + 1.3f * ridge(d * 7.f + noise3(d * 3.f, 763) * .5f, 764, 4, .6f, .9f))));      /* torn: folds and bare patches, as where the shock has run ahead or broken through */ }
}
// pts: x y z, width, red green blue, dust; light is per point (integrated over its volume)
static int SHARE = 1; extern "C" void share(int on) { SHARE = on; }      // 1: a point is shared between the two slices it lies between, so nothing jumps when the slices move with the eye
extern "C" void web(const Glow *Gp, const Cam2 *C, int n, const f32 *pt, int nz, f32 rad, int half, f32 zmin, f32 *img, double *count) {
    const Glow &G = *Gp; int W = C->w, H = C->h; Neb N = {0, 0, 0, G.torus, G.ax, G.ay, G.az, G.t, G.seed, 5, G.shock}; V eye = vv(C->eye), F = vv(C->f), Rr = vv(C->r), U = vv(C->u); f32 de = len(eye), z0 = max(de - rad, 0.f), z1 = de + rad; auto edge = [&](f32 u) { return z0 + (z1 - z0) * u; }; size_t A = (size_t)W * H; std::vector<int> sl(n), ord((size_t)n * 2); std::vector<f32> part(n); std::vector<int> cnt(nz + 1, 0);
    for (int i = 0; i < n; i++) { f32 z = dot(vv(pt + 8 * i) - eye, F); f32 u = (len(vv(pt + 8 * i) - eye) - z0) / (z1 - z0) * nz - (SHARE ? .5f : 0.f); int s = (int)floorf(u); part[i] = SHARE ? u - s : 0; sl[i] = z < zmin || s < -1 || s >= nz ? -2 : s; if (s == -1 && sl[i] == -1 && !SHARE) sl[i] = -2; if (sl[i] >= 0) cnt[sl[i] + 1]++; if (SHARE && sl[i] >= -1 && sl[i] + 1 < nz) cnt[sl[i] + 2]++; } for (int s = 0; s < nz; s++) cnt[s + 1] += cnt[s]; { auto c = cnt; for (int i = 0; i < n; i++) { if (sl[i] >= 0) ord[c[sl[i]]++] = i; if (SHARE && sl[i] >= -1 && sl[i] + 1 < nz) ord[c[sl[i] + 1]++] = i; } }
    std::vector<f32> em(A * 4), gl; int w2 = (W + half - 1) / half + 1, h2 = (H + half - 1) / half + 1; gl.resize((size_t)w2 * h2 * 3); double steps = 0, drawn = 0; std::fill(img, img + A * 3, 0.f);
    for (int s = nz - 1; s >= 0; s--) {
        std::fill(em.begin(), em.end(), 0.f); const int BH = 24; int nb = (H + BH - 1) / BH; std::vector<std::vector<int>> band(nb);      // rows are shared out in bands, so no two threads touch one pixel
        for (int k = cnt[s]; k < cnt[s + 1]; k++) { int i = ord[k]; const f32 *q = pt + 8 * i; V e = vv(q) - eye; f32 z = dot(e, F), Y = H * .5f - dot(e, U) / z / C->pix, sg = max(q[3] / z / C->pix, .52f), re = 3.f * sg + 1; int b0 = max((int)floorf((Y - re) / BH), 0), b1 = min((int)floorf((Y + re) / BH), nb - 1); for (int b = b0; b <= b1; b++) band[b].push_back(i); }
#pragma omp parallel for schedule(dynamic, 1) reduction(+ : drawn)
        for (int b = 0; b < nb; b++) for (int i : band[b]) { const f32 *q = pt + 8 * i; V e = vv(q) - eye; f32 z = dot(e, F), X = W * .5f + dot(e, Rr) / z / C->pix - .5f, Y = H * .5f - dot(e, U) / z / C->pix - .5f, sg = max(q[3] / z / C->pix, .52f), re = 3.f * sg; int x0 = max((int)ceilf(X - re), 0), x1 = min((int)floorf(X + re), W - 1), y0 = max((int)ceilf(Y - re), b * BH), y1 = min((int)floorf(Y + re), min((b + 1) * BH, H) - 1); if (x0 > x1 || y0 > y1) continue; drawn++;
            f32 k = (sl[i] == s ? 1 - part[i] : part[i]) / (dot(e, e) * C->pix * C->pix) / (2 * PI * sg * sg), i2 = .5f / (sg * sg), gx[1024]; int nx = min(x1 - x0 + 1, 1024); for (int x = 0; x < nx; x++) gx[x] = expf(-sq(x0 + x - X) * i2);
            for (int y = y0; y <= y1; y++) { f32 g = k * expf(-sq(y - Y) * i2); f32 *o = em.data() + 4 * ((size_t)y * W + x0); f32 a0 = q[4] * g, a1 = q[5] * g, a2 = q[6] * g, a3 = q[7] * g;
#pragma omp simd
                for (int x = 0; x < nx; x++) { o[4 * x] += a0 * gx[x]; o[4 * x + 1] += a1 * gx[x]; o[4 * x + 2] += a2 * gx[x]; o[4 * x + 3] += a3 * gx[x]; } } }
        bool lit = G.fill > 0 || G.torus > 0 || G.skin > 0; f32 ta = edge(s / (f32)nz), tb = edge((s + 1) / (f32)nz); if (lit) {
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : steps)
            for (int y = 0; y < h2; y++) for (int x = 0; x < w2; x++) { V d = unit(F + Rr * ((x * half + .5f - W * .5f) * C->pix) + U * ((H * .5f - y * half - .5f) * C->pix)); f32 B = dot(eye, d), D = 1.21f - dot(eye, eye) + B * B; V c = {0, 0, 0}; if (D > 0) { f32 lo = max(ta, -B - sqrtf(D)), hi = min(tb, -B + sqrtf(D)); if (hi > lo && hi > 0) { lo = max(lo, 0.f); f32 rm = sqrtf(max(dot(eye, eye) - B * B, 0.f)), t = lo; int k = 0; while (t < hi) { V p = eye + d * t; f32 h = min(clamp(.045f * len(p), .0030f, .022f), hi - t + 1e-6f); V g; glow(G, N, eye + d * (t + h * rnd(x, y, s * 64 + k, 5)), d * -1.f, g); c += g * h; t += h; k++; steps++; } (void)rm; } } f32 *o = gl.data() + 3 * ((size_t)y * w2 + x); o[0] = c.x; o[1] = c.y; o[2] = c.z; } }
#pragma omp parallel for
        for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t i = (size_t)y * W + x; f32 *o = img + 3 * i, *e = em.data() + 4 * i; f32 g[3] = {0, 0, 0}; if (lit) { f32 u = x / (f32)half, v = y / (f32)half; int a = u, b = v; u -= a; v -= b; const f32 *q = gl.data() + 3 * ((size_t)b * w2 + a), *p = q + 3 * w2; for (int c = 0; c < 3; c++) g[c] = (q[c] * (1 - u) + q[c + 3] * u) * (1 - v) + (p[c] * (1 - u) + p[c + 3] * u) * v; }
            const f32 kx[3] = {.78f, 1.f, 1.28f}; for (int c = 0; c < 3; c++) o[c] = o[c] * expf(-e[3] * kx[c]) + e[c] + g[c]; }
    }
    count[0] = steps / ((double)W * H); count[1] = drawn;
}
