// Soft light and reflections as compute passes: portable WGSL, default limits, no ray-tracing hardware, bounded work.
//   first   one pixel in 8 x 8 names the cells it needs (two levels)
//   trace   a fixed number of cells a picture send rays into the stored distances; what they find is kept by direction
//   shade   each pixel: its cell's light over its own facing, corrected by one short ray; one reflection ray through the chain screen, stored distances, cells, sky
//   smooth  an edge-aware blur of the soft light, holes 1, 2, 4, 8
//   finish  colour laid on, everything added
// Bounces come from earlier pictures: a ray that lands on a cell takes the light that cell held last.
struct Params {
  eye: vec4f, ahead: vec4f, right: vec4f, up: vec4f,      // ahead.w: size of a pixel at 1 m
  sun: vec4f, sunlight: vec4f,                            // sun.w: radius, radians
  size: vec4u,                                            // width, height, picture number, cells in the store
  work: vec4u,                                            // cells traced a picture, rays of each (squared side), steps of a cell ray, passes done by smooth
  look: vec4u,                                            // steps: short ray, screen, stored distances for a reflection; 1: short ray on
  cell: vec4f,                                            // pixels to a cell side, -, -, -
  grid: array<vec4f, 6>,                                  // corner of each nested grid, and its step
}
@group(0) @binding(0) var<uniform> P: Params;
@group(0) @binding(1) var<storage, read> G: array<u32>;             // 8 words a pixel: distance; broad facing; facing; colour and open; f0 and gloss roughness; direct light x3 (f32)
@group(0) @binding(2) var<storage, read> W: array<u32>;             // nested grids: distance (f32) then colour and roughness, each SIDE^3 a level; then the sky, 40 x 40 x 4 f32
@group(0) @binding(3) var<storage, read_write> K: array<atomic<u32>>;    // names of the cells, then the pictures each has been traced in
@group(0) @binding(4) var<storage, read_write> C: array<vec4f>;          // 3 a cell: place and pixel size; facing; light sent out
@group(0) @binding(5) var<storage, read_write> M: array<u32>;            // 64 a cell: light by direction, shared-exponent colour
@group(0) @binding(6) var<storage, read_write> L: array<vec4f>;          // 4 a pixel: soft light, its other buffer, reflection, result
@group(0) @binding(7) var<storage, read_write> N: array<atomic<u32>>;    // counters: 0 rays, 1 steps, 2 cells traced, 3 misses, 4 screen steps, 5 screen answers, 6 grid answers, 7 sky answers, 8 reads of cells

const PI = 3.14159265; const SIDE = 64u; const LEVELS = 6u; const RAYS = 64u; const SKY = 40u;

fn hash(a: u32, b: u32, c: u32) -> u32 { var h = a * 0x8da6b343u + b * 0xd8163841u + c * 0x165667b1u; h = (h ^ (h >> 15u)) * 0x2c1b3c6du; h = (h ^ (h >> 12u)) * 0x297a2d39u; return h ^ (h >> 15u); }
fn unit(h: u32) -> f32 { return f32(h >> 8u) / 16777216.0; }
fn unpackDir(v: u32) -> vec3f { let e = unpack2x16snorm(v); var n = vec3f(e, 1.0 - abs(e.x) - abs(e.y)); if (n.z < 0.0) { n = vec3f((1.0 - abs(n.yx)) * select(vec2f(-1.0), vec2f(1.0), n.xy >= vec2f(0.0)), n.z); } return normalize(n); }
fn pack9(c: vec3f) -> u32 { let m = clamp(max(c.x, max(c.y, c.z)), 1e-7, 60000.0); let e = clamp(i32(floor(log2(m))) + 16, 0, 31); let s = exp2(f32(e) - 24.0); let q = vec3u(min(max(c, vec3f(0.0)) / s + 0.5, vec3f(511.0))); return q.x | (q.y << 9u) | (q.z << 18u) | (u32(e) << 27u); }
fn unpack9(v: u32) -> vec3f { return vec3f(f32(v & 511u), f32((v >> 9u) & 511u), f32((v >> 18u) & 511u)) * exp2(f32(v >> 27u) - 24.0); }
fn basis(n: vec3f) -> mat3x3f { let s = select(-1.0, 1.0, n.z >= 0.0); let a = -1.0 / (s + n.z); let b = n.x * n.y * a; return mat3x3f(vec3f(1.0 + s * n.x * n.x * a, s * b, -s * n.x), vec3f(b, s + n.y * n.y * a, -n.y), n); }

