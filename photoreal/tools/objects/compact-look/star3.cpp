// A bare neutron star, and a magnetar's fireball, along bent rays. Length unit: the stellar radius. Spin axis +z.
// EXACT: light paths outside a non-spinning mass, emission angle, redshift, Doppler factor and aberration of the turning surface, dipole field lines, where each photon energy meets the cyclotron resonance.
// APPROXIMATE: the atmosphere's beaming (a fitted power of mu per band), cap edges, the plasma's profile across field lines, one scattering in the halo.
// The surface is drawn smooth because it is: ellipticities found so far allow hills of centimetres at most on a star of 12 km.
#include "gas.h"
struct Cap { f32 at[3], r, off[3], inner, T, edge, grad, pad; };                      // a disc of angular radius r round `at`; if inner > 0 a second disc round `off` is cut out of it, which leaves a crescent
struct NS { // read by name from star3.py: keep one `float` list
    float M, spin, t, look, T0, Teq, tilt, tiltph, hr, hg, hb, grid, fire, Lm, span, fT, fa, soft, beam, halo, hw, r0, r1, r2, thread, irr, rmed, wind;
};
struct Three3 { f32 a[3]; };
static f32 cap_T4(const NS &N, const Cap *C, int nc, V n, f32 *in = 0) {
    V m = v3(sinf(N.tilt) * cosf(N.tiltph), sinf(N.tilt) * sinf(N.tiltph), cosf(N.tilt)); f32 mu = dot(n, m), c2 = 4 * mu * mu / (1 + 3 * mu * mu);      // heat runs along the field: T^4 follows the square of its angle to the vertical (Greenstein and Hartke's rule)
    f32 t4 = sq(sq(N.T0)) * c2 + sq(sq(N.Teq)) * (1 - c2);
    for (int i = 0; i < nc; i++) { const Cap &k = C[i]; f32 a = acosf(clamp(dot(n, vv(k.at)), -1, 1)), w = 1 / (1 + expf((a - k.r) / k.edge)); if (k.inner > 0) w /= 1 + expf(-(acosf(clamp(dot(n, vv(k.off)), -1, 1)) - k.inner) / k.edge); t4 += w * sq(sq(k.T)) * (1 + k.grad * (sq(a / k.r) - .5f)); if (in) *in += w; }
    return t4;
}
static f32 gshift(f32 M, f32 r) { return sqrtf(max(1 - 2 * M / r, .01f)); }
// Fireball: pairs held on closed dipole lines rooted in one patch. A line is named by its size L and longitude ph; s = 0 deep inside, 1 at the rim.
struct Fire { f32 s, L, ph, mu; V b; };
static Fire line_of(const NS &N, V p, f32 r) {
    V m = v3(sinf(N.tilt) * cosf(N.tiltph), sinf(N.tilt) * sinf(N.tiltph), cosf(N.tilt)), e = v3(cosf(N.tilt) * cosf(N.tiltph), cosf(N.tilt) * sinf(N.tiltph), -sinf(N.tilt)), f = cross(m, e);
    f32 mu = dot(p, m) / r, s2 = max(1 - mu * mu, 1e-5f), L = r / s2, ph = atan2f(dot(p, f), dot(p, e)); V er = p * (1 / r); V b = unit(er * (3 * mu) - m); f32 q = sq(sq(ph / N.span)); f32 Lm = 1 + (N.Lm - 1) * expf(-.5f * sq(ph / N.span) - .25f * q);
    f32 w = Lm - 1; return {w < .12f ? 9.f : (L - 1) / w + 1.2f * smooth(.45f, .12f, w), L, ph, mu, b};      /* toward the sides of the patch the lines get short and the plasma runs out */
}
static f32 threads3(const NS &N, const Fire &f, f32 r, f32 t) { return fbm(v3(f.ph * 17 + .8f * noise(v3(f.L * 3, f.ph * 3, .2f), 901), f.L * 21, f.mu * .9f + t), 902, 5, .62f); }
extern "C" void star3(const NS *Np, const Cap *C, int nc, const Maps *mp, const Cam2 *K_, const f32 *fpt, int nf, f32 *img, f32 *see, double *count) {
    const NS &N = *Np; const Maps &m = *mp; f32 M = N.M; double nst = 0, nr = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : nst, nr)
    for (int iy = 0; iy < K_->h; iy++) for (int ix = 0; ix < K_->w; ix++) { V sum = {0, 0, 0}; f32 sn = 0; int ns = K_->ss * K_->ss;
        for (int sp = 0; sp < ns; sp++) {
            f32 a = (ix + (sp % K_->ss + rnd(ix, iy, sp, 1)) / K_->ss - K_->w * .5f) * K_->pix, b = (K_->h * .5f - iy - (sp / K_->ss + rnd(ix, iy, sp, 2)) / K_->ss) * K_->pix; V d = unit(vv(K_->f) + vv(K_->r) * a + vv(K_->u) * b), p = vv(K_->eye), c = {0, 0, 0}, tr = {1, 1, 1}; f32 r = len(p), q = sqrtf(1 - 2 * M / r); V er = p * (1 / r); f32 rd = dot(er, d); V v = er * rd + (d - er * rd) * (1 / q);
            V Lm = cross(p, v); f32 K = -3 * M * dot(Lm, Lm); bool hit = false; nr++;
            for (int k = 0; k < 700; k++) {
                f32 rv = dot(p, v) / r; if (r > max(N.rmed, 14.f) && rv > 0) break; f32 h = r > 1.6f ? .12f * r : .06f + .10f * (r - 1);
                if (N.fire > 0) { if (r > N.rmed) h = rv < 0 ? max(min(2 * h, r - N.rmed * .995f), .02f) : 2 * h; else { Fire f = line_of(N, p, r); h = min(h, f.s < 1.6f && r < N.Lm * 1.3f ? .030f : clamp(.10f * (f.s - 1.2f) + .03f, .03f, .07f * r)); } }
                if (k == 0) h *= rnd(ix, iy, sp, 3) * .9f + .1f;
                auto acc = [&](V x) { f32 r2 = dot(x, x); return x * (K / (r2 * r2 * sqrtf(r2))); }; V a1 = acc(p), a2 = acc(p + v * (.5f * h)), a3 = acc(p + v * (.5f * h) + a1 * (.25f * h * h)), a4 = acc(p + v * h + a2 * (.5f * h * h)); V n = p + v * h + (a1 + a2 + a3) * (h * h / 6), u = v + (a1 + a2 * 2 + a3 * 2 + a4) * (h / 6); f32 rn = len(n), fr = 1;
                if (rn < 1) { f32 lo = 0, hi = 1; V X = n; for (int i = 0; i < 18; i++) { f32 z = .5f * (lo + hi), z2 = z * z, z3 = z2 * z, A = 2 * z3 - 3 * z2 + 1; X = p * A + v * ((z3 - 2 * z2 + z) * h) + n * (1 - A) + u * ((z3 - z2) * h); if (dot(X, X) < 1) hi = z; else lo = z; } fr = hi; n = X; hit = true; rn = 1; }
                if (N.fire > 0 && min(r, rn) < N.rmed) { f32 z = rnd(ix, iy, sp, 20 + k); V x = mix(p, n, z); f32 rx = max(len(x), 1.0001f), sv = len(v); V kk = v * (-1 / sv); f32 ds = h * fr * sv; nst++; Fire f = line_of(N, x, rx); f32 gs = gshift(M, rx); V al = {0, 0, 0}, so = {0, 0, 0};
                    if (f.s < 2.2f && rx < 1.5f * N.Lm) {
                        // Pair density falls by e for every `soft` in s, with no wall anywhere: where the gas turns thin its light fades away over several of these lengths.
                        f32 th = threads3(N, f, rx, N.t * .15f), s = f.s * (1 + .035f * th * smooth(.4f, 1.f, f.s)); f32 al0 = N.fa * expf(-max(s - .62f, 0.f) / N.soft) * (1 + N.thread * th * smooth(.5f, 1.2f, s));
                        f32 T = N.fT * powf(clamp(1.45f - 1.0f * s * s, .16f, 1.45f), .42f) * (1 + .05f * N.thread * th);
                        // Light with its electric vector across the field scatters little and leaves from deeper; its opacity goes as sin^2 of the angle to the field, so the surface shines hardest along the field.
                        f32 cb = sq(dot(kk, f.b)); f32 op = mix(1.f, .12f + 1.32f * (1 - cb), N.beam) * clamp(rx * rx / 2.2f, .25f, 3.f);      /* and it falls as the field grows, so the feet of the arch show deeper, hotter plasma */ f32 aa = max(al0, 0.f) * op; V L = light(m, T * gs); al = v3(aa, aa, aa); so = L * (aa * mix(1.f, .55f + 1.1f * cb, N.beam)); }
                    if (N.halo > 0 && rx < N.rmed) {
                        // Halo: electrons on the wider closed lines scatter each photon where its energy matches their cyclotron energy: low energies far out, high energies close in. B falls as 1/r^3, so r goes as E^(-1/3).
                        f32 sh = powf(1 + 3 * f.mu * f.mu, 1 / 6.f), open = smooth(.02f, .20f, 1 - f.mu * f.mu); f32 rr[3] = {N.r0 * sh, N.r1 * sh, N.r2 * sh}; f32 *A = &al.x, *J = &so.x; f32 d2 = 0; V Lsum = {0, 0, 0}; for (int i = 0; i < nf; i++) { V e = vv(fpt + 3 * i) - x; f32 e2 = dot(e, e) + .15f; Lsum += v3(1, 1, 1) * (1 / e2); (void)d2; } f32 J0 = Lsum.x / max(nf, 1); f32 str = expf(.34f * fbm(v3(f.ph * 6, logf(f.L) * 9, f.mu * .6f), 911, 4, .6f));
                        V Lf = light(m, N.fT * .80f * gs); const f32 *lf = &Lf.x; for (int c_ = 0; c_ < 3; c_++) { f32 g = logf(rx / rr[c_]) / N.hw; f32 t_ = N.halo * expf(-.5f * g * g) / (2.5f * N.hw * rr[c_]) * open * str; f32 cb = sq(dot(kk, f.b)); A[c_] += t_; J[c_] += t_ * (.75f * (1 + cb)) * lf[c_] * J0 * N.fire * .32f; } }
                    f32 *T_ = &tr.x, *A = &al.x, *J = &so.x, *o = &c.x; for (int c_ = 0; c_ < 3; c_++) if (A[c_] > 0) { f32 e = expf(-min(A[c_] * ds, 60.f)); o[c_] += T_[c_] * J[c_] * (1 - e) / A[c_]; T_[c_] *= e; } if (tr.x + tr.y + tr.z < .004f) break; }
                p = n; v = u; r = rn; if (hit) break; }
            if (hit && tr.x + tr.y + tr.z > .004f) {
                f32 ca = clamp(-dot(p, v), 0, 1), q1 = sqrtf(1 - 2 * M); V tt = v * -1.f - p * ca; V kk = p * ca + tt * q1; f32 be = 2 * PI * N.spin * N.look / q1; f32 g = 1 / sqrtf(1 - be * be * (p.x * p.x + p.y * p.y)), D = 1 / (g * (1 - be * (-p.y * kk.x + p.x * kk.y))), mu = clamp(ca * D, 0.f, 1.f); f32 an = -2 * PI * (f32)fmod((double)N.spin * N.t, 1.0); V X = N.fire > 0 ? p : rotz(p, an); f32 t4 = cap_T4(N, C, nc, X);
                if (N.irr > 0) { f32 e = 0; for (int i = 0; i < nf; i++) { V x = vv(fpt + 3 * i) - p; f32 e2 = dot(x, x) + .045f; e += max(dot(x, p) / sqrtf(e2) + .03f, 0.f) / e2; } t4 += sq(sq(N.fT)) * N.irr * e / max(nf, 1); }
                f32 T = powf(t4, .25f); V L = light(m, T * D * q1); V H = {powf(.03f + .97f * mu, N.hr) * (1 + .5f * N.hr), powf(.03f + .97f * mu, N.hg) * (1 + .5f * N.hg), powf(.03f + .97f * mu, N.hb) * (1 + .5f * N.hb)}; c += L * H * tr;      // hydrogen atmosphere: darker toward the limb, more so for hard photons; each band keeps its flux
                if (N.grid > 0) { f32 la = asinf(clamp(X.z, -1, 1)) * (12 / PI), lo = atan2f(X.y, X.x) * (12 / PI), fl = K_->pix * len(vv(K_->eye)) * 4, cs = sqrtf(max(1 - X.z * X.z, 1e-4f)); f32 g1 = fabsf(la - floorf(la + .5f)), g2 = fabsf(lo - floorf(lo + .5f)) * cs; f32 w = max(smooth(1.6f * fl, .5f * fl, g1), fabsf(la) < 5.5f ? smooth(1.6f * fl, .5f * fl, g2) : 0); c += v3(.55f, .75f, 1.f) * (w * N.grid); }
            } else if (tr.x + tr.y + tr.z > .004f) { for (int i = 0; i < 40 && len(p) < 400; i++) { f32 h = .25f * len(p), r2; V mid = p + v * (.5f * h); r2 = dot(mid, mid); V ac = mid * (K / (r2 * r2 * sqrtf(r2))); p += v * h + ac * (.5f * h * h); v += ac * h; } c += milky(m.gal, unit(v)) * tr * m.sky; sn += tr.y; }
            sum += c; }
        f32 n = 1.f / ns, *o = img + 3 * ((size_t)iy * K_->w + ix); o[0] = sum.x * n; o[1] = sum.y * n; o[2] = sum.z * n; see[(size_t)iy * K_->w + ix] = sn * n; }
    count[0] = nst / max(nr, 1.);
}
extern "C" void caps_at(const NS *N, const Cap *C, int nc, int n, const f32 *x, f32 *o) { for (int i = 0; i < n; i++) o[i] = powf(cap_T4(*N, C, nc, vv(x + 3 * i)), .25f); }
extern "C" void fire_s(const NS *N, int n, const f32 *x, f32 *o) { for (int i = 0; i < n; i++) o[i] = line_of(*N, vv(x + 3 * i), len(vv(x + 3 * i))).s; }
