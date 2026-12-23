// Pages inside a galaxy (photometric/volume/shells.ts): depth shells, stored
// by direction for one camera. The split kernels march each shell with nothing
// in front of it (dust-volume-march.wgsl, u_acc.range), `pack_main` averages
// and packs it, `cover` marks the rays of a frame the page does not hold, and
// `draw_frame` draws a frame: the near part marched now, then the shells behind it,
// each at its own parallax and dimmed by all that is in front.
//
// A texel of a shell holds the light it adds (rgb9e5ufloat), -ln of the mean light it lets through over the mean kappa
// (r16float: precise for clear and for opaque dust alike) and the inverse depths of its dust and of its light (rg8unorm):
// a nebula and the dust before it part as the eye moves. None is writable from compute, so they go through a buffer.
const SH_LIGHT: f32 = 1e-3; // store scale of the light
struct SceneCam { r0: vec4f, r1: vec4f, r2: vec4f }  // rotation rows, w = cx, cy, focal. A quick copy fills only the store's first 2 cx by 2 cy pixels.
struct Shell {
  cam: SceneCam,          // the camera it was marched for
  eye: vec4f,             // the frame's eye from its own, w inner radius (the last shell runs to infinity)
}
struct ShellU {
  now: SceneCam,
  k_ext: vec4f,           // w source area (flux_cfg.y)
  size: vec4u,            // the frame's half-resolution size, shells, first shell stored at half size
  first: vec4u,           // x the first shell read (what is nearer is marched), y two bits a shell: which of its three layers is read, z the same for the copies fading out, w their weight (f32)
  rows: vec4u,            // pack: first row, rows, shell, words of one row of the buffer
  shells: array<Shell, 16>, // the copies read, then from 8 those fading out
}
@group(0) @binding(0) var<uniform> sh: ShellU;
@group(0) @binding(1) var in_a: texture_2d<f32>;   // knots, column and light, as the march writes them
@group(0) @binding(2) var in_b: texture_2d<f32>;
@group(0) @binding(3) var in_t: texture_2d<f32>;
@group(0) @binding(4) var in_d: texture_2d<f32>;
@group(0) @binding(5) var<storage, read_write> out_words: array<u32>;

fn sh_kv() -> f32 { return max((sh.k_ext.x + sh.k_ext.y + sh.k_ext.z) / 3.0, 1e-12); }
fn sh_dir(c: SceneCam, h: vec2f) -> vec3f {
  let a = (2.0 * h + 1.0 - vec2f(c.r0.w, c.r1.w)) / c.r2.w;
  return c.r0.xyz * a.x + c.r1.xyz * a.y - c.r2.xyz;
}
fn sh_exit(o: vec3f, d: vec3f, R: f32) -> f32 {
  let a = dot(d, d); let b = dot(o, d);
  return max((sqrt(max(b * b - a * (dot(o, o) - R * R), 0.0)) - b) / a, 0.0);
}
fn sh_rgb9e5(c: vec3f) -> u32 {
  let v = clamp(c, vec3f(0.0), vec3f(65408.0));
  let m = max(v.x, max(v.y, v.z));
  var e = max(-16.0, floor(log2(max(m, 1e-20)))) + 16.0;
  if (floor(m / exp2(e - 24.0) + 0.5) >= 512.0) { e += 1.0; }
  let q = vec3u(v / exp2(e - 24.0) + 0.5);
  return q.x | (q.y << 9u) | (q.z << 18u) | (u32(e) << 27u);
}

