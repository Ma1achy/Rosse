// A small shearing flow for discs: one patch of a Kepler disc, full circle in azimuth, |ln r| < 0.5, run once and kept as looping maps.
// Two-dimensional gas (r, phi), locally isothermal, thickness H = h r. Orbital motion is taken out exactly by shifting rows (as FARGO does);
// the rest is second-order finite volume with HLL fluxes, so waves steepen into thin trailing fronts. Magnetic turbulence cannot live in two
// dimensions, so its stress is replaced by short-lived random stirring of size about H that rides with the gas (named approximation).
// A heat tracer is fed by the same stirring, carried, sheared and lost with a cooling time.
#include <cmath>
#include <vector>
#include <cstring>
#include <algorithm>
#include <random>
#include <cstdint>
#include <omp.h>
typedef float f32; using std::min; using std::max;
static const double TAU = 6.283185307179586;
static inline f32 sq(f32 x) { return x * x; }
struct W4 { f32 a[4]; };                                      // surface density, radial and azimuthal momentum, heat tracer times density
static inline f32 lim(f32 a, f32 b) { return a * b <= 0 ? 0 : (2 * a * b) / (a + b); }     // van Leer slope
struct Blob { double u, p; f32 t0, life, amp, heat, l, s, tilt; };
static void hll(const f32 *L, const f32 *R, int n, f32 cs, f32 *F) {      // primitive states: density, v normal/tangent in slots 1,2, tracer
    int t = 3 - n; f32 vl = L[n], vr = R[n], sl = min(min(vl, vr) - cs, 0.f), sr = max(max(vl, vr) + cs, 0.f), c2 = cs * cs, d = 1 / (sr - sl);
    f32 UL[4] = {L[0], L[0] * L[1], L[0] * L[2], L[0] * L[3]}, UR[4] = {R[0], R[0] * R[1], R[0] * R[2], R[0] * R[3]};
    for (int k = 0; k < 4; k++) { f32 fl = UL[k] * vl + (k == n ? c2 * L[0] : 0), fr = UR[k] * vr + (k == n ? c2 * R[0] : 0); F[k] = (sr * fl - sl * fr + sl * sr * (UR[k] - UL[k])) * d; } (void)t;
}
extern "C" int flow(int nu, int np, int frames, int blend, double span, double spin_up, double h, double stir, double cool, int seed, uint8_t *out, f32 *stats) {
    const double U = .5; double du = 2 * U / nu, dp = TAU / np; std::vector<W4> A((size_t)nu * np), B(A.size()); std::vector<double> om(nu), rr(nu), shift(nu, 0.);
    for (int i = 0; i < nu; i++) { double u = -U + (i + .5) * du; rr[i] = exp(u); om[i] = exp(-1.5 * u); }
    for (auto &w : A) w = {{1, 0, 0, 0}};
    std::mt19937 g(seed); std::uniform_real_distribution<double> r01(0, 1); std::normal_distribution<double> nrm(0, 1);
    int nb = (int)(1.1 * 2 * U * TAU / (h * h)); std::vector<Blob> bl(nb); auto born = [&](Blob &b, double t, double age) {
        b.u = -U + 2 * U * r01(g); b.p = TAU * r01(g); double o = exp(-1.5 * b.u); b.life = (f32)((.5 + 1.2 * r01(g)) / o); b.t0 = (f32)(t - age * b.life); double sz = h * exp(.50 * nrm(g)) * .85; b.l = (f32)min(sz * 1.6, .30); b.s = (f32)min(sz * .75, .15); b.tilt = (f32)(.35 + .25 * nrm(g)); b.amp = (f32)(nrm(g)); b.heat = (f32)(nrm(g) + .35); };
    for (auto &b : bl) born(b, 0, r01(g));
    double t = 0, tend = (spin_up + span * (1 + blend / (double)frames)) * TAU, tsave = spin_up * TAU, dts = span * TAU / frames; int saved = 0, total = frames + blend, steps = 0; std::vector<f32> rec((size_t)total * nu * np * 2);
    std::vector<f32> fr(A.size() * 3); double tstir = -1;
    while (saved < total && steps < 20000) {
        double vmax = 0;
#pragma omp parallel for reduction(max : vmax)
        for (int i = 0; i < nu; i++) { double cs = h / sqrt(rr[i]); for (int j = 0; j < np; j++) { const f32 *a = A[(size_t)i * np + j].a; double iv = 1 / max(a[0], 1e-4f); vmax = max(vmax, (max(fabs(a[1] * iv) / du, fabs(a[2] * iv) / dp) + cs / min(du, dp)) / rr[i]); } }
        double dt = min(.42 / vmax, .10); if (t + dt > tsave) dt = max(tsave - t, 1e-6);
        // stirring
        bool fresh = t >= tstir; if (fresh) { tstir = t + .12; memset(fr.data(), 0, fr.size() * 4); for (auto &b : bl) if (t > b.t0 + b.life) born(b, t, 0); }     // held for a fifth of a radian, riding with the rows
#pragma omp parallel if (fresh)
        { int id = omp_get_thread_num(), nt = omp_get_num_threads(), i0 = nu * id / nt, i1 = nu * (id + 1) / nt;
          if (fresh) for (const Blob &b : bl) {
            double age = (t - b.t0) / b.life; if (age < 0 || age > 1) continue; f32 e = (f32)sq(1); e = sinf((f32)(M_PI * age)); double o = exp(-1.5 * b.u), rc = exp(b.u); double pc = b.p + o * (t - b.t0); f32 F = (f32)(b.amp * e * stir * h * o * o * rc) , Q = b.heat * e * (f32)o; f32 ct = cosf(b.tilt), st = sinf(b.tilt); double R = 2.2 * max(b.l, b.s);
            int a0 = max(i0, (int)((b.u - R + U) / du)), a1 = min(i1, (int)((b.u + R + U) / du) + 1); int m = (int)(R / dp) + 1; if (m > np / 2) m = np / 2;
            for (int i = a0; i < a1; i++) { f32 x = (f32)(-U + (i + .5) * du - b.u); double P = pc - shift[i] ; int jc = (int)floor(P / dp); for (int q = -m; q <= m; q++) { f32 y = (f32)((jc + q + .5) * dp - P); f32 X = (-x * ct + y * st) , Y = (y * ct + x * st); f32 k = sq(X / b.s) + sq(Y / b.l); if (k > 5) continue; f32 w = expf(-.5f * k * 1.2f); int j = (jc + q) % np; if (j < 0) j += np; f32 *f = &fr[((size_t)i * np + j) * 3];
                f32 dX = -X / (b.s * b.s) * w, dY = -Y / (b.l * b.l) * w; f32 fx = (-ct * dX + st * dY), fy = (st * dX + ct * dY); f32 z = F * b.s; f[0] += z * fy; f[1] -= z * fx; f[2] += Q * w * (1 - .0f * k); } } } }
        // radial sweep, then azimuthal sweep of the leftover motion
#pragma omp parallel for schedule(static)
        for (int j0 = 0; j0 < np; j0 += 64) { std::vector<f32> P((nu + 4) * 4), F((nu + 1) * 4); for (int j = j0; j < min(j0 + 64, np); j++) {
            for (int i = -2; i < nu + 2; i++) { int k = i < 0 ? -1 - i : i >= nu ? 2 * nu - 1 - i : i; const f32 *a = A[(size_t)k * np + j].a; f32 *p = &P[(i + 2) * 4], iv = 1 / max(a[0], .02f); p[0] = max(a[0], .02f); p[1] = a[1] * iv * (k == i ? 1 : -1); p[2] = a[2] * iv; p[3] = a[3] * iv; }
            for (int i = 0; i <= nu; i++) { f32 L[4], R[4]; const f32 *p = &P[i * 4]; for (int k = 0; k < 4; k++) { f32 a = p[k], b = p[k + 4], c = p[k + 8], d = p[k + 12]; L[k] = b + .5f * lim(b - a, c - b); R[k] = c - .5f * lim(c - b, d - c); } hll(L, R, 1, (f32)(h * exp(.25 * U) * exp(-.5 * (-U + i * du)) * exp(-.25 * U)), &F[i * 4]); }
            for (int i = 0; i < nu; i++) { f32 *b = B[(size_t)i * np + j].a, *a = A[(size_t)i * np + j].a; f32 k = (f32)(dt / (rr[i] * du)); f32 cg = (f32)(h * h / rr[i]); for (int c = 0; c < 4; c++) b[c] = a[c] - k * (F[(i + 1) * 4 + c] - F[i * 4 + c]); b[1] -= (f32)(dt / rr[i]) * cg * a[0]; } } }
        t += dt;
#pragma omp parallel for schedule(static)
        for (int i = 0; i < nu; i++) { std::vector<f32> P((np + 4) * 4), F((np + 1) * 4); f32 cs = (f32)(h / sqrt(rr[i])); double u = -U + (i + .5) * du; f32 damp = (f32)(exp(-dt * om[i] * 2 * pow(max(0., (fabs(u) - .80 * U) / (.2 * U)), 2)));
            for (int j = -2; j < np + 2; j++) { const f32 *a = B[(size_t)i * np + (j + np) % np].a; f32 *p = &P[(j + 2) * 4], iv = 1 / max(a[0], .02f); p[0] = max(a[0], .02f); p[1] = a[1] * iv; p[2] = a[2] * iv; p[3] = a[3] * iv; }
            for (int j = 0; j <= np; j++) { f32 L[4], R[4]; const f32 *p = &P[j * 4]; for (int k = 0; k < 4; k++) { f32 a = p[k], b = p[k + 4], c = p[k + 8], d = p[k + 12]; L[k] = b + .5f * lim(b - a, c - b); R[k] = c - .5f * lim(c - b, d - c); } hll(L, R, 2, cs, &F[j * 4]); }
            f32 k = (f32)(dt / (rr[i] * dp)); double O = om[i], q = O * dt; f32 cq = (f32)cos(q), sq_ = (f32)sin(q); std::vector<W4> row(np);
            for (int j = 0; j < np; j++) { W4 w = B[(size_t)i * np + j]; for (int c = 0; c < 4; c++) w.a[c] -= k * (F[(j + 1) * 4 + c] - F[j * 4 + c]); const f32 *f = &fr[((size_t)i * np + j) * 3]; f32 d = max(w.a[0], .02f); w.a[0] = d;
                f32 vr = w.a[1] / d + f[0] * (f32)dt, vp = w.a[2] / d + f[1] * (f32)dt; f32 a = vr * cq + 2 * vp * sq_, b = vp * cq - .5f * vr * sq_; f32 s = w.a[3] / d; s = (s + f[2] * (f32)dt) * (f32)exp(-q / cool); f32 rl = (f32)exp(-q / 25.);   // exact epicycle; slow return to an even disc
                d = 1 + (d - 1) * rl * damp; w.a[0] = d; w.a[1] = d * a * damp; w.a[2] = d * b * damp; w.a[3] = d * s; row[j] = w; }
            // the row's own coordinate turns with the gas; `shift` remembers by how much, so nothing is smeared by interpolation
            shift[i] += O * dt; memcpy(&B[(size_t)i * np], row.data(), np * sizeof(W4)); }
        // rows slide past each other by whole cells: neighbours must share one frame before the next radial sweep
#pragma omp parallel for schedule(static)
        for (int i = 0; i < nu; i++) { int n = (int)floor(shift[i] / dp + .5); shift[i] -= n * dp; n = ((n % np) + np) % np; W4 *a = &A[(size_t)i * np], *b = &B[(size_t)i * np]; memcpy(a + n, b, (np - n) * sizeof(W4)); memcpy(a, b + np - n, n * sizeof(W4)); if (n) { f32 *f = &fr[(size_t)i * np * 3]; std::rotate(f, f + (size_t)(np - n) * 3, f + (size_t)np * 3); } }
        steps++;
        if (t >= tsave - 1e-6) {
#pragma omp parallel for
            for (int i = 0; i < nu; i++) for (int j = 0; j < np; j++) { double x = j - shift[i] / dp; double fx = floor(x); f32 f = (f32)(x - fx); int a = (((int)fx) % np + np) % np, b = (a + 1) % np; const f32 *p = A[(size_t)i * np + a].a, *q = A[(size_t)i * np + b].a; f32 *o = &rec[((size_t)saved * nu * np + (size_t)i * np + j) * 2]; o[0] = logf(max(p[0] * (1 - f) + q[0] * f, .02f)); o[1] = p[3] / p[0] * (1 - f) + q[3] / q[0] * f; }
            saved++; tsave += dts; }
    }
    // Each row to zero mean and unit spread: the buffers near the edges and the slower outer clock leave no trace. Raw spreads go to `stats`.
    (void)tend; for (int q = 0; q < 5; q++) stats[q] = 0; stats[4] = (f32)steps;
    for (int i = 0; i < nu; i++) for (int c = 0; c < 2; c++) { double m = 0, v = 0; for (int k = 0; k < total; k++) for (int j = 0; j < np; j++) { double x = rec[((size_t)k * nu * np + (size_t)i * np + j) * 2 + c]; m += x; v += x * x; } double N = (double)total * np; m /= N; v = sqrt(max(v / N - m * m, 1e-12)); for (int k = 0; k < total; k++) for (int j = 0; j < np; j++) { f32 &x = rec[((size_t)k * nu * np + (size_t)i * np + j) * 2 + c]; x = (f32)((x - m) / v); } stats[2 * c] += (f32)(m / nu); stats[2 * c + 1] += (f32)(v / nu); }
    // Close the loop: the first `blend` frames fade in from the frames after the end. The end frames are in the same turning frame, so nothing jumps.
#pragma omp parallel for
    for (int k = 0; k < frames; k++) { f32 a = 1, b = 0; if (k < blend) { f32 x = (k + .5f) / blend * (f32)M_PI / 2; a = sinf(x); b = cosf(x); } for (size_t c = 0; c < (size_t)nu * np; c++) for (int q = 0; q < 2; q++) { f32 x = rec[((size_t)k * nu * np + c) * 2 + q]; if (b > 0) x = a * x + b * rec[((size_t)(k + frames) * nu * np + c) * 2 + q]; out[((size_t)k * nu * np + c) * 2 + q] = (uint8_t)min(max(x * 28 + 112, 0.f), 255.f); } }
    return steps;
}
