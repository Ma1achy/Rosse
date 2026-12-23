// A feeding binary marched as one medium along (where it matters) bent rays: disc, stream, splash, wind, Roche star.
// Frame: turns with the orbit, separation 1, accretor at the origin, donor at (1, 0, 0), gas and orbit counter-clockwise.
// EXACT: Roche shape, ballistic stream path, light paths round a non-spinning mass, Doppler and gravitational shift, transfer for the given gas.
// APPROXIMATE: grey opacity, vertical profile, shocks, bulge, splash shape, one scattering in the wind. Structure comes from flow.cpp's maps.
#include "gas.h"
// Granules, swollen where gravity is weak: their width follows the pressure scale height, so it goes as 1 / gravity and grows many-fold toward the stream point.
// The width changes smoothly by fading between two lattices a factor two apart. Granules smaller than a pixel still leave a grain: the mean of N cells keeps rms / sqrt(N).
static f32 donor_grain(const Star &S, V n, f32 F, f32 swell) {
    f32 L = log2f(clamp(swell, 1, 48)); int l = (int)L; f32 fr = L - l, g = 0; for (int a = 0; a < 2; a++) { f32 w = a ? sinf(fr * PI / 2) : cosf(fr * PI / 2); if (w < .03f) continue; Star T = S; T.gran = S.gran * (1 << (l + a)); T.seed = S.seed + 977 * (l + a); f32 seen = expf(-sq(F / (.55f * T.gran))), v = granules(T, n, F);
        if (seen < .97f) for (int o = 0; o < 7; o++) { f32 lam = 2.2f * T.gran * (1 << o); if (lam < 1.6f * F) continue; v += (1 - seen) * smooth(1.6f * F, 3.2f * F, lam) * (1.5f * T.gran / lam) * noise(n * (1 / lam), S.seed + 611 + o); }
        g += w * v; }
    return g;
}
// The companion's surface is the shared one of stars-look (donor.h). What does not change while the system is looked at (gas relief, spots, gravity) is baked once per system;
// a pixel finer than the map takes the function itself, with this star's true granules on top. Heat arrives from the shadowed map made in Python.
static const f32 *cell(const f32 *a, int nv, int nu, V n, int nc, f32 *o) {
    f32 v = clamp((asinf(clamp(n.z, -1, 1)) / PI + .5f) * nv - .5f, 0, nv - 1.001f), u = (atan2f(n.y, n.x) / (2 * PI) + .5f) * nu - .5f; u -= nu * floorf(u / nu); int iv = (int)v, iu = min((int)u, nu - 1), i2 = (iu + 1) % nu; f32 fv = v - iv, fu = u - iu; const f32 *p = a + (size_t)iv * nu * nc, *q = p + (size_t)nu * nc;
    for (int c = 0; c < nc; c++) o[c] = (p[iu * nc + c] * (1 - fu) + p[i2 * nc + c] * fu) * (1 - fv) + (q[iu * nc + c] * (1 - fu) + q[i2 * nc + c] * fu) * fv; return o; }
