// Star life on top of the star kernels, which are included as they are. Light stays linear.
#include "../stars-look/look.cpp"
#include "mat.h"
#include "near.h"
extern "C" {
void mat_at(const Star *S, const Mat *M, int n, const f32 *p, f32 foot, f32 *out) {
#pragma omp parallel for schedule(dynamic, 64)
    for (int i = 0; i < n; i++) out[i] = mat_field(*S, *M, unit(vv(p + 3 * i)), foot); }
// Share of light let through by the mat for every pixel, and the way the pixel looks through it. Two decks, so the mat has depth at the limb. out: through, on the star, cover seen from above, -
void mat_view(const Star *Sp, const Mat *Mp, const Cam *C, f32 *out) {
    const Star &S = *Sp; const Mat &M = *Mp; pixels(*C, 4, out, [&](V o, V d, f32 j, f32 *q) {
        f32 t0, t1; bool on = sphere(o, d, 1, t0, t1) && t0 > 0; f32 tau = 0, top = 0; q[0] = 1; q[1] = on;
        for (int k = 0; k < 2; k++) { f32 a0, a1, R = 1 + M.h + (k ? M.H : 0); if (!sphere(o, d, R, a0, a1) || a0 < 0) continue; for (int e = 0; e < (on ? 1 : 2); e++) { f32 t = e ? a1 : a0; V p = o + d * t, n = unit(p); f32 mu = fabsf(dot(n, d)); Mat K = M; if (k) { K.cut += .22f * M.soft; K.days += 1.3f; } f32 dep = mat_depth(K, mat_field(S, K, n, t * C->pix / C->ss)) * (k ? .4f : .6f); tau += slant(dep, mu); top += dep; } }
        q[0] = expf(-tau); q[2] = 1 - expf(-top); });
}
// A tangent square of the mat's field, with the small eddies a far view does not need: the same flow idea, carried down to a few hundred km.
void mat_patch(const Star *S, const Mat *M, const Patch *P, f32 *out) {
#pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < P->n; j++) for (int i = 0; i < P->n; i++) { V n = unit(vv(P->c) + vv(P->e) * (((i + .5f) * 2 / P->n - 1) * P->half) + vv(P->f) * (((j + .5f) * 2 / P->n - 1) * P->half)); f32 k = 1 / (1.6f * S->super_); V p = n; for (int a = 0; a < 24; a++) p = unit(p - small_flow(p, P->seed + 40, k, P->t) * (.62f / k / 24)); f32 kk = S->mm;
        out[(size_t)j * P->n + i] = mat_field(*S, *M, p, 2 * P->half / P->n) + .20f * fbm(p * (kk * .30f), P->seed + 60, 4, .68f) + .05f * fbm(n * (kk * 1.7f), P->seed + 65, 3, .7f); } }
// Marched mat: share of the star's light let through, and light thrown back by the cells (they return 2 % of what falls on them) as a share of the star's own surface light.
void mat_near(const Star *Sp, const Patch *Pp, const Cam *C, int steps, f32 *out) {
    const Star &S = *Sp; const Patch &P = *Pp; pixels(*C, 4, out, [&](V o, V d, f32 jit, f32 *q) {
        f32 t0, t1, a0, a1, b0, b1; bool on = sphere(o, d, 1, t0, t1) && t0 > 0; q[0] = 1; q[1] = on; if (!sphere(o, d, 1 + P.hi * 1.35f, a0, a1)) return; a0 = max(a0, 0.f); f32 end = a1; if (sphere(o, d, 1 + P.lo * .8f, b0, b1) && b0 > 0) end = b0; f32 L = end - a0; if (L <= 0) return; int N = steps; f32 ds = L / N, T = 1, I = 0;
        for (int i = 0; i < N; i++) { f32 t = a0 + (i + jit) * ds; V p = o + d * t; bool in; f32 tau = patch_read(P, unit(p), in); if (tau < .004f) continue; f32 k = mat_density(S, P, p, t * C->pix / C->ss, tau); if (k <= 0) continue; f32 dt = k * ds * S.mm, a = 1 - expf(-dt); f32 h = clamp((len(p) - 1 - P.lo) / (P.hi - P.lo), 0, 1); I += T * a * .02f * .5f * expf(-.55f * tau * h); T *= 1 - a; if (T < .004f) { T = 0; break; } }
        q[0] = T; q[2] = I; }); }
}
