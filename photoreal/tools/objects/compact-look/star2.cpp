// A neutron star and the gas round it along bent rays. Length unit: the stellar radius. Spin axis +z.
// EXACT: light paths outside a non-spinning mass, emission angle, redshift, Doppler factor of the surface. APPROXIMATE: patterns, plasma shapes.
#include "gas.h"
struct Neutron { // read by name from star2.py: keep one `float` list
    float M, spin, t, sky, ld, tilt, col_h, col_w, col_T, col_a, bub, rin, fun_a, fun_w, fun_T, arc, irr, rmed, disc, step, look, thin;
};
struct SMap { const float *T; int nv, nu; };
// Field of many buried poles: B = sum q (x - p) / |x - p|^3. Heat leaks out along the field, so T^4 follows cos^2 of the angle between field and vertical.
extern "C" void crust(int np, const f32 *pole, int nv, int nu, f32 *br, f32 *bt) {
#pragma omp parallel for schedule(dynamic, 4)
    for (int j = 0; j < nv; j++) { f32 z = 1 - 2 * (j + .5f) / nv; z = cosf(PI * (j + .5f) / nv); f32 s = sqrtf(1 - z * z); for (int i = 0; i < nu; i++) { f32 a = 2 * PI * (i + .5f) / nu; V n = {s * cosf(a), s * sinf(a), z}; f32 x = 0, y = 0, w = 0;
#pragma omp simd reduction(+ : x, y, w)
        for (int k = 0; k < np; k++) { f32 dx = n.x - pole[k], dy = n.y - pole[np + k], dz = n.z - pole[2 * np + k], d = dx * dx + dy * dy + dz * dz, q = pole[3 * np + k] / (d * sqrtf(d)); x += q * dx; y += q * dy; w += q * dz; }
        V b = {x, y, w}; f32 r = dot(b, n); br[(size_t)j * nu + i] = r; bt[(size_t)j * nu + i] = len(b - n * r); } }
}
static inline f32 cub(f32 a, f32 b, f32 c, f32 d, f32 t) { return b + .5f * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a))); }
static f32 surf_T(const SMap &m, V n) {
    f32 v = acosf(clamp(n.z, -1, 1)) / PI * m.nv - .5f, u = (atan2f(n.y, n.x) / (2 * PI)) * m.nu - .5f; u -= m.nu * floorf(u / m.nu); int i = (int)u, j = (int)floorf(v); f32 fu = u - i, fv = v - j, r[4];
    for (int k = -1; k <= 2; k++) { const f32 *a = m.T + (size_t)clamp(j + k, 0, m.nv - 1) * m.nu; r[k + 1] = cub(a[(i - 1 + m.nu) % m.nu], a[i % m.nu], a[(i + 1) % m.nu], a[(i + 2) % m.nu], fu); }
    return max(cub(r[0], r[1], r[2], r[3], fv), 1e3f);
}
static f32 shift(f32 M, V p, f32 r, V k, V v) { f32 b2 = min(dot(v, v), .97f); return sqrtf(max(1 - 2 * M / r, .01f)) * sqrtf(1 - b2) / (1 - dot(v, k)); }
// Columns and curtains. The magnetic axis m lies in the x-z plane. Gas leaves the disc at rin on the side to which each pole leans and
// falls along dipole lines (L = r / sin^2 = rin). Near the star a radiation shock stops it: below it a slowly sinking, opaque, glowing wall.
static void feed_star(const Neutron &N, const Maps &m, V p, f32 r, V k, V &s, f32 &a, V &j) {
    f32 st = sinf(N.tilt), ct = cosf(N.tilt), mz = st * p.x + ct * p.z, mx = ct * p.x - st * p.z, my = p.y, mu = mz / r, s2 = max(1 - mu * mu, 1e-6f), L = r / s2, side = mu > 0 ? 1.f : -1.f, ph = atan2f(my, mx * side), l = L / N.rin;      // ph = 0: the side that leans to the disc
    if (l < .55f || l > 1.8f) return; f32 id = side > 0 ? 0 : 53, c = cosf(ph), sn = sinf(ph); f32 t = N.t;
    f32 bend = .05f * noise(v3(c * 1.5f, sn * 1.5f, id), 601) + .02f * noise(v3(c * 6, sn * 6, id), 602); f32 d = (l - 1 - bend) / N.fun_w; f32 span = smooth(-N.arc, N.arc * .9f + .1f, c - .1f * noise(v3(c * 3, sn * 3, id + 9), 603) - (.75f - N.arc)); if (N.thin > 0) span *= span * (.55f + .45f * smooth(-.6f, 1.f, c)); if (span <= 0 || fabsf(d) > 3.2f) return;
    if (N.thin > 1) {      // fourth pass. Gas is loaded unevenly along the arc; more gas stands higher. Light holds the gas up over a depth, so the wall ends in a slow fade, not a line, and the curtain just above it is lit from below.
        f32 h = r - 1, load = span * expf(.55f * noise(v3(c * 5, sn * 5, id + 31), 631) + .30f * noise(v3(c * 13, sn * 13, id + 32), 632)), Hs = N.col_h * powf(load, .55f) * (1 + .05f * noise(v3(c * 6, sn * 6, t * 6 + id), 604)), y = h / Hs, wall = expf(-d * d);
        f32 fold = fbm(v3(c * 10, sn * 10, d * .8f + id), 633, 4, .6f), v = min(sqrtf(2 * N.M * max(1 / r - 1 / N.rin, .003f)), .75f);
        if (y < 2.6f) { V q = v3(ph * 34, d * 1.1f + id, h / N.col_h * 7 - t * 5); V w = noise3(q * .45f, 611) * .8f; f32 cell = ridge(v3(q.x * .55f, q.y, q.z * .32f) + w, 612, 4, .55f, .9f), fine = fbm(v3(q.x * 1.5f, q.y * 2, q.z * .8f) + w, 613, 4, .6f);      // bubbles of light rise through it: rounded cells, taller than wide
            f32 hold = 1 / (1 + expf((y - 1) / .20f)), dens = wall * hold * expf(.40f * fine) * (1 + .5f * expf(-y * 3)), al = N.col_a * dens; if (al > 1e-3f) { f32 T = N.col_T * powf(1.10f - .74f * smooth(0, 1.35f, y), .25f) * (1 + N.bub * (2.2f * (cell - .28f) + .5f * fine)) * (.80f + .20f * expf(-2.5f * d * d)) * mix(1.f, .80f, smooth(.8f, 1.5f, y)); a += al; s += light(m, T * sqrtf(max(1 - 2 * N.M / r, .1f))) * al; } }
        // Free fall: the disc's edge lets go in tongues, so the curtain is a sheet of folds, each a bundle of thinner ones, drawn out along the field as the gas speeds up.
        f32 lr = logf(r), tongue = fbm(v3(c * 5, sn * 5, id + .15f * lr), 621, 3, .6f), str = fbm(v3(c * 24, sn * 24, d * .7f + id + .3f * lr), 623, 4, .62f), knot = fbm(v3(c * 11, sn * 11, lr * 4.f + t * 2.4f / max(sqrtf(r), 1.f) + id), 622, 4, .6f);
        f32 den = powf(r, -2.5f) / (v / .5f + .05f) * expf(-sq(d - .7f * fold)) * load * expf(1.0f * tongue + (.65f * str + .45f * knot) * smooth(.9f, 3.2f, y) - .75f) * (1 - 1 / (1 + expf((y - 1.05f) / .22f)))      /* light brakes the gas above the shock and evens it out */ * smooth(1.0f, .62f, r / N.rin), al = N.fun_a * den; f32 cb = sqrtf(1 + 3 * mu * mu); V er = p * (1 / r), mv = v3(st, 0, ct); V et = unit(mv * -1.f + er * mu); V dir = er * (-2 * fabsf(mu) / cb) + et * (-side * sqrtf(s2) / cb); f32 D = shift(N.M, p, r, k, dir * v);
        V base = mv * side + unit(v3(ct, 0, -st) * side * c + v3(0, 1, 0) * sn) * (1 / sqrtf(N.rin)); V dv = p - unit(base) * (1 + .5f * Hs); f32 e2 = dot(dv, dv), g = N.col_h * N.arc * .55f / (e2 + sq(N.col_h) * .5f), cl = dot(k, dv) / sqrtf(e2 + 1e-6f); V lc = light(m, N.col_T * .90f * D); a += al; j += lc * (al * g * .080f * (1 + cl * cl) * .75f); s += light(m, N.fun_T * D * powf(r, -.25f)) * (al * .25f); return;
    }
    f32 h = r - 1, wall = expf(-d * d) * span; f32 Hs = N.col_h * (.65f + .35f * span) * (1 + (N.thin > 0 ? .04f : .10f) * noise(v3(c * 4, sn * 4, t * 9 + id), 604) + .025f * noise(v3(c * 17, sn * 17, t * 23 + id), 605)); f32 e = N.col_w;
    if (h < Hs * 1.35f) {  // the sinking zone, pierced by rising bubbles of light
        f32 y = h / Hs, u = ph / e * .11f; V q = v3(u * 9, d * 1.2f + id, h * 26 / max(N.col_h * 4, .4f) - t * 6); V w = noise3(q * .5f, 611) * .45f; f32 b1 = ridge(v3((q.x + w.x) * 1.0f, q.y + w.y, (q.z + w.z) * .40f), 612, 4, .6f, .95f), b2 = fbm(q * 2.3f + w, 613, 4, .6f);
        f32 in = N.thin > 0 ? smooth(1.12f, .45f, y + .04f * b2) : 1 - smooth(.86f, 1.04f, y + .05f * b2); if (in > .001f) { f32 al = N.col_a * wall * in * expf(.45f * b2); f32 T = N.col_T * powf(max(1.08f - .80f * y, .14f), .25f) * (1 + N.bub * (1.1f * (b1 - .28f) + .13f * b2)); T *= .84f + .16f * expf(-3 * d * d); a += al; s += light(m, T * sqrtf(max(1 - 2 * N.M / r, .1f))) * al; }
        f32 sh = N.thin > 0 ? 0 : expf(-sq((y - 1) / .07f)) * wall; if (sh > .01f) { f32 al = N.col_a * .10f * sh; a += al; s += light(m, N.col_T * 1.12f * sqrtf(max(1 - 2 * N.M / r, .1f))) * al; }
    }
    if (h > Hs * .8f) {      // free fall: thin, fast, split into sheets by the way it left the disc
        f32 v = min(sqrtf(2 * N.M * max(1 / r - 1 / N.rin, .003f)), .75f); f32 str = fbm(v3(c * 7, sn * 7, id + .25f * logf(r)), 621, 5, .66f), knot = fbm(v3(c * 9, sn * 9, logf(r) * 3.5f + t * 2.4f / max(sqrtf(r), 1.f) + id), 622, 4, .6f);
        f32 den = powf(N.rin / r, 2.5f) / powf(N.rin, 2.5f) * 1.f / (v / .5f + .05f) * wall * expf((N.thin > 0 ? .40f : .95f) * str + (N.thin > 0 ? .25f : .55f) * knot - .5f) * smooth(Hs * .8f, Hs * 1.1f, h) * (N.thin > 0 ? smooth(.95f, .50f, r / N.rin) : smooth(1.02f, .80f, r / N.rin));
        f32 al = N.fun_a * den; f32 cb = sqrtf(1 + 3 * mu * mu); V er = p * (1 / r), mv = v3(st, 0, ct); V et = unit(mv * -1.f + er * mu); V dir = er * (-2 * fabsf(mu) / cb) + et * (-side * sqrtf(s2) / cb); f32 D = shift(N.M, p, r, k, dir * v);
        // it scatters the column's light: two poles, falling off with distance, plus its own faint heat
        V c1 = mv * (1 + .4f * Hs) * side; V dv = p - c1; f32 g = sq(N.col_w * 1.4f) / (dot(dv, dv) + sq(N.col_w)); V lc = light(m, N.col_T * .92f * D); a += al; j += lc * (al * g * .55f) ; s += light(m, N.fun_T * D * powf(r, -.35f)) * (al * .12f);
    }
}
extern "C" void star(const Neutron *Np, const Sys *Pp, const Maps *mp, const SMap *sm, const Cam2 *C, f32 *img, f32 *see, double *count) {
    const Neutron &N = *Np; const Sys &P = *Pp; const Maps &m = *mp; f32 M = N.M; double nst = 0, nr = 0; f32 unitB = N.disc > 0 ? P.rd / N.disc : 1;       // binary length per stellar radius; N.disc = outer radius in R
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : nst, nr)
    for (int iy = 0; iy < C->h; iy++) for (int ix = 0; ix < C->w; ix++) { V sum = {0, 0, 0}; f32 sn = 0; int ns = C->ss * C->ss;
        for (int sp = 0; sp < ns; sp++) {
            f32 a = (ix + (sp % C->ss + rnd(ix, iy, sp, 1)) / C->ss - C->w * .5f) * C->pix, b = (C->h * .5f - iy - (sp / C->ss + rnd(ix, iy, sp, 2)) / C->ss) * C->pix; V d = unit(vv(C->f) + vv(C->r) * a + vv(C->u) * b), p = vv(C->eye), c = {0, 0, 0}; f32 tr = 1, r = len(p), q = sqrtf(1 - 2 * M / r); V er = p * (1 / r); f32 rd = dot(er, d); V v = er * rd + (d - er * rd) * (1 / q);
            V Lm = cross(p, v); f32 K = -3 * M * dot(Lm, Lm); bool hit = false; double t = P.t; nr++;
            for (int k = 0; k < (N.thin > 0 ? 2500 : 900); k++) {
                f32 rv = dot(p, v) / r; if (r > max(N.rmed, 14.f) && rv > 0) break; f32 h = r > 1.6f ? .12f * r : .06f + .10f * (r - 1);
                if (r > N.rmed) h = rv < 0 ? max(min(2 * h, r - N.rmed * .995f), .02f) : 2 * h; else {
                    if (N.col_h > 0 || N.fun_a > 0) { f32 mu = (sinf(N.tilt) * p.x + cosf(N.tilt) * p.z) / r, L = r / max(1 - mu * mu, 1e-6f) / N.rin; if (N.thin > 0 && r < N.rin * 1.02f) { f32 de = max(.5f * r * sqrtf(r / N.rin), .02f), nr = (fabsf(L - 1) - 3.2f * N.fun_w) * de; h = min(h, nr > 0 ? max(.7f * nr, .35f * N.fun_w * de) : max(.45f * N.fun_w * de, .0012f)); } else if (r < N.rin * 1.02f) { f32 near_ = fabsf(L - 1) - 3.5f * N.fun_w; h = min(h, near_ > 0 ? max(.25f * near_ * r, N.step * 2 * r) : N.step * r); if (r < 1 + 1.6f * N.col_h) h = min(h, near_ > 0 ? .03f : N.col_w * .10f); } }
                    if (N.disc > 0) { V pb = p * unitB; f32 rc = hypotf(p.x, p.y); if (rc > .7f * N.rin && rc < 1.4f * N.disc) h = min(h, max(step_length(P, pb, v) / unitB, .004f)); } }
                if (k == 0) h *= rnd(ix, iy, sp, 3) * .9f + .1f;
                auto acc = [&](V x) { f32 r2 = dot(x, x); return x * (K / (r2 * r2 * sqrtf(r2))); }; V a1 = acc(p), a2 = acc(p + v * (.5f * h) + a1 * (0.f)), a3 = acc(p + v * (.5f * h) + a1 * (.25f * h * h)), a4 = acc(p + v * h + a2 * (.5f * h * h)); V n = p + v * h + (a1 + a2 + a3) * (h * h / 6), u = v + (a1 + a2 * 2 + a3 * 2 + a4) * (h / 6); f32 rn = len(n), fr = 1;
                if (rn < 1) { f32 lo = 0, hi = 1; V X = n; for (int i = 0; i < 18; i++) { f32 z = .5f * (lo + hi), z2 = z * z, z3 = z2 * z, A = 2 * z3 - 3 * z2 + 1; X = p * A + v * ((z3 - 2 * z2 + z) * h) + n * (1 - A) + u * ((z3 - z2) * h); if (dot(X, X) < 1) hi = z; else lo = z; } fr = hi; n = X; hit = true; rn = 1; }
                if (min(r, rn) < N.rmed) { f32 z = rnd(ix, iy, sp, 20 + k); V x = mix(p, n, z); f32 rx = max(len(x), 1.0001f), sp_ = len(v); V kk = v * (-1 / sp_); f32 ds = h * fr * sp_ * .999f; V s = {0, 0, 0}, j = {0, 0, 0}; f32 al = 0; nst++;
                    if (N.col_h > 0 || N.fun_a > 0) feed_star(N, m, x, rx, kk, s, al, j);
                    if (N.disc > 0 && hypotf(x.x, x.y) > .8f * N.rin) { Gas g = gas(P, m, x * unitB, t, kk, 0); f32 a2_ = g.a * unitB; al += a2_; s += g.s * unitB; }
                    if (al > 0) { f32 e = expf(-min(al * ds, 60.f)), f = tr * (1 - e) / al; c += (s + j) * f; tr *= e; if (tr < .003f) break; } }
                p = n; v = u; r = rn; if (hit) break; }
            if (hit && tr > .003f) {
                f32 ca = clamp(-dot(p, v), 0, 1), q1 = sqrtf(1 - 2 * M); V tt = v * -1.f - p * ca; V kk = p * ca + tt * q1; f32 be = 2 * PI * N.spin * N.look / q1; f32 g = 1 / sqrtf(1 - be * be * (p.x * p.x + p.y * p.y)), D = 1 / (g * (1 - be * (-p.y * kk.x + p.x * kk.y))), mu = min(ca * D, 1.f); f32 an = -2 * PI * (f32)fmod((double)N.spin * N.t, 1.0); V X = rotz(p, an); f32 T = surf_T(*sm, X);
                if (N.irr > 0) for (int sd = -1; sd <= 1; sd += 2) { V mv = v3(sinf(N.tilt), 0, cosf(N.tilt)) * (f32)sd; for (int i = 0; i < 5; i++) { f32 an_ = (i - 2) * .55f * N.arc * 1.6f; f32 co = asinf(min(sqrtf(1 / N.rin), 1.f)); V ex = v3(cosf(N.tilt), 0, -sinf(N.tilt)) * (f32)sd; V ey = v3(0, 1, 0); V base = mv * cosf(co) + (ex * cosf(an_) + ey * sinf(an_)) * sinf(co); V sc = base * (1 + .4f * N.col_h); V e = sc - p; f32 e2 = dot(e, e) + sq(N.col_w); T = powf(sq(sq(T)) + sq(sq(N.col_T)) * N.irr * max(dot(e, p) / sqrtf(e2) + .10f, 0.f) * sq(N.col_w) / e2 * .2f, .25f); } }
                c += light(m, T * D * q1) * (tr * (1 + N.ld * (.42822f + .92236f * mu - .085751f * mu * mu - 1)));
            } else if (tr > .003f) { for (int i = 0; i < 40 && len(p) < 400; i++) { f32 h = .25f * len(p), r2 = dot(p, p); V mid = p + v * (.5f * h); r2 = dot(mid, mid); V ac = mid * (K / (r2 * r2 * sqrtf(r2))); p += v * h + ac * (.5f * h * h); v += ac * h; } c += milky(m.gal, unit(v)) * (tr * m.sky); sn += tr; }
            sum += c; }
        f32 n = 1.f / ns, *o = img + 3 * ((size_t)iy * C->w + ix); o[0] = sum.x * n; o[1] = sum.y * n; o[2] = sum.z * n; see[(size_t)iy * C->w + ix] = sn * n; }
    count[0] = nst / max(nr, 1.);
}
