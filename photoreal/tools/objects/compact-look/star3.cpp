// A bare neutron star, and a magnetar's fireball, along bent rays. Length unit: the stellar radius. Spin axis +z.
// EXACT: light paths outside a non-spinning mass, emission angle, redshift, Doppler factor and aberration of the turning surface, dipole field lines, where each photon energy meets the cyclotron resonance.
// APPROXIMATE: the atmosphere's beaming (a fitted power of mu per band), cap edges, the plasma's load on each line (diffusion across the lines is then solved), one scattering in the halo.
// The surface is drawn smooth because it is: ellipticities found so far allow hills of centimetres at most on a star of 12 km.
#include "gas.h"
struct Cap { f32 at[3], r, off[3], inner, T, edge, grad, pad; };                      // a disc of angular radius r round `at`; if inner > 0 a second disc round `off` is cut out of it, which leaves a crescent
struct NS { // read by name from star3.py: keep one `float` list
    float M, spin, t, look, T0, Teq, tilt, tiltph, hr, hg, hb, grid, fire, Lm, span, fT, fa, soft, beam, halo, hw, r0, r1, r2, thread, irr, rmed, wind, B12, twist, fstep;
};
struct Three3 { f32 a[3]; };
static f32 cap_T4(const NS &N, const Cap *C, int nc, V n, f32 *in = 0) {
    V m = v3(sinf(N.tilt) * cosf(N.tiltph), sinf(N.tilt) * sinf(N.tiltph), cosf(N.tilt)); f32 mu = dot(n, m), c2 = 4 * mu * mu / (1 + 3 * mu * mu);      // heat runs along the field: T^4 follows the square of its angle to the vertical (Greenstein and Hartke's rule)
    f32 t4 = sq(sq(N.T0)) * c2 + sq(sq(N.Teq)) * (1 - c2);
    for (int i = 0; i < nc; i++) { const Cap &k = C[i]; f32 a = acosf(clamp(dot(n, vv(k.at)), -1, 1)), w = 1 / (1 + expf((a - k.r) / k.edge)); if (k.inner > 0) w /= 1 + expf(-(acosf(clamp(dot(n, vv(k.off)), -1, 1)) - k.inner) / k.edge); t4 += w * sq(sq(k.T)) * (1 + k.grad * (sq(a / k.r) - .5f)); if (in) *in += w; }
    return t4;
}
static f32 gshift(f32 M, f32 r) { return sqrtf(max(1 - 2 * M / r, .01f)); }
// Fireball: plasma held on closed dipole lines rooted in one uneven patch. A line is named by its size L and longitude ph; s = 0 deep inside, 1 near the skin.
// Density: even inside, then e-folding every `soft` in s, and loaded unevenly from line to line (each bundle has its own feet), so nothing has an edge.
// Light: two modes. O scatters as sin^2 of its angle to the field; X as (E / E_cyclotron)^2, which grows as r^6, so X light leaves from deep, hot layers at the feet and from high up at the top.
// Heat crosses the field by diffusion of X light from a core of one temperature T0: T^4 = T0^4 (tau + 2/3) / (tau_core + 2/3) at each place along the line, with tau in closed form.
struct Fire { f32 s, L, ph, mu, w, perp; V b; };
static f32 fire_Lm(const NS &N, f32 ph) { f32 q = sq(ph / N.span); f32 n = noise(v3(ph * 1.9f, 3.3f, 7), 921) * .30f + noise(v3(ph * 4.6f, 1.3f, 9), 922) * .20f + noise(v3(ph * 11.f, 5.3f, 2), 923) * .09f; return 1 + (N.Lm - 1) * expf(-.5f * q - .25f * q * q) * expf(1.1f * n); }
static Fire line_of(const NS &N, V p, f32 r) {
    V m = v3(sinf(N.tilt) * cosf(N.tiltph), sinf(N.tilt) * sinf(N.tiltph), cosf(N.tilt)), e = v3(cosf(N.tilt) * cosf(N.tiltph), cosf(N.tilt) * sinf(N.tiltph), -sinf(N.tilt)), f = cross(m, e);
    f32 mu = dot(p, m) / r, s2 = max(1 - mu * mu, 1e-5f), L = r / s2, ph = atan2f(dot(p, f), dot(p, e)); V er = p * (1 / r); V b = unit(er * (3 * mu) - m); ph += N.twist * mu * sqrtf(max(1 - 1 / L, 0.f));      /* the flare has twisted the lines */
    f32 w = fire_Lm(N, ph) - 1; return {w < .12f ? 9.f : (L - 1) / w + 1.2f * smooth(.45f, .12f, w), L, ph, mu, w, s2 * sqrtf(s2) / sqrtf(1 + 3 * mu * mu), b};      /* toward the sides of the patch the lines get short and the plasma runs out; perp: distance across lines for a step in L */
}
static const f32 EB[3] = {5, 17, 50};      // keV, middle of each band
static f32 cyc_keV(const NS &N, f32 r, f32 mu) { return 11.6f * N.B12 * .5f * sqrtf(1 + 3 * mu * mu) / (r * r * r); }
static f32 kx(const NS &N, f32 E, f32 ec) { return .0004f + min(sq(E / ec), 1.f); }      // the floor: a little X light turns into O light and back
struct Plasma { f32 al, T; };
// What the lines carry does not depend on the view and hardly on time, so it can be read from a small volume in (longitude, line size, place along the line): one read for 17 noise octaves.
static std::vector<uint8_t> LOAD; static int LP = 0, LL = 0, LM = 0; static const f32 PH1 = 2.6f, L1 = 6.f;
static void load_of(f32 ph, f32 l, f32 mu, f32 t, f32 &A, f32 &B);
static bool load_map(f32 ph, f32 l, f32 mu, f32 &A, f32 &B) {
    if (!LP || fabsf(ph) >= PH1 || l >= L1) return false; f32 x = (ph / PH1 * .5f + .5f) * LP - .5f, y = sqrtf(max(l, 0.f) / L1) * LL - .5f, z = (mu * .5f + .5f) * LM - .5f; x = clamp(x, 0, LP - 1.001f); y = clamp(y, 0, LL - 1.001f); z = clamp(z, 0, LM - 1.001f); int i = x, j = y, k = z; x -= i; y -= j; z -= k; f32 o[2] = {0, 0};
    for (int c = 0; c < 8; c++) { f32 w = (c & 1 ? x : 1 - x) * (c & 2 ? y : 1 - y) * (c & 4 ? z : 1 - z); const uint8_t *q = &LOAD[2 * (((size_t)(k + (c >> 2)) * LL + j + (c >> 1 & 1)) * LP + i + (c & 1))]; o[0] += w * q[0]; o[1] += w * q[1]; } A = (o[0] - 128) / 32; B = (o[1] - 128) / 640; return true; }
