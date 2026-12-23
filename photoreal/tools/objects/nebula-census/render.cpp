// Pictures of a census by marching the galaxy's own gas (tools/remnants/gas.h), on the CPU, linear light out.
//   g++ -O3 -march=native -fopenmp -I tools/remnants -o render tools/objects/nebula-census/render.cpp
//   ./render SCENE.bin OUT.f32 W H PX_PC X0 Y0 INCL [STEPS]     centre in pc in the disc; INCL degrees from face-on
// 7 floats a pixel, per pc^2 of sky: H-alpha, [O III], [N II], [S II] (1e36 erg/s), starlight (Lsun) red, green, blue.
// Each region: the front is found in 24 x 24 to 192 x 192 directions through the same gas the dust is drawn from (its photons
// against the recombinations they meet, held by the census's mean radius), and its light adds up to the census's.
#include "gas.h"
#include <cstring>
#include <string>
using std::vector;
struct Region { V3 at; float R, L, age, o3, n2, s2, edge; V3 cloud; float cpc, cn, key; int n; vector<float> front, used; float norm; };
struct Star { V3 at; float L, T; }; struct Cloud { V3 at; float R, n; }; struct Shell { V3 at; float kind, R, ha, o3, n, key; }; struct Young { V3 at; float s, L, age; };
// Light that left the regions, spread over the gas near them: a square map of the disc, 1e36 erg/s per pc^2.
struct Glow { int n = 0; float cell = 0; vector<float> v; float at(float x, float y) const { float u = x / cell + .5f * n - .5f, w = y / cell + .5f * n - .5f; int i = int(std::floor(u)), j = int(std::floor(w)); if (i < 0 || j < 0 || i >= n - 1 || j >= n - 1) return 0; float a = u - i, b = w - j; const float* q = &v[size_t(j) * n + i]; return (1 - b) * ((1 - a) * q[0] + a * q[1]) + b * ((1 - a) * q[n] + a * q[n + 1]); } };
static Glow leakMap; struct Pn { V3 at; float R, ha, o3, n2; };
static Gas G; static float head[16]; static vector<float> M; static vector<Region> regs; static vector<Star> stars; static vector<Cloud> clouds; static vector<Shell> shells; static vector<Pn> pns; static vector<Young> young;
template <class T> static void take(FILE* f, vector<T>& v, size_t n, size_t k) { v.resize(n); vector<float> b(n * k); if (fread(b.data(), 4, n * k, f) != n * k) exit(2); for (size_t i = 0; i < n; i++) memcpy((void*)&v[i], &b[i * k], k * 4); }
static bool load(const char* p) {
  if (!G.load(p)) return false; FILE* f = fopen(p, "rb"); fseek(f, 16624 * 4, SEEK_SET); if (fread(head, 4, 16, f) != 16) return false;
  size_t nm = size_t(head[0]) * size_t(head[1]) * 5; M.resize(nm); if (fread(M.data(), 4, nm, f) != nm) return false;
  take(f, regs, head[3], 16); take(f, stars, head[4], 5); take(f, clouds, head[5], 5); take(f, shells, head[6], 9); take(f, pns, head[7], 7); take(f, young, head[8], 6); fclose(f); return true;
}
// Mean gas of the disc, H per cm^3, and the height of its middle; without clouds.
struct Mean { float h2, hi, s2, si, z0; };
static Mean column(float x, float y) {
  int nr = head[0], np = head[1]; float r = std::hypot(x, y) / 1000 / head[2] * nr - 0.5f, p = std::atan2(y, x) / 6.2831853f * np; if (r > nr - 1) return {0, 0, 1, 1, 0};
  r = std::max(r, 0.f); int i = std::min(nr - 2, int(r)); float a = r - i, pf = std::floor(p), b = p - pf; int j = ((int(pf) % np) + np) % np, k = (j + 1) % np; float o[5];
  for (int c = 0; c < 5; c++) { auto v = [&](int I, int J) { return M[(size_t(I) * np + J) * 5 + c]; }; o[c] = (1 - a) * ((1 - b) * v(i, j) + b * v(i, k)) + a * ((1 - b) * v(i + 1, j) + b * v(i + 1, k)); }
  return {o[0], o[1], o[2], o[3], o[4]};
}
// The older stars keep to the disc's warp alone (its mean and first harmonic, over 1.5 kpc): the young gas's ripples of some hundred pc are not theirs.
static vector<float> oldZ;
static void oldPlane() {
  int nr = head[0], np = head[1], e = std::max(1, int(.75f / head[2] * nr)); vector<float> a(nr * 3), &b = oldZ; b.assign(nr * 3, 0.f);
  for (int i = 0; i < nr; i++) for (int j = 0; j < np; j++) { float z = M[(size_t(i) * np + j) * 5 + 4] / np, p = 6.2831853f * j / np; a[3 * i] += z; a[3 * i + 1] += 2 * z * std::cos(p); a[3 * i + 2] += 2 * z * std::sin(p); }
  for (int i = 0; i < nr; i++) { int n = 0; for (int d = -e; d <= e; d++) if (i + d >= 0 && i + d < nr) { n++; for (int c = 0; c < 3; c++) b[3 * i + c] += a[3 * (i + d) + c]; } for (int c = 0; c < 3; c++) b[3 * i + c] /= n; }
}
static float oldAt(float x, float y) { int nr = head[0]; float R = std::max(1e-3f, std::hypot(x, y)), r = clampf(R / 1000 / head[2] * nr - .5f, 0, nr - 1.001f); int i = int(r); float f = r - i, v[3]; for (int c = 0; c < 3; c++) v[c] = (1 - f) * oldZ[3 * i + c] + f * oldZ[3 * i + 3 + c]; return v[0] + (v[1] * x + v[2] * y) / R; }
static float meanAt(const Mean& m, float z) { float a = (z - m.z0) / m.s2, b = (z - m.z0) / m.si; return 0.3989f * (m.h2 / m.s2 * std::exp(-.5f * a * a) + m.hi / m.si * std::exp(-.5f * b * b)); }
static float field(V3 p, float fp) { return G.at(p.x / 1000.0, p.y / 1000.0, p.z / 1000.0, fp / 1000); }
// A cloud's edge is pushed about by the same eddies as its gas: a smooth ball of the right mass would show as a disc.
static float cloudAt(const V3& p, const V3& c, float R, float n) { V3 d = p - c; if (dot(d, d) > 4.4f * R * R) return 0; V3 k = p * (0.85f / R); d = d + V3{Gas::noise(k.x, k.y, k.z) + .5f * Gas::noise(2.3f * k.x, 2.3f * k.y, 2.3f * k.z), Gas::noise(k.y + 31, k.z, k.x) + .5f * Gas::noise(2.3f * k.y + 7, 2.3f * k.z, 2.3f * k.x), Gas::noise(k.z, k.x + 57, k.y)} * (1.1f * R); float q = dot(d, d) / (R * R); return q > 2.2f ? 0 : 1.6f * n * (std::exp(-2.6f * q) - 0.0033f); }

