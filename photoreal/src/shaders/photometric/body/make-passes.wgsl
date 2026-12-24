// #import ./make.wgsl

// The passes over the points of make.wgsl, for a batch of pages that do not need one another: list, refine, lay, name. The textures'
// texels and the pages' heads come out in one buffer and are copied to their places, which needs no texture format of its own.

struct Batch { first: u32, count: u32, pad0: u32, pad1: u32 }
@group(0) @binding(6) var<storage, read_write> work: array<atomic<u32>>;    // WORK words a job: lowest and highest node, steepest slope, then sums of the shares
@group(1) @binding(0) var<uniform> batch: Batch;

const WORK = 16u;
const NODES = 68u;
const ROW = 128u;
const PLANE = 8704u;        // ROW * NODES
// A job's part of `made`: head, four planes of rows of 128 words, shares before they are named, the coarser page's folds.
const SOILS = 8u;

@compute @workgroup_size(64) fn list(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.y;
  let o = id.z;
  if (o >= jobs[job].octaves) { return; }
  let n = jobs[job].octave[o].cells;
  if (id.x >= n.x * n.y * n.z) { return; }
  list_craters(o, vec3i(vec3u(id.x % n.x, id.x / n.x % n.y, id.x / (n.x * n.y))));
}
@compute @workgroup_size(11, 11) fn before_page(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.z;
  slope_before(i32(id.x), i32(id.y));
  if (id.x < 10u && id.y < 10u) { tile_before(i32(id.x), i32(id.y), atomicLoad(&counts[job])); }
}
@compute @workgroup_size(8, 8) fn fold(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.z;
  fold_before(i32(id.x), i32(id.y));
}
@compute @workgroup_size(8, 8) fn refine_page(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.z;
  let x = i32(id.x) - MAKE_MARGIN;
  let y = i32(id.y) - MAKE_MARGIN;
  if (x >= MAKE_ACROSS - MAKE_MARGIN || y >= MAKE_ACROSS - MAKE_MARGIN) { return; }
  let s = refine(x, y);
  state_put(jobs[job].slot, x, y, s);
  if (x >= 0 && y >= 0 && x <= 64 && y <= 64) {
    let h = bitcast<u32>(s.height) ^ 0x80000000u;
    atomicMin(&work[WORK * job], h);
    atomicMax(&work[WORK * job + 1u], h);
  }
}
fn bounds() -> vec2i { return vec2i(bitcast<i32>(atomicLoad(&work[WORK * job]) ^ 0x80000000u), bitcast<i32>(atomicLoad(&work[WORK * job + 1u]) ^ 0x80000000u)); }
fn middle() -> i32 { let b = bounds(); return (b.x >> 1u) + (b.y >> 1u); }
@compute @workgroup_size(8, 8) fn lay(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.z;
  if (id.x >= NODES || id.y >= NODES) { return; }
  let x = i32(id.x) - 1;
  let y = i32(id.y) - 1;
  var s = skin(x, y);
  let o = MADE * job + 64u + id.y * ROW + id.x;
  let here = state_at(jobs[job].slot, x, y).height;
  made[o] = pack2x16float(vec2f(f32(here - middle()) / 65536.0, s.slopes));
  made[o + 3u * PLANE] = pack4x8unorm(sqrt(max(s.cover, vec4f(0.0))));
  made[o + 2u * PLANE] = u32(round(255.0 * s.loose));
  // The running sum of the whole list is rounded, not each share: pages that name different ones store the same numbers.
  var words = array<u32, 2>(0u, 0u);
  var run = 0.0;
  var last = 0u;
  for (var q = 0u; q < SOILS; q++) {
    run += s.share[q];
    let now = u32(round(255.0 * min(run, 1.0)));
    let one = now - last;
    last = now;
    words[q / 4u] |= one << (8u * (q % 4u));
    if (one > 0u) { atomicAdd(&work[WORK * job + 4u + q], one); }
  }
  let t = MADE * job + 64u + 4u * PLANE + 2u * (id.y * NODES + id.x);
  made[t] = words[0]; made[t + 1u] = words[1];
  if (x >= 0 && y >= 0 && x < 64 && y < 64) {
    // A cell's plane can be steeper than either of its sides, by their two slopes together.
    let e = way_to(f32(x + 1), f32(y)) - way_to(f32(x), f32(y));
    let n = way_to(f32(x), f32(y + 1)) - way_to(f32(x), f32(y));
    let a = f32(state_at(jobs[job].slot, x + 1, y).height - here) / 65536.0;
    let b = f32(state_at(jobs[job].slot, x, y + 1).height - here) / 65536.0;
    atomicMax(&work[WORK * job + 2u], u32(1024.0 * min(sqrt(2.0 * (a * a / dot(e, e) + b * b / dot(n, n))), 1e5)));
  }
}
struct Names { names: array<u32, 5>, rest: array<f32, 8> }
// The five that cover most, by their place in the list; equal amounts in the list's order. `rest`: the mean of the others.
fn names_of() -> Names {
  var sums: array<u32, 8>;
  var taken: array<bool, 8>;
  var o: Names;
  for (var q = 0u; q < SOILS; q++) { sums[q] = atomicLoad(&work[WORK * job + 4u + q]); taken[q] = false; }
  for (var k = 0u; k < 5u; k++) {
    var best = SOILS;
    for (var q = 0u; q < SOILS; q++) { if (!taken[q] && (best == SOILS || sums[q] > sums[best])) { best = q; } }
    taken[best] = true;
  }
  var at = 0u;
  var others = 0u;
  for (var q = 0u; q < SOILS; q++) { if (taken[q]) { o.names[at] = q; at++; } else { others += sums[q]; } }
  for (var q = 0u; q < SOILS; q++) { o.rest[q] = select(select(1.0 / 3.0, f32(sums[q]) / f32(max(others, 1u)), others > 0u), 0.0, taken[q]); }
  return o;
}
@compute @workgroup_size(8, 8) fn name(@builtin(global_invocation_id) id: vec3u) {
  job = batch.first + id.z;
  if (id.x >= NODES || id.y >= NODES) { return; }
  let n = names_of();
  let base = MADE * job;
  let t = base + 64u + 4u * PLANE + 2u * (id.y * NODES + id.x);
  let words = array<u32, 2>(made[t], made[t + 1u]);
  var share = 0u;
  for (var c = 0u; c < 4u; c++) { let q = n.names[c]; share |= ((words[q / 4u] >> (8u * (q % 4u))) & 255u) << (8u * c); }
  let o = base + 64u + id.y * ROW + id.x;
  made[o + PLANE] = share;
  let q = n.names[4];
  made[o + 2u * PLANE] |= ((words[q / 4u] >> (8u * (q % 4u))) & 255u) << 24u;
  if (id.x == 0u && id.y == 0u) {
    // The head, as land.wgsl reads it. Bounds hold for all finer pages too: what their bands can add at most is on top.
    let b = bounds();
    let steep = f32(atomicLoad(&work[WORK * job + 2u]) + 1u) / 1024.0;
    made[base] = bitcast<u32>(f32(middle()) / 65536.0 / 1000.0);
    made[base + 1u] = (n.names[0] + 1u) | ((n.names[1] + 1u) << 8u) | ((n.names[2] + 1u) << 16u) | ((n.names[3] + 1u) << 24u);
    made[base + 2u] = bitcast<u32>((f32(b.y) / 65536.0 + jobs[job].above) / 1000.0);
    made[base + 3u] = bitcast<u32>(1.3 * steep + 0.05);
    for (var k = 0u; k < 8u; k++) { made[base + 4u + k] = bitcast<u32>(n.rest[k]); }
    made[base + 12u] = jobs[job].name.x | (n.names[4] << 16u);
    made[base + 13u] = jobs[job].name.y;
    made[base + 14u] = jobs[job].name.z;
    made[base + 15u] = jobs[job].name.w;
    // For the processor: its lowest ground, m.
    made[base + 16u] = bitcast<u32>(f32(b.x) / 65536.0);
  }
}