struct Packed { light: u32, column: f32, depths: vec2f }
// Rows of one marched shell. Light and transmittance are averaged over the 3 x 3 tent a moving frame is drawn through,
// so the light of a block is kept.
fn sh_pack(c: vec2i, dims: vec2u, half_size: bool) -> Packed {
  let kv = sh_kv();
  var E = vec3f(0.0); var T = 0.0; var m = vec2f(0.0); var l = vec2f(0.0); var spot = 0.0;
  for (var j = -1; j <= 1; j++) { for (var i = -1; i <= 1; i++) {
    let q = clamp(c + vec2i(i, j), vec2i(0), vec2i(dims) - 1);
    let w = f32(2 - abs(i)) * f32(2 - abs(j)) / 16.0;
    let t = textureLoad(in_t, q, 0);
    let tr = exp(-kv * t.x);
    E += w * t.yzw; T += w * tr;
    // Depths are averaged as inverse distances, as parallax goes.
    if (t.x > 0.0) { let a = textureLoad(in_a, q, 0); let b = textureLoad(in_b, q, 0); m += w * (1.0 - tr) * vec2f(4.0 / max(a.x + a.w + b.x + b.w, 1e-9), 1.0); }
    let g = textureLoad(in_d, q, 0);
    if (g.z > 0.0) { let v = w * g.z; l += v * vec2f(1.0 / max(g.x, 1e-9), 1.0); spot += v * smoothstep(0.15, 0.05, g.y / max(g.x, 1e-9)); }
  } }
  var cam = sh.shells[sh.rows.z].cam;
  if (half_size) { cam.r0.w *= 0.5; cam.r1.w *= 0.5; cam.r2.w *= 0.5; }
  let dl = length(sh_dir(cam, vec2f(c)));
  let R = sh.shells[sh.rows.z].eye.w;
  let light = E * dl * dl * dl / max(sh.k_ext.w, 1e-30) * SH_LIGHT;
  // Where its dust is, or, clear of dust, its light. Light from one place has a depth of its own; light spread through
  // the shell is seen by the dust that cuts it.
  let lit = l.x / max(l.y, 1e-30);
  let dust = select(lit, m.x / m.y, m.y > 0.0);
  let own = select(dust, mix(dust, lit, spot / max(l.y, 1e-30)), l.y > 0.0);
  return Packed(sh_rgb9e5(light), -log(max(T, 1e-30)) / kv, clamp(R * vec2f(dust, own), vec2f(0.0), vec2f(1.0)));
}
// Two texels at a time: their columns share a word, and so do their depths.
@compute @workgroup_size(4, 8)
fn pack_main(@builtin(global_invocation_id) id: vec3u) {
  let half_size = sh.rows.z >= sh.size.w;
  let dims = select(sh.size.xy, (sh.size.xy + 1u) / 2u, vec2<bool>(half_size));
  if (2u * id.x >= dims.x || id.y >= sh.rows.y) { return; }
  let c = vec2i(vec2u(2u * id.x, sh.rows.x + id.y));
  let a = sh_pack(c, dims, half_size); let b = sh_pack(c + vec2i(1, 0), dims, half_size);
  let row = sh.rows.w; let all = sh.rows.y * row;
  let at = id.y * row + 2u * id.x; let pair = id.y * row / 2u + id.x;
  out_words[at] = a.light; out_words[at + 1u] = b.light;
  out_words[all + pair] = pack2x16float(vec2f(a.column, b.column));
  out_words[all + all / 2u + pair] = pack4x8unorm(vec4f(a.depths, b.depths));
}

@group(1) @binding(0) var t_light: texture_2d_array<f32>;
@group(1) @binding(1) var t_dust: texture_2d_array<f32>;
@group(1) @binding(2) var t_depth: texture_2d_array<f32>;
@group(1) @binding(3) var t_light2: texture_2d_array<f32>; // the shells stored at half size
@group(1) @binding(4) var t_dust2: texture_2d_array<f32>;
@group(1) @binding(5) var t_depth2: texture_2d_array<f32>;
@group(1) @binding(6) var s_shell: sampler;
@group(1) @binding(7) var out_a: texture_storage_2d<rgba16float, write>;
@group(1) @binding(8) var out_b: texture_storage_2d<rgba16float, write>;
@group(1) @binding(9) var out_t: texture_storage_2d<rgba32float, write>;
@group(1) @binding(10) var fill_a: texture_2d<f32>;
@group(1) @binding(11) var fill_b: texture_2d<f32>;
@group(1) @binding(12) var fill_t: texture_2d<f32>;

