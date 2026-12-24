// Pages of ground, each made from its coarser page and what is new at its own size. The points' functions are also run by the
// processor from this same text (tools/wgsl-twin.mjs), so they keep to numbers, vectors, loops and storage. Lengths in m.
//
// What has a fold in it (a ridge's crest, a crater's rim, a bed's edge) is never read from the coarser page, which would round it: it is worked
// out from its own few numbers at the coarser page's nodes, taken off, and worked out again at this page's. Only the smooth rest is inherited.

// The state of a point, 16 bytes (GROUND-STATE.md): what the ground is before light. One packing, state_put.
struct State {
  height: i32,       // top of the ground, cover included, in steps of 1 / 65536 m
  rough: f32,        // relief still to come below this size, 0 to 1; 0: nothing finer may change it
  age: f32,          // impacts gathered: craters over 1 km a km^2
  rock_a: u32, rock_b: u32, share_b: f32,   // rows of the substances
  cover: f32,        // sand and soil that settle here, 0 to 1
  grain: f32,        // 0 dust to 1 coarse sand
  cover_kind: u32,   // row of the substances
  open: f32,         // to the wind, a mean over its directions, 0 to 1
  broken: f32,       // bare broken rock: half where a rim's rubble covers what it can, more where it is fresh (bare_of)
  iron: f32,
  drained: f32,      // logarithm of the area that drains through, 0 to 1
}
struct Band { cell: vec3i, seed: i32, rest: vec3f, inv: f32, rms: f32, weight: f32, ridge: u32, pad: u32 }
// Craters of one doubling of width: `size` of their cells, `d` the least width, mean number a cell, slope of the law of widths, longest age,
// the count of cells looked through from `cell` on, and how old a crater's rays get.
struct Octave { cell: vec3i, seed: i32, rest: vec3f, size: f32, cells: vec3u, number: i32, d: f32, mean: f32, slope: f32, life: f32, fade: f32, pad0: u32, pad1: u32, pad2: u32 }
struct Job {
  at: vec3f, radius: f32,            // the page's middle as a unit vector
  axis: u32, way: f32, u: f32, v: f32,        // its face and place on it
  step: f32, texel: f32, quarter: vec2i,      // face coordinates between nodes; m; which quarter of the coarser page
  node: vec2i, parent: u32, slot: u32,        // the first node's number on the face; slots of the states
  ridges: u32, octaves: u32, wet: vec2f,       // ages between which water still ran
  scale: f32, wear: f32, least: f32, seed: i32,        // widths as of the Moon's craters; wear of a crater 1 km wide at age 1; least width
  ridge_rest: f32, fine_rest: f32, above: f32, pad1: f32,   // slopes too small for the texel, as variance over amplitude squared; m that all finer pages can add at most
  name: vec4u,                       // the page's head: ball, face and level, i, j, when it began to come
  wind: vec3f, pad2: f32,            // the way it blows, and how steadily
  waves: u32, folds: f32, wide: u32, pad4: u32,        // bands of fine relief; ridges so wide that they are smooth here; craters under this width are worked out anew wherever they reach, wider ones at their rims
  band: array<Band, 16>, octave: array<Octave, 16>,    // the ridges first, all of them, then the fine relief that is new at this size
  craters_rest: array<vec4f, 64>,             // the same of craters, by the age's 256 steps
  lie: array<vec4f, 81>,                      // of the beds, at every eighth node: their height under the ground's own, m; their tilt; depth where they end
  cause: array<vec4f, 81>,                    // likewise: how rough the country is, and its age before any crater
}
@group(0) @binding(0) var<storage, read> jobs: array<Job>;
@group(0) @binding(1) var<storage, read> ways: array<f32>;          // the 256 gradients of the noise
@group(0) @binding(2) var<storage, read_write> state: array<u32>;   // MAKE_ACROSS^2 points a slot, 4 words each
@group(0) @binding(3) var<storage, read_write> craters: array<u32>; // CRATERS a job, CRATER words each: foot from the page's middle, radius, age, depth, rim, share left, fill, how complex, name, freshness (below 0: wide, and here only for what it covers)
@group(0) @binding(4) var<storage, read_write> counts: array<atomic<u32>>;   // craters of each job
@group(0) @binding(5) var<storage, read> weathered: array<f32>;     // land/weathered.ts
@group(0) @binding(7) var<storage, read_write> made: array<u32>;     // MADE words a job (make-passes.wgsl); from FOLDS on, the folded relief at the coarser page's nodes

const MAKE_ACROSS = 72;     // 64 cells, 4 nodes more on every side
const MAKE_MARGIN = 4;
const CRATERS = 1024u;
const CRATER = 12u;
const REACH = 3.0;          // ejecta to three radii
const AGE_LEAST = 1e-6;
const MADE = 52544u;        // 64 + 4 * 128 * 68 + 2 * 68 * 68 + FOLD_ACROSS^2 + 3 * 11 * 11 + 100 * TILE, to a multiple of 64
const FOLDS = 44128u;
const SLOPES_AT = 45728u;
const TILES = 46096u;
const TILE = 64u;           // the number of craters and their places in the list
const FOLD_ACROSS = 40;     // the coarser page's nodes under this one, from 3 before its first
const HITS = 40u;
var<private> job: u32;