static void load_of(f32 ph, f32 l, f32 mu, f32 t, f32 &A, f32 &B) {
    V q = v3(ph * 5.5f, l * 6.5f, mu * .55f + t); f32 a = fbm(q + noise3(q * .6f, 901) * .35f, 902, 6, .68f), b = fbm(v3(ph * 23, l * 19, mu * .9f + 2 * t), 903, 4, .66f), c = fbm(v3(ph * 4.f, l * 5.f, mu * 3.2f - t), 904, 4, .6f);      // load of each bundle of lines, almost even along it
    A = 1.05f * a + .38f * b + .45f * c; B = .055f * a + .05f * b;
}
extern "C" void bake_load(int np, int nl, int nm) { LP = 0; if (!np) return; LOAD.assign((size_t)2 * np * nl * nm, 0);
#pragma omp parallel for schedule(dynamic, 2)
    for (int j = 0; j < nl; j++) for (int k = 0; k < nm; k++) for (int i = 0; i < np; i++) { f32 A, B; load_of(((i + .5f) / np * 2 - 1) * PH1, sq((j + .5f) / nl) * L1, (k + .5f) / nm * 2 - 1, 0, A, B); uint8_t *q = &LOAD[2 * (((size_t)k * nl + j) * np + i)]; q[0] = clamp(A * 32 + 128.5f, 0, 255); q[1] = clamp(B * 640 + 128.5f, 0, 255); }
    LL = nl; LM = nm; LP = np; }