// ---- the half sphere laid on a square, equal areas kept
fn mapDir(uv: vec2f) -> vec3f { let a = 2.0 * uv - 1.0; if (all(a == vec2f(0.0))) { return vec3f(0.0, 0.0, 1.0); } var r: f32; var p: f32; if (abs(a.x) > abs(a.y)) { r = a.x; p = PI / 4.0 * a.y / a.x; } else { r = a.y; p = PI / 2.0 - PI / 4.0 * a.x / a.y; } let h = r * sqrt(2.0 - r * r); return vec3f(h * cos(p), h * sin(p), 1.0 - r * r); }
fn texel(d: vec3f) -> u32 { let r = sqrt(max(0.0, 1.0 - d.z)); var p = atan2(d.y, d.x); if (p < -PI / 4.0) { p += 2.0 * PI; } let k = 4.0 / PI; var a: f32; var c: f32; if (p < PI / 4.0) { a = r; c = p * a * k; } else if (p < 3.0 * PI / 4.0) { c = r; a = -(p - PI / 2.0) * c * k; } else if (p < 5.0 * PI / 4.0) { a = -r; c = (p - PI) * a * k; } else { c = -r; a = -(p - 1.5 * PI) * c * k; } return min(7u, u32((c + 1.0) * 4.0)) * 8u + min(7u, u32((a + 1.0) * 4.0)); }

// ---- sky
fn skyAt(d: vec3f) -> vec3f { let h = max(length(d.xy), 1e-6); let s = max(length(P.sun.xy), 1e-6); let c = clamp(dot(d.xy, P.sun.xy) / (h * s), -1.0, 1.0); let u = sqrt(clamp(d.z, 0.0, 1.0)) * (f32(SKY) - 1.001); let v = acos(c) / PI * (f32(SKY) - 1.001); let i = u32(u); let j = u32(v); let a = u - f32(i); let b = v - f32(j); return mix(mix(skyRead(i, j), skyRead(i, j + 1u), b), mix(skyRead(i + 1u, j), skyRead(i + 1u, j + 1u), b), a); }
fn skyRead(i: u32, j: u32) -> vec3f { let o = LEVELS * SIDE * SIDE * SIDE * 2u + (i * SKY + j) * 4u; return vec3f(bitcast<f32>(W[o]), bitcast<f32>(W[o + 1u]), bitcast<f32>(W[o + 2u])); }

