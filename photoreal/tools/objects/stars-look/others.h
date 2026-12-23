// Stars whose look is their gas: giants, hot winds, Wolf-Rayet stars, dusty shells, feeding pairs, eclipse corona and ejections.
#pragma once
#include "corona.h"
#include "spots.h"
static f32 cell_flux(V n, f32 cell, u32 s, f32 t, f32 foot);      // more.h
struct Bb { const f32 *t; };                                   // log linear-sRGB of a black body, 256 steps in log T from 500 K to 200,000 K
static V bb(const f32 *t, f32 T) { f32 u = clamp((logf(max(501.f, T)) - 6.214608f) / 5.991465f * 255, 0, 254.99f); int i = (int)u; f32 f = u - i; const f32 *a = t + 3 * i; return {expf(mix(a[0], a[3], f)), expf(mix(a[1], a[4], f)), expf(mix(a[2], a[5], f))}; }
static inline f32 dilute(f32 r) { return .5f * (1 - sqrtf(max(1 - 1 / (r * r), 0.f))); }
static inline void add(V &I, V &tr, V dtau, V src) { V e = {expf(-dtau.x), expf(-dtau.y), expf(-dtau.z)}; I += tr * (v3(1, 1, 1) - e) * src; tr = tr * e; }

// ---- giants: the whole outer star is a volume --------------------------------------------------------------------------------
static inline V vv3(const f32 *a) { return {a[0], a[1], a[2]}; }
static inline bool sphere_hit(V o, V d, f32 R, f32 &t0, f32 &t1) { f32 b = dot(o, d); V c = o - d * b; f32 h2 = R * R - dot(c, c); if (h2 <= 0) return false; f32 s = sqrtf(h2); t0 = -b - s; t1 = -b + s; return t1 > 0; }
// Limb darkening I(mu)/I(1) = 1 - a (1 - mu^b) with a and b by temperature and colour: 0.6 in green for the Sun, deeper in blue and for cool stars, shallow and sharp at the edge for hot ones (fits remembered from the usual tables: PRIOR).
static V limb_law(f32 T, f32 mu, V c) { f32 x = clamp(5800 / T, .16f, 1.9f); V a = v3(.44f, .60f, .76f) * (x < 1 ? .30f + .70f * x : 1 + .16f * (x - 1)); a = v3(min(a.x, .93f), min(a.y, .94f), min(a.z, .96f)); f32 b = x > 1 ? .80f - .10f * (x - 1) : .55f + .25f * x; f32 m = powf(max(mu, 1e-4f), b); return c * v3(1 - a.x * (1 - m), 1 - a.y * (1 - m), 1 - a.z * (1 - m)); }
struct Giant { f32 T, H, cell, contrast, lump, env, rin, dust, life, t; u32 seed; f32 mol; };
// Flux pattern, after the published supergiant models: a few huge upwellings with broad soft dark lanes; smaller cells ride inside and fade
// into the lanes; lanes hold thin darker threads where the falling gas gathers. No outlines: every edge is warped and wide.
static f32 giant_flux(const Giant &G, V n, f32 foot) {
    f32 k = 1 / G.cell; f32 u = G.t / G.life; V w0 = noise3(n * (k * .9f) + v3(0, 0, u * .4f), G.seed + 1) * .22f + noise3(n * (k * 2.6f), G.seed + 2) * .10f;
    auto lay = [&](f32 f, u32 s, f32 wp, f32 &id) { V p = n * (k * f) + w0 * (.6f * f); V q = p + noise3(p * 1.7f, s) * wp; Cell c = cells(q * .8f, s + 9, u * f * .5f); id = c.id; return max(c.e, 0.f); };
    f32 ia, ib, ic; f32 ea = lay(1, G.seed, .16f, ia), eb = lay(2.9f, G.seed + 40, .20f, ib); f32 ec = foot < .10f * G.cell ? lay(7.5f, G.seed + 80, .22f, ic) : (ic = .5f, .3f);
    f32 A = 1 - expf(-sq(ea / .36f)), B = 1 - expf(-sq(eb / .36f)), D = 1 - expf(-sq(ec / .34f)); f32 thread = expf(-sq(ea / .050f)) ; f32 tur = fbm(n * (4.2f * k) + w0 * 3, G.seed + 4, 4, .58f), big = noise(n * (.5f * k) + v3(u * .2f, 0, 0), G.seed + 3);
    f32 up = (.22f + .78f * A) * (.62f + .75f * ia); f32 v = up * (.62f + .38f * B * (.55f + .9f * ib)) * (.86f + .20f * D * (.5f + ic)) - .05f * thread; return 1.7f * (v - .46f) + .30f * big + .10f * tur * (.4f + A);
}
static void giant_ray(const Giant &G, const f32 *tab, V o, V d, f32 jit, f32 pix, f32 *q) {
    V I = {0, 0, 0}, tr = {1, 1, 1}; f32 a0, a1; if (!sphere_hit(o, d, G.env, a0, a1)) { q[4] = 1; return; } a0 = max(a0, 0.f);
    V Jc = bb(tab, G.T); f32 s0, s1; f32 top = 1 + G.lump * 2.2f + 9 * G.H; bool in = sphere_hit(o, d, top, s0, s1); f32 stop = in ? s0 : a1;
    auto veil = [&](f32 from, f32 to) {   // lifted gas, molecules and new dust: scatters the star's light, reddens what is behind it
        int N = (int)(Q * 110); f32 b = -dot(o, d); V c = o + d * b; f32 h = max(len(c), .8f); f32 u0 = asinhf((from - b) / h), u1 = asinhf((to - b) / h);
        for (int i = 0; i < N; i++) { f32 u = mix(u0, u1, (i + jit) / N), t = b + h * sinhf(u), ds = h * coshf(u) * (u1 - u0) / N; V p = o + d * t; f32 r = len(p); if (r < 1.01f) continue; V n = p * (1 / r);
            f32 drift = G.t * .02f; V qn = n * 2.1f + noise3(n * 1.7f + v3(logf(r) * .8f, 0, 0), G.seed + 21) * .35f; f32 plume = smooth(-.3f, 1.7f, fbm(qn + n * (.35f * logf(r)), G.seed + 22, 4, .55f)); f32 arc = expf(.95f * fbm(v3(n.x * 3.2f, n.y * 3.2f, n.z * 3.2f) + n * (2.6f * logf(r) - drift) + noise3(p * .9f, G.seed + 23) * .3f, G.seed + 24, 5, .6f) - .4f);
            f32 shell1 = expf(-sq((r - 1.12f - .05f * noise(n * 1.9f, G.seed + 26)) / .10f)), shell2 = expf(-sq((r - 1.34f - .10f * noise(n * 1.5f, G.seed + 27)) / .13f)); f32 mol = G.mol * (.75f * shell1 + .42f * shell2 * (.35f + 1.2f * plume) + .20f * expf(-(r - 1) / .22f)) * (.55f + .75f * arc); f32 gas = .07f * powf(r, -2.4f) * arc * (.15f + 2.2f * plume * plume) * smooth(G.env, .55f * G.env, r); f32 du = G.dust * smooth(G.rin, G.rin * 1.35f, r) * powf(r / G.rin, -2.f) * sq(arc) * (.08f + 1.8f * plume * plume) * smooth(G.env, .5f * G.env, r) / G.rin;
            f32 W = dilute(max(r, 1.f)); f32 cs = -dot(n, d); f32 ph = .75f * (1 + cs * cs), hg = .55f + 1.1f * sq(sat(.5f - .5f * dot(n, d) * -1)); V ex = v3(.55f, 1.f, 1.45f) * (mol + du) + v3(1, 1, 1) * (.25f * gas); V em = Jc * (W * ph * .9f) * (gas + mol * .55f) + Jc * v3(.62f, .55f, .42f) * (W * hg * 1.6f * du);
            V dt = ex * ds; V sr = {em.x / max(ex.x, 1e-6f), em.y / max(ex.y, 1e-6f), em.z / max(ex.z, 1e-6f)}; add(I, tr, dt, sr); }
    };
    veil(a0, stop); f32 hit = 0;
    if (in) {
        f32 t = s0; for (int i = 0; i < 260 && t < s1; i++) { V p = o + d * t; f32 r = len(p); V n = p * (1 / r); if (r < 1 - 3 * G.lump - 6 * G.H) { hit = 1; break; }
            f32 R0 = 1 + G.lump * .9f * noise(n * (.75f / G.cell) + v3(0, G.t / G.life * .3f, 0), G.seed + 5); f32 clear = (r - R0 - .54f * G.lump) / G.H; if (clear > 5.5f) { t += max(.3f * (clear - 5.f), .3f) * G.H * (i == 0 ? jit + .05f : 1); continue; }      /* still transparent: no pattern needed */ f32 fl; if (MAPS) cubeA.read(n, &fl); else fl = giant_flux(G, p, t * pix); f32 R = R0 + G.lump * .45f * clamp(fl, -1, 1.2f); f32 x = (r - R) / G.H; f32 ds = G.H * clamp(.45f + .32f * max(x, 0.f), .3f, 3.f); ds *= (i == 0) ? jit + .05f : 1; ds /= .3f + .7f * Q; if (x > 9) { t += ds; continue; }
            f32 g = clamp(-dot(n, d) * ds / G.H, -4.f, 4.f); f32 tau = expf(-x) * (fabsf(g) > .02f ? (expf(g) - 1) / g : 1 + .5f * g); f32 dt = min(tau / G.H * ds, 6.f);      /* mean depth over the step, closed form */ f32 F = max(1 + G.contrast * fl, .10f); f32 T = G.T * powf(F * .75f * (min(tau, 4.f) + .60f), .25f); V sr = bb(tab, T); f32 low = smooth(3150, 2500, T); sr = sr * v3(1 - .15f * low, 1 - .35f * low, 1 - .55f * low);
            add(I, tr, v3(dt, dt, dt), sr); hit = 1 - tr.y; if (tr.y < .004f) break; t += ds; }
        if (tr.y > .004f && s1 < a1 && hit < .5f) veil(s1, a1);
    }
    q[0] = I.x; q[1] = I.y; q[2] = I.z; q[3] = hit; q[4] = tr.y;
}
// ---- Roche shapes: fast spinners and lobe-filling donors ------------------------------------------------------------------------
struct Roche { f32 o2, q, a, xc, lev, lim; };
static f32 rpot(const Roche &R, V p) { f32 v = 1 / max(len(p), 1e-5f) + .5f * R.o2 * (sq(p.x - R.xc) - sq(R.xc) + p.y * p.y); if (R.q > 0) v += R.q * (1 / max(len(p - v3(R.a, 0, 0)), 1e-5f) - 1 / R.a); return v; }
static V rgrad(const Roche &R, V p) { f32 r = max(len(p), 1e-5f); V g = p * (-1 / (r * r * r)) + v3(p.x - R.xc, p.y, 0) * R.o2; if (R.q > 0) { V d = p - v3(R.a, 0, 0); f32 l = max(len(d), 1e-5f); g = g - d * (R.q / (l * l * l)); } return g; }
static bool rhit(const Roche &R, V o, V d, f32 &t) {
    f32 a, b; if (!sphere_hit(o, d, R.lim * 1.02f, a, b)) return false; a = max(a, 0.f); const int N = 90; f32 pr = a; auto in = [&](f32 s) { V p = o + d * s; return len(p) < R.lim && (R.q <= 0 || p.x < R.lim) && rpot(R, p) > R.lev; };
    for (int i = 1; i <= N; i++) { f32 s = a + (b - a) * i / N; if (in(s)) { f32 lo = pr, hi = s; for (int k = 0; k < 18; k++) { f32 m = .5f * (lo + hi); if (in(m)) hi = m; else lo = m; } t = hi; return true; } pr = s; } return false;
}
// ---- hot winds ------------------------------------------------------------------------------------------------------------------
struct Wind { f32 T, tau_e, line, uv, clump, spiral, rmax, spin, t, beta, wr, disc; Roche R; f32 dark; u32 seed; };
static f32 wind_density(const Wind &W, V p, f32 r, f32 &shock) { if (W.clump <= 0) { shock = 0; return 1 / (r * r * max(powf(max(1 - .99f / r, .01f), W.beta), .03f)); }   // rho r^2 v / const, with spiral arms from spots on the surface and clumps that ride out and stretch
    V n = p * (1 / r); f32 v = max(powf(max(1 - .99f / r, .01f), W.beta), .03f); f32 lr = logf(r); f32 tr = (r - 1) + 2.2f * logf(max(r, 1.f));                       // travel time from the surface in crossing times
    f32 adv = tr - W.t; V m = rotz(n, W.spin * tr); f32 cir = 0, hole = 0;
    if (W.spiral > 0) { f32 wob = .10f * noise(n * 2 + v3(0, 0, adv * .4f), W.seed + 41); f32 az = atan2f(m.y, m.x) - W.spin * W.t, la = asinf(clamp(n.z, -1, 1)); for (int i = 0; i < 3; i++) { f32 a = az - 6.283f * (i / 3.f + .16f * rnd(i, 3, 7, W.seed)); a += wob; a -= 6.283f * roundf(a / 6.283f); f32 w = .17f + .035f * tr, l = expf(-sq((la - (rnd(i, 9, 7, W.seed) - .5f) * .5f) / .42f)) * (.6f + .7f * rnd(i, 5, 7, W.seed)); cir += (a > 0 ? expf(-sq(a / (.45f * w))) : expf(a / w)) * l; hole += expf(-sq((a - .30f - w) / .30f)) * l; } }      // three streams from bright patches on the star: a sharp leading edge where fast gas rams slow, a soft trailing one, thin gas ahead
    f32 R = logf(r); f32 c = 0, a = 1, sum = 0, f = 3.4f; V n1 = n + noise3(n * 2.6f + v3(0, 0, adv * .4f), W.seed + 30) * .11f, along = v3(.577f, .577f, .577f) * (2.0f * R - W.t * .5f); for (int o = 0; o < 4; o++) { c += a * noise((n1 + along) * f + v3(11.3f * o, 0, 0), W.seed + 11 + o); sum += a * a; a *= .78f; f *= 2.1f; } c /= sqrtf(sum);
    shock = smooth(.9f, 2.0f, c) * smooth(1.2f, 1.7f, r); f32 grow = smooth(1.03f, 1.8f, r); f32 k = W.clump * grow; f32 cl = expf(k * c - .5f * sq(k)); return cl * (1 + W.spiral * cir) * (1 - .55f * min(hole, 1.f) * (W.spiral > 0)) / (r * r * v);
}
static void wind_ray(const Wind &W, const f32 *tab, V o, V d, f32 jit, f32 *q) {
    f32 ts = 1e9; V I = {0, 0, 0}; V st = {0, 0, 0}; bool on = false;
    if (W.R.o2 > 0) on = rhit(W.R, o, d, ts); else { f32 a, b; on = sphere_hit(o, d, 1, a, b) && a > 0; ts = a; }
    V Jc = bb(tab, W.T);
    if (on) { V p = o + d * ts, n; f32 T = W.T; if (W.R.o2 > 0) { V g = rgrad(W.R, p); f32 gm = len(g); n = g * (-1 / gm); T *= powf(gm / W.dark, .25f - .333f * (1 - 1.02f / W.R.lim));      /* the exponent falls with flattening (Espinosa Lara and Rieutord 2011, from memory) */
        } else n = unit(p); f32 mu = sat(-dot(n, d)); V u = unit(p); f32 wave = 0; { f32 az = atan2f(u.y, u.x), sl = sqrtf(max(1 - u.z * u.z, 0.f)); wave = .022f * powf(sl, 6) * sinf(7 * az + W.seed) + .014f * powf(sl, 3) * u.z * 2.6f * sinf(4 * az + 1.3f) ; } T *= 1 + wave * (W.disc > 0) + .008f * fbm(u * 9, W.seed + 71, 5, .7f) + .010f * noise(u * 2.3f, W.seed + 72);      /* pulsation waves of a B star, faint patches from the thin iron convection zone */ st = limb_law(T, mu, bb(tab, T)); }
    if (W.disc > 0) {   // gas thrown off the equator: thin and flat, so its column has a closed form and one sample does. Keplerian shear, a one-armed wave, fine rings
        f32 tr = 1; q[5] = on ? 0 : 1; if (fabsf(d.z) > 1e-3f) { f32 t = -o.z / d.z; if (t > 0 && (!on || t < ts)) { V p = o + d * t; f32 R = sqrtf(p.x * p.x + p.y * p.y), Re = W.R.lim / 1.02f, x = R / Re; if (x > .97f && x < 7) { f32 az = atan2f(p.y, p.x), lr = logf(x), sp = az - W.t * powf(x, -1.5f); f32 arm = 1 + .62f * cosf(az - 2.2f * lr - .5f); f32 ringy = .55f * noise(v3(lr * 14, 3.1f, .4f), W.seed + 81) + .40f * noise(v3(lr * 37, 1.1f, 2.4f), W.seed + 82) + .45f * fbm(v3(cosf(sp) * 1.6f, sinf(sp) * 1.6f, lr * 7), W.seed + 83, 4, .62f);
                f32 dn = powf(x, -2.5f) * arm * expf(.55f * ringy) * smooth(.98f, 1.06f, x) * smooth(6.8f, 2.4f, x); f32 sl = max(fabsf(d.z), .06f); f32 tau = W.disc * .04f * dn / sl; f32 a = 1 - expf(-tau); V s = bb(tab, .60f * W.T) * (.34f * powf(x, -.75f)); I += s * a; tr = 1 - a; q[3] = W.disc * .05f * dn * dn / sl / (1 + 2 * tau) * expf(-.35f * tau) * powf(x, .5f); } } }
        I += st * tr; q[0] = I.x; q[1] = I.y; q[2] = I.z; q[5] *= tr; return; }
    f32 a0, a1; if (PART != 2 && sphere_hit(o, d, W.rmax, a0, a1)) { a0 = max(a0, 0.f); f32 e = on ? ts : a1; f32 b = -dot(o, d); f32 h = max(len(o + d * b), .35f); f32 u0 = asinhf((a0 - b) / h), u1 = asinhf((e - b) / h); int N = (int)(Q * (W.wr > 0 ? 170 : 120)); f32 tr = 1; f32 ha = 0, uv = 0;
        for (int i = 0; i < N; i++) { f32 u = mix(u0, u1, (i + jit) / N), t = b + h * sinhf(u), ds = h * coshf(u) * (u1 - u0) / N; V p = o + d * t; f32 r = len(p), sh; if (W.R.o2 > 0) { f32 z2 = sq(p.z / r), rq = W.R.lim / 1.02f; r *= sqrtf((1 - z2) / (rq * rq) + z2 * W.R.lev * W.R.lev); } r = max(r, 1.004f); f32 rho = wind_density(W, p, r, sh); f32 edge = smooth(W.rmax, .45f * W.rmax, r); rho *= edge;
            f32 dt = rho * W.tau_e * ds; f32 Wd = dilute(r); f32 cs = dot(p, d) / r; f32 ph = .75f * (1 + cs * cs);
            if (W.wr > 0) { V s = Jc * min(1.f, Wd * ph * 1.2f + .75f * W.tau_e / (3 * r * r * r)); f32 x = expf(-dt); I += s * (tr * (1 - x)); ha += tr * W.line * rho * rho * ds * (1 + 2 * sh); uv += tr * W.uv * rho * rho * smooth(1.3f, 3.5f, r) * ds; tr *= x; if (tr < .002f) break; }
            else { I += Jc * (tr * dt * Wd * ph); ha += tr * W.line * rho * rho * ds; uv += tr * W.uv * rho * Wd * ds; tr *= expf(-dt); }
        }
        if (PART != 1) I += st * tr; q[3] = ha; q[4] = uv; q[5] = PART == 1 ? tr : tr * (on ? 0 : 1);
    } else { I = st; q[5] = on ? 0 : 1; }
    q[0] = I.x; q[1] = I.y; q[2] = I.z;
}
// ---- dusty shells of a cool giant: arcs from pulses, a spiral from a companion, radial tails, lit from inside --------------------------
struct Shell { f32 T, rin, rout, tau, pitch, t, bipolar; u32 seed; };
static f32 shell_density(const Shell &G, V p, f32 r, int oct = 6) {
    V n = p * (1 / r); f32 sum = 0; V w = noise3(n * 2.3f, G.seed + 1); f32 fine = noise(n * 6, G.seed + 3);
    // every puff is its own sphere: a slightly different centre, a cap 40 to 200 degrees wide, thickness a tenth of the usual spacing (IRC +10216: arcs 1.6 arcsec thick, 5 to 20 apart)
    int k0 = (int)floorf((r - G.t) / G.pitch); for (int i = k0 - 1; i <= k0 + 2; i++) { u32 h = hash(i, 5, 9, G.seed); if (h01(h) < .12f) continue; f32 R = (i + .75f * (h01(h * 0x2c1b3c6du) - .5f)) * G.pitch + G.t; if (R < G.rin * .8f) continue; u32 h2 = h * 0x9e3779b1u ^ (h >> 13); V c = unit(v3(h01(h2) - .5f, h01(h2 * 0x8da6b343u) - .5f, h01(h2 * 0xd8163841u) - .5f)); f32 r0 = len(p - c * (.05f * R)), x0 = (r0 - R) / (.075f * G.pitch + .008f * R); if (x0 > 3.2f || x0 < -5.5f) continue; f32 rr = r0 * (1 + .010f * w.x + .006f * fine), x = (rr - R) / (.075f * G.pitch + .008f * R);
        f32 cap = smooth(-.75f, .35f, dot(n, c) + .22f * noise(n * 3.1f + v3(i * 3.7f, 0, 0), G.seed + 4) + .5f * (h01(h2 * 0x1b873593u) - .5f)); sum += (x > 0 ? expf(-sq(x * 1.8f)) : expf(x * 1.5f)) * cap * (.35f + 1.3f * sq(h01(h2 * 0x5bd1e995u))); }
    f32 lr = logf(r / G.rin); f32 clump = expf(.85f * fbm(n * 7.5f + v3(.577f, .577f, .577f) * (lr * 6.f), G.seed + 5, oct, .66f) - .35f); f32 bi = 1 - G.bipolar * smooth(.62f, .95f, fabsf(n.z + .1f * w.z)) * .8f;
    return (.055f + 5.f * sum) * clump * bi * smooth(G.rin * .9f, G.rin * 1.25f, r) * G.rin / (r * r);
}
static void shell_ray(const Shell &G, const f32 *tab, V o, V d, f32 jit, f32 *q) {
    f32 s0, s1, a0, a1; bool on = sphere_hit(o, d, 1, s0, s1) && s0 > 0; V I = {0, 0, 0}, tr = {1, 1, 1}; if (PART == 2 && !on) return; if (!sphere_hit(o, d, G.rout, a0, a1)) return; a0 = max(a0, 0.f); f32 e = on ? s0 : a1, b = -dot(o, d), h = max(len(o + d * b), .5f * G.rin); f32 u0 = asinhf((a0 - b) / h), u1 = asinhf((e - b) / h); V Js = bb(tab, G.T); const V k = v3(.72f, 1.f, 1.42f); int N = PART == 2 ? 0 : (int)(Q * 150);
    for (int i = 0; i < N; i++) { f32 u = mix(u0, u1, (i + jit) / N), t = b + h * sinhf(u), ds = h * coshf(u) * (u1 - u0) / N; V p = o + d * t; f32 r = len(p); if (r < G.rin * .9f) continue; f32 dn = shell_density(G, p, r) * G.tau * smooth(G.rout, .55f * G.rout, r); V n = p * (1 / r);
        f32 sh = 0; const int J = TILE ? 1 : 3; for (int j = 0; j < J; j++) { f32 x = G.rin * powf(r / G.rin, (j + .5f) / J); sh += shell_density(G, n * x, x, 2) * x * logf(max(r / G.rin, 1.f)) / J; } sh *= G.tau; f32 cs = dot(n, d), g = .45f; f32 hg = (1 - g * g) / powf(1 + g * g - 2 * g * cs, 1.5f); V lit = Js * v3(expf(-k.x * sh), expf(-k.y * sh), expf(-k.z * sh)) * (dilute(max(r, 1.f)) * hg * .62f); f32 td = max(G.T * powf(.5f / r, .4f), 501.f); V th = bb(tab, td) * .4f; V amb = Js * v3(.55f, .72f, 1.f) * 5.5e-5f; add(I, tr, k * (dn * ds), lit + th + amb); }
    if (on && PART != 1) { V n = unit(o + d * s0); f32 mu = sat(-dot(n, d)); Giant g = {G.T, .01f, .5f, .5f, 0, 1, 1, 0, 1, 0, G.seed + 50, 0}; f32 fl = giant_flux(g, n, .01f); I += tr * limb_law(G.T, mu, bb(tab, G.T * powf(max(1 + .4f * fl, .2f), .25f))); } q[0] = I.x; q[1] = I.y; q[2] = I.z; q[3] = PART == 1 ? tr.y : on ? 0 : tr.y;
}
// ---- a feeding pair ---------------------------------------------------------------------------------------------------------------
struct Pair2 { Roche R; f32 T1, g1, T2, r2, rd, Hd, taud, mdot, t, alb; int ns; const f32 *path; u32 seed; const SpotMap *spots; };     // donor at the origin, gainer at (1,0,0); path: x y s speed
static f32 path_near(const Pair2 &P, V p, f32 &s, f32 &side) { f32 best = 1e9; s = 0; side = 0; f32 pre = 0; for (int i = 0; i + 1 < P.ns; i++) { const f32 *a = P.path + 4 * i, *b = a + 4; f32 ex = b[0] - a[0], ey = b[1] - a[1], l2 = ex * ex + ey * ey, u = clamp(((p.x - a[0]) * ex + (p.y - a[1]) * ey) / l2, 0.f, 1.f); f32 dx = p.x - a[0] - u * ex, dy = p.y - a[1] - u * ey, d2 = dx * dx + dy * dy; if (d2 < best) { best = d2; s = mix(a[2], b[2], u); side = (dx * -ey + dy * ex) / sqrtf(l2); } } (void)pre; return sqrtf(best); }
// Noise carried by the disc's own shear, no winding up: two hashed lifetimes cross-faded.
static f32 disc_noise(const Pair2 &P, V x, f32 r, f32 f, int oct) { f32 w = 5.2f * powf(r / .15f, -1.5f); f32 o = 0; for (int m = 0; m < 2; m++) { f32 life = 1.1f, u = P.t / life + .5f * m, k = floorf(u); u -= k; f32 wt = sinf(PI * u); if (wt < .01f) continue; V y = rotz(x, -w * (u + .30f) * life); o += wt * fbm(v3(y.x, y.y, y.z * 1.6f) * f, P.seed + 200 + (u32)((int)k * 31 + m), oct, .60f); } return o; }
static void pair_gas(const Pair2 &P, V p, f32 &den, f32 &T, f32 &haze, f32 &lift) {
    den = 0; T = 0; haze = 0; lift = 0; f32 tot = 0, Ts = 0; V x = p - v3(1, 0, 0); f32 R = sqrtf(x.x * x.x + x.y * x.y), r = len(x);
    f32 imp_s = P.path[4 * (P.ns - 1) + 2]; const f32 *en = P.path + 4 * (P.ns - 1); V hit = v3(en[0], en[1], 0);
    if (R > P.r2 * .9f && R < P.rd * 1.35f && fabsf(p.z) < .22f) {
        f32 az = atan2f(x.y, x.x), azh = atan2f(hit.y, hit.x - 1); f32 da = az - azh; da -= 6.283185f * floorf(da / 6.283185f);                                 // angle since the splash, in the flow's direction
        f32 bulge = expf(-da / 1.1f) * smooth(P.rd * .45f, P.rd * .95f, R); f32 tb = disc_noise(P, x, R, 17, 5), tl = disc_noise(P, x, R, 7, 2); f32 sp = cosf(2 * (az - 2.3f * logf(R / P.rd) - .7f) ) ; f32 shock = powf(sat(.5f + .5f * sp), 5) * smooth(P.rd * .25f, P.rd * .6f, R);
        f32 H = P.Hd * powf(R / P.rd, 1.18f) * P.rd * (1 + .75f * bulge + .22f * shock + .20f * tl); f32 edge = smooth(P.rd * (1.14f + .05f * tl + .10f * bulge), P.rd * (.72f + .03f * tl), R) * smooth(P.r2 * .95f, P.r2 * 1.10f, R); f32 zz = p.z / H;
        f32 dd = edge * expf(-.5f * zz * zz * (1 + .15f * zz * zz)) * powf(P.rd / R, .6f) * (1 + 1.3f * shock) * expf(.75f * tb - .25f); f32 dT = P.T2 * .43f * powf(P.r2 / R, .55f) * (1 + .26f * shock + .30f * bulge * expf(-da / .5f)) * (1 + .06f * tb); dT = max(dT, 3900.f); f32 bl = expf(-(R - P.r2) / (.10f * P.r2)); dT = mix(dT, 1.05f * P.T2, bl);
        dT *= 1 + .10f * smooth(.6f, 2.2f, fabsf(zz)); tot += dd * P.taud; Ts += dd * P.taud * dT; haze += .06f * edge * expf(-fabsf(p.z) / (3.2f * H)) * expf(.8f * tb);
    }
    if (p.x > .3f && p.x < 1.5f && fabsf(p.z) < .2f) { f32 s, side; f32 ds = path_near(P, p, s, side); f32 u = s / imp_s; if (ds < .16f) {
        f32 fl = s - P.t * .9f; f32 cy = side, tn = fbm(v3(fl * 16, cy * 42, p.z * 42), P.seed + 301, 5, .62f), tb = noise(v3(fl * 7, .5f, .5f), P.seed + 302), tm = noise(v3(fl * 20, cy * 30, p.z * 30), P.seed + 304); f32 wv = .010f * u * noise(v3(fl * 9, 3.5f, .5f), P.seed + 303); f32 w = mix(.036f, .017f, smooth(0, .6f, u)) * max(1 + .30f * tb * u + .22f * tm, .3f); f32 rr = sqrtf(sq(cy - wv) + p.z * p.z * 1.2f) / w; f32 core = expf(-rr * rr * 1.4f), sheath = .0035f * expf(-rr * 1.0f);
        f32 dd = (core * expf(1.1f * tn - .5f) + sheath * expf(.8f * tn)) * mix(1.5f, .75f, u) * smooth(-.03f, .03f, s); f32 Tq = mix(P.T1 * 1.02f, 7600.f, smooth(.1f, .95f, u)) * (1 + .05f * tn); tot += dd * P.mdot; Ts += dd * P.mdot * Tq; haze += 6.f * sheath * expf(.6f * tn); } }
    { V y = p - hit; f32 l = len(y); if (l < .20f) { f32 tb = fbm(y * 26 + v3(-P.t * 6, 0, 0), P.seed + 401, 4, .5f); f32 az = expf(-sq(l / (.040f * max(1 + .15f * tb, .3f))) * 1.f); f32 spray = expf(-l / .024f) * expf(.9f * tb - .5f) * .05f; f32 dd = az * .9f * expf(.35f * tb) + spray; dd *= .22f; tot += dd * P.mdot; Ts += dd * P.mdot * (P.T2 * .50f + P.T2 * .24f * az); lift = az; } }
    { f32 RR = sqrtf(sq(p.x - .5f) + p.y * p.y); if (RR < 2.6f) { f32 az = atan2f(p.y, p.x - .75f); f32 arm = powf(sat(.5f + .5f * cosf(az - 2.4f * logf(max(RR, .2f)) + 2.2f)), 2.5f); V w = noise3(p * 2.1f + v3(0, 0, P.t * .1f), P.seed + 501) * .16f; f32 tb = fbm((p + w) * v3(3.4f, 3.4f, 5), P.seed + 502, 6, .62f); f32 H = .07f + .14f * RR; f32 h = expf(-.5f * sq(p.z / H)) * expf(-RR / .75f) * (.10f + arm) * expf(1.25f * tb - .75f) * smooth(2.6f, 1.6f, RR); haze += .055f * h; } }
    den = tot; T = tot > 1e-6f ? Ts / tot : 6000;
}
static void pair_ray(const Pair2 &P, const f32 *tab, V o, V d, f32 jit, f32 pix, f32 *q) {
    f32 t1 = 1e9, a, b; bool h1 = rhit(P.R, o, d, t1); V c2 = v3(1, 0, 0); f32 t2 = 1e9; bool h2 = sphere_hit(o - c2, d, P.r2, a, b) && a > 0; if (h2) t2 = a; f32 e = min(t1, t2); V st = {0, 0, 0}; V Lh = bb(tab, P.T2); f32 ha = 0;
    if (h1 && t1 < t2) { V p = o + d * t1; V g = rgrad(P.R, p); f32 gm = len(g); V n = g * (-1 / gm); f32 mu = sat(-dot(n, d)); V u = unit(p); f32 tb = 0; Cell c = cells(u * 26 + noise3(u * 14, P.seed + 1) * .3f, P.seed + 2, P.t * .3f); f32 gr = (1 - expf(-sq(max(c.e, 0.f) / .62f))) * (.55f + .8f * c.id) - .50f + .22f * noise(u * 41, P.seed + 4); tb = fbm(u * 7, P.seed + 3, 4, .6f);
        f32 F = powf(gm / P.g1, .32f) * (1 + .20f * gr + .07f * tb); if (P.spots) { Spot sp = spot_at(*P.spots, u, t1 * pix / max(len(p), .1f)); F *= sp.T4 * (1 + .05f * sp.plage); } V l = c2 - p; f32 dl = len(l); l = l * (1 / dl); f32 ci = dot(n, l);
        f32 shade = 1 - .85f * expf(-sq((p.z) / (.040f + .02f * noise(v3(p.y * 30, p.z * 30, P.t), P.seed + 7)))); f32 irr = P.alb * sq(sq(P.T2 / P.T1)) * sq(P.r2 / dl) * smooth(-.06f, .5f, ci) * max(ci + .06f, 0.f) * shade * (1 + .35f * tb + .30f * gr); f32 T = P.T1 * powf(max(F + irr, .05f), .25f); st = bb(tab, T) * (.30f + .70f * mu); ha = .10f * (1 + 6 * irr) * (1 + .5f * tb) * (1 + 2.5f * powf(1 - mu, 4)); }
    else if (h2) { V n = (o + d * t2 - c2) * (1 / P.r2); f32 mu = sat(-dot(n, d)); f32 bl = expf(-sq(n.z / .16f)); st = bb(tab, P.T2 * (1 + .16f * bl)) * ((.62f + .38f * mu) / .87f); }
    V I = {0, 0, 0}, tr = {1, 1, 1}; f32 hz = 0; f32 a0, a1; if (sphere_hit(o - v3(.55f, 0, 0), d, 2.4f, a0, a1)) { a0 = max(a0, 0.f); a1 = min(a1, e); f32 t = a0; int g = 0;
        while (t < a1 && g++ < 700) { V p = o + d * t; f32 z = fabsf(p.z); V x = p - c2; f32 R = sqrtf(x.x * x.x + x.y * x.y); f32 far = max(z - .10f, 0.f) + max(R - .75f, 0.f) * .6f; f32 ds = clamp(.0042f + .20f * far, .0042f, .09f); if (R < P.rd * 1.3f && z < .05f) ds = .0032f; ds /= Q; ds = min(ds, a1 - t + 1e-5f); p = o + d * (t + jit * ds); f32 dn, T, h, lf; pair_gas(P, p, dn, T, h, lf);
            if (dn + h > 1e-5f) { x = p - c2; f32 r = max(len(x), P.r2); V n = x * (1 / r); f32 ang = fabsf(x.z) / r; f32 sh = expf(-6.f * expf(-sq(ang / .11f)) * smooth(P.r2, P.r2 * 2.5f, r)); f32 W = .25f * sq(P.r2 / r); f32 cs = dot(n, d), hg = (1 - .16f) / powf(1.16f - .8f * cs, 1.5f); V lit = Lh * (W * sh * (.45f + .55f * hg)); V s = bb(tab, T) + lit * .12f; f32 kt = dn * 1.f + h * .12f; V dt = v3(kt, kt, kt) * ds; f32 hf = dn / (dn + h * .12f + 1e-9f); add(I, tr, dt, s * hf + lit * (1 - hf) * 2.2f); hz += tr.y * (h * (1.0f + 5 * W * 30 * sh) + dn * .012f * smooth(6500, 9500, T)) * ds; }
            t += ds; if (tr.y < .004f) break; } }
    I += tr * st; hz += tr.y * ha * .02f; q[0] = I.x; q[1] = I.y; q[2] = I.z; q[3] = hz; q[4] = (h1 || h2) ? 0 : tr.y;
}
// ---- electron-scattered corona, streamers, and a mass ejection as a twisted rope --------------------------------------------------------
struct Rope { int n; const f32 *p; f32 twist, mass, front, core; u32 seed; f32 dir[3]; };      // path rows: x y z s radius nx ny nz (normal points away from the star's side of the loop)
// What the march carries of an ejection: a smooth shock, the thin folded front behind it, and the hole it has swept in the corona. The front is the
// level set f = 1 of one closed-form bubble (a teardrop on the direction k, dented by the uneven wind ahead). The layers are far thinner than a march step, so
// each is integrated in closed form along the step (a Gaussian in f, f linear over the step): no aliasing, and no facets, because nothing is a polyline.
struct Front { f32 k[3], a[3]; f32 nose, wa, wb, mass, shock; u32 seed; };
struct FrontAt { f32 f, sh; V u; };
static FrontAt front_at(const Front &F, V p) {
    V k = vv3(F.k), a = vv3(F.a), b = cross(k, a); f32 R = .5f * (F.nose - .9f), x = (dot(p, k) - .9f) / R - 1, y = dot(p, a), z = dot(p, b); f32 slim = .30f + .70f * smooth(-1.05f, .25f, x);      // narrow at the feet
    V q = v3(x, y / (F.wa * slim), z / (F.wb * slim)); f32 l = len(q); V u = q * (1 / max(l, 1e-4f)); if (l > 1.6f) return {l / 1.1f, l / F.shock, u}; f32 d = .085f * noise(u * 1.25f, F.seed + 1) + .040f * noise(u * 2.9f, F.seed + 2) + .013f * noise(u * 7.f + noise3(u * 3, F.seed + 4) * .3f, F.seed + 3);
    return {l / (1 + d), l / (F.shock * (1 + .45f * .085f * noise(u * 1.25f, F.seed + 1))), u};
}
static inline f32 slab(f32 f0, f32 f1, f32 c, f32 w) { f32 a = (f0 - c) / w, b = (f1 - c) / w; if (fabsf(b - a) < .02f) return expf(-sq(.5f * (a + b))); if ((a > 4 && b > 4) || (a < -4 && b < -4)) return 0; return .8862269f * (erff(b) - erff(a)) / (b - a); }      // mean of the Gaussian over the step
// Mean density over the step between two points, and how much of the old corona is left there.
static f32 front_mean(const Front &F, const FrontAt &A, const FrontAt &B, f32 r) {
    V u = unit(A.u + B.u); f32 fm = .5f * (A.f + B.f), sm = .5f * (A.sh + B.sh); if (sm > 1.03f || fm < .60f || r < 1.05f) return 0; f32 ahead = smooth(-1.f, .55f, u.x + .25f * noise(u * 1.1f, F.seed + 5)); f32 o = 0;
    V w = u + noise3(u * 2.2f, F.seed + 6) * .10f; f32 lum = expf(.75f * noise(w * 1.7f, F.seed + 7) + .55f * noise(w * 4.3f, F.seed + 8) + .30f * noise(w * 11, F.seed + 9) - .5f);
    f32 g1 = -.050f - .040f * noise(w * 2.3f, F.seed + 10), g2 = -.13f - .06f * noise(w * 1.9f, F.seed + 11);
    o += 1.00f * lum * slab(A.f, B.f, 1, .016f); o += .60f * expf(.9f * noise(w * 3.1f, F.seed + 12) - .4f) * slab(A.f, B.f, 1 + g1, .012f); o += .30f * expf(.9f * noise(w * 2.6f, F.seed + 13) - .4f) * slab(A.f, B.f, 1 + g2, .022f);
    o += .16f * lum * slab(A.f, B.f, .95f, .075f);                                                                  // gas piled up behind the front
    f32 in = smooth(1.012f, .985f, sm), out = smooth(.97f, 1.02f, fm); o += .055f * in * out * (1 + 1.4f * smooth(.86f, 1.f, sm));      // shocked wind between shock and front: smooth, sharp outside
    return o * ahead * F.mass / (r * r);
}
// Radial field on the source surface, on a latitude-longitude map made once per time step: zero along the streamer belt.
static std::vector<f32> beltmap;
static void bake_belt(const Star &S) { beltmap.assign(128 * 256, 0);
#pragma omp parallel for
    for (int i = 0; i < 128; i++) for (int j = 0; j < 256; j++) { f32 la = (i / 127.f - .5f) * PI, lo = j / 256.f * 2 * PI; V n = v3(cosf(la) * cosf(lo), cosf(la) * sinf(lo), sinf(la)); beltmap[i * 256 + j] = dot(Bfield(S, n * (S.rss * .98f)), n); } }