// The near part through the 3 x 3 tent of dust-volume-spatial.wgsl, but with its mean transmittance, not its mean column:
// all the light behind it is seen through it, and most of that through the gaps in a ragged cloud.
// Its group's texels and the ring around them, read once.
var<workgroup> na: array<vec4f, 100>;
var<workgroup> nb: array<vec4f, 100>;
var<workgroup> nt: array<vec4f, 100>;
@compute @workgroup_size(8, 8)
fn near_main(@builtin(workgroup_id) wid: vec3u, @builtin(local_invocation_id) lid: vec3u, @builtin(local_invocation_index) li: u32) {
  let base = vec2i(wid.xy) * 8 - 1; let kv = sh_kv();
  for (var n = li; n < 100u; n += 64u) {
    let q = clamp(base + vec2i(vec2u(n % 10u, n / 10u)), vec2i(0), vec2i(sh.size.xy) - 1);
    na[n] = textureLoad(in_a, q, 0); nb[n] = textureLoad(in_b, q, 0); nt[n] = textureLoad(in_t, q, 0);
  }
  workgroupBarrier();
  let c = wid.xy * 8u + lid.xy;
  if (any(c >= sh.size.xy)) { return; }
  var E = vec3f(0.0); var T = 0.0; var m = 0.0; var a = vec4f(0.0); var b = vec4f(0.0);
  for (var j = 0u; j < 3u; j++) { for (var i = 0u; i < 3u; i++) {
    let q = 10u * (lid.y + j) + lid.x + i;
    let w = f32((1u + (i & 1u)) * (1u + (j & 1u))) / 16.0; let t = nt[q];
    E += w * t.yzw; T += w * exp(-kv * t.x);
    m += w * t.x; a += w * t.x * na[q]; b += w * t.x * nb[q];
  } }
  let inv = 1.0 / max(m, 1e-30);
  textureStore(out_a, c, a * inv); textureStore(out_b, c, b * inv);
  textureStore(out_t, c, vec4f(-log(max(T, 1e-30)) / kv, E));
}

// Below, j counts copies: shell j, or shell j - 8 as it is fading out.
// Position in shell j, 0 to 1, of a direction from its eye; z <= 0 behind it.
fn sh_uv(j: u32, p: vec3f) -> vec3f {
  let z = -dot(p, sh.shells[j].cam.r2.xyz);
  let a = vec2f(sh.shells[j].cam.r0.w, sh.shells[j].cam.r1.w) + sh.shells[j].cam.r2.w * vec2f(dot(p, sh.shells[j].cam.r0.xyz), dot(p, sh.shells[j].cam.r1.xyz)) / max(z, 1e-9);
  return vec3f(0.5 * a / vec2f(sh.size.xy), z);
}
fn sh_front(j: u32, d: vec3f) -> f32 { return sh_exit(sh.shells[j].eye.xyz, d, sh.shells[j].eye.w); }
fn sh_covered(d: vec3f, copies: u32) -> bool {
  let e = 2.0 / vec2f(sh.size.xy);
  for (var j = copies + sh.first.x; j < copies + sh.size.z; j++) {
    // The image of a ray is a line: its ends decide.
    let u = sh_uv(j, sh.shells[j].eye.xyz + d * sh_front(j, d)); let v = sh_uv(j, d);
    let end = vec2f(sh.shells[j].cam.r0.w, sh.shells[j].cam.r1.w) / vec2f(sh.size.xy) - e;
    if (min(u.z, v.z) <= 0.0 || any(min(u.xy, v.xy) < e) || any(max(u.xy, v.xy) > end)) { return false; }
  }
  return true;
}
@compute @workgroup_size(8, 8)
fn cover(@builtin(global_invocation_id) id: vec3u) {
  if (any(id.xy >= sh.size.xy)) { return; }
  // One texel wider, for the tent.
  var ok = true;
  for (var i = 0u; i < 4u; i++) { ok = ok && sh_covered(sh_dir(sh.now, vec2f(id.xy) + 2.0 * vec2f(f32(i & 1u), f32(i >> 1u)) - 1.0), 0u); }
  textureStore(out_t, id.xy, vec4f(select(-1.0, 0.0, ok), 0.0, 0.0, 0.0));
}

// Half-size stores round an odd size up.
fn sh_uv2(uv: vec2f) -> vec2f { return uv * 0.5 * vec2f(sh.size.xy) / vec2f((sh.size.xy + 1u) / 2u); }
fn sh_half(j: u32) -> bool { return (j & 7u) >= sh.size.w; }
fn sh_layer(j: u32) -> i32 { let k = j & 7u; return i32(3u * select(k, k - sh.size.w, sh_half(j)) + ((select(sh.first.y, sh.first.z, j >= 8u) >> (2u * k)) & 3u)); }
fn sh_dust(j: u32, uv: vec2f) -> f32 {
  if (sh_half(j)) { return textureSampleLevel(t_dust2, s_shell, sh_uv2(uv), sh_layer(j), 0.0).x; }
  return textureSampleLevel(t_dust, s_shell, uv, sh_layer(j), 0.0).x;
}
// Inverse depths of the dust and of the light, 1 at the shell's inner radius.
fn sh_depth(j: u32, uv: vec2f) -> vec2f {
  if (sh_half(j)) { return textureSampleLevel(t_depth2, s_shell, sh_uv2(uv), sh_layer(j), 0.0).xy; }
  return textureSampleLevel(t_depth, s_shell, uv, sh_layer(j), 0.0).xy;
}
fn sh_light(j: u32, uv: vec2f) -> vec3f {
  if (sh_half(j)) { return textureSampleLevel(t_light2, s_shell, sh_uv2(uv), sh_layer(j), 0.0).xyz; }
  return textureSampleLevel(t_light, s_shell, uv, sh_layer(j), 0.0).xyz;
}