// ---- stored distances
/** The finest grid that holds p. */
fn levelOf(p: vec3f) -> u32 { for (var l = 0u; l < LEVELS; l++) { let q = (p - P.grid[l].xyz) / P.grid[l].w; if (all(q > vec3f(1.0)) && all(q < vec3f(f32(SIDE) - 2.0))) { return l; } } return LEVELS; }
fn at(l: u32, q: vec3u) -> u32 { return l * SIDE * SIDE * SIDE * 2u + (q.z * SIDE + q.y) * SIDE + q.x; }
fn clear(p: vec3f, l: u32) -> f32 { let g = (p - P.grid[l].xyz) / P.grid[l].w; let i = vec3u(g); let f = g - vec3f(i); var v: array<f32, 8>; for (var k = 0u; k < 8u; k++) { v[k] = bitcast<f32>(W[at(l, i + vec3u(k & 1u, (k >> 1u) & 1u, k >> 2u))]); } let a = mix(vec4f(v[0], v[2], v[4], v[6]), vec4f(v[1], v[3], v[5], v[7]), f.x); let b = mix(a.xz, a.yw, f.y); return mix(b.x, b.y, f.z); }
fn facing(p: vec3f, l: u32) -> vec3f { let e = P.grid[l].w * 0.75; return normalize(vec3f(clear(p + vec3f(e, 0.0, 0.0), l) - clear(p - vec3f(e, 0.0, 0.0), l), clear(p + vec3f(0.0, e, 0.0), l) - clear(p - vec3f(0.0, e, 0.0), l), clear(p + vec3f(0.0, 0.0, e), l) - clear(p - vec3f(0.0, 0.0, e), l)) + vec3f(0.0, 0.0, 1e-6)); }
/** Matte rock sends more of the sun back toward it than away (EON): how much more, or less, toward v than on average. r: roughness. */
fn shape(r: f32, n: vec3f, l: vec3f, v: vec3f) -> f32 { let a = max(dot(n, l), 0.0); let b = max(dot(n, v), 0.0); let s = dot(l, v) - a * b; var q = s; if (s > 0.0) { q = s / max(max(a, b), 1e-3); } return max(1.0 + r * q, 0.0) / (1.0 + 0.0724882 * r); }
fn roughAt(p: vec3f, l: u32) -> f32 { let g = vec3u((p - P.grid[l].xyz) / P.grid[l].w + 0.5); return unpack4x8unorm(W[at(l, g) + SIDE * SIDE * SIDE]).w; }
fn colourAt(p: vec3f, l: u32) -> vec3f { let g = vec3u((p - P.grid[l].xyz) / P.grid[l].w + 0.5); return unpack4x8unorm(W[at(l, g) + SIDE * SIDE * SIDE]).xyz; }
struct Hit { t: f32, level: u32 }   // t < 0: nothing met
/** At most `steps` steps. A ray that runs out of steps counts as met where it stands: it was skimming a surface. */
fn march(o: vec3f, d: vec3f, t0: f32, far: f32, steps: u32) -> Hit { var t = t0; atomicAdd(&N[0], 1u); for (var i = 0u; i < steps; i++) { let p = o + d * t; let l = levelOf(p); if (l == LEVELS || t > far) { atomicAdd(&N[1], i); return Hit(-1.0, 0u); } let v = P.grid[l].w; let g = clear(p, l); if (g < 0.12 * v) { atomicAdd(&N[1], i + 1u); return Hit(t, l); } t += max(g, 0.3 * v); } atomicAdd(&N[1], steps); let l = levelOf(o + d * t); if (l == LEVELS) { return Hit(-1.0, 0u); } return Hit(t, l); }
fn sunny(p: vec3f, n: vec3f, l: u32, steps: u32) -> f32 { let m = dot(n, P.sun.xyz); if (m <= 0.0 || P.sun.z <= 0.0) { return 0.0; } let v = P.grid[l].w; if (march(p + n * 0.5 * v, P.sun.xyz, 0.4 * v, 1e4, steps).t >= 0.0) { return 0.0; } return m; }

