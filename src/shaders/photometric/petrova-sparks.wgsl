// Single cells of the crowd round the eye (star-life/spark.ts): which are seen, where, how large out of focus and how bright now; then each as a point or as the lens shows it.
struct SparkView { right: vec4f, up: vec4f, ahead: vec4f, flow: vec4f, eye: vec4f, look: vec4f, count: vec4f, boxes: array<vec4f, 8> }
@group(0) @binding(0) var<uniform> v: SparkView;
@group(0) @binding(1) var<storage, read_write> seen: array<vec4f>;            // two a spark: x, y, radius (pixels), light; seed
@group(0) @binding(2) var<storage, read_write> ask: array<atomic<u32>, 4>;    // of an indirect draw: corners, sparks, 0, 0
const TAU = 6.2831853;
fn sp_hash(a: u32) -> u32 { let s = a * 747796405u + 2891336453u; let w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u; return (w >> 22u) ^ w; }
fn sp_01(h: u32) -> f32 { return f32(h >> 8u) * (1.0 / 16777216.0); }
fn sp_three(h: u32) -> vec3f { let a = sp_hash(h); let b = sp_hash(a); let c = sp_hash(b); return vec3f(sp_01(a), sp_01(b), sp_01(c)); }
fn sp_bell(h: u32) -> f32 { let a = sp_hash(h); return sqrt(-2.0 * log(1.0 - sp_01(a))) * cos(TAU * sp_01(sp_hash(a))); }
fn sp_way(h: u32) -> vec3f { let q = sp_three(h); let z = 2.0 * q.x - 1.0; let r = sqrt(max(1.0 - z * z, 0.0)); return vec3f(r * cos(TAU * q.y), r * sin(TAU * q.y), z); }
// Thick and thin places, long along the stream: ridges of slow waves that come round after 4096 m.
fn sp_wave(k: vec3f, p: vec3f, first: f32) -> f32 { return sin(dot(k, p) * (TAU / 4096.0) + first); }
fn sp_trails(p: vec3f) -> f32 {
  let f = v.flow.xyz; let q = p + 3.2 * sp_wave(sp_wide(vec3f(61.0, 23.0, -28.0), f), p, 1.1) * vec3f(0.36, -0.77, 0.52) + 2.0 * sp_wave(sp_wide(vec3f(-52.0, 103.0, 61.0), f), p, 4.0) * vec3f(0.81, 0.21, -0.55);
  let a = sp_wave(sp_wide(vec3f(21.0, -48.0, 26.0), f), q, 0.4) + sp_wave(sp_wide(vec3f(57.0, 33.0, 47.0), f), q, 2.6); let b = sp_wave(sp_wide(vec3f(-43.0, 71.0, 41.0), f), q, 5.2) + sp_wave(sp_wide(vec3f(37.0, 18.0, -35.0), f), q, 3.3);
  return 0.06 + 2.3 * exp(-min((a / 0.42) * (a / 0.42), 60.0)) + 0.9 * exp(-min((b / 0.30) * (b / 0.30), 60.0));
}
// A wave made longer along the stream, still whole over the tile.
fn sp_wide(k: vec3f, f: vec3f) -> vec3f { return round(k - 0.72 * dot(k, f) * f); }
@compute @workgroup_size(64) fn find_sparks(@builtin(global_invocation_id) id: vec3u) {
  let each = u32(v.count.y); let k = id.x / each; if (k >= u32(v.count.x)) { return; } let h = sp_hash(id.x * 16u + 5u); let box = v.boxes[k]; let side = box.w;
  // Drift: a whole number of boxes an hour.
  let drift = round(51.0 * vec3f(sp_bell(h + 1u), sp_bell(h + 2u), sp_bell(h + 3u))); let p = sp_three(h + 4u) + fract(drift * v.flow.w); let x = (fract(p - box.xyz / side + 0.5) - 0.5) * side; let d = length(x); let s = 2.0 * d / side;
  let z = dot(x, v.ahead.xyz); let show = clamp((1.0 - s) / 0.22, 0.0, 1.0) * select(clamp((s - 0.36) / 0.2, 0.0, 1.0), 1.0, k == 0u); if (show <= 0.0 || z < 0.35) { return; }
  let size = v.right.w; let at = 0.5 * vec2f(v.up.w, v.ahead.w) + size / z * vec2f(dot(x, v.right.xyz), -dot(x, v.up.xyz)); let out_of = min(v.look.z * abs(1.0 / z - 1.0 / v.look.w) * 0.5 * size, 0.07 * v.up.w);
  if (any(at < vec2f(-out_of - 3.0)) || any(at > vec2f(v.up.w, v.ahead.w) + out_of + 3.0)) { return; }
  // Three faces that turn; a flash where one looks this way.
  let turns = round(3600.0 / exp(mix(0.47, 2.398, sp_01(sp_hash(h + 5u))))); let an = TAU * (fract(turns * v.flow.w) + sp_01(sp_hash(h + 6u))); let ax = sp_way(h + 7u); let to = -x / max(d, 1e-6); var flash = 0.0;
  for (var i = 0u; i < 3u; i++) { let n = sp_way(h + 8u + i); let m = max(dot(n * cos(an) + cross(ax, n) * sin(an) + ax * dot(n, ax) * (1.0 - cos(an)), to), 0.0); let m8 = m * m * m * m * m * m * m * m; flash += mix(0.077, 5.5 * pow(max(m, 1e-3), 70.0), v.count.w) + mix(0.028, 0.5 * m8, v.count.w); }
  let own = exp(1.25 * sp_bell(h + 11u) - 0.35); let light = v.look.x * v.eye.w * own * (0.22 + flash) * show * sp_trails(x + v.eye.xyz) * (size / 950.0) * (size / 950.0) * pow(max(d, 0.8), -v.look.y) * pow(side, v.look.y - 0.88);
  if (light < 0.004 * (1.0 + 3.0 * out_of * out_of)) { return; }
  let i = atomicAdd(&ask[1], 1u); if (2u * i + 1u >= arrayLength(&seen)) { atomicSub(&ask[1], 1u); return; } seen[2u * i] = vec4f(at, out_of, light); seen[2u * i + 1u] = vec4f(f32(h & 0xffffffu), 0.0, 0.0, 0.0);
}
