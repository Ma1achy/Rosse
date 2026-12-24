// One bed of sand, one geometry, seen by light (path traced) or by an electron beam (secondary electrons).
// Every grain is a function of its cell and the seed. Nothing is stored but a list of the grains near the view.
#include "z.h"
#include "grain.h"
static bool isLight = true;
static V sunDir, sunCol; static D sunCos;
static V sky(V d) { D t = clamp(d.z, -.2, 1); V c = mix(V(.95, .92, .9), V(.30, .48, .85), std::pow(clamp(t, 0, 1), .45)); if (t < 0) c = V(.22, .19, .15); D s = std::max(0., dot(d, sunDir)); return c * .55 + V(1, .75, .5) * (.9 * std::pow(s, 24)); }
static D fres(D c, D n) { D s2 = (1 - c * c) / (n * n); if (s2 >= 1) return 1; D ct = std::sqrt(1 - s2), a = (c - n * ct) / (c + n * ct), b = (n * c - ct) / (n * c + ct); return .5 * (a * a + b * b); }
static V rough(V n, D s, Rng &r) { if (s <= 0) return n; V t, b; basis(n, t, b); D u = r(), a = 2 * M_PI * r(), m = s * std::sqrt(-std::log(u)); return unit(n + t * (m * std::cos(a)) + b * (m * std::sin(a))); }
static V path(V o, V d, D px, D spread, Rng &r) {
  V L(0), T(1); bool in = false; int g = -2; Hit h;
  for (int k = 0; k < 40; k++) {
    V p, n; D t; int gi;
    if (in) { D a, b; V na, nb; if (!cut(grains[g], o, d, a, b, na, nb)) b = 0; t = std::max(b, 0.); gi = g; const Grain &G = grains[g]; if (G.milk > 0) { D s = -std::log(r()) / G.milk; if (s < t) { T = T * exp3(G.ab * -s); o = o + d * s; d = ball(r(), r()); D q = std::max(T.x, std::max(T.y, T.z)); if (k > 5) { if (r() > q) break; T = T / q; } continue; } } T = T * exp3(G.ab * -t); p = o + d * t; n = -plain(G, local(G, p)); }
    else { bool ok = trace(o, d, h, px, spread, 1e18, k ? g : -2); if (!ok) { if (dot(d, sunDir) > sunCos) L = L + T * sunCol; L = L + T * sky(d); break; } t = h.t; gi = h.g; p = o + d * t; n = k ? plain(grains[gi], local(grains[gi], p)) : normal(gi, p, px + spread * t); }
    const Grain &G = grains[gi]; if (dot(n, d) > -1e-3) n = unit(n - d * (dot(n, d) + .02)); D rs = k ? G.rough + .05 : G.rough; V m = rough(n, rs, r); if (dot(m, d) > -1e-3) m = n; D c = -dot(m, d);
    if (G.clear) {
      D F = in ? fres(c, 1 / G.n) : fres(c, G.n);
      if (r() < F) { d = d + m * (2 * c); if (dot(d, n) < 0) d = d - n * (2 * dot(d, n)); }
      else { D e = in ? G.n : 1 / G.n, q = 1 - e * e * (1 - c * c); if (q < 0) q = 0; d = unit(d * e + m * (e * c - std::sqrt(q))); if (dot(d, n) > 0) d = d - n * (2 * dot(d, n) + .01); in = !in; }
      T = T * G.stain; g = gi; o = p;
    } else {
      D F = fres(c, 1.6); if (r() < F) d = d + m * (2 * c); else { V t1, b; basis(n, t1, b); D u = r(), a = 2 * M_PI * r(), q = std::sqrt(u); d = t1 * (q * std::cos(a)) + b * (q * std::sin(a)) + n * std::sqrt(1 - u); T = T * G.ab; }
      if (dot(d, n) < 0) d = d - n * (2 * dot(d, n)); o = p; g = gi;
    }
    d = unit(d); if (k > 5) { D q = std::min(.97, std::max(T.x, std::max(T.y, T.z))); if (r() > q) break; T = T / q; }
  }
  return V(std::min(L.x, 6.), std::min(L.y, 6.), std::min(L.z, 6.));
}
// light the detector would get from one place: tilt (longer path inside the escape layer), thin edges, side of the detector, electrons caught again in hollows
static D sem(V p, V n, int g, V view, V det, D px, uint32_t seed) {
  D c = clamp(-dot(n, view), .08, 1), tilt = std::min(1 / c, 3.2) - 1, side = .5 + .5 * dot(n, det); Rng r{seed}; int N = 10; D open = 0; if (px < .4) { for (int i = 0; i < N; i++) { V d = ball((i + r()) / N, r()); if (dot(d, n) < 0) d = -d; D s = px * std::pow(40., (i + r()) / N) * 1.5, f = solid(grains[g], p + d * s, std::max(px, s * .3)); open += clamp(.5 + .75 * f / s, 0, 1); } }
  else for (int i = 0; i < N; i++) { V d = ball((i + r()) / N, r()); if (dot(d, n) < 0) d = -d; Hit h; D reach = 60 * px; if (!trace(p + n * (px * .6), d, h, px * 1.5, 0, reach)) open += 1; else open += .55 * h.t / reach; } open /= N;
  return grains[g].se * (.34 + .30 * tilt + .34 * side) * ((px < .4 ? .42 : .12) + (px < .4 ? .58 : .88) * std::pow(open, 1.25));
}
int main(int c, char **v) {
  // out w h field(um) mode(light|sem) spp tilt(deg) aperture(um) sun-height sun-side [origin of time]
  std::string out = v[1]; int W = atoi(v[2]), H = atoi(v[3]); D F = atof(v[4]); isLight = !strcmp(v[5], "light"); int spp = atoi(v[6]); D tilt = atof(v[7]) * M_PI / 180, ap = atof(v[8]); D sh = atof(v[9]) * M_PI / 180, sa = atof(v[10]) * M_PI / 180;
  bool film = c > 11;   // film: one line of sight at every size and a far eye, so that keys lie on one another
  begin(F); D far = smooth(std::log(2000.), std::log(60000.), std::log(F)); if (film) far = 0; V N = unit(axis * (1 - far) + V(-.30, -.52, .80) * far);                                   // the direction the summit faces
  V t, b; basis(N, t, b); V up = unit(V(0, 1, 0) - N * N.y), rt = cross(up, N);
  V back = unit(N * std::cos(tilt) - up * std::sin(tilt)); V cu = unit(up - back * dot(up, back)), cr = cross(cu, back); (void)rt;
  sh = mix(sh, .20, film ? smooth(std::log(2000.), std::log(60000.), std::log(F)) : far); sunDir = V(std::cos(sh) * std::cos(sa), std::cos(sh) * std::sin(sa), std::sin(sh)); { D R = F > 30000 ? 6 : 17; sunCos = std::cos(R * M_PI / 180); } sunCol = V(1, .84, .64) * (1.15 / (1 - sunCos));   // a low sun through thin cloud: wide enough to be found by chance 
  if (!strcmp(v[5], "height")) {   // height along the summit's axis, nm, for the probe; and the frame of the lattice, for the atoms
    const Grain &g = grains[target]; M X = crystal(g); D px = F / W; std::vector<float> im((size_t)W * H); rows(H, [&](int y) { for (int x = 0; x < W; x++) { V q = cr * ((x + .5 - W * .5) * px) + cu * ((H * .5 - y - .5) * px); D m = 0; for (int i = 0; i < 14; i++) m -= clamp(solid(g, q + N * m, px), -.3 * F, .3 * F); im[(size_t)y * W + x] = m * 1e3; } }); save(out, im, W, H, 1);
    printf("{\"right\":[%.17g,%.17g,%.17g],\"up\":[%.17g,%.17g,%.17g],\"axis\":[%.17g,%.17g,%.17g],\"centre_um\":[%.17g,%.17g,%.17g],\"a\":[%.17g,%.17g,%.17g],\"b\":[%.17g,%.17g,%.17g],\"c\":[%.17g,%.17g,%.17g],\"grain\":%d}\n", cr.x, cr.y, cr.z, cu.x, cu.y, cu.z, N.x, N.y, N.z, g.c.x, g.c.y, g.c.z, X.a.x, X.a.y, X.a.z, X.b.x, X.b.y, X.b.z, X.c.x, X.c.y, X.c.z, g.id); return 0; }
  D dist = F * (film ? 14 : 2.2), px = F / W; V eye = back * dist; std::vector<float> img((size_t)W * H * 3); V det = unit(cr * .75 + cu * .55 + back * .3);
  rows(H, [&](int y) { for (int x = 0; x < W; x++) { V s(0); for (int k = 0; k < spp; k++) { Rng r{hash(x, y, k, 77)}; D X = (x + r() - W * .5) * px, Y = (H * .5 - y - r()) * px; V foc = cr * X + cu * Y;
      if (isLight) { D a = 2 * M_PI * r(), q = ap * std::sqrt(r()); V o = eye + cr * (q * std::cos(a)) + cu * (q * std::sin(a)); V d = unit(foc - o); s = s + path(o, d, 0, px / dist, r); }
      else { V o = foc + back * std::max(3 * F, 5000.), d = -back; Hit h; if (trace(o, d, h, px, 0)) { V p = o + d * h.t, n = normal(h.g, p, px); D q = sem(p, n, h.g, d, det, px, hash(x, y, k, 5)); s = s + V(q); } } }
    s = s / spp; float *o = &img[((size_t)y * W + x) * 3]; o[0] = s.x; o[1] = s.y; o[2] = s.z; } });
  save(out, img, W, H, 3);
}