// ---- cells
fn cap() -> u32 { return P.size.w; }
fn side(fp: f32, j: f32) -> f32 { return exp2(round(log2(P.cell.x * fp) + j)); }
fn nameOf(p: vec3f, n: vec3f, s: f32) -> u32 { let q = vec3i(floor(p / s)); let a = abs(n); var f = 4u + u32(n.z < 0.0); if (a.x > a.y && a.x > a.z) { f = u32(n.x < 0.0); } else if (a.y > a.z) { f = 2u + u32(n.y < 0.0); } return hash(hash(bitcast<u32>(q.x), bitcast<u32>(q.y), 7u), bitcast<u32>(q.z), (bitcast<u32>(i32(log2(s) + 64.5)) * 8u + f)) | 1u; }
fn find(name: u32) -> i32 { atomicAdd(&N[8], 1u); var i = (name >> 7u) & (cap() - 1u); for (var q = 0u; q < 16u; q++) { let k = atomicLoad(&K[i]); if (k == name) { return i32(i); } if (k == 0u) { return -1; } i = (i + 1u) & (cap() - 1u); } return -1; }
fn ask(p: vec3f, n: vec3f, s: f32) -> i32 { var c = find(nameOf(p, n, s)); if (c < 0) { c = find(nameOf(p, n, s * 2.0)); } if (c < 0) { c = find(nameOf(p, n, s * 0.5)); } return c; }
fn claim(p: vec3f, n: vec3f, s: f32, fp: f32) -> i32 { let name = nameOf(p, n, s); var i = (name >> 7u) & (cap() - 1u); for (var q = 0u; q < 16u; q++) { let r = atomicCompareExchangeWeak(&K[i], 0u, name); if (r.exchanged) { C[i * 3u] = vec4f(p, fp); C[i * 3u + 1u] = vec4f(n, s); C[i * 3u + 2u] = vec4f(0.0); return i32(i); } if (r.old_value == name) { return i32(i); } if (r.old_value != 0u) { i = (i + 1u) & (cap() - 1u); } } return -1; }

struct Pixel { t: f32, p: vec3f, g: vec3f, n: vec3f, rho: vec3f, open: f32, f0: vec3f, a: f32, direct: vec3f, d: vec3f, fp: f32 }
fn rayOf(x: vec2f) -> vec3f { let q = (x - 0.5 * vec2f(P.size.xy)) * P.ahead.w; return normalize(P.ahead.xyz + P.right.xyz * q.x - P.up.xyz * q.y); }
fn pixel(i: vec2u) -> Pixel { let o = (i.y * P.size.x + i.x) * 8u; var q: Pixel; q.t = bitcast<f32>(G[o]); q.d = rayOf(vec2f(i) + 0.5); q.p = P.eye.xyz + q.d * q.t; q.g = unpackDir(G[o + 1u]); q.n = unpackDir(G[o + 2u]); let c = unpack4x8unorm(G[o + 3u]); q.rho = c.xyz * c.xyz; q.open = c.w; let f = unpack4x8unorm(G[o + 4u]); q.f0 = f.xyz; q.a = max(f.w, 0.02); q.direct = vec3f(bitcast<f32>(G[o + 5u]), bitcast<f32>(G[o + 6u]), bitcast<f32>(G[o + 7u])); q.fp = P.ahead.w * q.t; return q; }

@compute @workgroup_size(8, 8) fn first(@builtin(global_invocation_id) id: vec3u) {
  let h = hash(id.x, id.y, P.size.z); let i = id.xy * 8u + vec2u(h & 7u, (h >> 3u) & 7u); if (any(i >= P.size.xy)) { return; } let q = pixel(i); if (q.t <= 0.0) { return; }
  let s = side(q.fp, unit(hash(h, 1u, 2u)) - 0.5); let p = q.p + q.g * 0.05 * s; claim(p, q.g, s, q.fp); claim(p, q.g, s * 2.0, q.fp * 2.0);
}

/** Only cells in sight name the cells their rays meet (kept with a negative pixel size); those name none, so the store stays bounded.
    A share of all cells, chosen by turn: never more than P.work.x of them do any work. */
