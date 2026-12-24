// Shared: vectors, whole-number chance (the same hash as num.ts), value noise by cell address. Lengths are micrometres in doubles from the frame's own origin.
#pragma once
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
#include <thread>
#include <atomic>
#include <algorithm>
#include <functional>
typedef double D;
struct V { D x, y, z; V(D a = 0) : x(a), y(a), z(a) {} V(D a, D b, D c) : x(a), y(b), z(c) {} };
inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; } inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V operator*(V a, D s) { return {a.x * s, a.y * s, a.z * s}; } inline V operator*(D s, V a) { return a * s; } inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V operator/(V a, D s) { return a * (1 / s); } inline V operator-(V a) { return {-a.x, -a.y, -a.z}; }
inline D dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; } inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline D len(V a) { return std::sqrt(dot(a, a)); } inline V unit(V a) { return a / len(a); }
inline D clamp(D x, D a, D b) { return x < a ? a : x > b ? b : x; } inline D mix(D a, D b, D t) { return a + (b - a) * t; } inline V mix(V a, V b, D t) { return a + (b - a) * t; }
inline D smooth(D a, D b, D x) { D t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
inline V exp3(V a) { return {std::exp(a.x), std::exp(a.y), std::exp(a.z)}; }
struct M { V a, b, c; V operator*(V p) const { return {dot(a, p), dot(b, p), dot(c, p)}; } V back(V p) const { return a * p.x + b * p.y + c * p.z; } };
inline void basis(V n, V &t, V &b) { t = unit(std::fabs(n.z) < .9 ? cross(V(0, 0, 1), n) : cross(V(1, 0, 0), n)); b = cross(n, t); }
// ---- chance
inline uint32_t mixh(uint32_t h, uint32_t v) { h = (h ^ v) * 0x85ebca6bu; h ^= h >> 13; h *= 0xc2b2ae35u; h ^= h >> 16; return h; }
inline uint32_t endh(uint32_t h) { h = (h ^ (h >> 15)) * 0x2c1b3c6du; return h ^ (h >> 13); }
template <class... T> inline uint32_t hash(T... w) { uint32_t h = 0x9e3779b9u; int a[] = {(h = mixh(h, (uint32_t)(int32_t)(w)), 0)...}; (void)a; return endh(h); }
inline D u01(uint32_t h) { return (h + .5) / 4294967296.; }
struct Rng { uint32_t s; D operator()() { s += 0x9e3779b9u; uint32_t z = s; z = (z ^ (z >> 16)) * 0x85ebca6bu; z = (z ^ (z >> 13)) * 0xc2b2ae35u; return u01(z ^ (z >> 16)); } };
inline V ball(D u, D v) { D z = 2 * u - 1, r = std::sqrt(1 - z * z), a = 2 * M_PI * v; return {r * std::cos(a), r * std::sin(a), z}; }
inline M turn(uint32_t s) { V n = ball(u01(hash((int)s, 1)), u01(hash((int)s, 2))); V t, b; basis(n, t, b); D a = 2 * M_PI * u01(hash((int)s, 3)); return {t * std::cos(a) + b * std::sin(a), b * std::cos(a) - t * std::sin(a), n}; }
// value noise, -1..1, quintic
inline D noise(V p, int s) {
  D fx = std::floor(p.x), fy = std::floor(p.y), fz = std::floor(p.z); int i = (int)(int64_t)fx, j = (int)(int64_t)fy, k = (int)(int64_t)fz; D x = p.x - fx, y = p.y - fy, z = p.z - fz;
  auto q = [](D t) { return t * t * t * (t * (t * 6 - 15) + 10); }; x = q(x); y = q(y); z = q(z);
  auto h = [&](int a, int b, int c) { return u01(hash(i + a, j + b, k + c, s)) * 2 - 1; };
  return mix(mix(mix(h(0, 0, 0), h(1, 0, 0), x), mix(h(0, 1, 0), h(1, 1, 0), x), y), mix(mix(h(0, 0, 1), h(1, 0, 1), x), mix(h(0, 1, 1), h(1, 1, 1), x), y), z);
}
// octaves from wavelength L down to the footprint fp; each fades out over an octave as the pixel outgrows it
inline D fbm(V p, D L, D low, D H, D fp, int s) { D a = 1, v = 0; for (int o = 0; L > low; o++, L *= .5, a *= std::pow(.5, H)) { D w = smooth(1.5, 4, L / fp); if (w <= 0) break; v += w * a * noise(p / L + V(17.3 * o, 5.1 * o, 9.7 * o), s + o); } return v; }
inline D smax(D a, D b, D k) { D h = std::max(k - std::fabs(a - b), 0.) / k; return std::max(a, b) + h * h * k * .25; }
inline D smin(D a, D b, D k) { return -smax(-a, -b, k); }
// ---- rows over cores
inline void rows(int h, std::function<void(int)> f) { std::atomic<int> n{0}; std::vector<std::thread> t; int c = std::max(1u, std::thread::hardware_concurrency()); for (int i = 0; i < c; i++) t.emplace_back([&] { for (int y; (y = n++) < h;) f(y); }); for (auto &x : t) x.join(); }
inline void save(const std::string &f, const std::vector<float> &a, int w, int h, int c) { FILE *o = fopen(f.c_str(), "wb"); int d[3] = {w, h, c}; fwrite(d, 4, 3, o); fwrite(a.data(), 4, a.size(), o); fclose(o); }