// A copy's texels at `uv` through the Catmull-Rom cubic, in five filtered reads: a bilinear read of a picture that has moved by
// part of a texel blurs it.
struct Taps { uv: array<vec2f, 5>, w: array<f32, 5> }
fn sh_taps(j: u32, uv: vec2f) -> Taps {
  let size = vec2f(sh.size.xy) * select(1.0, 0.5, sh_half(j));
  let p = uv * size - 0.5; let c = floor(p); let f = p - c;
  let a = f * (-0.5 + f * (1.0 - 0.5 * f)); let z = f * f * (0.5 * f - 0.5);
  let b = 1.0 + f * f * (1.5 * f - 2.5); let m = 1.0 - a - z;
  let mid = (c + 0.5 + (m - b) / m) / size; let lo = (c - 0.5) / size; let hi = (c + 2.5) / size;
  var w = array<f32, 5>(m.x * m.y, a.x * m.y, z.x * m.y, m.x * a.y, m.x * z.y);
  let n = 1.0 / (w[0] + w[1] + w[2] + w[3] + w[4]);
  for (var i = 0; i < 5; i++) { w[i] *= n; }
  return Taps(array<vec2f, 5>(mid, vec2f(lo.x, mid.y), vec2f(hi.x, mid.y), vec2f(mid.x, lo.y), vec2f(mid.x, hi.y)), w);
}