@compute @workgroup_size(64) fn trace(@builtin(global_invocation_id) id: vec3u) {
  let c = id.x; if (c >= cap() || atomicLoad(&K[c]) == 0u) { return; } let seen = atomicLoad(&K[cap() + c]);
  if (seen > 0u && unit(hash(c, P.size.z, 9u)) > P.cell.y) { return; }                             // new cells first; old ones by turn
  if (atomicAdd(&N[2], 1u) >= P.work.x) { return; }
  let a = C[c * 3u]; let g = C[c * 3u + 1u]; let n = g.xyz; let B = basis(n); let n2 = P.work.y * P.work.y; let step = 8u / P.work.y; var sum = vec3f(0.0); var w = 0.0; let keep = 1.0 / f32(min(seen + 1u, 8u));
  let l0 = levelOf(a.xyz); var step0 = 0.0; if (l0 < LEVELS) { step0 = P.grid[l0].w; } var start = a.xyz; for (var q = 0u; q < 3u && l0 < LEVELS; q++) { let away = 0.35 * step0 - clear(start, l0); if (away <= 0.0) { break; } start += n * min(away, step0); }   // the stored shape is blunter than the picture's: stand clear of it
  for (var i = 0u; i < n2; i++) { let h = hash(i, c, P.size.z); let cellUv = vec2f(f32(i % P.work.y), f32(i / P.work.y)); let uv = (cellUv + vec2f(unit(h), unit(hash(h, 3u, 1u)))) / f32(P.work.y); let l = mapDir(uv); let mid = mapDir((cellUv + 0.5) / f32(P.work.y)).z; let d = B * l; var r = vec3f(0.0);
    let hit = march(start, d, max(0.5 * g.w, 0.3 * step0), 1e4, P.work.z); if (hit.t < 0.0) { if (d.z > 0.0) { r = skyAt(d); } } else { let p = start + d * hit.t; let m = facing(p, hit.level); let rho = colourAt(p, hit.level); r = rho / PI * P.sunlight.xyz * sunny(p, m, hit.level, P.work.z); let s = side(max(abs(a.w), 0.4 * hit.t / P.cell.x), 0.0); var k = ask(p, m, s); if (k < 0 && a.w > 0.0) { k = claim(p, m, s, -s / P.cell.x); } if (k >= 0) { r += C[u32(k) * 3u + 2u].xyz; } }
    r *= l.z / mid; sum += r * mid; w += mid; let tx = (i % P.work.y) * step; let ty = (i / P.work.y) * step; for (var y = 0u; y < step; y++) { for (var x = 0u; x < step; x++) { let o = c * RAYS + (ty + y) * 8u + tx + x; M[o] = pack9(mix(unpack9(M[o]), r, keep)); } } }
  let l = levelOf(a.xyz); var rho = vec3f(0.3); if (l < LEVELS) { rho = colourAt(a.xyz, l); } C[c * 3u + 2u] = vec4f(mix(C[c * 3u + 2u].xyz, rho * sum / w, keep), 1.0); atomicAdd(&K[cap() + c], 1u);   // bounced light only: a ray that lands here finds the sun for itself
}

/** Light on a face turned to n, over pi, from cell c. */
fn arriving(c: u32, n: vec3f) -> vec3f { let g = C[c * 3u + 1u].xyz; let m = transpose(basis(g)) * n; var e = vec3f(0.0); var w = 0.0; for (var i = 0u; i < RAYS; i += 1u) { let d = mapDir((vec2f(f32(i & 7u), f32(i >> 3u)) + 0.5) / 8.0); let k = max(dot(d, m), 0.0); w += k; e += k * unpack9(M[c * RAYS + i]); } let low = 0.5 * (1.0 - m.z); return e / max(w, 1e-4) * (1.0 - low) + low * C[c * 3u + 2u].xyz; }
fn lightFrom(c: u32, d: vec3f) -> vec3f { let l = transpose(basis(C[c * 3u + 1u].xyz)) * d; if (l.z <= 0.0) { return C[c * 3u + 2u].xyz; } return unpack9(M[c * RAYS + texel(l)]); }
/** Everything a lit place sends out toward v: the sun there, and the cell's bounced light. */
fn sent(p: vec3f, n: vec3f, l: u32, fp: f32, v: vec3f) -> vec3f { var r = colourAt(p, l) / PI * P.sunlight.xyz * sunny(p, n, l, P.look.z) * shape(roughAt(p, l), n, P.sun.xyz, v); let c = ask(p, n, side(fp, 0.0)); if (c >= 0) { r += C[u32(c) * 3u + 2u].xyz; } else { atomicAdd(&N[3], 1u); } return r; }

