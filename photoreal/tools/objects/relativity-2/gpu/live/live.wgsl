struct Frame {
  size: vec4f,           // width, height, pixel size (tangent), time
  right: vec4f, up: vec4f, ahead: vec4f,          // picture axes in the carried frame; .w: colour switch, beaming switch, exposure, cell
  grid: vec4f,           // columns, rows, tolerance in pixels, unused
}
@group(0) @binding(0) var<uniform> F: Frame;
@group(0) @binding(1) var<uniform> hole: Hole;
@group(0) @binding(2) var<storage, read_write> cells: array<vec4f>;
@group(0) @binding(3) var sky: texture_2d_array<f32>;
@group(0) @binding(4) var skyb: texture_2d_array<f32>;
@group(0) @binding(5) var smp: sampler;
@group(0) @binding(6) var<storage, read> tab: array<f32>;       // band scales, blackbody, weights, extinction
@group(0) @binding(7) var<storage, read> cell_start: array<u32>;
@group(0) @binding(8) var<storage, read> stars: array<vec4f>;
@group(0) @binding(9) var pic: texture_storage_2d<rgba16float, write>;
const PI = 3.14159265;
const NB = 27; const BB = 54; const WT = 1078; const EX = 1110;  // offsets in tab

fn view_dir(p: vec2f) -> vec3f { return normalize(F.ahead.xyz + (p.x - 0.5 * F.size.x) * F.size.z * F.right.xyz + (0.5 * F.size.y - p.y) * F.size.z * F.up.xyz); }
fn uses_grid() -> bool { return F.ahead.w > 1.5; }

@compute @workgroup_size(8, 8) fn grid_main(@builtin(global_invocation_id) i: vec3u) {
  let c = vec2u(F.grid.xy); if (i.x >= c.x || i.y >= c.y) { return; }
  cells[i.y * c.x + i.x] = hole_view(view_dir((vec2f(i.xy) - 1.0) * F.ahead.w), hole);
}
fn at_cell(x: i32, y: i32) -> vec4f { let c = vec2i(F.grid.xy); let p = clamp(vec2i(x, y), vec2i(0), c - 1); return cells[p.y * c.x + p.x]; }
// how far a straight blend may miss, from the bend of the map; dark neighbours count as too far
fn bend(x: i32, y: i32) -> f32 {
  let m = at_cell(x, y); let a = at_cell(x - 1, y); let b = at_cell(x + 1, y); let c = at_cell(x, y - 1); let d = at_cell(x, y + 1);
  if (min(min(min(a.w, b.w), min(c.w, d.w)), m.w) <= 0.0) { return 9.0; }
  return max(length(a.xyz - 2.0 * m.xyz + b.xyz), length(c.xyz - 2.0 * m.xyz + d.xyz)) * 0.125;
}

fn blackbody(lt: f32) -> vec3f {
  let x = clamp((lt - 5.521461) / (15.201805 - 5.521461) * 255.0, 0.0, 254.99); let i = u32(x); let f = x - f32(i); let a = BB + i * 4u;
  return exp(mix(vec3f(tab[a], tab[a + 1u], tab[a + 2u]), vec3f(tab[a + 4u], tab[a + 5u], tab[a + 6u]), f));
}
fn dust(um: f32) -> f32 { let x = clamp((log(um) + 3.912023) / (4.0943446 + 3.912023) * 127.0, 0.0, 126.99); let i = u32(x); return exp(mix(tab[EX + i], tab[EX + i + 1u], x - f32(i))); }

// Smooth sky: five band layers, blended in logarithms, eight wavelengths, three sums.
fn smooth_sky(q: vec3f, du: vec2f, dv: vec2f, gc: f32, share: f32) -> vec3f {
  let uv = vec2f(atan2(q.y, q.x) / (2.0 * PI) + 0.5, acos(clamp(q.z, -1.0, 1.0)) / PI);
  let x0 = log2(4.0 * gc) * 3.0; let base = clamp(i32(floor(x0)), 0, NB - 1);          // 0.4 um over 0.1 um
  var L: array<f32, 5>;
  for (var k = 0; k < 5; k++) {
    let b = min(base + k, NB - 1); let lo = tab[b * 2]; let s = tab[b * 2 + 1];
    let v = textureSampleGrad(sky, smp, uv, b, du, dv).r; let w = textureSampleGrad(skyb, smp, uv, b, du, dv).r;
    L[k] = lo + s * mix(v, w, share);
  }
  var o = vec3f(0.0);
  for (var c = 0; c < 8; c++) {
    let x = log2((0.4 + f32(c) * 0.3 / 7.0) * gc * 10.0) * 3.0; let fade = clamp((x + 0.17) / 0.34, 0.0, 1.0); if (x > f32(NB - 1)) { continue; }
    let y = clamp(x - f32(base), 0.0, 3.999); let i = u32(y); let v = fade * exp(mix(L[i], L[i + 1u], y - f32(i)) + 40.0);      // e40 keeps clear of the smallest floats
    let w = WT + c * 4; o += v * vec3f(tab[w], tab[w + 1], tab[w + 2]);
  }
  return o * 4.248354e-18;
}

