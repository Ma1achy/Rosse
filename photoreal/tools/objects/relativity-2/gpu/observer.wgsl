// The moving observer, for the live engine. Portable WGSL: 32-bit floats, storage buffers, no extensions.
// Everything a pixel needs is a sky direction and two numbers (slide gc, gain), whichever way the camera moves.

struct Observer {
  axis: vec4f,          // flight direction in the star frame; w = beta
  boost: vec4f,         // 1 - beta (from the CPU, in 64 bits), gamma, gamma beta, unused
  on: vec4f,            // switches 0..1: aberration (already folded into axis and boost), colour, beaming, delay
  own: vec4f,           // the TRUE motion for g when aberration is off or half on: axis * beta, gamma
}

struct Seen { dir: vec3f, g: f32 }

// Ship view direction -> star-frame direction and g. 24 operations. Exact to 3e-7 at any speed.
fn boost_view(d: vec3f, o: Observer) -> Seen {
  let mu = dot(d, o.axis.xyz);
  let e = d - o.axis.xyz;
  let h = 0.5 * dot(e, e);                                   // 1 - mu without cancellation
  let g = 1.0 / (o.boost.y * (o.boost.x + o.axis.w * h));
  let along = (o.boost.y - 1.0) * mu - o.boost.z;
  return Seen((d + along * o.axis.xyz) * g, g);
}

// g of a star-frame direction for the camera's true motion: used while the aberration switch is not fully on.
fn own_g(n: vec3f, o: Observer) -> f32 { return o.own.w * (1.0 + dot(n, o.own.xyz)); }

// (spectral slide, gain on I_nu). obj is the ratio that belongs to the object (its own motion and gravity) and always stays.
fn slide(g_own: f32, obj: f32, o: Observer) -> vec2f {
  let l = log2(max(g_own, 1e-20));
  let gc = exp2(l * o.on.y);
  return vec2f(gc * obj, exp2(l * (4.0 * o.on.z - o.on.y)) * obj * obj * obj);
}

// ---- things that move under the camera -----------------------------------------------------------------------------
// How long ago the light left a thing that is at x (from the camera) now, moving steadily at v. Closed form.
fn delay_steady(x: vec3f, v: vec3f, on: f32) -> f32 {
  let b = dot(x, v); let a = max(1.0 - dot(v, v), 1e-9); let r2 = dot(x, x);
  return on * (sqrt(b * b + a * r2) - b) / a;
}
// Circle of radius r, rate w, phase p, in the plane (e1, e2) round c: one closed step and one Newton step.
fn delay_circle(c: vec3f, e1: vec3f, e2: vec3f, r: f32, w: f32, p: f32, on: f32) -> f32 {
  let x0 = c + r * (cos(p) * e1 + sin(p) * e2); let v0 = r * w * (cos(p) * e2 - sin(p) * e1);
  var s = delay_steady(x0, v0, 1.0);
  for (var i = 0; i < 2; i++) {
    let q = p - w * s; let x = c + r * (cos(q) * e1 + sin(q) * e2); let v = r * w * (cos(q) * e2 - sin(q) * e1); let l = length(x);
    s -= (s - l) / (1.0 + dot(x, v) / l);
  }
  return on * s;
}

// ---- maps that are round about one axis: warp bubble from the bridge, hole without spin --------------------------------
// One table a frame. Bubble: entry k at angle pi k / (n - 1). Hole: entry k at w = -ln(1 - angle / edge), w = 14 k / (n - 1),
// which turns the endless winding at the edge of the dark into a straight line. Entries: (sky angle, g).
struct Round { axis: vec3f, edge: f32 }                         // edge < 0: bubble
fn round_view(d: vec3f, m: Round, tab: ptr<storage, array<vec2f>, read>) -> vec4f {
  let n = f32(arrayLength(tab) - 1u);
  let s = d - dot(d, m.axis) * m.axis; let q = length(s);
  let ang = atan2(q, dot(d, m.axis));
  var x = ang / 3.14159265 * n;
  if (m.edge > 0.0) {
    if (ang >= m.edge) { return vec4f(0.0); }
    x = min(-log(1.0 - ang / m.edge) / 14.0, 1.0) * n;
  }
  let i = min(u32(x), u32(n) - 1u); let e = mix(tab[i], tab[i + 1u], x - f32(i));
  if (e.y < 1e-3) { return vec4f(0.0); }                       // behind a bubble faster than light
  return vec4f(cos(e.x) * m.axis + sin(e.x) * s / max(q, 1e-12), e.y);
}

// ---- a hole with spin: light traced through the horizon -----------------------------------------------------------------
struct Hole {
  // E, L, S theta', S r' of the light seen along d are linear in d: value = x.w + dot(x.xyz, d). Four rows a frame from the CPU
  // (64 bits), so no metric is ever evaluated here, inside or outside.
  e: vec4f, l: vec4f, t: vec4f, r: vec4f,
  at: vec4f,            // u = 1/r, sin theta, cos theta, spin a
  way: vec4f,           // cos phi, sin phi (infalling azimuth), 1 / r+, steps N
}