struct Seen { hit: bool, sure: f32, light: vec3f }
/** Along a reflected ray on the picture itself. sure: 0 near the picture's edge or where the ray passes behind something, so that the next answer takes over smoothly. */
fn screen(o: vec3f, d: vec3f, start: f32, seed: f32) -> Seen { var t = start * (1.0 + seed); var last = t; for (var i = 0u; i < P.look.y; i++) { atomicAdd(&N[4], 1u); let v = o + d * t - P.eye.xyz; let z = dot(v, P.ahead.xyz); if (z <= 0.01) { break; } let x = vec2f(dot(v, P.right.xyz), -dot(v, P.up.xyz)) / (z * P.ahead.w) + 0.5 * vec2f(P.size.xy); if (any(x < vec2f(0.0)) || any(x >= vec2f(P.size.xy))) { break; } let o2 = (u32(x.y) * P.size.x + u32(x.x)); let s = bitcast<f32>(G[o2 * 8u]); let r = length(v); let behind = r - s; let thick = 0.06 * r + (t - last); if (s > 0.0 && behind > 0.0) { if (behind < thick) { let e = min(x, vec2f(P.size.xy) - x) / (0.08 * vec2f(P.size.xy)); let q = pixel(vec2u(x)); let sure = clamp(min(e.x, e.y), 0.0, 1.0) * smoothstep(1.0, 0.5, behind / thick) * smoothstep(-0.1, 0.15, -dot(q.g, d)); let turn = shape(q.a, q.n, P.sun.xyz, -d) / max(shape(q.a, q.n, P.sun.xyz, -q.d), 0.1);   // the picture holds the sun's light toward the eye; the ray looks from elsewhere
      return Seen(true, sure, q.direct * turn + q.rho * q.open * L[o2 * 4u].xyz); } break; } last = t; t *= 1.0 + 6.0 / f32(P.look.y); } return Seen(false, 0.0, vec3f(0.0)); }

// ---- the law of law.ts: the same table, the same matte formula
fn tab(k: u32) -> f32 { return bitcast<f32>(W[LEVELS * SIDE * SIDE * SIDE * 2u + SKY * SKY * 4u + k]); }
/** Share of light the gloss returns when seen at cosine m, later bounces between facets included. The table: 24 x 24 of A, then of B, then 24 means. */
fn albedoGloss(f0: vec3f, a: f32, m: f32) -> vec3f { let u = sqrt(clamp(a, 0.0, 1.0)) * 23.0; let v = clamp(m, 0.0, 1.0) * 23.0; let i = min(u32(u), 22u); let j = min(u32(v), 22u); let s = u - f32(i); let t = v - f32(j); let o = i * 24u + j;
  let A = mix(mix(tab(o), tab(o + 1u), t), mix(tab(o + 24u), tab(o + 25u), t), s); let B = mix(mix(tab(576u + o), tab(577u + o), t), mix(tab(600u + o), tab(601u + o), t), s); let mean = mix(tab(1152u + i), tab(1153u + i), s); let f = f0 + (1.0 - f0) / 21.0; return f0 * A + B + (1.0 - A - B) * f * f * mean / (1.0 - f * (1.0 - mean)); }