static Plasma plasma(const NS &N, const Fire &f, f32 r, f32 t) {
    f32 A, B; if (!load_map(f.ph, f.L - 1, f.mu, A, B)) load_of(f.ph, f.L - 1, f.mu, t, A, B); f32 load = expf(N.thread * A), e = expf(-max(f.s - .55f, 0.f) / N.soft), al = N.fa * e * load, dl = N.soft * f.w * f.perp, ec = cyc_keV(N, r, f.mu), k = kx(N, 22, ec);
    f32 tau = al * k * dl * (1 + max(.55f - f.s, 0.f) / N.soft), core = N.fa * load * k * dl * (1 + .45f / N.soft); return {al, N.fT * powf((tau + .667f) / (max(core, tau) + .667f), .25f) * expf(N.thread * B)};      // bundles with more heat of their own
}
extern "C" void star3(const NS *Np, const Cap *C, int nc, const Maps *mp, const Cam2 *K_, const f32 *fpt, int nf, f32 *img, f32 *see, double *count) {
    const NS &N = *Np; const Maps &m = *mp; f32 M = N.M; double nst = 0, nr = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : nst, nr)
    for (int iy = 0; iy < K_->h; iy++) for (int ix = 0; ix < K_->w; ix++) { V sum = {0, 0, 0}; f32 sn = 0; int ns = K_->ss * K_->ss;
        for (int sp = 0; sp < ns; sp++) {
            f32 a = (ix + (sp % K_->ss + rnd(ix, iy, sp, 1)) / K_->ss - K_->w * .5f) * K_->pix, b = (K_->h * .5f - iy - (sp / K_->ss + rnd(ix, iy, sp, 2)) / K_->ss) * K_->pix; V d = unit(vv(K_->f) + vv(K_->r) * a + vv(K_->u) * b), p = vv(K_->eye), c = {0, 0, 0}, tr = {1, 1, 1}; f32 r = len(p), q = sqrtf(1 - 2 * M / r); V er = p * (1 / r); f32 rd = dot(er, d); V v = er * rd + (d - er * rd) * (1 / q);
            f32 tO[3] = {1, 1, 1}, tX[3] = {1, 1, 1}; V Lm = cross(p, v); f32 K = -3 * M * dot(Lm, Lm); bool hit = false; nr++;
            for (int k = 0; k < 700; k++) {
                f32 rv = dot(p, v) / r; if (r > max(N.rmed, 14.f) && rv > 0) break; f32 h = r > 1.6f ? .12f * r : .06f + .10f * (r - 1);
                if (N.fire > 0) { if (r > N.rmed) h = rv < 0 ? max(min(2 * h, r - N.rmed * .995f), .02f) : 2 * h; else { Fire f = line_of(N, p, r); h = min(h, f.s < 2.1f ? N.fstep * clamp(.5f * N.soft * f.w * f.perp, .010f, .045f) : N.fstep * clamp(.10f * (f.s - 1.8f) + .02f, .02f, .07f * r)); } }
                if (k == 0) h *= rnd(ix, iy, sp, 3) * .9f + .1f;
                auto acc = [&](V x) { f32 r2 = dot(x, x); return x * (K / (r2 * r2 * sqrtf(r2))); }; V a1 = acc(p), a2 = acc(p + v * (.5f * h)), a3 = acc(p + v * (.5f * h) + a1 * (.25f * h * h)), a4 = acc(p + v * h + a2 * (.5f * h * h)); V n = p + v * h + (a1 + a2 + a3) * (h * h / 6), u = v + (a1 + a2 * 2 + a3 * 2 + a4) * (h / 6); f32 rn = len(n), fr = 1;
                if (rn < 1) { f32 lo = 0, hi = 1; V X = n; for (int i = 0; i < 18; i++) { f32 z = .5f * (lo + hi), z2 = z * z, z3 = z2 * z, A = 2 * z3 - 3 * z2 + 1; X = p * A + v * ((z3 - 2 * z2 + z) * h) + n * (1 - A) + u * ((z3 - z2) * h); if (dot(X, X) < 1) hi = z; else lo = z; } fr = hi; n = X; hit = true; rn = 1; }
                if (N.fire > 0 && min(r, rn) < N.rmed) { f32 z = rnd(ix, iy, sp, 20 + k); V x = mix(p, n, z); f32 rx = max(len(x), 1.0001f), sv = len(v); V kk = v * (-1 / sv); f32 ds = h * fr * sv; nst++; Fire f = line_of(N, x, rx); f32 gs = gshift(M, rx), AO[3] = {0, 0, 0}, AX[3] = {0, 0, 0}, SO[3] = {0, 0, 0}, SX[3] = {0, 0, 0};
                    f32 cb = sq(dot(kk, f.b)), t_ = N.t * .15f; if (f.s < 3.2f && rx < 2.2f * N.Lm) { Plasma P = plasma(N, f, rx, t_); if (P.al > 1e-3f) { V L = light(m, P.T * gs) * .5f; const f32 *l = &L.x; f32 ec = cyc_keV(N, rx, f.mu), ao = P.al * (.01f + .99f * (1 - cb)); for (int c_ = 0; c_ < 3; c_++) { f32 ax = P.al * kx(N, EB[c_], ec), o_ = ao + ax; AO[c_] += o_; SO[c_] += o_ * l[c_]; AX[c_] += ax; SX[c_] += ax * l[c_]; } } }
                    if (N.halo > 0 && rx > 1.3f) {
                        // Halo: electrons on the wider lines scatter each photon where its energy matches their cyclotron energy: low energies far out, high ones close in. The electrons sit on the lines the flare loaded, so the halo is made of loops too.
                        f32 sh = powf(1 + 3 * f.mu * f.mu, 1 / 6.f), open = smooth(.02f, .30f, 1 - f.mu * f.mu), side = .12f + .88f * expf(-.5f * sq(wrap(f.ph) / (1.35f * N.span))); f32 rr[3] = {N.r0 * sh, N.r1 * sh, N.r2 * sh}, J0 = 0; int st = max(nf / 12, 1), nn = 0; for (int i = 0; i < nf; i += st) { V e = vv(fpt + 3 * i) - x; J0 += 1 / (dot(e, e) + .25f); nn++; } J0 /= nn;
                        f32 str = expf(1.0f * fbm(v3(f.ph * 5.f, logf(f.L) * 7, f.mu * .8f + t_), 911, 6, .66f) - .35f); V Lf = light(m, N.fT * .36f * gs); const f32 *lf = &Lf.x; for (int c_ = 0; c_ < 3; c_++) { f32 g = logf(rx / rr[c_]) / (N.hw * (rx < rr[c_] ? 1.5f : .9f)); f32 a_ = N.halo * expf(-.5f * g * g) / (2.5f * N.hw * rr[c_]) * open * str * side, j_ = a_ * (.75f * (1 + cb)) * lf[c_] * J0 * .30f; AO[c_] += a_; SO[c_] += .5f * j_; AX[c_] += a_; SX[c_] += .5f * j_; } }
                    f32 *o = &c.x; for (int c_ = 0; c_ < 3; c_++) { if (AO[c_] > 0) { f32 e = expf(-min(AO[c_] * ds, 60.f)); o[c_] += tO[c_] * SO[c_] * (1 - e) / AO[c_]; tO[c_] *= e; } if (AX[c_] > 0) { f32 e = expf(-min(AX[c_] * ds, 60.f)); o[c_] += tX[c_] * SX[c_] * (1 - e) / AX[c_]; tX[c_] *= e; } }
                    tr = v3(.5f * (tO[0] + tX[0]), .5f * (tO[1] + tX[1]), .5f * (tO[2] + tX[2])); if (tr.x + tr.y + tr.z < .004f) break; }
                p = n; v = u; r = rn; if (hit) break; }
            if (hit && tr.x + tr.y + tr.z > .004f) {
                f32 ca = clamp(-dot(p, v), 0, 1), q1 = sqrtf(1 - 2 * M); V tt = v * -1.f - p * ca; V kk = p * ca + tt * q1; f32 be = 2 * PI * N.spin * N.look / q1; f32 g = 1 / sqrtf(1 - be * be * (p.x * p.x + p.y * p.y)), D = 1 / (g * (1 - be * (-p.y * kk.x + p.x * kk.y))), mu = clamp(ca * D, 0.f, 1.f); f32 an = -2 * PI * (f32)fmod((double)N.spin * N.t, 1.0); V X = N.fire > 0 ? p : rotz(p, an); f32 t4 = cap_T4(N, C, nc, X);
                if (N.irr > 0 && N.fire > 0) { f32 e = 0; for (int i = 0; i < nf; i++) { V x = vv(fpt + 3 * i) - p; f32 e2 = dot(x, x) + .045f; e += max(dot(x, p) / sqrtf(e2) + .03f, 0.f) / e2; } t4 += sq(sq(N.fT * .42f)) * N.irr * (e / max(nf, 1) + .0035f);      /* the last term: light that the halo sends back to every side */ }
                f32 T = powf(t4, .25f); V L = light(m, T * D * q1); V H = {powf(.03f + .97f * mu, N.hr) * (1 + .5f * N.hr), powf(.03f + .97f * mu, N.hg) * (1 + .5f * N.hg), powf(.03f + .97f * mu, N.hb) * (1 + .5f * N.hb)}; c += L * H * tr;      // hydrogen atmosphere: darker toward the limb, more so for hard photons; each band keeps its flux
                if (N.grid > 0) { f32 la = asinf(clamp(X.z, -1, 1)) * (12 / PI), lo = atan2f(X.y, X.x) * (12 / PI), fl = K_->pix * len(vv(K_->eye)) * 4, cs = sqrtf(max(1 - X.z * X.z, 1e-4f)); f32 g1 = fabsf(la - floorf(la + .5f)), g2 = fabsf(lo - floorf(lo + .5f)) * cs; f32 w = max(smooth(1.6f * fl, .5f * fl, g1), fabsf(la) < 5.5f ? smooth(1.6f * fl, .5f * fl, g2) : 0); c += v3(.55f, .75f, 1.f) * (w * N.grid); }
            } else if (tr.x + tr.y + tr.z > .004f) { for (int i = 0; i < 40 && len(p) < 400; i++) { f32 h = .25f * len(p), r2; V mid = p + v * (.5f * h); r2 = dot(mid, mid); V ac = mid * (K / (r2 * r2 * sqrtf(r2))); p += v * h + ac * (.5f * h * h); v += ac * h; } c += milky(m.gal, unit(v)) * tr * m.sky; sn += tr.y; }
            sum += c; }
        f32 n = 1.f / ns, *o = img + 3 * ((size_t)iy * K_->w + ix); o[0] = sum.x * n; o[1] = sum.y * n; o[2] = sum.z * n; see[(size_t)iy * K_->w + ix] = sn * n; }
    count[0] = nst / max(nr, 1.);
}
extern "C" void caps_at(const NS *N, const Cap *C, int nc, int n, const f32 *x, f32 *o) { for (int i = 0; i < n; i++) o[i] = powf(cap_T4(*N, C, nc, vv(x + 3 * i)), .25f); }
extern "C" void fire_s(const NS *N, int n, const f32 *x, f32 *o) { for (int i = 0; i < n; i++) o[i] = line_of(*N, vv(x + 3 * i), len(vv(x + 3 * i))).s; }
extern "C" f32 fire_size(const NS *N, f32 ph) { return fire_Lm(*N, ph); }
extern "C" void fire_at(const NS *N, int n, const f32 *x, f32 *o) { for (int i = 0; i < n; i++) { V p = vv(x + 3 * i); f32 r = len(p); Plasma P = plasma(*N, line_of(*N, p, r), r, 0); o[2 * i] = P.al; o[2 * i + 1] = P.T; } }
