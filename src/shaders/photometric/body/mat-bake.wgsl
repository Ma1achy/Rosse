// The map of the dark growth over a whole star: six faces of a cube, steps of even angle, edges shared. A number holds both decks, twelve bits each; a texel four places beside one another. Rows as the shared tables have them, with room for a copy.
struct MatWork { star: MatStar, first: u32, side: u32, later: f32, pad: f32 }
@group(0) @binding(0) var<uniform> work: MatWork;
@group(0) @binding(1) var<storage, read> poles: array<vec4f>;
@group(0) @binding(2) var<storage, read_write> map: array<vec4f>;
var<private> mat_star: MatStar;
fn mat_pole(i: u32) -> vec4f { return poles[i]; }
fn mat_way(face: u32, a: f32, b: f32) -> vec3f { let s = select(1.0, -1.0, (face & 1u) == 1u); let k = vec2f(tan(a * 0.78539816), tan(b * 0.78539816)); if (face < 2u) { return normalize(vec3f(s, k)); } if (face < 4u) { return normalize(vec3f(k.x, s, k.y)); } return normalize(vec3f(k, s)); }
fn mat_bits(f: f32) -> f32 { return floor(clamp((f + 2.5) / 5.0, 0.0, 1.0) * 4095.0 + 0.5); }
@compute @workgroup_size(16) fn bake(@builtin(global_invocation_id) id: vec3u) {
  mat_star = work.star; let n = work.side; let t = work.first + id.x; if (4u * t >= 6u * n * n) { return; } var o = vec4f(0.0);
  for (var c = 0u; c < 4u; c++) { let i = 4u * t + c; let p = vec2f(f32(i % n), f32(i / n % n)) * 2.0 / f32(n - 1u) - 1.0; let w = mat_way(i / (n * n), p.x, p.y); o[c] = mat_bits(mat_field(w, mat_star.days)) * 4096.0 + mat_bits(mat_field(w, mat_star.days + work.later)); }
  let l = t % 2701u; map[(t / 2701u * 37u + l / 73u) * 80u + l % 73u] = o;
}
