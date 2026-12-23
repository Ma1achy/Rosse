// Threads: thin tubes of gas along curves (loop strands, flare arcades, spicules, ropes, accretion streams), drawn by laying their light
// down along the projected curve. A tube is Gaussian across, so its column has a closed form; light is conserved when it is thinner than a pixel.
#pragma once
#include "solar.h"
// Vertices are (x y z w c0..c[nch-1]): place, 1/e half-width, emission per unit volume and length. out += column of each channel.
static void lay_threads(const f32 *eye, const f32 *F, const f32 *R, const f32 *U, f32 pix, int W, int H, int nl, const int *start, int nch, const f32 *v, f32 ball, const f32 *axes, f32 blur, f32 *out) {
    int st = 4 + nch; V E = {eye[0], eye[1], eye[2]}, f = {F[0], F[1], F[2]}, r = {R[0], R[1], R[2]}, u = {U[0], U[1], U[2]}; V iv = axes ? v3(1 / axes[0], 1 / axes[1], 1 / axes[2]) : v3(1, 1, 1);
    const int T = 32; int bands = (H + T - 1) / T;                                                                 // rows are shared out in bands, so no locks and the same sum every time
    std::vector<std::vector<int>> bin(bands);
    for (int l = 0; l < nl; l++) for (int i = start[l]; i + 1 < start[l + 1]; i++) {
        const f32 *a = v + (size_t)i * st, *b = a + st; f32 lo = 1e9, hi = -1e9; bool ok = true; for (const f32 *p : {a, b}) { V d = v3(p[0], p[1], p[2]) - E; f32 z = dot(d, f); if (z < 1e-4f) { ok = false; break; } f32 y = H * .5f - dot(d, u) / z / pix, w = 2.6f * sqrtf(sq(p[3] / z / pix) + blur * blur) + 1; lo = min(lo, y - w); hi = max(hi, y + w); }
        if (!ok || hi < 0 || lo >= H) continue; for (int k = max((int)lo / T, 0); k <= min((int)hi / T, bands - 1); k++) bin[k].push_back(i); }
#pragma omp parallel for schedule(dynamic, 1)
    for (int k = 0; k < bands; k++) { int y0 = k * T, y1 = min(H, y0 + T);
        for (int i : bin[k]) { const f32 *a = v + (size_t)i * st, *b = a + st; V A = v3(a[0], a[1], a[2]), B = v3(b[0], b[1], b[2]); V da = A - E, db = B - E; f32 za = dot(da, f), zb = dot(db, f); f32 xa = W * .5f + dot(da, r) / za / pix, ya = H * .5f - dot(da, u) / za / pix, xb = W * .5f + dot(db, r) / zb / pix, yb = H * .5f - dot(db, u) / zb / pix;
            f32 wa = sqrtf(sq(a[3] / za / pix) + blur * blur); f32 span = sqrtf(sq(xb - xa) + sq(yb - ya)); if (max(xa, xb) < -3 * wa || min(xa, xb) > W + 3 * wa) continue; int n = clamp(span / (1.05f * wa) + 1, 1, 400);      // ripple of evenly spaced Gaussians: 2 exp(-(pi w / step)^2), under 0.03 %
             f32 dl = len(B - A) / n;
            for (int j = 0; j < n; j++) { f32 t = (j + .5f) / n; V p = mix(A, B, t); f32 z = mix(za, zb, t), w = mix(a[3], b[3], t); f32 q = z * pix, wp = sqrtf(sq(w / q) + blur * blur); V d = p - E; f32 zz = dot(d, f); f32 x = W * .5f + dot(d, r) / zz / pix, y = H * .5f - dot(d, u) / zz / pix;
                if (ball > 0) { V o2 = E * iv, d2 = p * iv - o2; f32 L = len(d2); d2 = d2 * (1 / L); f32 bb = dot(o2, d2), c = dot(o2, o2) - ball * ball, h = bb * bb - c; if (h > 0) { f32 t0 = -bb - sqrtf(h); if (t0 > 0 && t0 < L * .99999f) continue; } }
                f32 g = w * w * dl * 1.008f / (q * q * wp * wp), k2 = 1 / (wp * wp); int x0 = max((int)floorf(x - 2.2f * wp), 0), x1 = min((int)ceilf(x + 2.2f * wp), W - 1), Y0 = max((int)floorf(y - 2.2f * wp), y0), Y1 = min((int)ceilf(y + 2.2f * wp), y1 - 1); f32 e[16]; for (int c = 0; c < nch; c++) e[c] = g * mix(a[4 + c], b[4 + c], t);
                TALLY(nD); for (int Y = Y0; Y <= Y1; Y++) for (int X = x0; X <= x1; X++) { f32 m = expf(-(sq(X + .5f - x) + sq(Y + .5f - y)) * k2); TALLY(nW); f32 *o = out + ((size_t)Y * W + X) * nch; for (int c = 0; c < nch; c++) o[c] += e[c] * m; } } } }
}
// The field line through a point as m places evenly spaced in length, from the + foot to the - foot. info: length, open, field at both feet.
static void line_points(const Star &S, V p, int m, f32 *out, f32 *info) {
    V q = untwist(S, p, -1); std::vector<V> side[2]; bool closed[2];
    for (int g = 0; g < 2; g++) { V a = q; closed[g] = false; for (int n = 0; n < 1500; n++) { f32 r = len(a), h = r - 1; if (h <= 0 && n) { a = a * (1 / r); side[g].push_back(a); closed[g] = true; break; } side[g].push_back(a); if (r > S.rss) break; f32 ds = clamp(.10f * h + .0010f, .0010f, .03f) * (g ? 1 : -1); V k = unit(Bfield(S, a)); k = unit(Bfield(S, a + k * (.5f * ds))); a = a + k * ds; } }
    std::vector<V> L(side[0].rbegin(), side[0].rend()); L.insert(L.end(), side[1].begin() + 1, side[1].end()); if (!closed[0] && closed[1]) std::reverse(L.begin(), L.end());
    f32 b0 = dot(Bfield(S, unit(L.front())), unit(L.front())), b1 = dot(Bfield(S, unit(L.back())), unit(L.back())); for (V &a : L) a = untwist(S, a, 1);
    std::vector<f32> s(L.size(), 0); for (size_t i = 1; i < L.size(); i++) s[i] = s[i - 1] + len(L[i] - L[i - 1]); size_t j = 0;
    for (int i = 0; i < m; i++) { f32 x = s.back() * i / (m - 1); while (j + 2 < L.size() && s[j + 1] < x) j++; f32 t = L.size() > 1 ? sat((x - s[j]) / max(s[j + 1] - s[j], 1e-9f)) : 0; V a = L.size() > 1 ? mix(L[j], L[j + 1], t) : L[0]; out[3 * i] = a.x; out[3 * i + 1] = a.y; out[3 * i + 2] = a.z; }
    info[0] = s.back(); info[1] = !(closed[0] && closed[1]); info[2] = b0; info[3] = b1;
}
