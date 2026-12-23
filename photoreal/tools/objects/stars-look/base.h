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
static long long nN, nC, nF, nL, nD, nW; 
#define TALLY(x) x++
#else
#define TALLY(x)
#endif
static f32 Q = 1;          // 1 reference; below 1: fewer steps in proportion, one octave less, no fine strands where nothing is heated
// Gradient noise: zero mean, unit variance (bounded near +-3).
static f32 noise(V p, u32 s) { TALLY(nN);
    f32 X = floorf(p.x), Y = floorf(p.y), Z = floorf(p.z); int i = (int)X, j = (int)Y, k = (int)Z; f32 x = p.x - X, y = p.y - Y, z = p.z - Z;
    f32 u = x * x * x * (x * (x * 6 - 15) + 10), v = y * y * y * (y * (y * 6 - 15) + 10), w = z * z * z * (z * (z * 6 - 15) + 10);
    f32 a = mix(corner(i, j, k, s, x, y, z), corner(i + 1, j, k, s, x - 1, y, z), u), b = mix(corner(i, j + 1, k, s, x, y - 1, z), corner(i + 1, j + 1, k, s, x - 1, y - 1, z), u);
    f32 c = mix(corner(i, j, k + 1, s, x, y, z - 1), corner(i + 1, j, k + 1, s, x - 1, y, z - 1), u), d = mix(corner(i, j + 1, k + 1, s, x, y - 1, z - 1), corner(i + 1, j + 1, k + 1, s, x - 1, y - 1, z - 1), u);
    return mix(mix(a, b, v), mix(c, d, v), w) * 5.2f;
}
static f32 fbm(V p, u32 s, int oct, f32 gain = .5f) {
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
