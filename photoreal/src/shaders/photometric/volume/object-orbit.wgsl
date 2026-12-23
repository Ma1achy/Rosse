// Light paths round a mass that does not spin, for one distance of the camera (docs/objects/object-speed.md, section 6). A path stays in a plane, and in
// it only one number counts: the angle between the ray and the way to the hole. One row a path, evenly spaced in the angle swept round the hole.
//   om_orbit   b / r and its change with the swept angle      om_sweep   whole angle swept, b
// Rows 0 to N/2 - 1 fall in, the rest pass by; both halves crowd towards the path that winds for ever, where everything changes with the logarithm.
struct OoFrame { r0: f32, edge: f32, crowd: f32, rows: f32 }      // camera's distance over the mass; angle of the winding path; how strongly rows crowd
@group(0) @binding(0) var<uniform> oo: OoFrame;
@group(0) @binding(1) var oo_orbit: texture_storage_2d<rgba16float, write>;
@group(0) @binding(2) var oo_sweep: texture_storage_2d<rgba32float, write>;
fn oo_pull(u: vec2f) -> vec2f { return vec2f(u.y, u.x * (3.0 * u.x - 1.0)); }       // u = M / r: u'' = 3 u^2 - u
fn oo_step(u: vec2f, h: f32) -> vec2f {
  let a = oo_pull(u);
  let b = oo_pull(u + 0.5 * h * a);
  let c = oo_pull(u + 0.5 * h * b);
  let d = oo_pull(u + h * c);
  return u + h / 6.0 * (a + 2.0 * (b + c) + d);
}
const OO_COLS: u32 = 512u;
@compute @workgroup_size(1)
fn orbit(@builtin(global_invocation_id) id: vec3u) {
  let n = 0.5 * oo.rows;
  if (f32(id.x) >= oo.rows) { return; }
  let falls = f32(id.x) < n;
  let k = (f32(id.x) - select(n, 0.0, falls)) / (n - 1.0);
  let near = (exp(oo.crowd * k) - 1.0) / (exp(oo.crowd) - 1.0);
  // The two rows at the edge stand a hair to either side of it.
  let off = max(near, 1e-5);
  let turn = select(oo.edge + (3.14159265 - oo.edge) * off * 0.99999, oo.edge * (1.0 - off * 0.99999), falls);
  let u0 = 1.0 / oo.r0;
  let b = oo.r0 * sin(turn) / sqrt(1.0 - 2.0 * u0);
  let start = vec2f(u0, cos(turn) / b);
  // First how far it goes, then again in even pieces.
  var u = start;
  var all = 0.0;
  for (var i = 0; i < 6000; i++) {
    let h = 0.01;
    let v = oo_step(u, h);
    if (v.x <= 0.0) { all += h * u.x / (u.x - v.x); break; }
    if (v.x >= 0.495) { all += h * (0.495 - u.x) / (v.x - u.x); break; }
    all += h;
    u = v;
  }
  u = start;
  let piece = all / f32(OO_COLS - 1u);
  let parts = max(ceil(piece / 0.01), 1.0);
  for (var c = 0u; c < OO_COLS; c++) {
    textureStore(oo_orbit, vec2u(c, id.x), vec4f(b * u, 0.0, 1.0));
    for (var i = 0; i < i32(parts); i++) { u = oo_step(u, piece / parts); }
  }
  textureStore(oo_sweep, vec2u(id.x, 0u), vec4f(all, b, 0.0, 0.0));
}
