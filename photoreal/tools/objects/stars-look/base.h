// Shared maths for the stars-look kernels: vectors, integer hashing, noise. Single precision, no state: ports to WGSL line by line.
#pragma once
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
using std::min; using std::max;
typedef float f32; typedef uint32_t u32;
static const f32 PI = 3.14159265f;
struct V { f32 x, y, z; };
static inline V v3(f32 a, f32 b, f32 c) { return {a, b, c}; }
static inline V operator+(V a, V b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
static inline V operator-(V a, V b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
static inline V operator*(V a, f32 s) { return {a.x * s, a.y * s, a.z * s}; }
static inline V operator*(f32 s, V a) { return a * s; }
static inline V operator*(V a, V b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
static inline V &operator+=(V &a, V b) { a = a + b; return a; }
static inline f32 dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V cross(V a, V b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
static inline f32 len(V a) { return sqrtf(dot(a, a)); }
static inline V unit(V a) { return a * (1.f / max(len(a), 1e-20f)); }
static inline V mix(V a, V b, f32 t) { return a + (b - a) * t; }
static inline f32 mix(f32 a, f32 b, f32 t) { return a + (b - a) * t; }
static inline f32 clamp(f32 x, f32 a, f32 b) { return min(max(x, a), b); }
static inline f32 sat(f32 x) { return clamp(x, 0, 1); }
static inline f32 smooth(f32 a, f32 b, f32 x) { f32 t = sat((x - a) / (b - a)); return t * t * (3 - 2 * t); }
static inline f32 sq(f32 x) { return x * x; }
static inline V rotz(V p, f32 a) { f32 c = cosf(a), s = sinf(a); return {c * p.x - s * p.y, s * p.x + c * p.y, p.z}; }
static inline V rotaxis(V p, V k, f32 a) { f32 c = cosf(a), s = sinf(a); return p * c + cross(k, p) * s + k * (dot(k, p) * (1 - c)); }
static inline void frame(V n, V &e, V &f) { e = unit(cross(fabsf(n.z) < .9f ? v3(0, 0, 1) : v3(1, 0, 0), n)); f = cross(n, e); }   // east, north

static inline u32 hash(int i, int j, int k, u32 s) {
    u32 h = (u32)i * 0x8da6b343u ^ (u32)j * 0xd8163841u ^ (u32)k * 0xcb1ab31fu ^ s * 0x9e3779b1u;
    h ^= h >> 15; h *= 0x2c1b3c6du; h ^= h >> 12; h *= 0x297a2d39u; return h ^ (h >> 15);
}
static inline f32 h01(u32 h) { return (h >> 8) * (1.f / 16777216.f); }
static inline f32 rnd(int i, int j, int k, u32 s) { return h01(hash(i, j, k, s)); }
static inline f32 corner(int i, int j, int k, u32 s, f32 x, f32 y, f32 z) {
    u32 h = hash(i, j, k, s);
    return ((h & 1023) * (2 / 1023.f) - 1) * x + (((h >> 10) & 1023) * (2 / 1023.f) - 1) * y + (((h >> 20) & 1023) * (2 / 1023.f) - 1) * z;
}
#ifdef COUNT
static long long nN, nC, nF, nL, nD, nW, nT, nM, nBake;
#define TALLY(x) x++
#else
#define TALLY(x)
#endif
// Work done while tracing curves is counted apart too: it is redone about once an hour of star time, not per pixel.
struct Aside {
#ifdef COUNT
    long long k[6] = {nN, nC, nF, nT, nL, nM}; ~Aside() { nN = k[0]; nC = k[1]; nF = k[2]; nT = k[3]; nL = k[4]; nM = k[5]; }
#endif
};
static f32 Q = 1;          // 1 reference; below 1: fewer steps in proportion, one octave less, no fine strands where nothing is heated
// The fast setting. TILE: noise is read from one shared periodic 128^3 tile (two channels: one octave, and three octaves already summed) instead of computed.
// MAPS: patterns that depend only on a direction (surface light, or anything carried along field lines from their feet) are read from cube maps baked beforehand.
static int TILE = 0, MAPS = 0;
static std::vector<f32> tileA, tileB; static const int TN = 128;
static inline f32 tile_read(const std::vector<f32> &t, V p, u32 s) { TALLY(nT); const f32 k = TN / 16.f; u32 h = s * 0x9e3779b1u; h ^= h >> 15; f32 x = p.x * k + (h & 127), y = p.y * k + ((h >> 7) & 127), z = p.z * k + ((h >> 14) & 127); f32 X = floorf(x), Y = floorf(y), Z = floorf(z); int i = (int)X, j = (int)Y, l = (int)Z; x -= X; y -= Y; z -= Z; auto g = [&](int a, int b, int c) { return t[(((size_t)(c & 127) * TN) + (b & 127)) * TN + (a & 127)]; };
    return mix(mix(mix(g(i, j, l), g(i + 1, j, l), x), mix(g(i, j + 1, l), g(i + 1, j + 1, l), x), y), mix(mix(g(i, j, l + 1), g(i + 1, j, l + 1), x), mix(g(i, j + 1, l + 1), g(i + 1, j + 1, l + 1), x), y), z); }
// Cube map with ch values a texel, bilinear, faces overlapping by a texel.
struct Cube { int n = 0, ch = 0; std::vector<f32> v;
    static V dir(int f, f32 a, f32 b) { V k = v3(0, 0, 0); f32 s = (f & 1) ? -1 : 1; if (f < 2) k = v3(s, a, b); else if (f < 4) k = v3(a, s, b); else k = v3(a, b, s); return unit(k); }
    template <class F> void bake(int N, int C, F fn) { n = N; ch = C; v.assign((size_t)6 * n * n * ch, 0);
#ifdef COUNT
        long long keep[4] = {nN, nC, nF, nT};      // baking is counted apart: it is shared by every pixel and by many frames
#endif
#pragma omp parallel for schedule(dynamic, 8) collapse(2)
        for (int f = 0; f < 6; f++) for (int j = 0; j < N; j++) for (int i = 0; i < N; i++) fn(dir(f, tanf((i * 2.f / (N - 1) - 1) * PI / 4), tanf((j * 2.f / (N - 1) - 1) * PI / 4)), &v[(((size_t)f * n + j) * n + i) * ch]);
#ifdef COUNT
        nBake += ((nN - keep[0]) * 120 + (nC - keep[1]) * 1200 + (nF - keep[2]) * 500 + (nT - keep[3]) * 50); nN = keep[0]; nC = keep[1]; nF = keep[2]; nT = keep[3];
#endif
    }
    void read(V d, f32 *o) const { TALLY(nM); f32 ax = fabsf(d.x), ay = fabsf(d.y), az = fabsf(d.z); int f; f32 a, b, m; if (ax >= ay && ax >= az) { f = d.x < 0; m = ax; a = d.y; b = d.z; } else if (ay >= az) { f = 2 + (d.y < 0); m = ay; a = d.x; b = d.z; } else { f = 4 + (d.z < 0); m = az; a = d.x; b = d.y; }
        f32 x = clamp((atanf(a / m) * 4 / PI * .5f + .5f) * (n - 1), 0, n - 1.001f), y = clamp((atanf(b / m) * 4 / PI * .5f + .5f) * (n - 1), 0, n - 1.001f); int i = (int)x, j = (int)y; x -= i; y -= j; const f32 *q = &v[(((size_t)f * n + j) * n + i) * ch], *r = q + (size_t)n * ch; for (int c = 0; c < ch; c++) o[c] = mix(mix(q[c], q[c + ch], x), mix(r[c], r[c + ch], x), y); } };
static Cube cubeA, cubeB;
// Gradient noise: zero mean, unit variance (bounded near +-3).
static f32 noise(V p, u32 s) { if (TILE) return tile_read(tileA, p, s); TALLY(nN);
    f32 X = floorf(p.x), Y = floorf(p.y), Z = floorf(p.z); int i = (int)X, j = (int)Y, k = (int)Z; f32 x = p.x - X, y = p.y - Y, z = p.z - Z;
    f32 u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10);
    f32 a = mix(corner(i, j, k, s, x, y, z), corner(i + 1, j, k, s, x - 1, y, z), u), b = mix(corner(i, j + 1, k, s, x, y - 1, z), corner(i + 1, j + 1, k, s, x - 1, y - 1, z), u);
    f32 c = mix(corner(i, j, k + 1, s, x, y, z - 1), corner(i + 1, j, k + 1, s, x - 1, y, z - 1), u), d = mix(corner(i, j + 1, k + 1, s, x, y - 1, z - 1), corner(i + 1, j + 1, k + 1, s, x - 1, y - 1, z - 1), u);
    return mix(mix(a, b, v), mix(c, d, v), w) * 5.2f;
}
static f32 fbm(V p, u32 s, int oct, f32 gain = .5f) {
    if (TILE && oct >= 3) { f32 a = tile_read(tileB, p, s); if (oct == 3) return a; f32 g3 = gain * gain * gain, c = tile_read(tileB, p * 8.f, s + 303); return (a + g3 * c) / sqrtf(1 + g3 * g3); }      /* six octaves in two reads */
    f32 a = 1, t = 0, n = 0; if (Q < 1 && oct > 2) oct--;
    for (int o = 0; o < oct; o++) { t += a * noise(p, s + 101 * o); n += a * a; p = v3(p.x * 2.03f + 17.1f, p.y * 2.03f + 5.3f, p.z * 2.03f + 9.7f); a *= gain; }
    return t / sqrtf(n);
}
static V noise3(V p, u32 s) { return {noise(p, s), noise(p + v3(31.7f, 5.1f, 0), s + 7), noise(p + v3(0, 47.3f, 11.9f), s + 13)}; }
// Bright ridges: 1 on zero sheets of noise.
static f32 ridge(V p, u32 s, int oct, f32 gain = .55f, f32 sharp = .9f) {
    f32 a = 1, t = 0, n = 0, w = 1;
    for (int o = 0; o < oct; o++) { f32 r = max(0.f, 1 - fabsf(noise(p, s + 131 * o)) * sharp); r = r * r * r * w; t += a * r; n += a; w = min(1.f, r * 1.6f + .15f); p = v3(p.x * 2.07f + 3.1f, p.y * 2.07f + 11.3f, p.z * 2.07f + 7.7f); a *= gain; }
    return t / n;
}
// A pattern that changes with time and never jumps: two hashed slots, sine and cosine weights keep the variance.
template <class F> static f32 slots(f32 t, f32 life, u32 s, F fn) {
    f32 u = t / life, k = floorf(u), f = u - k; f32 a = cosf(f * PI / 2), b = sinf(f * PI / 2); f32 o = 0;
    if (a > 1e-3f) o += a * fn(s + (u32)((int)k * 7919)); if (b > 1e-3f) o += b * fn(s + (u32)(((int)k + 1) * 7919)); return o;
}
// Convection cells. Sites are born, swell, are squeezed out and replaced; e is the distance to the wall, id the cell's own number.
struct Cell { f32 e, d, id, phase; };
static Cell cells(V p, u32 s, f32 t) { TALLY(nC);
    int i = (int)floorf(p.x), j = (int)floorf(p.y), k = (int)floorf(p.z); f32 a = 9, b = 9; Cell c = {0, 0, 0, 0};
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
        u32 h0 = hash(i + x, j + y, k + z, s); f32 u = t + h01(h0) * 1.f, g = floorf(u), f = u - g; u32 h = hash(i + x, j + y, k + z, s + 31 + (u32)((int)g) * 977u), h2 = h * 0x9e3779b1u ^ (h >> 13);
        V q = v3(x + i + h01(h) - p.x, y + j + h01(h * 0x2c1b3c6du) - p.y, z + k + h01(h2 * 0x297a2d39u) - p.z);
        f32 r = .42f * powf(max(sinf(PI * f), 0.f), .6f) * (.45f + .75f * h01(h2)); f32 d = len(q) - r + .30f;              // additively weighted cells: unequal sizes, curved walls
        if (d < a) { b = a; a = d; c.id = h01(h2 * 0x8da6b343u); c.phase = f; c.d = len(q); } else if (d < b) b = d;
    }
    c.e = b - a; return c;
}

static void make_tiles() { if (!tileA.empty()) return; int hold = TILE; TILE = 0; std::vector<f32> A((size_t)TN * TN * TN), B(A.size());
    auto per = [](V p, u32 s, int P) { f32 X = floorf(p.x), Y = floorf(p.y), Z = floorf(p.z); int i = (int)X, j = (int)Y, k = (int)Z; f32 x = p.x - X, y = p.y - Y, z = p.z - Z; f32 u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10); int M = P - 1; auto c = [&](int a, int b, int d) { return corner((i + a) & M, (j + b) & M, (k + d) & M, s, x - a, y - b, z - d); }; return mix(mix(mix(c(0, 0, 0), c(1, 0, 0), u), mix(c(0, 1, 0), c(1, 1, 0), u), v), mix(mix(c(0, 0, 1), c(1, 0, 1), u), mix(c(0, 1, 1), c(1, 1, 1), u), v), w) * 5.2f; };
#pragma omp parallel for
    for (int k = 0; k < TN; k++) for (int j = 0; j < TN; j++) for (int i = 0; i < TN; i++) { V p = v3(i, j, k) * (16.f / TN); f32 a = per(p, 1, 16); A[((size_t)k * TN + j) * TN + i] = a; B[((size_t)k * TN + j) * TN + i] = (per(p, 2, 16) + .6f * per(p * 2.f, 3, 32) + .36f * per(p * 4.f, 4, 64)) / sqrtf(1 + .36f + .1296f); }
    tileA.swap(A); tileB.swap(B); TILE = hold; }