/** Matte light returned in even light, before the gloss takes its share (EON). */
fn albedoMatte(rho: vec3f, r: f32, m: f32) -> vec3f { let q = 1.0 - clamp(m, 0.0, 1.0); let A = 1.0 / (1.0 + 0.28779343 * r); let e = A * (1.0 + r * q * (0.0571085289 + q * (0.491881867 + q * (-0.332181442 + q * 0.0714429953)))); let avg = A * (1.0 + 0.07248821 * r); return rho * e + rho * rho * avg / (1.0 - rho * (1.0 - avg)) * (1.0 - e); }
@compute @workgroup_size(8, 8) fn shade(@builtin(global_invocation_id) id: vec3u) {
  if (any(id.xy >= P.size.xy)) { return; } let at0 = (id.y * P.size.x + id.x) * 4u; let q = pixel(id.xy); if (q.t <= 0.0) { L[at0] = vec4f(0.0); L[at0 + 2u] = vec4f(0.0); return; }
  let h = hash(id.x, id.y, P.size.z * 7u + 3u); let j = vec4f(unit(h), unit(hash(h, 1u, 1u)), unit(hash(h, 2u, 1u)), unit(hash(h, 3u, 1u))); let s = side(q.fp, j.x - 0.5); var jit = (j.yzw - 0.5) * s; jit -= q.g * dot(jit, q.g); var c = ask(q.p + q.g * 0.05 * s + jit, q.g, s); if (c < 0) { c = ask(q.p + q.g * 0.05 * s, q.g, s); }
  var e = vec3f(0.0); var told = 0.0; let lift = q.p + q.g * 1.5 * q.fp;
  if (c >= 0) { e = arriving(u32(c), q.n); told = 1.0;
    if (P.look.w == 1u) { let z = 2.0 * j.y - 1.0; let a = 2.0 * PI * j.z; let d = normalize(q.n + vec3f(sqrt(1.0 - z * z) * vec2f(cos(a), sin(a)), z) * 0.999); let near = screenNear(lift, d, s); if (near.x >= 0.0) { let p = u32(near.y); let r = L[p * 4u + 3u].xyz; e += r - lightFrom(u32(c), d); } } } else { atomicAdd(&N[3], 1u); }
  L[at0] = vec4f(e, told);
  // one reflection ray
  let o = -q.d; let mo = max(dot(q.n, o), 0.02); let F = albedoGloss(q.f0, q.a, mo); var g = vec3f(0.0); var who = -1.0;   // who answered: -1 no ray, 0 stored distances or sky, up to 1 the picture
  if (max(F.x, max(F.y, F.z)) > 0.004) { let B = basis(q.n); let v = transpose(B) * o; let hv = facet(v, q.a, j.zw); let r = B * reflect(-v, hv); var d = r; let b = dot(d, q.g); if (b < 0.02) { d = normalize(d + (0.03 - b) * q.g); }
    if (q.a > 0.55) { if (c >= 0) { g = lightFrom(u32(c), d); } } else {
      let see = screen(lift, d, 3.0 * q.fp + 0.01, j.x); if (see.hit) { atomicAdd(&N[5], 1u); g = see.light * see.sure; } who = see.sure;
      if (see.sure < 0.999) { let l0 = levelOf(lift); var v0 = 0.0; if (l0 < LEVELS) { v0 = P.grid[l0].w; } let m = march(lift + q.g * v0, d, v0, 1e4, P.look.z); var x: vec3f; if (m.t >= 0.0) { atomicAdd(&N[6], 1u); let p = lift + d * m.t; x = sent(p, facing(p, m.level), m.level, q.fp + m.t * (P.ahead.w + 0.7 * q.a * q.a), -d); } else { atomicAdd(&N[7], 1u); x = skyAt(vec3f(d.xy, max(d.z, 0.001))); } g += (1.0 - see.sure) * x; } }
    g *= F * q.open; }
  L[at0 + 2u] = vec4f(g, who);
}
/** The short ray, on the picture: x the distance or -1, y the pixel met. */
fn screenNear(o: vec3f, d: vec3f, far: f32) -> vec2f { for (var i = 1u; i <= P.look.x; i++) { atomicAdd(&N[4], 1u); let k = f32(i) / f32(P.look.x); let t = far * k * k; let v = o + d * t - P.eye.xyz; let z = dot(v, P.ahead.xyz); if (z <= 0.01) { return vec2f(-1.0); } let x = vec2f(dot(v, P.right.xyz), -dot(v, P.up.xyz)) / (z * P.ahead.w) + 0.5 * vec2f(P.size.xy); if (any(x < vec2f(0.0)) || any(x >= vec2f(P.size.xy))) { return vec2f(-1.0); } let p = u32(x.y) * P.size.x + u32(x.x); let s = bitcast<f32>(G[p * 8u]); let b = length(v) - s; if (s > 0.0 && b > 0.0 && b < 0.5 * far) { return vec2f(t, f32(p)); } } return vec2f(-1.0); }
fn facet(v: vec3f, a: f32, u: vec2f) -> vec3f { let s = normalize(vec3f(a * v.xy, v.z)); let q = length(s.xy); var t = vec3f(1.0, 0.0, 0.0); if (q > 1e-6) { t = vec3f(-s.y, s.x, 0.0) / q; } let b = cross(s, t); let r = sqrt(u.x); let p = 2.0 * PI * u.y; let c = r * cos(p); let k = 0.5 * (1.0 + s.z); let e = (1.0 - k) * sqrt(max(0.0, 1.0 - c * c)) + k * r * sin(p); let n = c * t + e * b + sqrt(max(0.0, 1.0 - c * c - e * e)) * s; return normalize(vec3f(a * n.xy, max(1e-5, n.z))); }