static V skin_light(const Sys &P, const Maps &m, V p, V d, f32 dist, f32 pix, f32 &mu, f32 *dbg = 0) {
    V g = grad(p, P.q); f32 gl = len(g); mu = max(-dot(g, d) / gl, 0.f); V X = p - v3(1, 0, 0), n = unit(X); f32 rr = len(X), foot = dist * pix / rr, k[3], texel = PI / max(m.sv, 1); f32 far_ = P.skin > 1 && m.skin_map ? smooth(.35f * texel, .8f * texel, foot) : 0;
    if (far_ > 0) cell(m.skin_map, m.sv, m.su, n, 3, k); if (far_ < 1) { DonorSkin s = donor_skin(n, gl / P.grav, m.spots, foot, P.t * .3f, m.seed); f32 F = s.F, gr = m.star->gran, w = smooth(3.f * gr, .7f * gr, foot); if (w > 0) F *= max(1 + w * 1.5f * m.star->gran_rms * donor_grain(*m.star, n, foot, P.grav / max(gl, 1e-4f)) * (1 - s.pen), .3f);
        f32 mid = 0, am = .075f, fr = 95; for (int o = 0; o < 5; o++, fr *= 1.9f, am *= .88f) { f32 sn = smooth(.45f, .12f, foot * fr); if (sn > 0) mid += sn * am * noise(n * fr + v3(o * 7.1f, 0, 0) + noise3(n * (fr * .45f), m.seed + 55) * .5f, m.seed + 50 + o); } mid *= smooth(.0010f, .0005f, foot); F *= max(1 + mid * (1 - .5f * s.pen), .4f);      // sizes between the big cells and the granules: each joins when a pixel can show it
        f32 q[3] = {F, donor_mottle(s) * (1 + .8f * mid), s.pen}; for (int c = 0; c < 3; c++) k[c] = far_ > 0 ? mix(q[c], k[c], far_) : q[c]; }
    f32 hv = clamp((n.z * .5f + .5f) * m.hv - .5f, 0, m.hv - 1.001f), hu = (atan2f(n.y, n.x) / (2 * PI) + .5f) * m.hu - .5f; hu -= m.hu * floorf(hu / m.hu); int iv = (int)hv, iu = min((int)hu, m.hu - 1), i2 = (iu + 1) % m.hu; f32 fv = hv - iv, fu = hu - iu; const f32 *a = m.heat + iv * m.hu, *b = a + m.hu; f32 fx = ((a[iu] * (1 - fu) + a[i2] * fu) * (1 - fv) + (b[iu] * (1 - fu) + b[i2] * fu) * fv) * max(k[1], .15f);
    f32 own = sq(sq(P.t2)) * max(k[0], .02f), T4 = own + fx, lit = fx / T4, T = powf(T4, .25f); if (dbg) { dbg[0] = T; dbg[1] = lit; dbg[2] = k[2]; } f32 ld = mix(.70f, .45f, sq(lit)); return light(m, T) * ((1 - ld * (1 - mu)) / (1 - ld / 3));
}
extern "C" void bake_skin(const Sys *Pp, const Maps *mp, const f32 *lobe, int lv, int lu, int nv, int nu, f32 *out) {      // lobe: distance from the star's centre by z and longitude, as the heat map's grid
    const Sys &P = *Pp; const Maps &m = *mp; auto at = [&](int j, int i) { f32 la = ((j + .5f) / nv - .5f) * PI, lo = ((i + .5f) / nu - .5f) * 2 * PI; return v3(cosf(la) * cosf(lo), cosf(la) * sinf(lo), sinf(la)); };
    SpotMap sm = *m.spots; std::vector<f32> B((size_t)nv * nu * 3);      // the poles' field first, so that combed threads read a map at each step instead of summing every pole
#pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { V b = pole_field(*m.spots, at(j, i)); f32 *o = &B[3 * ((size_t)j * nu + i)]; o[0] = b.x; o[1] = b.y; o[2] = b.z; }
    sm.bmap = B.data(); sm.bv = nv; sm.bu = nu;
#pragma omp parallel for schedule(dynamic, 8)
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { f32 la = ((j + .5f) / nv - .5f) * PI, lo = ((i + .5f) / nu - .5f) * 2 * PI; V n = v3(cosf(la) * cosf(lo), cosf(la) * sinf(lo), sinf(la)); f32 v = clamp((n.z * .5f + .5f) * lv - .5f, 0, lv - 1.001f), u = (i + .5f) / nu * lu - .5f; if (u < 0) u += lu; int iv = v, iu = min((int)u, lu - 1), i2 = (iu + 1) % lu; f32 fv = v - iv, fu = u - iu; const f32 *a = lobe + iv * lu, *b = a + lu; f32 R = (a[iu] * (1 - fu) + a[i2] * fu) * (1 - fv) + (b[iu] * (1 - fu) + b[i2] * fu) * fv;
        DonorSkin s = donor_skin(n, len(grad(v3(1, 0, 0) + n * R, P.q)) / P.grav, &sm, PI / nv, P.t * .3f, m.seed); f32 *o = out + 3 * ((size_t)j * nu + i); o[0] = s.F; o[1] = donor_mottle(s); o[2] = s.pen; }
}
static V donor_light(const Sys &P, const Maps &m, V p, V d, f32 dist, f32 pix, f32 &mu, f32 *dbg = 0) {
    const Star &S = *m.star; V g = grad(p, P.q); f32 gl = len(g); mu = max(-dot(g, d) / gl, 0.f); V X = p - v3(1, 0, 0); V n = unit(X); f32 rr = len(X), F = 1.3f * dist * pix / rr * powf(max(mu, .12f), -.5f);
    // Spots: the shared generator's field and thresholds. Where its penumbral threads are finer than a pixel they are replaced by their mean, which widens the edge; before, they were sampled raw and gave a saw-toothed speckle.
    f32 um = 0, pen = 0, fac = 0, grain = donor_grain(S, n, F, P.grav / max(gl, 1e-4f) * 1.0f), T4;
    V b = Bfield(S, n); f32 ab = fabsf(dot(b, n)) / S.bpeak, lump = 0; { f32 kd = 1 / (.010f * 696.f / S.mm), am = 1, nn = 0; V q = n * kd; for (int o = 0; o < 4; o++) { lump += am * smooth(1.4f, .5f, kd * F) * noise(q, S.seed + 31 + 101 * o); nn += am * am; am *= .42f; kd *= 2.03f; q = q * 2.03f + v3(17.1f, 5.3f, 9.7f); } lump = clamp(lump / sqrtf(nn), -.9f, 2.2f); }      /* no deep dips: they punched bright holes in the penumbrae */
    f32 e = ab * (1 + .34f * lump); pen = smooth(.135f, .270f, e); um = smooth(.56f, .92f, ab * (1 + .24f * lump)); f32 tu4 = sq(sq(S.tu)) * (1 + .25f * lump), tp4 = sq(sq(S.tp)) * (1 + .10f * lump);
    T4 = sq(sq(S.t0)) * max(1 + S.gran_rms * grain * (1 - pen), .3f) * (1 - pen) + pen * (tp4 * (1 - um) + tu4 * um); f32 near_ = smooth(.0011f, .0004f, F * S.mm / 350); if (near_ > 0) { Surf s = surface(S, n, F, mu); T4 = mix(T4, sq(sq(s.T)) * (1 + S.gran_rms * (1 - s.pen) * (grain - granules(S, n, F))), near_); pen = mix(pen, s.pen, near_); um = mix(um, s.um, near_); }
    // An active star's bright net and plage: faint at the middle of the disc, bright toward the limb.
    f32 clump = sat(.45f + .55f * fbm(n * (1 / (.9f * S.super_)), S.seed + 38, 3)); fac = sat(smooth(.004f, .05f, ab) * (1 - pen) * clump * clump * 1.6f + .50f * network(S, n, .22f) * clump);
    f32 T = powf(T4, .25f) * powf(clamp(gl / P.grav, .02f, 3), P.t2 < 7000 ? .08f : .25f) * (1 + fac * (.003f + .016f * (1 - mu) * smooth(0, .25f, mu))) * (1 + .003f * fbm(n * 5.f, 821, 4, .6f));
    f32 v = clamp((n.z * .5f + .5f) * m.hv - .5f, 0, m.hv - 1.001f), u = (atan2f(n.y, n.x) / (2 * PI) + .5f) * m.hu - .5f; u -= m.hu * floorf(u / m.hu); int iv = (int)v, iu = min((int)u, m.hu - 1), i2 = (iu + 1) % m.hu; f32 fv = v - iv, fu = u - iu; const f32 *a = m.heat + iv * m.hu, *bb_ = a + m.hu; f32 fx = (a[iu] * (1 - fu) + a[i2] * fu) * (1 - fv) + (bb_[iu] * (1 - fu) + bb_[i2] * fu) * fv;
    fx *= clamp(1 + .16f * fbm(n * 3.1f + noise3(n * 2.f, 811) * .5f, 812, 5, .6f), .4f, 1.7f) * (1 + .5f * S.gran_rms * grain);      // currents driven by the heating (a named guess, a sixth of the heat)
    T = powf(sq(sq(T)) + fx, .25f); if (dbg) { dbg[0] = T; dbg[1] = um; dbg[2] = pen; } f32 lit = fx / (sq(sq(T))); V own = table(S, T, mu) * m.star_unit; { V bb = light(m, T * .97f); f32 y = .2126f * own.x + .7152f * own.y + .0722f * own.z, z = .2126f * bb.x + .7152f * bb.y + .0722f * bb.z; own = mix(own, bb * (y / z), smooth(6200, 5200, T)); }   // cool stars: brightness from the atmosphere table, hue of a black body (the table leaks blue there, as its notes say)
    return mix(own, light(m, T) * ((1 - .45f * (1 - mu)) / .85f), sq(lit));   // gas heated from above glows like a black body with weaker limb darkening
}
extern "C" void render(const Sys *Pp, const Maps *mp, const Cam2 *C, f32 *img, f32 *see, double *count) {
    const Sys &P = *Pp; const Maps &m = *mp; double nstep = 0, ngas = 0, nray = 0;
#pragma omp parallel for schedule(dynamic, 2) reduction(+ : nstep, ngas, nray)
    for (int iy = 0; iy < C->h; iy++) for (int ix = 0; ix < C->w; ix++) { V sum = {0, 0, 0}; f32 seen = 0; int ns = C->ss * C->ss;
        for (int sp = 0; sp < ns; sp++) {
            f32 a = (ix + (sp % C->ss + rnd(ix, iy, sp, 1)) / C->ss - C->w * .5f) * C->pix, b = (C->h * .5f - iy - (sp / C->ss + rnd(ix, iy, sp, 2)) / C->ss) * C->pix; V d = unit(vv(C->f) + vv(C->r) * a + vv(C->u) * b), o = vv(C->eye), c = {0, 0, 0}; f32 tr = 1; double t = (double)P.t + P.shutter * (sp + rnd(ix, iy, sp, 6)) / ns;
            f32 far_ = 220 * P.M; bool bend = P.bh > 0 && P.M > 0; int what = 0; f32 td = donor_hit(P, o, d); if (td < 1e8f) what = 1; bool curved = bend && len(cross(o, d)) < far_ * .9f;
            if (P.rwd > 0) { f32 B = dot(o, d); V e = o - d * B; f32 D = P.rwd * P.rwd - dot(e, e); if (D > 0) { f32 h = -B - sqrtf(D); if (h > 0 && h < td) { td = h; what = 2; } } }
            // enter the marched region
            f32 B = dot(o, d); V e = o - d * B; f32 R0 = 1.65f, D = R0 * R0 - dot(e, e); V p = o; f32 run = 0; bool in = D > 0 && -B + sqrtf(D) > 0; if (in) { f32 h = max(-B - sqrtf(D), 0.f); p = o + d * h; run = h; }
            V v = d; f32 K = 0; bool deep = false, fell = false; int k = 0; if (in) for (; k < 1600 && tr > .004f; k++) {
                f32 r = len(p); if (r > R0 + .01f && dot(p, v) > 0) break; if (run >= td) break;
                f32 h = step_length(P, p, v); if (bend) { if (r < far_) { if (!deep) { deep = true; f32 q = sqrtf(1 - 2 * P.M / r); V er = p * (1 / r); f32 vr = dot(v, er); V vt = (v - er * vr) * (1 / q); v = er * vr + vt; V L = cross(p, v); K = -3 * P.M * dot(L, L); if (r < far_ * .5f || dot(p, v) < 0) { td = 1e9f; what = 0; } } if (r < 2.03f * P.M) { fell = true; break; } h = min(h, .09f * r); } else if (deep) { v = unit(v); deep = false; K = 0; f32 q = donor_hit(P, p, v); if (q < 1e8f) { td = run + q; what = 1; } } else if (curved) h = min(h, max((r - far_) * .9f, .2f * far_)); }
                h = min(h, td - run + 1e-6f); if (k == 0) h *= rnd(ix, iy, sp, 3) * .9f + .1f; f32 j = rnd(ix, iy, sp, 9 + k); V pm = p + v * (h * j); if (deep) { f32 r2 = dot(p, p); f32 q = K / (r2 * r2 * sqrtf(r2)); V a1 = p * q; V mid = p + v * (.5f * h) + a1 * (.125f * h * h); r2 = dot(mid, mid); q = K / (r2 * r2 * sqrtf(r2)); V a2 = mid * q; pm = pm + a1 * (.5f * h * h * j * j); p = p + v * h + a2 * (.5f * h * h); v = v + a2 * h; } else p = p + v * h; run += h;
                Gas g = gas(P, m, pm, t, v * -1.f, C->pix * run); nstep++; if (g.a > 0) { ngas++; f32 dl = h * (deep ? len(v) : 1); f32 x = expf(-min(g.a * dl, 60.f)), f = tr * (1 - x) / g.a; c += (g.s + g.j) * f; tr *= x; }
            }
            nray++; if (tr > .004f && !fell) {
                if (deep) v = unit(v);
                if (what == 1 && td < 1e8f) { V q = deep || bend ? p + v * (td - run) : o + d * td; f32 mu; c += (P.skin > 0 ? skin_light(P, m, q, v, td, C->pix / C->ss, mu) : donor_light(P, m, q, v, td, C->pix / C->ss, mu)) * tr; }
                else if (what == 2) { V q = o + d * td; f32 mu = max(-dot(q, d) / P.rwd, 0.f); f32 Tw = P.Twd, nr; if (P.mag > 0) { f32 k_ = curtain(P, m, q, t, P.rwd, nr); Tw = powf(sq(sq(Tw)) + sq(sq(P.mag_T * 6.f)) * min(k_, 2.f) + sq(sq(P.mag_T * 2.2f)) * expf(-max(nr - 1, 0.f) * .35f) * (nr < 8.9f), .25f); } c += light(m, Tw) * (tr * (1 - .3f * (1 - mu)) / .9f); }
                else { c += milky(m.gal, unit(v)) * (tr * m.sky); seen += tr; } }
            sum += c; }
        f32 n = 1.f / ns; f32 *q = img + 3 * ((size_t)iy * C->w + ix); q[0] = sum.x * n; q[1] = sum.y * n; q[2] = sum.z * n; see[(size_t)iy * C->w + ix] = seen * n; }
    count[0] = nstep / nray; count[1] = ngas / nray;
}
// share of the centre's light reaching each point through the disc (this makes the companion's shadow band and its penumbra)
extern "C" void shadow(const Sys *Pp, int n, const f32 *pts, int ns, const f32 *src, f32 *out) {
    const Sys &P = *Pp;
#pragma omp parallel for
    for (int i = 0; i < n; i++) { f32 s = 0; for (int j = 0; j < ns; j++) { V a = vv(src + 3 * j), d = vv(pts + 3 * i) - a; f32 tau = 0, L = len(d); for (int k = 0; k < 72; k++) { f32 u = (k + .5f) / 72, f = powf(u, 1.3f); V p = a + d * f; f32 r = hypotf(p.x, p.y); if (r > 1.25f * P.rd || r < .004f) continue; Shape S = shape(P, r, atan2f(p.y, p.x)); f32 z = (p.z - S.z0) / S.H; tau += L * 1.3f * powf(u, .3f) / 72 * 2 * P.tau / (2.5066f * S.H) * expf(-.5f * z * z) * (1 - smooth(.86f, 1.14f, r / P.rd)); } s += expf(-min(tau, 50.f)); } out[i] = s / ns; }
}
extern "C" void turb_at(const Sys *P, const Maps *m, int n, const f32 *q, double t, int lev, f32 *out) {
#pragma omp parallel for
    for (int i = 0; i < n; i++) { Eddy e = eddies(*P, *m, q[2 * i], q[2 * i + 1], t, lev); out[2 * i] = e.d; out[2 * i + 1] = e.s; }
}