fn drift(u: f32, v: f32, al: f32, k: f32, a2: f32) -> f32 {     // v = du/dMino along the light, forwards
  let p = 1.0 + al * u * u;
  if (v > 0.0) { return k * u * u / (p + v) - 1.0; }              // infalling light: regular through the horizon
  return (p - v) / (1.0 - 2.0 * u + a2 * u * u) - 1.0;
}
fn hermite1(p: f32, dp: f32, q: f32, dq: f32, h: f32, t: f32) -> f32 {
  return p + t * (h * dp + t * (3.0 * (q - p) - h * (2.0 * dp + dq) + t * (2.0 * (p - q) + h * (dp + dq))));
}

// -> sky direction, E (0 = dark). g = 1 / E. About 150 operations a step.
fn hole_view(d: vec3f, c: Hole) -> vec4f {
  let E = c.e.w + dot(c.e.xyz, d);
  if (E <= 0.0) { return vec4f(0.0); }
  let L = (c.l.w + dot(c.l.xyz, d)) / E; let td = (c.t.w + dot(c.t.xyz, d)) / E; let rr = (c.r.w + dot(c.r.xyz, d)) / E;
  let a = c.at.w; let a2 = a * a; let sn = c.at.y; let f1 = L / sn; let w0 = a * sn - f1;
  let K = td * td + w0 * w0; let q = K + 2.0 * a * L - a2; let al = a2 - a * L; let eta = K - (L - a) * (L - a);
  let uh = c.way.z; var u = c.at.x;
  if (u > uh && 1.0 + al * uh * uh <= 0.0) { return vec4f(0.0); }
  var v = rr * u * u; let cp = c.way.x; let sp = c.way.y;
  var n = vec3f(sn * cp, sn * sp, c.at.z);
  var m = -vec3f(td * c.at.z * cp - f1 * sp, td * c.at.z * sp + f1 * cp, -td * sn);
  var ph = 0.0; let c1 = a2 - q; let b3 = 3.0 * K; let b4 = 2.0 * a2 * eta; let s2 = 2.0 / c.way.w;
  for (var i = 0; i < 160; i++) {
    let h = s2 / sqrt(1.0 / (1.0 + u * u) + 0.25 * q + 1.5 * b3 * u);
    let a_1 = u * (c1 + u * (b3 - b4 * u)); var f_1 = -(q + 2.0 * a2 * n.z * n.z) * n; f_1.z += a2 * n.z;
    let ua = u + 0.5 * h * (v + 0.25 * h * a_1); let na = n + 0.5 * h * (m + 0.25 * h * f_1);
    let a_2 = ua * (c1 + ua * (b3 - b4 * ua)); var f_2 = -(q + 2.0 * a2 * na.z * na.z) * na; f_2.z += a2 * na.z;
    let ub = u + h * (v + 0.5 * h * a_2); let nb = n + h * (m + 0.5 * h * f_2);
    let a_3 = ub * (c1 + ub * (b3 - b4 * ub)); var f_3 = -(q + 2.0 * a2 * nb.z * nb.z) * nb; f_3.z += a2 * nb.z;
    var u1 = u + h * (v + h / 6.0 * (a_1 + 2.0 * a_2)); var v1 = v + h / 6.0 * (a_1 + 4.0 * a_2 + a_3);
    let n1 = n + h * (m + h / 6.0 * (f_1 + 2.0 * f_2)); let m1 = m + h / 6.0 * (f_1 + 4.0 * f_2 + f_3);
    var t = 1.0; let end = u1 <= 0.0;
    if (end) {
      t = u / (u - u1);
      for (var j = 0; j < 3; j++) {
        let A = h * v; let B = 3.0 * (u1 - u) - h * (2.0 * v + v1); let C = 2.0 * (u - u1) + h * (v + v1);
        t -= (u + t * (A + t * (B + t * C))) / (A + t * (2.0 * B + 3.0 * t * C));
      }
      u1 = 0.0; v1 = -1.0;
    }
    let g = h * t;
    if (a != 0.0) {
      let um = 0.5 * (u + u1) + 0.125 * g * (v - v1); let vm = 1.5 * (u1 - u) / g - 0.25 * (v + v1);
      ph -= g / 6.0 * a * (drift(u, -v, al, K, a2) + 4.0 * drift(um, -vm, al, K, a2) + drift(u1, -v1, al, K, a2));
    }
    if (end) {
      let o = vec3f(hermite1(n.x, m.x, n1.x, m1.x, h, t), hermite1(n.y, m.y, n1.y, m1.y, h, t), hermite1(n.z, m.z, n1.z, m1.z, h, t));
      let cs = cos(ph); let ss = sin(ph);
      return vec4f(normalize(vec3f(cs * o.x - ss * o.y, ss * o.x + cs * o.y, o.z)), E);
    }
    u = u1; v = v1; n = n1; m = m1;
    if (v > 0.0 && u >= uh) { return vec4f(0.0); }
  }
  return vec4f(0.0);
}