static f32 belt_at(V, V n) { f32 u = (atan2f(n.y, n.x) / (2 * PI) + 1) * 256, v = clamp((asinf(clamp(n.z, -1, 1)) / PI + .5f) * 127, 0, 126.99f); int j = (int)u, i = (int)v; f32 a = u - j, b = v - i; auto g = [&](int y, int x) { return beltmap[y * 256 + (x & 255)]; }; return mix(mix(g(i, j), g(i, j + 1), a), mix(g(i + 1, j), g(i + 1, j + 1), a), b); }
// Streamers are folds of one warped sheet seen on edge: a few broad ones, narrow rays inside some of them, and long gaps. Width and strength change from place to place.
static f32 streamer(const Star &S, V n) {
    V q = n + noise3(n * 2.4f, S.seed + 605) * .10f; f32 big = noise(q * 2.6f, S.seed + 606), mid = noise(q * 7.5f, S.seed + 607), gate = smooth(-.1f, 1.3f, noise(q * 3.1f, S.seed + 608)), gate2 = smooth(.2f, 1.5f, noise(q * 5.3f, S.seed + 609));
    return expf(1.15f * big + .75f * mid * (.35f + .65f * gate) + .75f * gate * noise(q * 21, S.seed + 610) + .8f * gate2 * noise(q * 48, S.seed + 611) - 1.0f);
}
static f32 strands_at(const Star &S, V f) { f32 gt = smooth(-.2f, 1.4f, noise(f * 4.7f, S.seed + 601)); return .75f * noise(f * 7.5f, S.seed + 603) + gt * (.75f * noise(f * 21, S.seed + 602) + .45f * noise(f * 60, S.seed + 604)) + .25f * noise(f * 34, S.seed + 612); }
static void corona_ray(const Star &S, V o, V d, f32 jit, f32 rmax, f32 rms, int nr, const Front *R, f32 *q) {
    f32 s0, s1, a0, a1; if (!sphere_hit(o, d, rmax, a0, a1)) return; bool on = sphere_hit(o, d, 1, s0, s1) && s0 > 0; q[1] = on; a0 = max(a0, 0.f); f32 e = on ? s0 : a1, b = -dot(o, d), h = max(len(o + d * b), .6f); f32 u0 = asinhf((a0 - b) / h), u1 = asinhf((e - b) / h); int N = TILE && MAPS ? 130 : (int)(Q * (nr ? 200 : 150)); f32 I = 0, Ic = 0; FrontAt F0[4]; f32 tp = 0;
    for (int i = 0; i < N; i++) { f32 u = mix(u0, u1, (i + jit) / N), t = b + h * sinhf(u), ds = h * coshf(u) * (u1 - u0) / N; V p = o + d * t; f32 r = max(len(p), 1.001f); V p0 = p; f32 left = 1; f32 Fc = 0;
        for (int j = 0; j < nr; j++) { FrontAt A = front_at(R[j], p0); if (i) Fc += front_mean(R[j], F0[j], A, r) * (t - tp) / ds; F0[j] = A; left *= mix(.13f, 1.f, smooth(.93f, 1.03f, A.f)); 
            if (A.f > .9f && A.f < 2.2f) { V k = vv3(R[j].k); V lat = p0 - k * dot(p0, k); p = p - lat * (.24f * expf(-max(A.f - 1, 0.f) / .28f) * smooth(1.2f, 2.5f, r)); } }                          // streamers beside it are pushed aside
        tp = t; r = max(len(p), 1.001f); V n = p * (1 / r), at = r > S.rss * .985f ? n * (S.rss * .985f) : p; Hot H = loop_state(S, at); r = max(len(p0), 1.001f);
        f32 ne = 2.99e8f * powf(r, -16) + 1.55e8f * powf(r, -6) + .036e8f * powf(r, -1.5f); f32 mp[2] = {0, 0}; if (MAPS) cubeA.read(n, mp); V bn = n * (S.rss * .98f); f32 br = MAPS ? mp[1] : belt_at(bn, n) / rms; f32 belt = expf(-sq(br / (.10f + .26f * smooth(2.6f, 1.2f, r)))); V f = H.foot;
        f32 fine; if (MAPS) cubeB.read(f, &fine); else fine = strands_at(S, f);
        f32 w = .20f * expf(.8f * fine - .1f) + 2.3f * belt * (MAPS ? mp[0] : streamer(S, n)) * smooth(1.2f, 2.5f, r); if (!H.l.open) w += (.45f + 1.3f * smooth(.4f, 1.6f, H.l.L)) * smooth(4.4f, 1.5f, H.l.L) * expf(.8f * fine);      // both sides meet at the outermost closed line
        V n0 = p0 * (1 / r); f32 cs = dot(n0, d), bm = sqrtf(max(1 - 1 / (r * r), 0.f)); f32 k = 6.652e-25f * dilute(r) * ((1 - bm) + bm * .75f * (1 + cs * cs)) * ds * S.mm * 1e8f; I += ne * w * k * left; Ic += Fc * k; }
    q[0] = I; q[2] = Ic;
}