fn sat(x: f32) -> f32 { return clamp(x, 0.0, 1.0); }
// Smoothstep with its ends in either order.
fn smooth_to(a: f32, b: f32, x: f32) -> f32 { let t = sat((x - a) / (b - a)); return t * t * (3.0 - 2.0 * t); }
fn shown(wave: f32, texel: f32) -> f32 { return smooth_to(2.0, 4.0, wave / texel); }
fn hash4(x: i32, y: i32, z: i32, w: i32) -> u32 {
  var h = bitcast<u32>(x) * 0x8da6b343u + bitcast<u32>(y) * 0xd8163841u + bitcast<u32>(z) * 0xcb1ab31fu + bitcast<u32>(w) * 0x165667b1u;
  h = (h ^ (h >> 15u)) * 0x2c1b3c6du;
  h = (h ^ (h >> 12u)) * 0x297a2d39u;
  return h ^ (h >> 15u);
}
var<private> chance: u32;
fn draw() -> f32 {
  chance = chance * 0x2c9277b5u + 0x3c6ef35fu;
  var h = chance;
  h = (h ^ (h >> 16u)) * 0x7feb352du;
  h = (h ^ (h >> 15u)) * 0x4cf5ad43u;
  return f32(h ^ (h >> 16u)) / 4294967296.0;
}
// Gradient noise of unit variance and its gradient, at cell + p.
fn noise(cell: vec3i, p: vec3f, seed: i32) -> vec4f {
  let base = floor(p);
  let c = cell + vec3i(i32(base.x), i32(base.y), i32(base.z));
  let g = p - base;
  let u = g * g * g * (g * (g * 6.0 - 15.0) + 10.0);
  let du = 30.0 * g * g * (g - 1.0) * (g - 1.0);
  var s = vec4f(0.0);
  for (var k = 0; k < 8; k++) {
    let a = k & 1;
    let b = (k >> 1u) & 1;
    let d = k >> 2u;
    let h = 3u * (hash4(c.x + a, c.y + b, c.z + d, seed) & 255u);
    let w = vec3f(ways[h], ways[h + 1u], ways[h + 2u]);
    let val = w.x * (g.x - f32(a)) + w.y * (g.y - f32(b)) + w.z * (g.z - f32(d));
    let wx = select(1.0 - u.x, u.x, a == 1);
    let wy = select(1.0 - u.y, u.y, b == 1);
    let wz = select(1.0 - u.z, u.z, d == 1);
    let q = wx * wy * wz;
    s.w += q * val;
    s.x += q * w.x + select(-du.x, du.x, a == 1) * wy * wz * val;
    s.y += q * w.y + select(-du.y, du.y, b == 1) * wx * wz * val;
    s.z += q * w.z + select(-du.z, du.z, d == 1) * wx * wy * val;
  }
  return s * 5.2423;
}

// The same noise without its gradient, at half the work.
fn level_of(p: vec3f, seed: i32) -> f32 {
  let base = floor(p);
  let c = vec3i(i32(base.x), i32(base.y), i32(base.z));
  let g = p - base;
  let u = g * g * g * (g * (g * 6.0 - 15.0) + 10.0);
  var s = 0.0;
  for (var k = 0; k < 8; k++) {
    let a = k & 1;
    let b = (k >> 1u) & 1;
    let d = k >> 2u;
    let h = 3u * (hash4(c.x + a, c.y + b, c.z + d, seed) & 255u);
    s += select(1.0 - u.x, u.x, a == 1) * select(1.0 - u.y, u.y, b == 1) * select(1.0 - u.z, u.z, d == 1)
      * (ways[h] * (g.x - f32(a)) + ways[h + 1u] * (g.y - f32(b)) + ways[h + 2u] * (g.z - f32(d)));
  }
  return s * 5.2423;
}

