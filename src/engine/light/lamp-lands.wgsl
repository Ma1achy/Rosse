// Where the light of the lamps with a view lands: LAMP_BACKS ways out of each, met with its own picture, and from every place met the light goes on (after Dachsbacher and Stamminger 2005, Reflective shadow maps).
// Once a picture; item-light.wgsl `item_back` reads the places from the end of the sun view. Follows on light/view-struct, light/view, light/lamp-view and body/air, body/mist.
// COUNTS a lamp: 32 places of 3 reads.
struct View { size: vec2f, focal: f32, omega: f32, balls: u32, sources: u32, near: f32, pad: f32, sea: vec4f }   // as in item-light.wgsl: what the air asks
@group(0) @binding(12) var<uniform> view: View;
@group(0) @binding(13) var<uniform> sun_view: SunView;
@group(0) @binding(14) var sun_depth: texture_depth_2d_array;
@group(0) @binding(16) var sun_near: sampler_comparison;
@group(0) @binding(0) var<storage, read_write> lands_at: array<LampBack>;

// Even ways over a ball; of a lamp that points somewhere, over the round part of its picture.
fn land_way(v: LampView, k: u32) -> vec3f {
  let a = 2.39996323 * f32(k);
  let part = (f32(k) + 0.5) / f32(LAMP_BACKS);
  let z = select(1.0 - 2.0 * part, mix(1.0, land_rim(v), part), v.tan_half > 0.0);
  return vec3f(sqrt(max(1.0 - z * z, 0.0)) * vec2f(cos(a), sin(a)), z);
}
fn land_rim(v: LampView) -> f32 { return 1.0 / sqrt(1.0 + 0.97 * v.tan_half * v.tan_half); }
// Where a way ends on the lamp's own axes, m; w: 0 where nothing was drawn.
fn land_end(v: LampView, way: vec3f) -> vec4f {
  let far = way * 100.0;
  let s = lamp_place(v, far);
  if (s.layer < 0) { return vec4f(0.0); }
  let d = textureLoad(sun_depth, vec2i(clamp(s.uv, s.lo, s.hi) * SUN_TEXELS), s.layer, 0);
  if (d <= 0.0) { return vec4f(0.0); }
  return vec4f(far * (s.depth / d), 1.0);
}
@compute @workgroup_size(32) fn lamp_lands(@builtin(global_invocation_id) id: vec3u) {
  let i = id.x / LAMP_BACKS;
  if (i >= 4u) { return; }
  var o = LampBack(vec3f(0.0), 0.0, vec3f(0.0), 0.0);
  if (f32(i) < sun_view.most.w) {
    let v = sun_view.lamps[i];
    let way = land_way(v, id.x % LAMP_BACKS);
    let q = land_end(v, way);
    // Two more a little beside it: how the place is turned.
    let e = normalize(cross(way, select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(way.z) > 0.9)));
    let a = land_end(v, way + 0.03 * e);
    let b = land_end(v, way + 0.03 * cross(way, e));
    if (q.w * a.w * b.w > 0.0) {
      let c = cross(a.xyz - q.xyz, b.xyz - q.xyz);
      let n = c * select(1.0, -1.0, dot(c, way) > 0.0) / max(length(c), 1e-12);
      let angle = select(12.5663706, 6.2831853 * (1.0 - land_rim(v)), v.tan_half > 0.0) / f32(LAMP_BACKS);
      let out = v.x * way.x + v.y * way.y + v.z * way.z;
      o.at = v.at + v.x * q.x + v.y * q.y + v.z * q.z;
      o.n = v.x * n.x + v.y * n.y + v.z * n.z;
      // The patch is a disc of its own size: near it its light does not grow without end.
      o.wide2 = angle * dot(q.xyz, q.xyz) / max(-dot(n, way), 0.2) / 3.14159265;
      o.gives = angle / 3.14159265 * lamp_aims(i, -out);
    }
  }
  lands_at[id.x] = o;
}