static V3 octDir(float u, float v) { float x = 2 * u - 1, y = 2 * v - 1, z = 1 - std::fabs(x) - std::fabs(y); if (z < 0) { float a = x; x = (1 - std::fabs(y)) * (a >= 0 ? 1 : -1); y = (1 - std::fabs(a)) * (y >= 0 ? 1 : -1); } return norm({x, y, z}); }
static void octUv(V3 d, float& u, float& v) { float s = 1 / (std::fabs(d.x) + std::fabs(d.y) + std::fabs(d.z)), x = d.x * s, y = d.y * s; if (d.z < 0) { float a = x; x = (1 - std::fabs(y)) * (a >= 0 ? 1 : -1); y = (1 - std::fabs(a)) * (y >= 0 ? 1 : -1); } u = .5f * x + .5f; v = .5f * y + .5f; }
static float mapAt(const vector<float>& m, int n, V3 d) {
  float u, v; octUv(d, u, v); u = u * n - .5f; v = v * n - .5f; int i = std::floor(u), j = std::floor(v); float a = u - i, b = v - j;
  auto g = [&](int p, int q) { if (p < 0) { p = -1 - p; q = n - 1 - q; } else if (p >= n) { p = 2 * n - 1 - p; q = n - 1 - q; } if (q < 0) { q = -1 - q; p = n - 1 - p; } else if (q >= n) { q = 2 * n - 1 - q; p = n - 1 - p; } return m[q * n + p]; };
  return (1 - b) * ((1 - a) * g(i, j) + a * g(i + 1, j)) + b * ((1 - a) * g(i, j + 1) + a * g(i + 1, j + 1));
}
static const float REACH = 2.4f;
// Glow inside a region: gas boiling off the front is thickest there and thins towards the star, the wind has emptied the middle,
// and the scene's own clumps show through. x: r over the front. Two decades of detail come from the field at the sample's size.
// Past the front light still leaks: a faint skirt, longest on the open sides, where no wall holds the gas. open: front over the mean.
static float glow(const Region& r, float x, float clump, float open) {
  if (x > 1.9f) return 0; float hole = 0.15f + 0.45f * smooth(0.5f, 4, r.age), in = 0.08f + 0.92f * smooth(hole * 0.5f, hole * 1.7f, x), way = smooth(0.95f, 1.7f, open);
  float body = (0.3f + 0.7f * x * x) * (1 - way * 0.75f * smooth(0.2f, 1, x)) * (1 - smooth(0.86f - 0.35f * way, 1.10f + 0.15f * way, x)), skirt = 0.05f * std::exp(-3.2f * std::max(0.f, x - 0.8f)) * (1 - smooth(1.2f, 1.9f, x));
  return in * (body + skirt) * std::pow(clump, 1.75f);
}
static float clumps(V3 p, float fp) { return clampf(field(p, fp) / std::max(0.03f, field(p, 60)), 0.05f, 12); }
static void shape(Region& r, float px) {
  r.n = r.R > 120 * px ? 192 : r.R > 40 * px ? 96 : r.R > 12 * px ? 56 : 24; int n = r.n; r.front.assign(n * n, 0); r.used.assign(n * n, 1); Mean m = column(r.at.x, r.at.y); const int K = 30; vector<float> col(n * n * K);
  // ln n met on the way out, on a grid of radii 0.12 to 2.4 R.
  for (int q = 0; q < n * n; q++) { V3 d = octDir((q % n + .5f) / n, (q / n + .5f) / n);
    for (int k = 0; k < K; k++) { float x = REACH * (k + 1) / K * r.R; V3 p = r.at + d * x; col[q * K + k] = field(p, std::max(3.5f / n * x, 0.03f * r.R)) * (meanAt(m, p.z) + cloudAt(p, r.cloud, r.cpc, r.cn)); } }
  // Even pressure: a direction is held where its gas is dense, radius ~ (mean density met)^-0.3, and the mean radius is the census's.
  float lo = 0; double sum = 0, w = 0; (void)lo;
  for (int q = 0; q < n * n; q++) { float s = 0, x = 1; for (int it = 0; it < 6; it++) { s = 0; int e = std::max(1, std::min(K, int(x / REACH * K))); float wt = 0; for (int k = 0; k < e; k++) { float g = (k + 1.f) * (k + 1.f); s += g * std::log(col[q * K + k] + 1e-3f); wt += g; } s /= wt; x = clampf(std::exp(-0.42f * (s - std::log(r.cn * 0.5f + 1e-2f))), 0.4f, REACH); } r.front[q] = -0.42f * s; }
  for (float f : r.front) { sum += f; w++; } float mid = sum / w; for (float& f : r.front) f = r.R * std::exp(0.85f * std::tanh((f - mid) / 0.85f));   // long fronts level off softly: a hard limit would show as an arc
  // The light a unit of `glow` gives, from the same samples a ray would take.
  double all = 0; const int Q = 12000; for (int i = 0; i < Q; i++) { float z = 1 - (2 * i + 1.f) / Q, a = 2.39996f * i, s = std::sqrt(1 - z * z); V3 d{s * std::cos(a), s * std::sin(a), z}; float f = mapAt(r.front, n, d), x = 1.9f * std::cbrt(std::fmod(i * 0.754877f + .5f, 1.f)); all += glow(r, x, clumps(r.at + d * (x * f), std::max(px, 0.03f * r.R)), f / r.R) * std::pow(1.9f * f, 3); }
  r.norm = r.L / std::max(1e-9, all / Q * 4.18879);
}
// Photons that get away travel some hundreds of pc before the disc's thin gas stops them: light ~ exp(-d / 350 pc) round each
// region, by what it lost (its key slot in the file). What the faint regions lose, and what the regions do not hold, follows the young stars.
static const float LEAK_PC = 350, LAYER_PC = 250;
static void spreadLeak() {
  Glow& g = leakMap; g.cell = 60; g.n = int(2 * 1000 * head[2] / g.cell) + 8; vector<float> a(size_t(g.n) * g.n, 0.f); double got = 0;
  for (auto& r : regs) { int i = int(std::floor(r.at.x / g.cell + .5f * g.n)), j = int(std::floor(r.at.y / g.cell + .5f * g.n)); if (i < 0 || j < 0 || i >= g.n || j >= g.n) continue; a[size_t(j) * g.n + i] += r.key; got += r.key; }
  double lost = std::max(0., double(head[12]) - got), light = 0; for (auto& y : young) if (y.age < 12) light += y.L;
  if (light > 0) for (auto& y : young) if (y.age < 12) { int i = int(std::floor(y.at.x / g.cell + .5f * g.n)), j = int(std::floor(y.at.y / g.cell + .5f * g.n)); if (i >= 0 && j >= 0 && i < g.n && j < g.n) a[size_t(j) * g.n + i] += lost * y.L / light; }
  // The kernel as four Gaussians in turn, each along both axes; widths and shares fit exp(-d/350) to 6 % out to 1.8 kpc.
  const float w[4] = {.016f, .163f, .446f, .375f}, sg[4] = {86, 242, 465, 800}; g.v.assign(a.size(), 0.f);
  #pragma omp parallel for
  for (int k = 0; k < 4; k++) { float s = sg[k] / g.cell; int e = std::ceil(3.5f * s); vector<float> q(e + 1), t(a.size()), u(a.size()); double sum = 0; for (int i = 0; i <= e; i++) sum += (q[i] = std::exp(-.5f * i * i / (s * s))) * (i ? 2 : 1); for (float& x : q) x /= sum;
    for (int j = 0; j < g.n; j++) for (int i = 0; i < g.n; i++) { float x = 0; for (int d = -e; d <= e; d++) if (i + d >= 0 && i + d < g.n) x += q[std::abs(d)] * a[size_t(j) * g.n + i + d]; t[size_t(j) * g.n + i] = x; }
    for (int j = 0; j < g.n; j++) for (int d = -e; d <= e; d++) if (j + d >= 0 && j + d < g.n) { const float* f = &t[size_t(j + d) * g.n]; float* o = &u[size_t(j) * g.n]; float m = q[std::abs(d)]; for (int i = 0; i < g.n; i++) o[i] += m * f[i]; }
    #pragma omp critical
    for (size_t i = 0; i < a.size(); i++) g.v[i] += w[k] * u[i] / (g.cell * g.cell); }
}
// Diffuse gas glows as its density squared, and it is the warm gas between the clouds, in sheets and loops, with holes: a
// contrast of its own from the scene's field. Mean one, found once for the field.
static float webOf(float f) { return std::pow(std::min(f, 9.f), 1.5f); }
static float webMean = 1;
int main(int c, char** v) {
  if (c < 9 || !load(v[1])) return 1; int W = atoi(v[3]), H = atoi(v[4]); float px = atof(v[5]), X0 = atof(v[6]), Y0 = atof(v[7]), inc = atof(v[8]) * 0.0174533f; int steps = c > 9 ? atoi(v[9]) : 90; bool bare = c > 10 && !strcmp(v[10], "bare");
  V3 ex{1, 0, 0}, ey{0, std::cos(inc), std::sin(inc)}, ez{0, -std::sin(inc), std::cos(inc)}; Mean m0 = column(X0, Y0); V3 C{X0, Y0, m0.z0};
  oldPlane(); spreadLeak(); { double sum = 0; const int N = 40000; for (int i = 0; i < N; i++) { float r = head[9] * (.3f + 2.2f * std::fmod(i * .7548777f, 1.f)), a = 6.2831853f * std::fmod(i * .5698403f, 1.f); sum += webOf(field({r * std::cos(a), r * std::sin(a), 150 * (std::fmod(i * .3819660f, 1.f) - .5f)}, std::max(px, 3.f))); } webMean = sum / N; }
  float half = 520 / std::max(std::cos(inc), 0.2f), dz = 2 * half / steps; auto proj = [&](V3 p, float& x, float& y, float& z) { V3 d = p - C; x = dot(d, ex) / px + .5f * W; y = .5f * H - dot(d, ey) / px; z = dot(d, ez); };
  // Tiles list the regions and clouds each ray may meet.
  const int T = 16; int tw = (W + T - 1) / T, th = (H + T - 1) / T; vector<vector<int>> tr(tw * th), tc(tw * th); vector<int> big;
  auto bin = [&](vector<vector<int>>& t, V3 p, float R, int id) { float x, y, z; proj(p, x, y, z); float e = R / px + 1; if (x + e < 0 || y + e < 0 || x - e > W || y - e > H) return false; for (int j = std::max(0, int((y - e) / T)); j <= std::min(th - 1, int((y + e) / T)); j++) for (int i = std::max(0, int((x - e) / T)); i <= std::min(tw - 1, int((x + e) / T)); i++) t[j * tw + i].push_back(id); return true; };
  for (size_t i = 0; i < regs.size(); i++) if (regs[i].R > 1.5f * px && bin(tr, regs[i].at, 3.2f * regs[i].R, i)) big.push_back(i);
  #pragma omp parallel for schedule(dynamic)
  for (size_t i = 0; i < big.size(); i++) shape(regs[big[i]], px);
  for (size_t i = 0; i < clouds.size(); i++) if (clouds[i].R > 0.7f * px) bin(tc, clouds[i].at, 2.2f * clouds[i].R, i);
  fprintf(stderr, "%zu regions with a front of %zu\n", big.size(), regs.size());
  vector<float> mid0(size_t(W) * H, 0.f), out(size_t(W) * H * 7, 0.f), depth(size_t(W) * H * 9, 0.f);  // depth: optical depth (V) at 8 heights and behind all, for the point lights
  const float KV = 5.3e-22f * 3.086e18f, kr[7] = {.81f, 1.12f, .81f, .79f, .76f, 1.06f, 1.35f}; float rd = head[9], old = head[10] / (2 * 3.14159f * rd * rd * 600) * 0.45f; const float zm = clampf(head[14], .15f, 1.2f), oldc[3] = {1.08f + .12f * zm, .97f, .84f - .16f * zm}, midc[3] = {.8f, 1, 1.3f};
  { double h = 0; int nr = head[0], np = head[1]; for (int a = 0; a < nr; a++) for (int b = 0; b < np; b++) h += M[(size_t(a) * np + b) * 5] * smooth(nr - 1, .8f * nr, a) * (a + .5) * std::pow(head[2] * 1000 / nr, 2) * 6.2832 / np; head[13] = 3 * .9e9 * head[15] / (h * 300);   // stars born 0.1 to 1 Gyr ago at today's rate, 3 Lsun a Msun [P]
     }
  #pragma omp parallel for schedule(dynamic, 4)
  for (int j = 0; j < H; j++) for (int i = 0; i < W; i++) {
    double E[7] = {0}; float tau = 0; auto& R = tr[(j / T) * tw + i / T]; auto& Q = tc[(j / T) * tw + i / T]; V3 o = C + ex * ((i + .5f - .5f * W) * px) + ey * ((.5f * H - j - .5f) * px); for (int it = 0; it < 4; it++) o = o + ez * (((it ? oldAt(o.x, o.y) : C.z) - o.z) / ez.z); size_t at = size_t(j) * W + i; mid0[at] = dot(o - C, ez);   // the warped mid-plane, where the ray meets it
    uint32_t hs = uint32_t(i) * 374761393u + uint32_t(j) * 668265263u; hs = (hs ^ (hs >> 13)) * 1274126177u; float jit = float((hs ^ (hs >> 16)) >> 8) / 16777216.f, z = half; vector<std::pair<int, float>> hit; for (int q : R) { V3 d = regs[q].at - o; float t = dot(d, ez), b2 = dot(d, d) - t * t, e = 3.2f * regs[q].R; if (b2 < e * e) hit.push_back({q, std::sqrt(e * e - b2)}); }
    z -= jit * std::min(dz, 6 * px + 1); int slot = 0; float z00 = oldAt(o.x, o.y); Mean m = column(o.x + ez.x * 0, o.y);
    while (z > -half) {
      float ds = dz; for (auto& h : hit) { float t = dot(regs[h.first].at - o, ez); float d = z - t; if (std::fabs(d) < h.second) ds = std::min(ds, std::max(0.03f * regs[h.first].R, 0.7f * px)); else if (d > h.second) ds = std::min(ds, std::max(d - h.second, 0.05f * regs[h.first].R)); }
      for (int q : Q) { float t = dot(clouds[q].at - o, ez), d = std::fabs(z - t), R = 2 * clouds[q].R; ds = std::min(ds, d < R ? std::max(.2f * clouds[q].R, .8f * px) : std::max(d - R, .2f * clouds[q].R)); }
      float zm = z - .5f * ds; V3 p = o + ez * zm; if (inc > 0.05f) m = column(p.x, p.y); float mean = meanAt(m, p.z), own = 0; for (int q : Q) own += cloudAt(p, clouds[q].at, clouds[q].R, clouds[q].n);
      float fp = std::max(px, 0.35f * ds), f = mean + own > 2e-3f ? field(p, fp) : 0, n = f * (0.55f * mean + own), keep = 1, wide = -1; double e[7] = {0};
      for (auto& h : hit) { Region& r = regs[h.first]; V3 d = p - r.at; float l = len(d); if (l > 3.2f * r.R) continue; float fr = mapAt(r.front, r.n, d * (1 / std::max(l, 1e-4f))), x = l / fr; if (x > 1.9f) continue;
        keep *= smooth(0.8f, 1.12f, x); if (x > 1 && x < 1.35f) n += 0.6f * f * (mean + own) * (1 - (x - 1) / .35f);   // swept wall
        if (wide < 0) wide = std::max(0.03f, field(p, 60)); if (f <= 0) continue; float g = glow(r, x, clampf(f / wide, 0.05f, 12), fr / r.R) * r.norm; if (g <= 0) continue;
        // Light left at this depth: the inner part shines in [O III], the rim in [N II] and [S II].
        float s = clampf(1.12f - x * x * x * (0.8f + 0.4f * std::min(2.f, f / wide)) , 0.03f, 1), hi = 1 / (1 + std::exp((r.edge - s) / .08f)), lo = std::exp(-s / (.18f * std::max(r.edge, .1f) / .35f)), hm = .08f * std::log((1 + std::exp((1 - r.edge) / .08f)) / (1 + std::exp(-r.edge / .08f))), w = .18f * std::max(r.edge, .1f) / .35f, lm = w * (1 - std::exp(-1 / w));
        e[0] += g; e[1] += g * r.o3 * hi / std::max(hm, .02f); e[2] += g * r.n2 * lo / lm; e[3] += g * r.s2 * lo / lm; }
      n *= keep; float dt = n * KV * ds, zo = inc > .05f ? oldAt(p.x, p.y) : z00, sr = std::hypot(p.x, p.y), star = old * (1 - head[11]) * std::exp(-sr / rd) / std::pow(std::cosh((p.z - zo) / 300), 2), rb = std::hypot(sr, p.z * 1.4f), core = .17f * rd;
      star += head[11] * head[10] * .45f / (8 * 3.14159f * core * core * core * .7f) * std::exp(-rb / core);
      // Stars of 0.1 to 1 Gyr: a thinner, bluer disc that still leans to the gas they came from.
      float mid = head[13] * m.h2 * smooth(1, .8f, std::hypot(p.x, p.y) / 1000 / head[2]) / std::pow(std::cosh((p.z - zo) / 150), 2);
      // Diffuse light: what the regions lost, stopped by the thin gas near them; layer of 250 pc (sech^2). A floor of a fifth is smoother than a pixel's sheets.
      float dig = leakMap.at(p.x, p.y) / (2 * LAYER_PC) / std::pow(std::cosh((p.z - m.z0) / LAYER_PC), 2) * (.2f + .8f * webOf(f > 0 ? f : field(p, fp)) / webMean);
      e[0] += dig; e[1] += .3f * dig; e[2] += .45f * head[14] * dig; e[3] += .38f * std::sqrt(head[14]) * dig; for (int k = 0; k < 3; k++) e[4 + k] = star * oldc[k] + mid * midc[k];
      for (int k = 0; k < 7; k++) { float a = dt * kr[k], T0 = std::exp(-tau * kr[k]); E[k] += e[k] * ds * T0 * (a > 1e-3f ? (1 - std::exp(-a)) / a : 1); }
      tau += dt; z -= ds; while (slot < 8 && z < half - (slot + 1) * half / 4) depth[at * 9 + slot++] = tau;
    }
    while (slot < 9) depth[at * 9 + slot++] = tau; // A pixel holds few of the giants that give half of an old disc's light: its brightness is grainy by sqrt(L* / L), L* = 120 Lsun [P]; at most 14 %, as most light is in fainter stars.
    float mean = E[5] * px * px, u1 = (float((hs * 2654435761u) >> 8) + .5f) / 16777216.f, u2 = float(((hs ^ 0x9e3779b9u) * 2246822519u) >> 8) / 16777216.f, sd = std::min(.14f, std::sqrt(120 / std::max(mean, 1.f))), grain = std::exp(sd * std::sqrt(-2 * std::log(u1)) * std::cos(6.2831853f * u2) - .5f * sd * sd);
    for (int k = 0; k < 7; k++) out[at * 7 + k] = E[k] * (k > 3 ? grain : 1);
  }
  // Point and small lights, each dimmed by the dust in front of it.
  auto tauAt = [&](int x, int y, float z) { z -= mid0[size_t(y) * W + x]; float s = (half - z) / (half / 4) - 1; int k = int(std::floor(s)); float a = s - k; size_t q = (size_t(y) * W + x) * 9; auto d = [&](int i) { return i < 0 ? 0.f : depth[q + std::min(i, 8)]; }; return (1 - a) * d(k) + a * d(k + 1); };
  auto splat = [&](V3 p, float s, const float* L, bool ring = false, float thick = -1) { float x, y, z; proj(p, x, y, z); float flat = thick < 0 ? 1 : std::max(std::hypot(s * std::cos(inc), thick * std::sin(inc)), .55f * px) / std::max(s, .55f * px); s = std::max(s / px, .55f); int e = std::ceil((ring ? 1.9f : 3.2f) * s); if (x < -e || y < -e || x > W + e || y > H + e) return; float inv = 1 / (px * px); double tot = 0; vector<float> g((2 * e + 1) * (2 * e + 1));
    for (int pass = 0; pass < 2; pass++) for (int b = -e; b <= e; b++) for (int a = -e; a <= e; a++) { int X = int(x) + a, Y = int(y) + b; float dx = X + .5f - x, dy = (Y + .5f - y) / flat, q = std::sqrt(dx * dx + dy * dy) / s, t = 0; float& w = g[(b + e) * (2 * e + 1) + a + e];
      if (!pass) { if (!ring) w = std::exp(-.5f * q * q); else { V3 at = p + ex * (dx * px) + ey * (-dy * px); float R = s * px, k = 1.6f / R, wob = 1 + .22f * Gas::noise(at.x * k, at.y * k, 3 + at.z * k) + .1f * Gas::noise(at.x * k * 3, at.y * k * 3, 9), Q = q * wob, f = clampf(field(at, std::max(px, .05f * R)), .05f, 8); w = f * (.12f * (1 - smooth(.85f, 1.02f, Q)) + 1.6f * std::exp(-std::pow((Q - .95f) / .05f, 2))); } tot += w; } else if (X >= 0 && Y >= 0 && X < W && Y < H && w > 0) { t = tauAt(X, Y, z); for (int k = 0; k < 7; k++) if (L[k] > 0) out[(size_t(Y) * W + X) * 7 + k] += L[k] * w / tot * inv * std::exp(-t * kr[k]); } } };
  if (!bare) {
    for (auto& r : regs) if (r.R <= 1.5f * px) { float l = r.L, L[7] = {l, l * r.o3, l * r.n2, l * r.s2, 0, 0, 0}; splat(r.at, .5f * r.R, L); }
    // An association: a third of its light in the smooth crowd, the rest in single bright stars spread over it, 3,000 Lsun each or more.
    for (auto& y : young) { float hot = y.age < 8 ? 1.7f : 1.25f, thick = 8 + .32f * (y.s - 8); int n = std::min(60, int(.66f * y.L / 3000)); float part = n ? .34f : 1, L[7] = {0, 0, 0, 0, .85f * y.L * part, y.L * part, hot * y.L * part}; splat(y.at, y.s, L, false, thick); if (!n) continue;
      uint32_t q = uint32_t(int(y.at.x * 8)) * 73856093u ^ uint32_t(int(y.at.y * 8)) * 19349663u; auto u = [&] { q = q * 1664525u + 1013904223u; uint32_t h = (q ^ (q >> 15)) * 2246822519u; h ^= h >> 13; return (float(h >> 8) + .5f) / 16777216.f; };
      vector<float> w(n); float sum = 0; for (float& x : w) sum += (x = std::pow(u(), -.7f)); for (float x : w) { float g = std::sqrt(-2 * std::log(u())) * y.s, a = 6.2831853f * u(), z = std::sqrt(-2 * std::log(u())) * std::cos(6.2831853f * u()) * thick, l = .66f * y.L * x / sum, r = u() < .12f ? 1.9f : .8f, S[7] = {0, 0, 0, 0, r * l, l, (r > 1 ? .5f : hot) * l}; splat(y.at + V3{g * std::cos(a), g * std::sin(a), z}, 0, S); } }
    for (auto& s : stars) { float b = clampf((s.T - 21000) / 27000, 0, 1), L[7] = {0, 0, 0, 0, .75f * s.L, 1.0f * s.L, (1.35f + .25f * b) * s.L}; splat(s.at, 0, L); }
    for (auto& s : shells) if (s.kind < 3 || s.kind == 4) { float l = s.ha, L[7] = {l, s.o3, .8f * l, .9f * l, 0, 0, 0}; if (s.kind == 1) L[2] = L[3] = 0; splat(s.at, s.R, L, s.R > 3 * px); }
    for (auto& s : pns) { float L[7] = {s.ha, s.o3, s.n2, 0, 0, 0, 0}; splat(s.at, s.R, L, s.R > 3 * px); }
  }
  for (float& x : out) if (!std::isfinite(x)) { fprintf(stderr, "a pixel is not finite: %zu\n", size_t(&x - &out[0])); return 3; }
  FILE* f = fopen(v[2], "wb"); fwrite(out.data(), 4, out.size(), f); fclose(f);
}