fn byte_at(w: u32, k: u32) -> f32 { return f32((w >> (8u * k)) & 255u) / 255.0; }
fn age_code(age: f32) -> f32 { return sat(log2(max(age, AGE_LEAST) / AGE_LEAST) / 21.0); }
fn state_at(slot: u32, x: i32, y: i32) -> State {
  let o = 4u * (slot * u32(MAKE_ACROSS * MAKE_ACROSS) + u32((y + MAKE_MARGIN) * MAKE_ACROSS + x + MAKE_MARGIN));
  let a = state[o + 1u];
  let b = state[o + 2u];
  let c = state[o + 3u];
  var s: State;
  s.height = bitcast<i32>(state[o]);
  s.rough = byte_at(a, 0u); s.age = AGE_LEAST * exp2(21.0 * byte_at(a, 1u)); s.rock_a = (a >> 16u) & 255u; s.rock_b = a >> 24u;
  s.share_b = byte_at(b, 0u); s.cover = byte_at(b, 1u); s.grain = byte_at(b, 2u); s.cover_kind = b >> 24u;
  s.open = byte_at(c, 0u); s.broken = byte_at(c, 1u); s.iron = byte_at(c, 2u); s.drained = byte_at(c, 3u);
  return s;
}
// Rounded up or down by chance, the same for a node in every page that has it: a slow change stays one, and shows no steps after many levels.
fn byte_of(x: f32, dither: u32, k: u32) -> u32 { return u32(clamp(floor(x * 255.0 + f32((dither >> (4u * k)) & 15u) / 16.0 + 0.03125), 0.0, 255.0)) << (8u * (k % 4u)); }
fn state_put(slot: u32, x: i32, y: i32, s: State) {
  let o = 4u * (slot * u32(MAKE_ACROSS * MAKE_ACROSS) + u32((y + MAKE_MARGIN) * MAKE_ACROSS + x + MAKE_MARGIN));
  let d = hash4(jobs[job].node.x + x, jobs[job].node.y + y, i32(jobs[job].axis), 77);
  let e = hash4(jobs[job].node.x + x, jobs[job].node.y + y, i32(jobs[job].axis), 78);
  state[o] = bitcast<u32>(s.height);
  // What is nothing or all stays so.
  state[o + 1u] = byte_of(s.rough, select(d, 0u, s.rough <= 0.0), 0u) | byte_of(age_code(s.age), d, 1u) | (s.rock_a << 16u) | (s.rock_b << 24u);
  state[o + 2u] = byte_of(s.share_b, d, 4u) | byte_of(s.cover, d, 5u) | byte_of(s.grain, d, 6u) | (s.cover_kind << 24u);
  state[o + 3u] = byte_of(s.open, e, 0u) | byte_of(s.broken, e, 1u) | byte_of(s.iron, e, 2u) | byte_of(s.drained, e, 3u);
}

// A node's way from the page's middle, m, without taking two like numbers from each other.
fn way_to(x: f32, y: f32) -> vec3f {
  let u = jobs[job].u;
  let v = jobs[job].v;
  let du = (x - 32.0) * jobs[job].step;
  let dv = (y - 32.0) * jobs[job].step;
  let whole = sqrt(1.0 + u * u + v * v);
  let more = 2.0 * (u * du + v * dv) + du * du + dv * dv;
  let long = sqrt(whole * whole + more);
  let grown = more / (long + whole);
  var q = jobs[job].at * -grown;
  q[(jobs[job].axis + 1u) % 3u] += du;
  q[(jobs[job].axis + 2u) % 3u] += dv;
  return q * (jobs[job].radius / long);
}

// ---- craters: listed once a page, in any order