// Every star near this pixel's place on the sky, drawn as a round dot on the SCREEN. Its light is spread over the dot, so nothing is lost however the
// sky is bent. A, B: how the sky place moves for one pixel right and down.
fn star_sky(q: vec3f, A: vec3f, B: vec3f, gc: f32) -> vec3f {
  let aa = dot(A, A); let bb = dot(B, B); let ab = dot(A, B); let det = max(aa * bb - ab * ab, 1e-30);
  let y0 = (1.0 - q.z) * 64.0; let x0 = (atan2(q.y, q.x) / (2.0 * PI) + 0.5) * 256.0; let flat_ = max(sqrt(1.0 - q.z * q.z), 0.02);
  let rx = clamp(2.2 * sqrt(aa + bb) / flat_ * 40.74, 0.0, 3.0); let ry = clamp(2.2 * sqrt(aa + bb) * flat_ * 64.0, 0.0, 2.0);
  var o = vec3f(0.0);
  for (var j = i32(floor(y0 - ry)); j <= i32(floor(y0 + ry)); j++) {
    if (j < 0 || j > 127) { continue; }
    for (var i = i32(floor(x0 - rx)); i <= i32(floor(x0 + rx)); i++) {
      let c = u32(j) * 256u + u32((i + 256) % 256);
      for (var s = cell_start[c]; s < cell_start[c + 1u]; s++) {
        let S = stars[s * 2u]; let d = S.xyz - q; let p = dot(d, A); let r = dot(d, B);
        let u = vec2f(p * bb - r * ab, r * aa - p * ab) / det; let e = dot(u, u);            // place on the screen, pixels
        if (e > 5.0) { continue; }
        let T = stars[s * 2u + 1u]; o += blackbody(T.x + log(gc)) * S.w * exp(-0.92 * T.y * dust(0.55 * gc)) * exp(-1.6 * e) * (1.6 / PI);
      }
    }
  }
  return o / sqrt(det);                                   // light per solid angle of SKY; the caller's gain turns it into light seen
}

@compute @workgroup_size(8, 8) fn sky_main(@builtin(global_invocation_id) id: vec3u) {
  let size = vec2u(F.size.xy); if (id.x >= size.x || id.y >= size.y) { return; }
  let p = vec2f(id.xy) + 0.5; var h = vec4f(0.0); var A = vec3f(0.0); var B = vec3f(0.0); var full = !uses_grid();
  if (!full) {
    let m = F.ahead.w; let x = p / m + 1.0; let i = vec2i(floor(x)); let f = x - floor(x);
    let a = at_cell(i.x, i.y); let b = at_cell(i.x + 1, i.y); let c = at_cell(i.x, i.y + 1); let d = at_cell(i.x + 1, i.y + 1);
    if (max(max(a.w, b.w), max(c.w, d.w)) <= 0.0) { textureStore(pic, id.xy, vec4f(0.0, 0.0, 0.0, 1.0)); return; }
    full = max(max(bend(i.x, i.y), bend(i.x + 1, i.y)), max(bend(i.x, i.y + 1), bend(i.x + 1, i.y + 1))) > F.grid.z * F.size.z;
    if (!full) {
      h = mix(mix(a, b, f.x), mix(c, d, f.x), f.y); h = vec4f(normalize(h.xyz), h.w);
      A = mix(b.xyz - a.xyz, d.xyz - c.xyz, f.y) / m; B = mix(c.xyz - a.xyz, d.xyz - b.xyz, f.x) / m;
    }
  }
  if (full) {
    h = hole_view(view_dir(p), hole);
    let r = hole_view(view_dir(p + vec2f(1.0, 0.0)), hole); let s = hole_view(view_dir(p + vec2f(0.0, 1.0)), hole);
    if (h.w <= 0.0) { textureStore(pic, id.xy, vec4f(0.0, 0.0, 0.0, 1.0)); return; }
    A = select(vec3f(0.3, 0.0, 0.0), r.xyz - h.xyz, r.w > 0.0); B = select(vec3f(0.0, 0.3, 0.0), s.xyz - h.xyz, s.w > 0.0);
  }
  let g = 1.0 / h.w; let gc = pow(g, F.right.w); let gain = pow(g, 4.0 * F.up.w) / gc;
  let q = h.xyz; let s2 = max(1.0 - q.z * q.z, 1e-4); let sn = sqrt(s2);
  let du = vec2f((q.x * A.y - q.y * A.x) / s2 / (2.0 * PI), -A.z / sn / PI); let dv = vec2f((q.x * B.y - q.y * B.x) / s2 / (2.0 * PI), -B.z / sn / PI);
  let wide = max(length(A), length(B)); let share = smoothstep(0.004, 0.012, wide);
  var c = smooth_sky(q, clamp(du, vec2f(-0.4), vec2f(0.4)), clamp(dv, vec2f(-0.4), vec2f(0.4)), gc, share) * gain;
  if (share < 1.0) { c += star_sky(q, A, B, gc) * (1.0 - share) * gain / (gc * gc * gc); }
  textureStore(pic, id.xy, vec4f(min(c * F.size.w, vec3f(6e4)), 1.0));
}