fn blur(id: vec2u, hole: i32, src: u32, dst: u32) { if (any(id >= P.size.xy)) { return; } let q = pixel(id); let o = (id.y * P.size.x + id.x) * 4u; if (q.t <= 0.0) { return; } var e = vec4f(0.0); var w = 0.0; for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) { let i = vec2i(id) + vec2i(x, y) * hole; if (any(i < vec2i(0)) || any(i >= vec2i(P.size.xy))) { continue; } let p = (u32(i.y) * P.size.x + u32(i.x)); let t = bitcast<f32>(G[p * 8u]); let v = L[p * 4u + src]; if (t <= 0.0 || v.w <= 0.0) { continue; } let c = max(dot(q.g, unpackDir(G[p * 8u + 1u])), 0.0); let k = f32((2 - abs(x)) * (2 - abs(y))) * pow(c, 16.0) * exp(-abs(t - q.t) / q.t * 60.0 / f32(hole + 1)); w += k; e += k * vec4f(v.xyz, 1.0); } } if (w > 0.0) { L[o + dst] = vec4f(e.xyz / w, 1.0); } else { L[o + dst] = L[o + src]; } }
@compute @workgroup_size(8, 8) fn smooth0(@builtin(global_invocation_id) id: vec3u) { blur(id.xy, 1, 0u, 1u); }
@compute @workgroup_size(8, 8) fn smooth1(@builtin(global_invocation_id) id: vec3u) { blur(id.xy, 2, 1u, 0u); }
@compute @workgroup_size(8, 8) fn smooth2(@builtin(global_invocation_id) id: vec3u) { blur(id.xy, 4, 0u, 1u); }
@compute @workgroup_size(8, 8) fn smooth3(@builtin(global_invocation_id) id: vec3u) { blur(id.xy, 8, 1u, 0u); }
@compute @workgroup_size(8, 8) fn finish(@builtin(global_invocation_id) id: vec3u) { if (any(id.xy >= P.size.xy)) { return; } let i = id.y * P.size.x + id.x; let q = pixel(id.xy); if (q.t <= 0.0) { L[i * 4u + 3u] = vec4f(skyAt(vec3f(q.d.xy, max(q.d.z, 0.0))), 0.0); return; } let mo = max(dot(q.n, -q.d), 0.02); let a = q.open / (1.0 - q.rho * (1.0 - q.open)); L[i * 4u + 3u] = vec4f(q.direct + albedoMatte(q.rho, q.a, mo) * a * (1.0 - albedoGloss(q.f0, q.a, mo)) * max(L[i * 4u].xyz, vec3f(0.0)) + L[i * 4u + 2u].xyz, 1.0); }