// Of the craters that share a cell, those it holds. cell: counted from the octave's first.
fn list_craters(o: u32, cell: vec3i) {
  let S = jobs[job].octave[o].size;
  let R = jobs[job].radius;
  let first = jobs[job].octave[o].cell;
  let id = hash4(first.x + cell.x, first.y + cell.y, first.z + cell.z, jobs[job].octave[o].seed);
  chance = id;
  // As many as a Poisson draw says.
  let none = exp(-jobs[job].octave[o].mean);
  var many = 0;
  var p = draw();
  for (var k = 0; k < 24 && p > none; k++) { many++; p *= draw(); }
  let at = jobs[job].at;
  for (var k = many; k > 0; k--) {
    let q0 = (vec3f(f32(cell.x), f32(cell.y), f32(cell.z)) - jobs[job].octave[o].rest) * S;
    var part = vec3f(0.0);
    part.x = draw(); part.y = draw(); part.z = draw();
    let q = q0 + part * S;
    let u = draw();
    let a = draw();
    // Its height over the sphere, and its foot on it.
    let along = 2.0 * R * dot(at, q) + dot(q, q);
    let up = along / (sqrt(R * R + along) + R);
    if (abs(up) > 0.5 * S) { continue; }
    let slope = jobs[job].octave[o].slope;
    let D = jobs[job].octave[o].d * pow(1.0 - u * (1.0 - exp2(-slope)), -1.0 / slope);
    if (D < jobs[job].least) { continue; }
    let foot = (q - at * up) / (1.0 + up / R);
    let away = length(foot);
    let half = 0.5 * D;
    let t = jobs[job].texel;
    let page = 52.0 * t;
    // Worked out here: the narrow ones wherever they reach, wide ones along their rims, unless they are so wide that single precision would shake them.
    let folded = D < 4e4 * t && ((D < jobs[job].folds && away < page + REACH * half) || abs(away - half) < page + 0.12 * half);
    if (!folded && away > page + 1.6 * half) { continue; }
    let slot = atomicAdd(&counts[job], 1u);
    if (slot >= CRATERS) { return; }
    let age = a * jobs[job].octave[o].life;
    let own = hash4(bitcast<i32>(id), k, jobs[job].octave[o].number, 3);
    let km = D / 1000.0 * jobs[job].scale;
    let to_m = 1000.0 / jobs[job].scale;
    let bowl_deep = 0.196 * pow(km, 1.01);
    let cx = smooth_to(10.0, 25.0, km);
    let worn = jobs[job].wear * age * pow(D / 1000.0, -1.1);
    let c = CRATER * (job * CRATERS + slot);
    craters[c] = bitcast<u32>(foot.x); craters[c + 1u] = bitcast<u32>(foot.y); craters[c + 2u] = bitcast<u32>(foot.z); craters[c + 3u] = bitcast<u32>(half);
    craters[c + 4u] = bitcast<u32>(age);
    craters[c + 5u] = bitcast<u32>(to_m * mix(bowl_deep, min(bowl_deep, 1.044 * pow(km, 0.301)), cx));
    craters[c + 6u] = bitcast<u32>(to_m * mix(0.036 * pow(km, 1.014), 0.236 * pow(km, 0.399), cx));
    craters[c + 7u] = bitcast<u32>(1.0 / (1.0 + 18.7 * pow(max(worn, 0.0), 1.108)));
    craters[c + 8u] = bitcast<u32>(smooth_to(jobs[job].wet.x, jobs[job].wet.y, age) * (0.35 + 0.5 * f32((own >> 10u) & 1023u) / 1023.0));
    craters[c + 9u] = bitcast<u32>(cx);
    craters[c + 10u] = own;
    craters[c + 11u] = bitcast<u32>(select(-1.0, exp(-age / jobs[job].octave[o].fade) * smooth_to(30.0, 1500.0, D), folded));
  }
}
fn crater(c: u32, k: u32) -> f32 { return bitcast<f32>(craters[c + k]); }
fn bite(n: f32) -> f32 { let q = sqrt(n * n + 0.03); return 0.45 - 0.9 * q / (0.45 + 0.5 * q) * 0.95; }
fn round_noise(x: f32, y: f32, z: f32, seed: i32) -> f32 { return level_of(vec3f(x, y, z), seed); }
// What one crater does to a place `r0` radii from it, towards (ca, sa), on texels this wide: height, m. As craters.ts stamp(), less the
// peaks and hummocks of wide ones: those have no folds and come with the coarser page.
fn bowl(c: u32, r0: f32, ca: f32, sa: f32, texel: f32) -> f32 {
  let D = crater(c, 5u);
  let H = crater(c, 6u);
  let left = crater(c, 7u);
  let fill = crater(c, 8u);
  let cx = crater(c, 9u);
  let id = bitcast<i32>(craters[c + 10u]);
  let ph = f32(craters[c + 10u] & 1023u) / 163.0;
  let det = shown(0.12 * crater(c, 3u), texel) * (1.0 - fill);
  var r = r0;
  // Outlines are round until their bends are as wide as a texel or so.
  let bends = smooth_to(4.0, 8.0, 2.0 * crater(c, 3u) / texel);
  var bend = 0.0;
  if (bends > 0.0 && r > 0.25 && r < 1.7) { bend = bends * (0.03 * round_noise(ca * 1.1, sa * 1.1, ph, id) + 0.02 * round_noise(ca * 2.6, sa * 2.6, ph, id + 1)); }
  if (cx * det > 0.0) { bend += cx * det * (0.05 * bite(round_noise(ca * 5.0, sa * 5.0, ph, id + 2)) + 0.022 * bite(round_noise(ca * 12.0, sa * 12.0, ph, id + 3))); }
  r /= 1.0 + bend * (1.0 - smooth_to(1.15, 1.7, r)) * smooth_to(0.25, 0.7, r);
  var z = 0.0;
  if (r < 1.0) {
    let floor_to = 0.6 * cx;
    let t = max(r - floor_to, 0.0) / (1.0 - floor_to);
    var wall = mix(t * t, 0.72 * t + 0.28 * t * t * t, cx);
    if (cx * det > 0.02 && t > 0.0) {
      // Slid blocks, each only part of the way round, treads leaning back.
      let u = t + 0.1 * round_noise(ca * 3.2, sa * 3.2, t * 1.6 + ph, id + 5) + 0.045 * round_noise(ca * 9.0, sa * 9.0, t * 3.0 + ph, id + 6);
      let v = max(u, 0.0) * 4.0;
      let i = floor(v);
      let g = v - i;
      let tread = (i + select(-0.1 + 1.1 * smooth_to(0.6, 1.0, g), -0.1 * g / 0.6, g < 0.6)) / 4.0;
      let there = sat(0.75 + 0.5 * round_noise(ca * 2.5, sa * 2.5, i * 3.7 + ph, id + 7));
      wall = mix(wall, min(tread, 1.0), cx * there * 0.85 * det * smooth_to(0.0, 0.12, t) * smooth_to(1.0, 0.9, t));
    }
    z = H - D + D * wall;
    if (cx <= 0.02 && det > 0.0) { z += D * det * 0.02 * round_noise(ca * 7.0, sa * 7.0, r * 1.5, id + 14) * smooth_to(0.2, 0.7, r) * smooth_to(1.0, 0.9, r); }
  } else {
    z = H * (1.0 / (r * r * r) - 1.0 / 27.0) / (1.0 - 1.0 / 27.0);
    if (r < 2.4 && det > 0.0) {
      let l = log2(r);
      z += H * det * (1.0 - smooth_to(1.6, 2.4, r)) * smooth_to(1.0, 1.12, r) * (0.12 * round_noise(ca * 9.0, sa * 9.0, l * 5.0 + ph, id + 15) + 0.08 * round_noise(ca * 21.0, sa * 21.0, l * 7.0, id + 16)) / r;
    }
  }
  if (fill > 0.0) {
    let level = H - D * (1.0 - fill);
    let q = 0.06 * D;
    z = 0.5 * (z + level + sqrt((z - level) * (z - level) + q * q)) - 0.5 * q;
    if (z > 0.0) { z *= 1.0 - fill * sat(0.8 + 0.6 * round_noise(ca * 2.2, sa * 2.2, ph, id + 23) + 0.35 * round_noise(ca * 6.0, sa * 6.0, ph, id + 24)); }
  }
  // Fully worn: a bowl that has lost no volume.
  let s = (r / 0.8) * (r / 0.8);
  let old = -(1.0 - s) * exp(-s) * D * (1.0 - 0.35 * cx);
  let worn = sat((1.0 - left) * 1.25);
  return left * mix(z, old, worn);
}