var<private> kn_tau: array<f32, 9>;
var<private> kn_lo: array<f32, 9>;
var<private> kn_hi: array<f32, 9>;
var<private> sh_total: f32; // column of the copies read, for the depths below
// How far along the frame's ray the content seen at `uv` of shell j is, at the inverse depth stored there.
fn sh_along(j: u32, uv: vec2f, place: f32, d: vec3f, dl2: f32, s0: f32, s1: f32) -> f32 {
  let pd = sh_dir(sh.shells[j].cam, uv * vec2f(sh.size.xy) - 0.5);
  return clamp(dot(pd * (sh.shells[j].eye.w / place) - sh.shells[j].eye.xyz, d) / dl2, s0, s1);
}
// Column and light of the near part and the shells behind it, from one set of copies.
fn sh_behind(d: vec3f, dl2: f32, near: vec4f, copies: u32) -> vec4f {
  let k = sh.k_ext.xyz;
  let unit = sh.k_ext.w / (SH_LIGHT * dl2 * sqrt(dl2));
  var E = near.yzw;
  var tr = exp(-k * near.x);
  var total = near.x;
  let first = copies + sh.first.x;
  let n = copies + sh.size.z;
  var s0 = sh_front(first, d);
  for (var j = first; j < n; j++) {
    let o = sh.shells[j].eye.xyz;
    let R = sh.shells[j].eye.w;
    // The join belongs to the shell behind: this one was marched up to it.
    var s1 = 40.0;
    if (j + 1u < n) { s1 = max(sh_front(j + 1u, d), s0); }
    let mid = 2.0 * s0 * s1 / max(s0 + s1, 1e-9);
    let from_mid = sh_uv(j, o + d * mid).xy;
    var at = vec2f(mid); var uv = from_mid; var uv_light = from_mid;
    // Each looks up the depth stored where it would be, twice: the dust, then the light.
    var place = sh_depth(j, from_mid);
    for (var it = 0; it < 2; it++) {
      if (it > 0) { place = vec2f(sh_depth(j, uv).x, sh_depth(j, uv_light).y); }
      if (place.x > 0.0) { at.x = sh_along(j, uv, place.x, d, dl2, s0, s1); uv = sh_uv(j, o + d * at.x).xy; }
      if (place.y > 0.0) { at.y = sh_along(j, uv_light, place.y, d, dl2, s0, s1); uv_light = sh_uv(j, o + d * at.y).xy; }
    }
    let s = at.x;
    var x = 0.0; var light = vec3f(0.0);
    if (sh.rows.x == 0u) { x = sh_dust(j, uv); light = sh_light(j, uv_light); }
    else {
      let q = sh_taps(j, uv); let ql = sh_taps(j, uv_light);
      for (var i = 0; i < 5; i++) { x += q.w[i] * sh_dust(j, q.uv[i]); light += ql.w[i] * sh_light(j, ql.uv[i]); }
    }
    x = max(x, 0.0); light = max(light, vec3f(0.0));
    E += tr * light * unit;
    tr *= exp(-k * x);
    let wid = max(min(s - s0, s1 - s), 0.0);
    if (copies == 0u) { kn_tau[j + 1u] = x; kn_lo[j + 1u] = s - wid; kn_hi[j + 1u] = s + wid; }
    total += x;
    s0 = s1;
  }
  if (copies == 0u) { sh_total = total; }
  return vec4f(total, E);
}
@compute @workgroup_size(8, 8)
fn draw_frame(@builtin(global_invocation_id) id: vec3u) {
  if (any(id.xy >= sh.size.xy)) { return; }
  let d = sh_dir(sh.now, vec2f(id.xy));
  let dl2 = dot(d, d);
  let near = textureLoad(in_t, id.xy, 0);
  let na = textureLoad(in_a, id.xy, 0); let nb = textureLoad(in_b, id.xy, 0);
  kn_tau[0] = near.x; kn_lo[0] = na.x; kn_hi[0] = nb.w;
  var seen: vec4f;
  if (sh_covered(d, 0u)) {
    seen = sh_behind(d, dl2, near, 0u);
    let old = bitcast<f32>(sh.first.w);
    if (old > 0.0 && sh_covered(d, 8u)) {
      let x = sh_behind(d, dl2, near, 8u);
      let kv = sh_kv();
      seen = vec4f(-log(max(mix(exp(-kv * seen.x), exp(-kv * x.x), old), 1e-30)) / kv, mix(seen.yzw, x.yzw, old));
    }
  } else {
    // What lies behind the near part was marched for this ray alone.
    let kv = sh_kv();
    var E = vec3f(0.0); var T = 0.0; var m = 1e-30; var ends = vec2f(0.0);
    for (var j = -1; j <= 1; j++) { for (var i = -1; i <= 1; i++) {
      let q = clamp(vec2i(id.xy) + vec2i(i, j), vec2i(0), vec2i(sh.size.xy) - 1);
      let w = f32(2 - abs(i)) * f32(2 - abs(j)) / 16.0; let x = textureLoad(fill_t, q, 0);
      E += w * x.yzw; T += w * exp(-kv * x.x); m += w * x.x; ends += w * x.x * vec2f(textureLoad(fill_a, q, 0).x, textureLoad(fill_b, q, 0).w);
    } }
    let n = sh.size.z;
    kn_tau[n] = -log(max(T, 1e-30)) / kv; kn_lo[n] = ends.x / m; kn_hi[n] = ends.y / m;
    sh_total = near.x + kn_tau[n];
    seen = vec4f(sh_total, near.yzw + exp(-sh.k_ext.xyz * near.x) * E);
  }
  let total = sh_total;
  let n = sh.size.z;
  let first = sh.first.x;
  // Depths at even steps of the column, for the light of stars in the dust.
  var a = vec4f(0.0); var b = vec4f(0.0);
  if (total > 0.0) {
    var acc = 0.0; var q = 0u; var last = 0.0;
    for (var j = 0u; j <= n && q < 8u; j++) {
      if (j > 0u && j <= first) { continue; }
      let t = kn_tau[j];
      if (t <= 0.0) { continue; }
      while (q < 8u && total * f32(q) / 7.0 <= acc + t) {
        let v = mix(kn_lo[j], kn_hi[j], clamp((total * f32(q) / 7.0 - acc) / t, 0.0, 1.0));
        if (q < 4u) { a[q] = v; } else { b[q - 4u] = v; }
        q += 1u;
      }
      acc += t; last = kn_hi[j];
    }
    while (q < 8u) { if (q < 4u) { a[q] = last; } else { b[q - 4u] = last; } q += 1u; }
  }
  textureStore(out_a, id.xy, a);
  textureStore(out_b, id.xy, b);
  textureStore(out_t, id.xy, seen);
}
