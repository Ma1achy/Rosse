// A folded shell summed by small even steps: the truth for the SHEET part of the shared march. Our own code. Called by try_shell.py.
// Light per direction d: ha(d) / (4 pi r^2) x a Gaussian layer of width 0.4 pixel round r = R exp(m(d)). Map read as a cubic B-spline.
#include <cmath>
#include <algorithm>
#include <cstdint>
typedef float F; using std::min; using std::max;
struct Map { const F *v; int w, n; };
static void cubic(const Map &M, F u, F v, F *o) {
    F x = u * M.n - .5f, y = v * M.n - .5f, i = floorf(x), j = floorf(y), a = x - i, b = y - j, p[4], q[4]; auto w = [](F t, F *k) { F s = 1 - t; k[0] = s * s * s / 6; k[1] = (4 - 6 * t * t + 3 * t * t * t) / 6; k[3] = t * t * t / 6; k[2] = 1 - k[0] - k[1] - k[3]; }; w(a, p); w(b, q); for (int c = 0; c < 4; c++) o[c] = 0;
    for (int s = 0; s < 4; s++) for (int r = 0; r < 4; r++) { int X = min(max((int)i - 1 + r, -1), M.n) + 1, Y = min(max((int)j - 1 + s, -1), M.n) + 1; const F *t = M.v + 4 * ((size_t)Y * M.w + X); for (int c = 0; c < 4; c++) o[c] += p[r] * q[s] * t[c]; }
}
extern "C" void shell(const F *map, int mw, int n, const F *eye, const F *f, const F *r, const F *u, F pix, int w, int h, int ss, F R0, F lo, F hi, F lag, F *out) {
    Map M{map, mw, n};
#pragma omp parallel for schedule(dynamic, 2)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { F S[2] = {0, 0};
        for (int k = 0; k < ss * ss; k++) {
            F a = (x + (k % ss + .5f) / ss - .5f * w) * pix, b = (.5f * h - y - (k / ss + .5f) / ss) * pix, d[3], L = 0; for (int c = 0; c < 3; c++) { d[c] = f[c] + a * r[c] + b * u[c]; L += d[c] * d[c]; } L = 1 / sqrtf(L); F ts = 0, ee = 0; for (int c = 0; c < 3; c++) { d[c] *= L; ts -= eye[c] * d[c]; } F e[3]; for (int c = 0; c < 3; c++) { e[c] = eye[c] + ts * d[c]; ee += e[c] * e[c]; }
            F px = pix * ts, sg = .4f * px, H = hi + 5 * sg; if (ee > H * H) continue; F h1 = sqrtf(H * H - ee), l = max(lo - 5 * sg, 0.f), h0 = sqrtf(max(l * l - ee, 0.f)), dt = .3f * sg;
            for (int side = -1; side < 2; side += 2) for (F t = h0; t < h1;) { F p[3], rr = 0; for (int c = 0; c < 3; c++) { p[c] = e[c] + side * t * d[c]; rr += p[c] * p[c]; } rr = sqrtf(rr); F A = fabsf(p[0]) + fabsf(p[1]) + fabsf(p[2]), q0 = p[0] / A, q1 = p[1] / A; if (p[2] < 0) { F z0 = (1 - fabsf(q1)) * (q0 >= 0 ? 1 : -1), z1 = (1 - fabsf(q0)) * (q1 >= 0 ? 1 : -1); q0 = z0; q1 = z1; }
                F m[4]; cubic(M, .5f * q0 + .5f, .5f * q1 + .5f, m); F g = rr - R0 * expf(m[0]), st = max(dt, .08f * (fabsf(g) - 5 * sg - lag * R0)); if (st == dt) { F c0 = (g + lag * R0) / sg, c1 = g / sg, W = dt * .0795774715f * .39894228f / (sg * rr * rr); S[0] += W * m[2] * expf(-.5f * min(c0 * c0, 160.f)); S[1] += W * m[3] * expf(-.5f * min(c1 * c1, 160.f)); } t += st; } }
        out[2 * ((size_t)y * w + x)] = S[0] / (ss * ss); out[2 * ((size_t)y * w + x) + 1] = S[1] / (ss * ss); }
}