// ---- folded relief at a place, on texels this wide

struct Folded { height: f32, age: f32, broken: f32 }
fn cause_at(x: f32, y: f32) -> vec4f {
  let u = clamp(x / 8.0, 0.0, 8.0);
  let v = clamp(y / 8.0, 0.0, 8.0);
  let i = min(i32(floor(u)), 7);
  let j = min(i32(floor(v)), 7);
  // Past the page's edges on along the last eighth, so that neighbours differ by little there.
  let a = x / 8.0 - f32(i);
  let b = y / 8.0 - f32(j);
  return mix(mix(jobs[job].cause[j * 9 + i], jobs[job].cause[j * 9 + i + 1], a), mix(jobs[job].cause[j * 9 + i + 9], jobs[job].cause[j * 9 + i + 10], a), b);
}
// (x, y): nodes of this page. Smooth numbers only go in, never those of a state, whose rounding would show as height.
fn folded(x: f32, y: f32, texel: f32) -> Folded {
  let p = way_to(x, y);
  let cause = cause_at(x, y);
  let base = max(cause.y, AGE_LEAST);
  var o = Folded(0.0, base, 0.0);
  // Wide ridges bend over many texels: they are inherited, and only how steep they are is known here, from every eighth node.
  var steep = wide_slope(x, y);
  for (var k = jobs[job].wide; k < jobs[job].ridges; k++) {
    let inv = jobs[job].band[k].inv;
    let w = shown(1.0 / inv, texel);
    // The widest first: once one is too narrow for the texel, all after it are.
    if (w <= 0.0) { break; }
    let n = noise(jobs[job].band[k].cell, jobs[job].band[k].rest + p * inv, jobs[job].band[k].seed);
    let r = sqrt(n.w * n.w + 0.01);
    let high = max(cause.x, 0.03) * jobs[job].band[k].rms;
    o.height += w * high * (0.8 - r) / (1.0 + 1.6 * dot(steep, steep));
    steep += n.xyz * (-n.w / r * high * inv);
  }
  let at = jobs[job].at;
  var hits = 0u;
  var near: array<u32, HITS>;
  // Only those that reach this place's tile, wide ones first come first.
  let tile = MADE * job + TILES + TILE * (u32(clamp((y + 8.0) / 8.0, 0.0, 9.0)) * 10u + u32(clamp((x + 8.0) / 8.0, 0.0, 9.0)));
  for (var k = 0u; k < made[tile] && hits < HITS; k++) {
    let c = made[tile + 1u + k];
    let d = p - vec3f(crater(c, 0u), crater(c, 1u), crater(c, 2u));
    let R = crater(c, 3u);
    let to = select(REACH, 1.6, crater(c, 11u) < 0.0) * R;
    if (dot(d, d) < to * to) { near[hits] = c; hits++; }
  }
  for (var k = 0u; k < hits; k++) {
    let c = near[k];
    let d = p - vec3f(crater(c, 0u), crater(c, 1u), crater(c, 2u));
    let R = crater(c, 3u);
    let r = length(d) / R;
    let n1 = crater(c, 4u);
    var w = shown(2.0 * R, texel) * (1.0 - smooth_to(0.92, 1.08, n1 / base));
    if (w <= 0.0) { continue; }
    // Nothing shows of it where a wider, younger one lies over it, whatever their order in the list.
    for (var j = 0u; j < hits; j++) {
      let e = near[j];
      if (crater(e, 3u) <= R || crater(e, 4u) >= n1) { continue; }
      w *= smooth_to(1.0, 1.6, length(p - vec3f(crater(e, 0u), crater(e, 1u), crater(e, 2u))) / crater(e, 3u));
    }
    if (w <= 0.0) { continue; }
    if (r < 1.6) { o.age = min(o.age, mix(base, min(base, n1), (1.0 - smooth_to(1.0, 1.6, r)) * w)); }
    let fresh = crater(c, 11u);
    if (fresh < 0.0) { continue; }
    // East and north at the crater, over the page's middle: towards its foot it is the same direction to a small part.
    let n = normalize(at + vec3f(crater(c, 0u), crater(c, 1u), crater(c, 2u)) / jobs[job].radius);
    let east = normalize(vec3f(-n.y, n.x, 0.0) + vec3f(1e-9, 0.0, 0.0));
    let north = cross(n, east);
    let ca = dot(d, east) / max(r * R, 1e-6);
    let sa = dot(d, north) / max(r * R, 1e-6);
    // Between eight texels and the size at which its blanket shows hummocks, a crater's only fold is its rim: the rest is smooth, and inherited.
    // On the coarser page's nodes and on this one's the same part is taken.
    let wide = 2.0 * R / jobs[job].texel;
    let part = select(1.0, smooth_to(0.5, 0.75, r) * smooth_to(1.5, 1.25, r), wide > 16.0 && wide < 33.0 && crater(c, 9u) <= 0.0);
    if (part > 0.0) { o.height += w * part * bowl(c, r, ca, sa, texel); }
    if (r > 0.8) { o.broken = max(o.broken, 0.5 * w * crater(c, 7u) * (1.0 - crater(c, 8u)) * smooth_to(0.8, 0.97, r) * smooth_to(2.0, 1.05, r)); }
    let bright = 0.75 * w * fresh * (1.0 - smooth_to(1.0, 1.3, r));
    o.broken = max(o.broken, select(0.5 + (bright - 0.3) / 0.9, bright / 0.6, bright < 0.3));
  }
  return o;
}
// Before the rest, once a page. The slope of the wide ridges at node (8 i - 8, 8 j - 8), i and j from 0 to 10.
fn slope_before(i: i32, j: i32) {
  let p = way_to(f32(8 * i - 8), f32(8 * j - 8));
  let rough = max(cause_at(f32(8 * i - 8), f32(8 * j - 8)).x, 0.03);
  var steep = vec3f(0.0);
  for (var k = 0u; k < jobs[job].wide; k++) {
    let inv = jobs[job].band[k].inv;
    let n = noise(jobs[job].band[k].cell, jobs[job].band[k].rest + p * inv, jobs[job].band[k].seed);
    steep += n.xyz * (-n.w / sqrt(n.w * n.w + 0.01) * rough * jobs[job].band[k].rms * inv);
  }
  let o = MADE * job + SLOPES_AT + 3u * u32(j * 11 + i);
  made[o] = bitcast<u32>(steep.x); made[o + 1u] = bitcast<u32>(steep.y); made[o + 2u] = bitcast<u32>(steep.z);
}
fn slope_node(i: i32, j: i32) -> vec3f { let o = MADE * job + SLOPES_AT + 3u * u32(j * 11 + i); return vec3f(bitcast<f32>(made[o]), bitcast<f32>(made[o + 1u]), bitcast<f32>(made[o + 2u])); }
fn wide_slope(x: f32, y: f32) -> vec3f {
  if (jobs[job].wide == 0u) { return vec3f(0.0); }
  let i = clamp(i32(floor((x + 8.0) / 8.0)), 0, 9);
  let j = clamp(i32(floor((y + 8.0) / 8.0)), 0, 9);
  let a = (x + 8.0) / 8.0 - f32(i);
  let b = (y + 8.0) / 8.0 - f32(j);
  return mix(mix(slope_node(i, j), slope_node(i + 1, j), a), mix(slope_node(i, j + 1), slope_node(i + 1, j + 1), a), b);
}
// And the craters that reach tile (i, j), of nodes 8 i - 8 to 8 i, i and j from 0 to 9.
fn tile_before(i: i32, j: i32, total: u32) {
  let mid = way_to(f32(8 * i - 4), f32(8 * j - 4));
  let o = MADE * job + TILES + TILE * u32(j * 10 + i);
  var n = 0u;
  for (var k = 0u; k < min(total, CRATERS) && n < TILE - 1u; k++) {
    let c = CRATER * (job * CRATERS + k);
    let d = mid - vec3f(crater(c, 0u), crater(c, 1u), crater(c, 2u));
    let to = select(REACH, 1.6, crater(c, 11u) < 0.0) * crater(c, 3u) + 6.0 * jobs[job].texel;
    if (dot(d, d) < to * to) { made[o + 1u + n] = c; n++; }
  }
  made[o] = n;
}
// Before the points: the folded relief at node (i, j) of the coarser page's part under this one, counted from 3 before it, as that page has it.
fn fold_before(i: i32, j: i32) {
  let f = folded(f32(2 * (i - 3)), f32(2 * (j - 3)), 2.0 * jobs[job].texel);
  made[MADE * job + FOLDS + u32(j * FOLD_ACROSS + i)] = bitcast<u32>(f.height);
}
fn before(i: i32, j: i32) -> f32 { return bitcast<f32>(made[MADE * job + FOLDS + u32((j + 3) * FOLD_ACROSS + i + 3)]); }