// ---- a plain star with spots, landing patches and a dusty disc ---------------------------------------------------------------------------
static f32 ball_flux(const Ball &B, V n, f32 foot, f32 mu) { f32 F = 1; if (B.cell > 0) F += B.rms * (cell_flux(n, B.cell, B.seed + 1, B.t / B.life, foot) + .30f * fbm(n * (.16f / B.cell), B.seed + 7, 3) + .38f * noise(n * 1.7f, B.seed + 8));      // right size, plus slow drift over the whole face
    if (B.spots) { Spot sp = spot_at(*B.spots, n, foot); F = mix(F, 1.f, sp.pen) * sp.T4 * (1 + .10f * sp.plage * (1.1f - mu)); } return F; }
static void ball_ray(const Ball &B, const f32 *tab, V o, V d, f32 jit, f32 pix, f32 *q) {
    f32 s0, s1; bool on = sphere_hit(o, d, 1, s0, s1) && s0 > 0; V I = {0, 0, 0}, tr = {1, 1, 1}; V Js = bb(tab, B.T);
    auto disc = [&]() { // a thin flared sheet: thermal glow of the hot inner rim, scattered starlight, clumps sheared by the turning
        if (B.rin <= 0 || fabsf(d.z) < 1e-4f) return; const int K = 5; for (int k = 0; k < K; k++) { f32 lay = (k + jit) / K * 2 - 1; if (d.z > 0) lay = lay; else lay = -lay; f32 t = -o.z / d.z; V a = o + d * t; f32 R = sqrtf(a.x * a.x + a.y * a.y); if (R > B.rout * 1.2f || R < B.rin * .6f) continue; f32 H = .035f * R * powf(R / B.rin, .2f); t = (lay * 1.6f * H - o.z) / d.z; if (t < 0 || (on && t > s0)) continue; a = o + d * t; R = sqrtf(a.x * a.x + a.y * a.y); f32 az = atan2f(a.y, a.x);
            f32 wind = az + 2.2f * logf(R / B.rin); V p = v3(cosf(wind) * 2.4f, sinf(wind) * 2.4f, 3.4f * logf(R)); f32 n = fbm(p * 1.8f, B.seed + 61, 5, .62f), n2 = fbm(v3(a.x, a.y, lay) * .55f, B.seed + 62, 4, .55f); f32 in = smooth(.94f, 1.05f, R / B.rin * (1 + .035f * n2)), out = smooth(B.rout, B.rout * .45f, R); f32 dn = in * out * expf(.55f * n + .30f * n2 - .2f) * powf(R / B.rin, -.7f) * expf(-sq(lay * 1.2f)); f32 tau = B.taudisc * dn / max(fabsf(d.z), .12f) / K;
            f32 rim = expf(-sq((R / B.rin - 1.0f) / .10f)); f32 Td = B.tdust * powf(B.rin / R, .55f) * (1 + .05f * n); V th = bb(tab, max(Td, 501.f)); f32 cs = (a.x * d.x + a.y * d.y) / R; f32 ph = .7f + .6f * sq(sat(.5f + .5f * cs)); V sc = Js * v3(1.f, .92f, .82f) * (.25f / (R * R) * (.10f + .55f * rim) * ph * 1.4f * (1 + .35f * n)); add(I, tr, v3(tau * .8f, tau, tau * 1.25f), th * .8f + sc); } };
    f32 td = fabsf(d.z) > 1e-4f ? -o.z / d.z : -1; bool front = td > 0 && (!on || td < s0); if (front || !on) disc();
    if (on) { V n = unit(o + d * s0); f32 mu = sat(-dot(n, d)), foot = s0 * pix; f32 F = 1, T = B.T; 
        if (MAPS) { cubeA.read(n, &F); T *= powf(max(F, .02f), .25f); } else { F = ball_flux(B, n, foot / max(mu, .25f), mu); T *= powf(max(F, .02f), .25f); }
        V c = limb_law(B.T, mu, bb(tab, T));
        for (int i = 0; i < B.nhot; i++) { const f32 *h = B.hot + 8 * i; V a = vv3(h); V df = n - a; f32 z = df.z * h[5]; f32 r2 = (sq(df.x) + sq(df.y) + z * z) / sq(h[3]); if (r2 > 9) continue; f32 tx = expf(.5f * fbm(n * 22, B.seed + 81, 4, .6f)); f32 g = expf(-r2) * tx; c += bb(tab, h[4]) * (g * h[6]); }
        I += tr * c; tr = v3(0, 0, 0); }
    q[0] = I.x; q[1] = I.y; q[2] = I.z; q[3] = on ? 1 : 0; q[4] = tr.y;
}
