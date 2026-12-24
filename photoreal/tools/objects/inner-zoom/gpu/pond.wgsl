// A drop of pond water in dark field. Each small thing is one record: place, turn, size, depth, kind. The CPU moves it (motion.ts, the same bits everywhere); here it is only drawn. Light bent at an edge is bright, pigment is green, and what lies out of focus spreads its same light over more room.
struct P { size: vec2u, count: u32, pad: u32, field: f32, focus: f32, na: f32, time: f32 }
struct Life { at: vec2f, turn: f32, len: f32, depth: f32, kind: f32, seed: f32, beat: f32 }     // um
@group(0) @binding(0) var<uniform> p: P;
@group(0) @binding(1) var<storage, read> life: array<Life>;
@group(0) @binding(3) var<storage, read_write> img: array<f32>;
fn egg(q: vec2f, r: vec2f) -> f32 { let k = length(q / r); return (k - 1.0) * min(r.x, r.y); }
fn h(i: f32, s: f32) -> f32 { return fract(sin(i * 12.9898 + s * 78.233) * 43758.547); }        // spots only: decides no place
@compute @workgroup_size(8, 8) fn main(@builtin(global_invocation_id) g: vec3u) {
  if (any(g.xy >= p.size)) { return; }
  let px = p.field / f32(p.size.x); let u = vec2f((f32(g.x) + 0.5 - 0.5 * f32(p.size.x)) * px, (0.5 * f32(p.size.y) - f32(g.y) - 0.5) * px); var c = vec3f(0.004, 0.0045, 0.005);
  for (var i = 0u; i < p.count; i++) {
    let l = life[i]; let e = u - l.at; let b = sqrt(0.0361 / (p.na * p.na) * 0.3025 + 0.18 * p.na * p.na * (l.depth - p.focus) * (l.depth - p.focus) + 0.25 * px * px); if (dot(e, e) > (l.len + 3.0 * b) * (l.len + 3.0 * b)) { continue; }
    let q = vec2f(e.x * cos(l.turn) + e.y * sin(l.turn), e.y * cos(l.turn) - e.x * sin(l.turn)); let L = l.len; let k = u32(l.kind); let w = b + 0.35; var d = 0.0; var green = 0.0; var gold = 0.0;
    if (k == 0u) { let x = max(abs(q.x) - L * 0.32, 0.0); d = length(vec2f(x, q.y)) - L * 0.16; }                                             // rod
    if (k == 1u) { d = egg(q, vec2f(L * 0.5, L * 0.38)); green = smoothstep(b, -b, egg(q + vec2f(L * 0.05, 0.0), vec2f(L * 0.36, L * 0.26)));    // whip-bearer
      let r = q.x - L * 0.45; if (r > 0.0 && r < L * 1.4) { for (var s = -1.0; s < 2.0; s += 2.0) { let y = q.y - s * (0.10 * L + 0.32 * r + 0.16 * L * sin(r / L * 5.0 - l.beat * 40.0)); c += vec3f(0.55, 0.6, 0.66) * 0.35 * exp(-y * y / (w * w)) * min(1.0, 0.3 / w); } } }
    if (k == 2u) { d = length(q) - L * 0.5; for (var s = 0.0; s < 14.0; s += 1.0) { let a = 6.2832 * h(s, l.seed); let r = L * 0.42 * sqrt(h(s, l.seed + 3.0)); gold = max(gold, smoothstep(b, -b, egg(q - r * vec2f(cos(a), sin(a)), vec2f(2.8, 2.0)))); } }   // round diatom
    if (k == 3u) { let y = q.y + 0.55 * q.x * q.x / L; let t = clamp(abs(q.x) / (L * 0.5), 0.0, 1.0); let r = L * 0.085 * pow(1.0 - pow(t, 2.6), 0.8); d = max(abs(y) - r, abs(q.x) - L * 0.5); green = smoothstep(b, -b, d + 1.5) * step(L * 0.02, abs(q.x)) * (0.75 + 0.25 * cos(y / max(r, 0.2) * 7.0)); }     // crescent desmid
    if (k == 4u) { let t = q.x / (L * 0.5); let r = L * 0.20 * sqrt(max(1.0 - t * t, 0.0)) * (1.0 + 0.22 * t); d = max(abs(q.y) - r, abs(q.x) - L * 0.5); let o = abs(q.y) - r; if (abs(t) < 1.0 && o > 0.0 && o < 9.0) { let a = 0.5 + 0.5 * cos((q.x + o * 0.6) * 1.9 - l.beat * 90.0); c += vec3f(0.6, 0.64, 0.7) * 0.30 * a * a * exp(-o * 0.25); } c += vec3f(0.35, 0.38, 0.45) * 0.10 * smoothstep(b, -b, d);
      for (var s = 0.0; s < 9.0; s += 1.0) { let f = egg(q - vec2f((h(s, l.seed) - 0.5) * 0.6 * L, (h(s, l.seed + 5.0) - 0.5) * 0.2 * L), vec2f(L * 0.035)); if (h(s, l.seed + 9.0) < 0.5) { green = max(green, 0.8 * smoothstep(b, -b, f)); } else { gold = max(gold, smoothstep(b, -b, f)); } } }   // cilia
    let lost = min(1.0, 0.8 / b * 0.9 + 0.12); c += vec3f(0.62, 0.68, 0.78) * exp(-d * d / (w * w * 1.6)) * lost * 0.8 + vec3f(0.16, 0.62, 0.05) * green * 0.62 + vec3f(0.70, 0.42, 0.08) * gold * 0.6;
  }
  let o = (g.y * p.size.x + g.x) * 3u; let v = 1.0 - exp(-1.5 * c); img[o] = v.x; img[o + 1u] = v.y; img[o + 2u] = v.z;
}