// ---- one point of a page

// Smooth weights of the coarser page's nodes at a child's node: on a node its own value, half way the cubic's.
struct Rest { s: State, more: f32 }   // more: m on the state's height
fn inherit(x: i32, y: i32) -> Rest {
  let slot = jobs[job].parent;
  let px = (x + 8) / 2 - 4 + 32 * jobs[job].quarter.x;
  let py = (y + 8) / 2 - 4 + 32 * jobs[job].quarter.y;
  let hx = (x + 8) % 2;
  let hy = (y + 8) % 2;
  // This node's place among the coarser page's nodes under this page.
  let i0 = (x + 8) / 2 - 4;
  let j0 = (y + 8) / 2 - 4;
  var s = state_at(slot, px, py);
  if (hx == 0 && hy == 0) { return Rest(s, -before(i0, j0)); }
  let cubic = vec4f(-0.0625, 0.5625, 0.5625, -0.0625);
  var h = 0.0;
  var age = 0.0; var rough = 0.0; var share = 0.0; var cover = 0.0; var grain = 0.0; var open = 0.0; var broken = 0.0; var iron = 0.0; var drained = 0.0;
  for (var j = 0; j < 4; j++) {
    let wy = select(select(0.0, 1.0, j == 1), cubic[j], hy == 1);
    for (var i = 0; i < 4; i++) {
      let w = wy * select(select(0.0, 1.0, i == 1), cubic[i], hx == 1);
      if (w == 0.0) { continue; }
      let q = state_at(slot, px + i - 1, py + j - 1);
      h += w * (f32(q.height - s.height) / 65536.0 - before(i0 + i - 1, j0 + j - 1));
      let in_x = select(select(0.0, 1.0, i == 1), select(0.0, 0.5, i == 1 || i == 2), hx == 1);
      let in_y = select(select(0.0, 1.0, j == 1), select(0.0, 0.5, j == 1 || j == 2), hy == 1);
      // The rest without overshoot, so that what is nothing stays nothing.
      let l = in_x * in_y;
      age += l * log2(q.age); rough += l * q.rough; share += l * q.share_b; cover += l * q.cover; grain += l * q.grain;
      open += l * q.open; broken += l * q.broken; iron += l * q.iron; drained += l * q.drained;
    }
  }
  s.age = exp2(age); s.rough = rough; s.share_b = share; s.cover = cover; s.grain = grain; s.open = open; s.broken = broken; s.iron = iron; s.drained = drained;
  return Rest(s, h);
}
// The state of node (x, y), from -4 to 67.
fn refine(x: i32, y: i32) -> State {
  let from_above = inherit(x, y);
  var s = from_above.s;
  var h = from_above.more;
  let f = folded(f32(x), f32(y), jobs[job].texel);
  h += f.height;
  s.age = f.age;
  s.broken = max(s.broken, f.broken);
  if (s.rough > 0.0) {
    let p = way_to(f32(x), f32(y));
    for (var k = jobs[job].ridges; k < jobs[job].ridges + jobs[job].waves; k++) {
      h += jobs[job].band[k].weight * (0.35 + s.rough) * jobs[job].band[k].rms * noise(jobs[job].band[k].cell, jobs[job].band[k].rest + p * jobs[job].band[k].inv, jobs[job].band[k].seed).w;
    }
  }
  s.height += i32(round(h * 65536.0));
  return s;
}
// Slopes too small for the texel, as variance.
fn unseen_slopes(s: State) -> f32 {
  let k = u32(round(255.0 * age_code(s.age)));
  let craters_part = jobs[job].craters_rest[k / 4u][k % 4u];
  let a = max(s.rough, 0.03);
  let b = 0.35 + s.rough;
  return craters_part + select(0.0, jobs[job].ridge_rest * a * a + jobs[job].fine_rest * b * b, s.rough > 0.0);
}

