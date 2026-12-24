// The bed: which grains there are, their form, and their skin down to the last nanometres. The atoms are those lattice sites for which solid() < 0 (see atoms.cpp).
#pragma once
#include "z.h"
static int SEED = 11; static const D CELL = 400;
struct Grain { V c; M R; D r; V ax; int id, kind; bool clear; D n, rough, milk, se; V ab, stain; int np; V pn[15]; D pd[15], round; int nd; V dc[5]; D dr[5]; V drib[5]; V lo, hi; };
struct Hit { D t; int g; };
static std::vector<Grain> grains; static std::vector<int> grid; static std::vector<std::pair<int, int>> cells; static V glo; static int gnx, gny, gnz; static D gs = 220; static V axis(0, 0, 1); static int target = -1; static V ORG;
static D bed(D x, D y) { D u = (x * .42 + y) / 27000 + .55 * noise(V(x / 42000, y / 30000, 0), 5) + .10 * noise(V(x / 9000, y / 9000, 1), 8); u -= std::floor(u); D w = u < .68 ? u / .68 : (1 - u) / .32; w = w * w * (3 - 2 * w); return 3000 * w * (.65 + .5 * noise(V(x / 36000, y / 40000, 3), 6)) + 420 * noise(V(x / 3400, y / 3400, 0), 7); }   // ripples of the wind, long back and steep front
struct Seed { V c; D w; bool on; };
static Seed at(int i, int j, int k) { Seed s; s.c = V(i + .5 + .9 * (u01(hash(SEED, i, j, k, 1)) - .5), j + .5 + .9 * (u01(hash(SEED, i, j, k, 2)) - .5), k + .5 + .9 * (u01(hash(SEED, i, j, k, 3)) - .5)) * CELL; s.w = std::exp(.32 * (u01(hash(SEED, i, j, k, 4)) + u01(hash(SEED, i, j, k, 5)) + u01(hash(SEED, i, j, k, 6)) - 1.5) * 2); s.on = s.c.z < bed(s.c.x, s.c.y); return s; }
// 0 quartz, 1 feldspar, 2 rock scrap, 3 shell, 4 dark heavy mineral, 5 garnet
static bool make(int i, int j, int k, Grain &g) {
  Seed s = at(i, j, k); if (!s.on) return false; D r = 1e9; for (int a = -2; a <= 2; a++) for (int b = -2; b <= 2; b++) for (int c = -2; c <= 2; c++) if (a || b || c) { Seed q = at(i + a, j + b, k + c); if (!q.on) continue; r = std::min(r, len(q.c - s.c) * s.w / (s.w + q.w)); }
  r = std::min(r * 1.12, 330.); if (r < 45) return false; int h = (int)hash(SEED, i, j, k, 9); g.id = h; g.c = s.c; g.r = r; g.R = turn(h);
  D e = u01(hash(h, 11)), f = u01(hash(h, 12)); g.ax = V(1.08, 1.0 - .16 * e, .94 - .24 * f);
  D m = u01(hash(h, 13)); g.kind = m < .80 ? 0 : m < .89 ? 1 : m < .935 ? 2 : m < .965 ? 3 : m < .99 ? 4 : 5;
  D q = u01(hash(h, 14)), w = u01(hash(h, 15)); g.clear = g.kind == 0 || g.kind == 5 || g.kind == 1 || g.kind == 3; g.n = 1.54; g.se = 1; g.stain = V(1); g.rough = .1 + .28 * w; g.milk = 0; g.ab = V(0);
  if (g.kind == 0) { g.milk = q < .5 ? .0006 : q < .8 ? .006 : .03; g.ab = V(.00002, .00005, .00012); D st = u01(hash(h, 16)); st = st * st * st; g.stain = V(1 - .012 * st, 1 - .09 * st, 1 - .24 * st); }
  if (g.kind == 1) { g.milk = .05; g.ab = q < .5 ? V(.0004, .0016, .0022) : V(.0005, .0007, .0011); g.stain = V(.99, .97, .94); }
  if (g.kind == 2) { g.ab = mix(V(.22, .20, .18), V(.36, .25, .18), q); g.se = 1.04; }
  if (g.kind == 3) { g.milk = .06; g.n = 1.6; g.ab = V(.0004, .0008, .0013); g.ax = V(1.15, 1.0, .32); g.se = 1.06; }
  if (g.kind == 4) { g.ab = V(.03, .028, .03); g.se = 1.22; g.rough = .15; } if (g.kind == 5) { g.n = 1.77; g.ab = V(.0012, .012, .009); g.se = 1.15; }
  g.np = 13; g.round = .10 + .26 * u01(hash(h, 17)); for (int a = 0; a < g.np; a++) { D z = 1 - 2 * (a + .5) / g.np, ph = a * 2.399963 + u01(hash(h, 20, a)); V n(std::sqrt(1 - z * z) * std::cos(ph), std::sqrt(1 - z * z) * std::sin(ph), z); n = unit(n + ball(u01(hash(h, 21, a)), u01(hash(h, 22, a))) * .55); g.pn[a] = n; g.pd[a] = .70 + .24 * u01(hash(h, 23, a)); }
  g.nd = (int)(u01(hash(h, 30)) * 5); for (int a = 0; a < g.nd; a++) { V n = ball(u01(hash(h, 31, a)), u01(hash(h, 32, a))); D R = .35 + .8 * u01(hash(h, 33, a)), dep = .03 + .10 * u01(hash(h, 34, a)); g.dr[a] = R; g.dc[a] = n * (.80 + R - dep); V o = ball(u01(hash(h, 35, a)), u01(hash(h, 36, a))); g.drib[a] = n * .8 + unit(o - n * dot(o, n)) * (R * .35); }
  return true;
}
static inline V local(const Grain &g, V p) { V q = g.R * (p - g.c); return V(q.x / g.ax.x, q.y / g.ax.y, q.z / g.ax.z) / g.r; }
// small things that sit in cells on the skin: V-shaped blows, etch pits, chips that stick. q in um in the grain's own axes; n is the way out there.
static D marks(V q, V n, D size, D share, D deep, int s, int form, D fp) {
  D vis = smooth(1, 3.5, size / fp); if (vis <= 0) return 0; V c(std::floor(q.x / size - .5), std::floor(q.y / size - .5), std::floor(q.z / size - .5)); D out = 0;   // no mark reaches past half a cell, so eight cells hold all that can touch q
  for (int a = 0; a <= 1; a++) for (int b = 0; b <= 1; b++) for (int d = 0; d <= 1; d++) { int i = (int)c.x + a, j = (int)c.y + b, k = (int)c.z + d; uint32_t h = hash(i, j, k, s); if (u01(h) > share) continue; V o((i + u01(hash((int)h, 1))) * size, (j + u01(hash((int)h, 2))) * size, (k + u01(hash((int)h, 3))) * size); V e = q - o; D z = dot(e, n); if (std::fabs(z) > .5 * size) continue; e = e - n * z; V t, w; basis(n, t, w); D x = dot(e, t), y = dot(e, w); D r = size * (.12 + .24 * u01(hash((int)h, 4))); D fade = smooth(.5, .3, std::fabs(z) / size); D an = form == 1 ? 0 : 2 * M_PI * u01(hash((int)h, 5)); D X = x * std::cos(an) + y * std::sin(an), Y = y * std::cos(an) - x * std::sin(an);
    if (form == 0) { D u = std::max(std::fabs(X) * 1.9 + Y, -Y * 1.0) / r; if (u < 1) out -= fade * deep * r * (1 - u) * (.5 + .5 * smooth(-.7, .8, Y / r)); }          // V: two straight sides, steep at the wide end
    if (form == 1) { D u = std::max(std::max(X * .866 + Y * .5, -X * .866 + Y * .5), -Y) / (r * .6); if (u < 1) out -= fade * deep * r * std::min(1 - u, .55); }          // three-sided pit, all one way round: the crystal decides
    if (form == 2) { D u = std::max(std::fabs(X) / r, std::fabs(Y) / (r * (.4 + .6 * u01(hash((int)h, 6))))); u = std::max(u, (std::fabs(X) + std::fabs(Y) * 1.2) / (r * 1.35)); if (u < 1) out += fade * deep * r * smooth(1, .82, u) * (1 + .5 * X / r); } }  // chip
  return vis * out;
}
// height of the skin over the plain form, um
static D skin(const Grain &g, V l, V p, D fp) {
  V q = g.R * (p - g.c); V n = unit(V(l.x / g.ax.x, l.y / g.ax.y, l.z / g.ax.z)); D k = .5 + .5 * noise(q / 95., g.id ^ 31), worn = smooth(.25, .75, k); D h = 0;
  h += g.r * .035 * fbm(q, g.r * .9, g.r * .2, 1, fp, g.id ^ 1);
  h += .42 * (1 - .75 * worn) * fbm(q, 24, .9, 1.05, fp, g.id ^ 2) ;
  if (fp < 9) { h += .5 * marks(q, n, 17, .5, .30, g.id ^ 41, 0, fp) + marks(q, n, 7, .32 * (1.2 - worn), .32, g.id ^ 42, 0, fp); }
  D stuck = 0; if (fp < 2) stuck = marks(q, n, 9, .10, .30, g.id ^ 43, 2, fp) + marks(q, n, 3.1, .16 * k, .5, g.id ^ 44, 2, fp);
  if (fp < .3) { h += marks(q, n, .85, .30 * worn + .05, .16, g.id ^ 45, 1, fp) + marks(q, n, .33, .22 * worn, .10, g.id ^ 46, 1, fp); stuck += marks(q, n, .9, .06, .45, g.id ^ 47, 2, fp); h += .0045 * fbm(q, .9, .02, 1.25, fp, g.id ^ 3); }
  if (stuck > 0) return h + stuck;                                   // chips are other stones: no ledges of this crystal run over them
  if (fp < .06) { D z = dot(p, axis), quiet = smooth(-.2, .5, noise(q / 60., g.id ^ 9)); (void)quiet; static const D rise[3] = {.09, .021, .0042}; for (int a = 0; a < 3; a++) { D H = rise[a], w = (a < 2 ? smooth(H * 26, H * 9, fp) : smooth(H * .28, H * .09, fp)) * .9;   // the last train is under what a beam can tell
    if (w <= 0) continue; D s = z / H + .7 * noise(q / (H * 260), g.id ^ (60 + a)) + .10 * noise(q / (H * 40), g.id ^ (70 + a)); D f = s - std::floor(s); h -= w * H * .5 * (f < .9 ? f / .9 : (1 - f) / .1) ; } }   // ledges run together in trains: risers of 90, 21 and 4 nm; the last step, one sheet of atoms, is made by the atoms themselves
  return h;
}
// under 0 in the solid. fp: size of a pixel there, um. Not a true distance; its slope stays under 1.35.
static D solid(const Grain &g, V p, D fp) {
  V l = local(g, p); D d = -1e9; for (int a = 0; a < g.np; a++) d = a ? smax(d, dot(g.pn[a], l) - g.pd[a], g.round) : dot(g.pn[a], l) - g.pd[a];
  if (d > .35) return d * g.r * g.ax.z;
  for (int a = 0; a < g.nd; a++) { V e = l - g.dc[a]; D q = g.dr[a] - len(e); if (q > -.25) { V rb = l - g.drib[a]; D ra = len(rb), w = 9 / g.r; if (fp < 4) q += smooth(4, 1.2, fp) * (.10 + .35 * ra) * (1.1 / g.r) * (std::fabs(std::sin(ra * g.r / 7.5 + 1.4 * noise(l * 3, g.id ^ 8))) - .5); d = smax(d, q, w); } }
  D far = d * g.r * g.ax.z, B = .075 * g.r + 2; if (far > 1.6 * B) return far - B; if (far < -1.6 * B) return far + B;
  return d * g.r * g.ax.z - skin(g, l, p, fp);
}
static V normal(int gi, V p, D fp) { const Grain &g = grains[gi]; D e = std::max(fp * .7, g.r * 1e-6); V n(solid(g, p + V(e, 0, 0), fp) - solid(g, p - V(e, 0, 0), fp), solid(g, p + V(0, e, 0), fp) - solid(g, p - V(0, e, 0), fp), solid(g, p + V(0, 0, e), fp) - solid(g, p - V(0, 0, e), fp)); return unit(n); }
static bool ballHit(const Grain &g, V o, V d, D &a, D &b) { V e = o - g.c; D R = g.r * 1.16, B = dot(e, d), C = dot(e, e) - R * R, q = B * B - C; if (q < 0) return false; q = std::sqrt(q); a = std::max(-B - q, 0.); b = -B + q; return b > 0; }
static bool enter(const Grain &g, V o, V d, D a, D b, D px, D spread, D &t) {
  t = a; D last = a, fl = 1; for (int i = 0; i < 160 && t < b; i++) { D fp = std::max(px + spread * t, g.r * 1e-7), f = solid(g, o + d * t, fp); if (f < fp * .12) { if (f < 0 && i > 0 && fl > 0) t = last + (t - last) * fl / (fl - f); return true; } last = t; fl = f; t += std::max(f * .72, fp * .25); } return false;
}
// later bounces of light meet the plain cut form, solved exactly: 13 planes a grain, no steps. n: blended over the rounded edges
static V plain(const Grain &g, V l) { V n(0); D best = -1e9, e[15]; for (int a = 0; a < g.np; a++) { e[a] = dot(g.pn[a], l) - g.pd[a]; best = std::max(best, e[a]); } D k = 5 / (g.round + .05); for (int a = 0; a < g.np; a++) { D w = std::exp((e[a] - best) * k); n = n + g.pn[a] * w; } n = V(n.x / g.ax.x, n.y / g.ax.y, n.z / g.ax.z); return unit(g.R.back(n)); }
static bool cut(const Grain &g, V o, V d, D &a, D &b, V &na, V &nb) { V l = local(g, o), q = g.R * d; q = V(q.x / g.ax.x, q.y / g.ax.y, q.z / g.ax.z) / g.r; a = -1e18; b = 1e18; D in = g.round * .16; for (int i = 0; i < g.np; i++) { D k = dot(g.pn[i], q), e = g.pd[i] - in - dot(g.pn[i], l); if (k > 0) b = std::min(b, e / k); else if (k < 0) a = std::max(a, e / k); else if (e < 0) return false; if (a > b) return false; } na = l + q * a; nb = l + q * b; return b > 0; }
static bool trace(V o, V d, Hit &h, D px, D spread, D reach = 1e18, int skip = -2) {   // skip >= -1: plain forms only, leaving that grain out
  // walk the grid of cells
  V hi = glo + V(gnx, gny, gnz) * gs; D t0 = 0, t1 = 1e18; for (int a = 0; a < 3; a++) { D O = (&o.x)[a], K = (&d.x)[a], l = (&glo.x)[a], u = (&hi.x)[a]; if (std::fabs(K) < 1e-12) { if (O < l || O > u) return false; continue; } D x = (l - O) / K, y = (u - O) / K; if (x > y) std::swap(x, y); t0 = std::max(t0, x); t1 = std::min(t1, y); } if (t0 >= t1) return false;
  V p = o + d * (t0 + 1e-7 * gs); int c[3]; int n[3] = {gnx, gny, gnz}; D tm[3], td[3]; int st[3]; for (int a = 0; a < 3; a++) { D O = (&o.x)[a], K = (&d.x)[a], l = (&glo.x)[a]; c[a] = std::min(n[a] - 1, std::max(0, (int)std::floor(((&p.x)[a] - l) / gs))); st[a] = K > 0 ? 1 : -1; if (std::fabs(K) < 1e-12) { tm[a] = 1e18; td[a] = 1e18; } else { tm[a] = (l + (c[a] + (K > 0)) * gs - O) / K; td[a] = gs / std::fabs(K); } }
  D best = reach; int bg = -1; t1 = std::min(t1, reach); int seen[8] = {-1, -1, -1, -1, -1, -1, -1, -1}, ns = 0;
  for (;;) { auto L = cells[((size_t)c[2] * n[1] + c[1]) * n[0] + c[0]]; for (int i = L.first; i < L.second; i++) { int g = grid[i]; bool dup = false; for (int q = 0; q < 8; q++) dup |= seen[q] == g; if (dup) continue; seen[ns++ & 7] = g; D a, b, t; if (g == skip || !ballHit(grains[g], o, d, a, b) || a > best) continue; if (skip > -2) { V na, nb; if (cut(grains[g], o, d, a, b, na, nb) && a > 0 && a < best) { best = a; bg = g; } continue; } if (enter(grains[g], o, d, a, std::min(b, best), px, spread, t) && t < best) { best = t; bg = g; } }
    int a = tm[0] < tm[1] ? (tm[0] < tm[2] ? 0 : 2) : (tm[1] < tm[2] ? 1 : 2); if (bg >= 0 && best <= tm[a]) break; c[a] += st[a]; if (c[a] < 0 || c[a] >= n[a] || tm[a] > t1) break; tm[a] += td[a]; }
  if (bg < 0) return false; h.t = best; h.g = bg; return true;
}
// the crystal inside a quartz grain: rows are a, b, c in the bed's axes; from the grain's own seed
static M crystal(const Grain &g) { return turn(hash(g.id, 900)); }
static D climb(const Grain &g, V &p, V n, D w, D fp, int steps) { V t, b; basis(n, t, b); auto high = [&](V q) { D m = 0; for (int i = 0; i < 9; i++) m -= clamp(solid(g, q + n * m, fp), -w * 3, w * 3); return m; }; D h = high(p), s = w; for (int i = 0; i < 40; i++) p = p - n * solid(g, p, fp); h = 0; for (int i = 0; i < steps; i++) { bool up = false; for (int a = 0; a < 8; a++) { V q = p + t * (s * std::cos(a * M_PI / 4)) + b * (s * std::sin(a * M_PI / 4)); D k = high(q); if (k > 1e-13) { p = q + n * k; up = true; break; } } if (!up) s *= .5; } return h; }
static void begin(D field) {
  // the grain we go to: the first clear quartz grain at the top near the middle, by address
  static bool found = false; D need = std::max(field * .82, 1600.); int top = 4;
  Grain T; { int bi = 0, bj = 0, bk = 0; D score = -1e18; for (int i = -3; i <= 3; i++) for (int j = -3; j <= 3; j++) for (int k = -8; k <= top; k++) { Grain g; if (!make(i, j, k, g) || g.kind != 0 || g.milk > .01 || g.r < 190) continue; D s = g.c.z + g.r - bed(g.c.x, g.c.y) - .12 * len(V(g.c.x, g.c.y, 0)); if (s > score) { score = s; bi = i; bj = j; bk = k; } } make(bi, bj, bk, T); }
  M X = crystal(T); D best = -2; V n; for (int s = 0; s < 6; s++) for (int sg = -1; sg <= 1; sg += 2) { D a = s * M_PI / 3; D ca = 5.405 / 4.913, th = std::atan(ca * 2 / std::sqrt(3.)); V l(std::sin(th) * std::cos(a), std::sin(th) * std::sin(a), sg * std::cos(th)); V w = X.back(l); if (w.z > best) { best = w.z; n = w; } }
  axis = n; V p = T.c + n * (T.r * .5); D a, b; ballHit(T, p, n, a, b); p = p + n * (T.r * .4); for (D fp : {8., 3., 1., .3, .1, .03, .01, .003}) climb(T, p, n, fp * 3, fp, 60); ORG = p; found = true; (void)found;
  int R = (int)std::ceil(need / CELL) + 2; std::vector<std::vector<Grain>> part(2 * R + 1); rows(2 * R + 1, [&](int r) { int i = r - R; int I = i + (int)std::floor(p.x / CELL); for (int j = -R; j <= R; j++) { int J = j + (int)std::floor(p.y / CELL); D z = bed((I + .5) * CELL, (J + .5) * CELL) / CELL; for (int k = (int)std::floor(z) + 2; k >= (int)std::floor(z) - (field > 60000 ? 3 : 6); k--) { Grain g; if (make(I, J, k, g)) { g.c = g.c - ORG; part[r].push_back(g); } } } });
  for (auto &v : part) for (auto &g : v) { if (g.id == T.id) target = (int)grains.size(); grains.push_back(g); }
  V lo(1e18), hi(-1e18); for (auto &g : grains) { for (int a = 0; a < 3; a++) { (&lo.x)[a] = std::min((&lo.x)[a], (&g.c.x)[a] - g.r * 1.17); (&hi.x)[a] = std::max((&hi.x)[a], (&g.c.x)[a] + g.r * 1.17); } } glo = lo; gnx = (int)((hi.x - lo.x) / gs) + 1; gny = (int)((hi.y - lo.y) / gs) + 1; gnz = (int)((hi.z - lo.z) / gs) + 1;
  size_t nc = (size_t)gnx * gny * gnz; std::vector<int> cnt(nc + 1, 0); auto each = [&](std::function<void(size_t, int)> f) { for (int gi = 0; gi < (int)grains.size(); gi++) { Grain &g = grains[gi]; D q = g.r * 1.16; int a0 = (g.c.x - q - lo.x) / gs, a1 = (g.c.x + q - lo.x) / gs, b0 = (g.c.y - q - lo.y) / gs, b1 = (g.c.y + q - lo.y) / gs, c0 = (g.c.z - q - lo.z) / gs, c1 = (g.c.z + q - lo.z) / gs; for (int z = std::max(0, c0); z <= std::min(gnz - 1, c1); z++) for (int y = std::max(0, b0); y <= std::min(gny - 1, b1); y++) for (int x = std::max(0, a0); x <= std::min(gnx - 1, a1); x++) { V m = lo + V(x + .5, y + .5, z + .5) * gs; if (len(m - g.c) < q + gs * .87) f(((size_t)z * gny + y) * gnx + x, gi); } } };
  each([&](size_t c, int) { cnt[c + 1]++; }); for (size_t i = 0; i < nc; i++) cnt[i + 1] += cnt[i]; grid.resize(cnt[nc]); std::vector<int> at2(cnt.begin(), cnt.end() - 1); each([&](size_t c, int g) { grid[at2[c]++] = g; }); cells.resize(nc); for (size_t i = 0; i < nc; i++) cells[i] = {cnt[i], cnt[i + 1]};
  fprintf(stderr, "grains %zu target r %.1f axis %.3f %.3f %.3f\n", grains.size(), target >= 0 ? grains[target].r : -1, axis.x, axis.y, axis.z);
}