// ---- what lies at a point, once the heights are there

struct Skin { share: array<f32, 8>, loose: f32, cover: vec4f, slopes: f32 }
const SLOPES = array<f32, 8>(0.0, 0.1, 0.2, 0.35, 0.5, 0.7, 1.0, 1.5);
const SANDS = array<f32, 8>(0.0, 0.01, 0.03, 0.06, 0.12, 0.25, 0.5, 1.0);
const HEIGHTS = array<f32, 5>(-8000.0, 0.0, 8000.0, 16000.0, 24000.0);
fn slope_place(x: f32) -> f32 { let v = clamp(x, 0.0, 1.5); var i = 0; while (i < 6 && v > SLOPES[i + 1]) { i++; } return f32(i) + (v - SLOPES[i]) / (SLOPES[i + 1] - SLOPES[i]); }
fn sand_place(x: f32) -> f32 { let v = clamp(x, 0.0, 1.0); var i = 0; while (i < 6 && v > SANDS[i + 1]) { i++; } return f32(i) + (v - SANDS[i]) / (SANDS[i + 1] - SANDS[i]); }
// Shares of bare rock, dust and moving sand that a long time leaves on this rock and slope: weathered.ts lies().
fn lies(rock: i32, slope: f32, sand: f32, z: f32) -> vec3f {
  let a = slope_place(slope);
  let b = sand_place(sand);
  let v = clamp(z, -8000.0, 24000.0);
  let c = v / 8000.0 + 1.0;
  let ia = min(i32(floor(a)), 6);
  let ib = min(i32(floor(b)), 6);
  let ic = min(i32(floor(c)), 3);
  var o = vec3f(0.0);
  for (var k = 0; k < 8; k++) {
    let q = select(1.0 - a + f32(ia), a - f32(ia), (k & 1) == 1) * select(1.0 - b + f32(ib), b - f32(ib), (k & 2) == 2) * select(1.0 - c + f32(ic), c - f32(ic), (k & 4) == 4);
    let at = (((rock * 5 + ic + (k >> 2u)) * 8 + ib + ((k >> 1u) & 1)) * 8 + ia + (k & 1)) * 4;
    o += q * vec3f(weathered[at], weathered[at + 1], weathered[at + 2]);
  }
  return o;
}
fn bare_of(broken: f32) -> f32 { return select(0.3 + 0.9 * (broken - 0.5), 0.6 * broken, broken < 0.5); }
fn lie_of(x: i32, y: i32) -> vec4f {
  let u = clamp(f32(x) / 8.0, 0.0, 8.0);
  let v = clamp(f32(y) / 8.0, 0.0, 8.0);
  let i = min(i32(floor(u)), 7);
  let j = min(i32(floor(v)), 7);
  let a = u - f32(i);
  let b = v - f32(j);
  return mix(mix(jobs[job].lie[j * 9 + i], jobs[job].lie[j * 9 + i + 1], a), mix(jobs[job].lie[j * 9 + i + 9], jobs[job].lie[j * 9 + i + 10], a), b);
}
fn bed(thick: f32, k: i32, pile: f32, steep: f32) -> f32 {
  let w = shown(2.0 * thick, jobs[job].texel * max(steep, 0.02));
  if (w <= 0.0) { return 0.0; }
  let z = pile / thick;
  return w * noise(vec3i(0, 0, i32(floor(z))), vec3f(0.5, 0.5, z - floor(z)), jobs[job].seed + k).w;
}
// Node (x, y) of the page's textures, from -1 to 66. The dry worlds' materials: rows 0 to 5 of the substances (relief.ts DRY).
fn skin(x: i32, y: i32) -> Skin {
  let slot = jobs[job].slot;
  let s = state_at(slot, x, y);
  let e = way_to(f32(x + 1), f32(y)) - way_to(f32(x - 1), f32(y));
  let n = way_to(f32(x), f32(y + 1)) - way_to(f32(x), f32(y - 1));
  let a = length(e);
  let b = length(n);
  let p = f32(state_at(slot, x + 1, y).height - state_at(slot, x - 1, y).height) / 65536.0 / a;
  let q = f32(state_at(slot, x, y + 1).height - state_at(slot, x, y - 1).height) / 65536.0 / b;
  let c = dot(e, n) / (a * b);
  let rise = e * ((p - c * q) / (a * (1.0 - c * c))) + n * ((q - c * p) / (b * (1.0 - c * c)));
  let steep = length(rise);
  let height = f32(s.height) / 65536.0;
  var o: Skin;
  o.slopes = unseen_slopes(s);
  let spread = sqrt(o.slopes / 2.0 + 0.0016);
  let wall = 1.0 / (1.0 + exp(-1.7 * (steep - 0.5) / spread));
  let laid = s.share_b;
  let pile = height + lie_of(x, y).x;
  let hard = sat(0.5 + 0.35 * bed(900.0, 44, pile, steep) + 0.3 * bed(210.0, 45, pile, steep) + 0.25 * bed(38.0, 46, pile, steep));
  let much = s.cover / max(1.0 - s.cover, 0.004);
  let supply = smooth_to(0.55, 0.3, steep) * much / (1.0 + 0.8 * much);
  var left = vec3f(0.0);
  for (var k = 0; k < 3; k++) {
    let t = select(select(steep + 1.2 * spread, abs(steep - 1.2 * spread), k == 1), steep, k == 0);
    let w = select(0.25, 0.5, k == 0);
    if (laid < 1.0) { left += w * (1.0 - laid) * lies(0, t, supply, height); }
    if (laid > 0.0) { left += w * laid * lies(1, t, supply, height); }
  }
  let bare = max(left.x, bare_of(s.broken));
  let rest = (1.0 - bare) / max(1.0 - left.x, 1e-6);
  let rubble = min(2.0 * s.broken, 1.0);
  let veil = clamp(1.5 * s.open - 1.6 * clamp(dot(rise, jobs[job].wind), -0.25, 0.35) - 0.45 * rubble, 0.15, 1.45);
  let dust = min(left.y * veil, 1.0 - left.z - left.x) * rest;
  let sand = left.z * rest;
  let soil = max(1.0 - bare - dust - sand, 0.0);
  let old = s.iron * smooth_to(1e-4, 4e-3, s.age);
  o.share[0] = bare * (1.0 - laid);
  o.share[1] = bare * laid * hard;
  o.share[2] = dust;
  o.share[3] = soil * old + 0.1 * bare * laid;
  o.share[4] = sand + soil * (1.0 - old);
  o.share[5] = 0.9 * bare * laid * (1.0 - hard);
  o.loose = sat(1.0 - bare);
  let fresh = max(bare_of(s.broken) - 0.3, 0.0) / 0.6;
  let k = clamp(0.045 * (1.0 - 0.8 * dust) * (1.0 - 0.9 * sand) + 0.37 * fresh + 0.12 * rubble + 0.8 * wall * (1.0 - wall), 0.002, 0.4);
  let f = 1.79 + 0.152 / k;
  let wide = vec3f(k * exp(-2.0 * f), k * exp(-0.5 * f), k * exp(-0.125 * f));
  o.cover = vec4f(wide.x, wide.y - wide.x, wide.z - wide.y, k - wide.z);
  return o;
}
