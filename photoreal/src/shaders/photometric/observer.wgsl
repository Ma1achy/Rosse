// What the camera's own motion and one hole do to a ray, for every pass that needs it. The host (photometric/observer/)
// computes the block below once a frame in 64 bits. Nothing here is built or bound while the observer is off.
//
// ob_look: a direction of the ship's camera -> the direction in the star frame the light came from, the ratio g of seen
// to sent frequency, and the share of sky one unit of view holds. After relativity-2 gpu/observer.wgsl.
struct Observer {
  axis: vec4f,                 // flight direction, w = beta shown
  boost: vec4f,                // 1 - beta, gamma, gamma beta of the shown motion; w: squared chord from the hole beyond which its bend is under 1/20 pixel
  own: vec4f,                  // 1 - beta, gamma, beta of the true motion
  on: vec4f,                   // colour share, power of g on the brightness
  nodes: vec4f,                // colour nodes: first (in steps of log2 g), steps per octave, count, the one at g = 1
  // A hole. Light seen along d: energy and direction in the free-fall ("rain") frame, and energy for the camera as it
  // moves, each row.w + dot(row.xyz, d). No metric is evaluated here, outside or inside.
  e: vec4f, x: vec4f, y: vec4f, z: vec4f, true_e: vec4f,
  hole: vec4f,                 // direction of the hole, w = half-angle of the dark
  lens: vec4f,                 // free-fall speed, distance (scene units), range of the table, legs (0: no hole)
  back: mat4x4f,               // rain (direction, 1) -> ship (direction, 1) times energy
  k: array<vec4f, 64>,         // opacities per node
  bend: array<vec4f, 512>,     // two entries (bend, slope) each, evenly spaced in -ln((x - dark) / (pi - dark))
  // A hole with spin: E, L, S theta', S r' of light seen along d, four rows; (1/r, sin, cos theta, a); (cos, sin phi,
  // 1/r+, steps); and three rows that turn the hole's frame into the scene's.
  spin: array<vec4f, 9>,
}
// True only in the pipelines a spinning hole asks for (observer/variants.ts withSpin).
const OB_SPIN: bool = false;
// sky: solid angle of sky per solid angle of view; wide: the longer side of a pixel's patch of sky, against a pixel;
// past: pixels outside the edge of the dark (negative inside).
struct ObLook { dir: vec3f, g: f32, sky: f32, wide: f32, past: f32 }
// A direction this many pixels inside the edge still looks at the light next to it, so that passes at half resolution
// know nothing of the edge; the scene pass then cuts it at full resolution (ob_cover).
const OB_RIM: f32 = 6.0;
const OB_BEND_N: f32 = 1024.0;
const OB_PI: f32 = 3.14159265;

fn ob_has_hole() -> bool { return ob.lens.w > 0.0; }

// (bend, d bend / dx) at angle x from the hole, `past` = x - dark edge > 0.
fn ob_bend(past: f32) -> vec2f {
  let w = clamp(-log(past / (OB_PI - ob.hole.w)), 0.0, ob.lens.z);
  let at = w / ob.lens.z * (OB_BEND_N - 1.0);
  let i = min(u32(at), u32(OB_BEND_N) - 2u);
  let t = at - f32(i);
  let p = ob.bend[i / 2u]; let q = ob.bend[(i + 1u) / 2u];
  let a = select(p.zw, p.xy, (i & 1u) == 0u);
  let b = select(q.zw, q.xy, (i & 1u) == 1u);
  let c = 3.0 * (b.x - a.x) - 2.0 * a.y - b.y;
  let d = 2.0 * (a.x - b.x) + a.y + b.y;
  let slope = a.y + t * (2.0 * c + 3.0 * t * d);
  return vec2f(a.x + t * (a.y + t * (c + t * d)), -slope * (OB_BEND_N - 1.0) / ob.lens.z / past);
}

fn ob_look(d: vec3f) -> ObLook {
  if (OB_SPIN) {
    let s = ob_trace(d);
    if (s.w <= 0.0) { return ObLook(d, 0.0, 1.0, 1.0, -1e6); }
    // The bundle's size on the sky, from the rays two pixels beside.
    let e1 = normalize(cross(d, select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(d.z) > 0.9))); let e2 = cross(d, e1);
    let h = 2.0 / obs.reserved0.y;
    let p = ob_trace(normalize(d + h * e1)); let q = ob_trace(normalize(d + h * e2));
    var a = 4.0; var b = 4.0; var sky = 4.0;
    if (min(p.w, q.w) > 0.0) {
      let u = (p.xyz - s.xyz) / h; let v = (q.xyz - s.xyz) / h;
      a = length(u); b = length(v); sky = length(cross(u, v));
    }
    return ObLook(s.xyz, (ob.true_e.w + dot(ob.true_e.xyz, d)) / s.w, max(sky, 1e-6), max(a, b), 1e6);
  }
  return ob_look_round(d);
}
fn ob_look_round(d: vec3f) -> ObLook {
  if (!ob_has_hole()) {
    // Boost without cancellation: 1 - mu from the half-chord. 24 operations.
    let c = d - ob.axis.xyz;
    let h = 0.5 * dot(c, c);
    let g = 1.0 / (ob.boost.y * (ob.boost.x + ob.axis.w * h));
    let n = (d + ((ob.boost.y - 1.0) * (1.0 - h) - ob.boost.z) * ob.axis.xyz) * g;
    // The true motion's g in the direction shown: equal to g above when the directions are fully shifted.
    let s = n + ob.axis.xyz;
    return ObLook(n, ob.own.y * (ob.own.x + ob.own.z * 0.5 * dot(s, s)), g * g, g, 1e6);
  }
  let chord = d - ob.hole.xyz;
  if (dot(chord, chord) > ob.boost.w) { return ObLook(d, 1.0, 1.0, 1.0, 1e6); }   // far from the hole: the plain ray
  let E = ob.e.w + dot(ob.e.xyz, d);
  let q = vec3f(ob.x.w + dot(ob.x.xyz, d), ob.y.w + dot(ob.y.xyz, d), ob.z.w + dot(ob.z.xyz, d)) / E;
  let mu = dot(q, ob.hole.xyz);
  let side = q - mu * ob.hole.xyz;
  let sn = length(side);
  let x = atan2(sn, mu);
  let edge = (x - ob.hole.w) * E * obs.reserved0.y;            // pixels: a ship angle is a rain angle times E
  if (edge <= -OB_RIM) { return ObLook(q, 0.0, 1.0, 1.0, edge); }
  let past = max(x - ob.hole.w, 0.25 / (E * obs.reserved0.y));
  let b = ob_bend(past);
  let y = ob.hole.w + past - b.x;
  let dir = cos(y) * ob.hole.xyz + sin(y) * side / max(sn, 1e-12);
  let g = (ob.true_e.w + dot(ob.true_e.xyz, d)) / (E * (1.0 - ob.lens.x * mu));
  let along = abs(1.0 - b.y); let across = abs(sin(y)) / max(sn, 1e-9);
  return ObLook(dir, g, max(along * across, 1e-6) / (E * E), max(along, across) / E, edge);
}
// Share of a pixel outside the dark.
fn ob_cover(l: ObLook) -> f32 { return clamp(0.5 + l.past, 0.0, 1.0); }

// Colour: the spectrum is read at (observed wavelength) x g^colour. `n` is where that lies on the nodes.
struct ObSlide { i: u32, f: f32, gain: f32 }
fn ob_slide(g: f32) -> ObSlide {
  let l = log2(max(g, 1e-6));
  let at = clamp(l * ob.on.x * ob.nodes.y + ob.nodes.w, 0.0, ob.nodes.z - 1.001);
  // Bolometric brightness goes as g^4; per unit of the slid frequency one power goes to the colour share.
  return ObSlide(u32(at), fract(at), exp2(clamp(l * ob.on.y, -60.0, 60.0)));
}
fn ob_kext(s: ObSlide) -> vec3f { return mix(ob.k[s.i].xyz, ob.k[s.i + 1u].xyz, s.f); }

// ---- points -----------------------------------------------------------------------------------------------------------
// Ship direction from a star-frame (or, with a hole, rain-frame) direction.
fn ob_unboost(n: vec3f) -> vec3f {
  let c = n + ob.axis.xyz;
  let h = 0.5 * dot(c, c);                                    // 1 + mu
  let g = ob.boost.y * (ob.boost.x + ob.axis.w * h);
  return (n + ((ob.boost.y - 1.0) * (h - 1.0) + ob.boost.z) * ob.axis.xyz) / g;
}
struct ObImage { dir: vec3f, flux: f32, g: f32 }   // ship direction, brightness of the image against the unlensed point; 0: none
// Image `which` (0: the star's own side, 1: the far side of the hole) of a star at `s` from the camera (star frame axes,
// scene units). With the way to the hole marched apart (lens.w = 2) the bend sits as far ahead as the hole is now.
fn ob_image(s: vec3f, which: u32) -> ObImage {
  let first = ob_image_round(s, which);
  if (!OB_SPIN || first.flux <= 0.0) { return first; }
  return ob_image_spin(normalize(s), first);
}
fn ob_image_round(s: vec3f, which: u32) -> ObImage {
  let far = length(s);
  if (!ob_has_hole()) {
    if (which > 0u) { return ObImage(vec3f(0.0), 0.0, 1.0); }
    let d = ob_unboost(s / far);
    let l = ob_look(d);
    return ObImage(d, 1.0 / l.sky, l.g);
  }
  let r = select(0.0, ob.lens.y, ob.lens.w > 1.5);
  let mu = dot(s, ob.hole.xyz) / far;
  let side = s / far - mu * ob.hole.xyz;
  let sn = length(side);
  let away = select(vec3f(1.0, 0.0, 0.0), side / max(sn, 1e-20), sn > 1e-12);
  let want = select(atan2(sn, mu), -atan2(sn, mu), which > 0u);
  // The sky angle grows steadily with the angle seen: bisect over the table, then close in.
  var lo = 0.0; var hi = ob.lens.z;                            // w: hi is at the dark, where the sky angle runs to -infinity
  for (var k = 0; k < 26; k++) {
    let w = 0.5 * (lo + hi);
    if (ob_sky_angle(w, r, far) > want) { lo = w; } else { hi = w; }
  }
  let w = 0.5 * (lo + hi);
  let past = (OB_PI - ob.hole.w) * exp(-w);
  let x = ob.hole.w + past;
  if (w > ob.lens.z - 0.01) { return ObImage(vec3f(0.0), 0.0, 1.0); }
  // Solid angle of the image over that of the star: sin x dx / (sin psi dpsi).
  let e = 0.01;
  let dpsi = (ob_sky_angle(w - e, r, far) - ob_sky_angle(w + e, r, far)) / (past * (exp(e) - exp(-e)));
  let mag = sin(x) / max(abs(sn * dpsi), 1e-5 * sin(x));
  let q = cos(x) * ob.hole.xyz + select(sin(x), -sin(x), which > 0u) * away;
  let b = vec4f(q, 1.0) * ob.back;
  let d = b.xyz / b.w;
  let E = 1.0 / b.w;                                           // rain energy per ship energy
  let g = (ob.true_e.w + dot(ob.true_e.xyz, d)) / (E * (1.0 - ob.lens.x * cos(x)));
  return ObImage(normalize(d), mag * E * E, g);
}
// Direction (angle from the hole) of a thing `far` away that is seen at table place w.
fn ob_sky_angle(w: f32, r: f32, far: f32) -> f32 {
  let past = (OB_PI - ob.hole.w) * exp(-w);
  let x = ob.hole.w + past;
  let y = x - ob_bend(past).x;
  if (r <= 0.0) { return y; }
  if (far <= r) { return x; }
  // On the leg that starts at r along x and runs along y, the point at distance `far`.
  let c = cos(x - y);
  let l = sqrt(max(r * r * c * c - r * r + far * far, 0.0)) - r * c;
  return x + atan2(-l * sin(x - y), r + l * c);
}

// ---- spin: light traced through the horizon, after relativity-2 gpu/observer.wgsl hole_view ---------------------------
// No metric is evaluated: the four rows carry it. About 150 operations a step.
fn ob_drift(u: f32, v: f32, al: f32, k: f32, a2: f32) -> f32 {  // v = du / dMino along the light, forwards
  let p = 1.0 + al * u * u;
  if (v > 0.0) { return k * u * u / (p + v) - 1.0; }              // light falling in: regular at the horizon
  return (p - v) / (1.0 - 2.0 * u + a2 * u * u) - 1.0;
}
fn ob_cubic(p: vec3f, dp: vec3f, q: vec3f, dq: vec3f, h: f32, t: f32) -> vec3f {
  return p + t * (h * dp + t * (3.0 * (q - p) - h * (2.0 * dp + dq) + t * (2.0 * (p - q) + h * (dp + dq))));
}
fn ob_pull(n: vec3f, q: f32, a2: f32) -> vec3f { return -(q + 2.0 * a2 * n.z * n.z) * n + vec3f(0.0, 0.0, a2 * n.z); }
// -> sky direction in the scene, energy far away (0: dark).
fn ob_trace(d: vec3f) -> vec4f {
  let v4 = vec4f(d, 1.0);
  let E = dot(ob.spin[0], v4);
  if (E <= 0.0) { return vec4f(0.0); }
  let L = dot(ob.spin[1], v4) / E; let td = dot(ob.spin[2], v4) / E; let rr = dot(ob.spin[3], v4) / E;
  let at = ob.spin[4]; let way = ob.spin[5];
  let a = at.w; let a2 = a * a; let sn = at.y; let f1 = L / sn; let w0 = a * sn - f1;
  let K = td * td + w0 * w0; let q = K + 2.0 * a * L - a2; let al = a2 - a * L; let eta = K - (L - a) * (L - a);
  let uh = way.z; var u = at.x;
  if (u > uh && 1.0 + al * uh * uh <= 0.0) { return vec4f(0.0); }
  var v = rr * u * u;
  var n = vec3f(sn * way.x, sn * way.y, at.z);
  var m = -vec3f(td * at.z * way.x - f1 * way.y, td * at.z * way.y + f1 * way.x, -td * sn);
  var ph = 0.0; let c1 = a2 - q; let b3 = 3.0 * K; let b4 = 2.0 * a2 * eta;
  for (var i = 0; i < 160; i++) {
    let h = 2.0 / way.w / sqrt(1.0 / (1.0 + u * u) + 0.25 * q + 1.5 * b3 * u);
    let a_1 = u * (c1 + u * (b3 - b4 * u)); let f_1 = ob_pull(n, q, a2);
    let ua = u + 0.5 * h * (v + 0.25 * h * a_1); let na = n + 0.5 * h * (m + 0.25 * h * f_1);
    let a_2 = ua * (c1 + ua * (b3 - b4 * ua)); let f_2 = ob_pull(na, q, a2);
    let ub = u + h * (v + 0.5 * h * a_2); let nb = n + h * (m + 0.5 * h * f_2);
    let a_3 = ub * (c1 + ub * (b3 - b4 * ub)); let f_3 = ob_pull(nb, q, a2);
    var u1 = u + h * (v + h / 6.0 * (a_1 + 2.0 * a_2)); var v1 = v + h / 6.0 * (a_1 + 4.0 * a_2 + a_3);
    let n1 = n + h * (m + h / 6.0 * (f_1 + 2.0 * f_2)); let m1 = m + h / 6.0 * (f_1 + 4.0 * f_2 + f_3);
    var t = 1.0; let end = u1 <= 0.0;
    if (end) {                                                     // land on infinity
      t = u / (u - u1);
      let A = h * v; let B = 3.0 * (u1 - u) - h * (2.0 * v + v1); let C = 2.0 * (u - u1) + h * (v + v1);
      for (var j = 0; j < 3; j++) { t -= (u + t * (A + t * (B + t * C))) / (A + t * (2.0 * B + 3.0 * t * C)); }
      u1 = 0.0; v1 = -1.0;
    }
    let g = h * t;
    let um = 0.5 * (u + u1) + 0.125 * g * (v - v1); let vm = 1.5 * (u1 - u) / g - 0.25 * (v + v1);
    ph -= g / 6.0 * a * (ob_drift(u, -v, al, K, a2) + 4.0 * ob_drift(um, -vm, al, K, a2) + ob_drift(u1, -v1, al, K, a2));
    if (end) {
      let o = ob_cubic(n, m, n1, m1, h, t); let cs = cos(ph); let ss = sin(ph);
      let w = normalize(vec3f(cs * o.x - ss * o.y, ss * o.x + cs * o.y, o.z));
      return vec4f(dot(ob.spin[6].xyz, w), dot(ob.spin[7].xyz, w), dot(ob.spin[8].xyz, w), E);
    }
    u = u1; v = v1; n = n1; m = m1;
    if (v > 0.0 && u >= uh) { return vec4f(0.0); }
  }
  return vec4f(0.0);
}
// A star's image: from the round hole's, closed in on the traced map (Newton, slopes from two rays beside).
fn ob_image_spin(s: vec3f, first: ObImage) -> ObImage {
  let s1 = normalize(cross(s, select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(s.z) > 0.9))); let s2 = cross(s, s1);
  var d = first.dir; var flux = 0.0; var E = 1.0; var off = 1.0;
  let reach = clamp(length(vec2f(0.02 * first.flux, 0.004)), 0.0005, 0.05);
  for (var i = 0; i < 6; i++) {
    let e1 = normalize(cross(d, select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(d.z) > 0.9))); let e2 = cross(d, e1);
    let h = 0.02 * reach;
    let p = ob_trace(d); let a = ob_trace(normalize(d + h * e1)); let b = ob_trace(normalize(d + h * e2));
    if (min(p.w, min(a.w, b.w)) <= 0.0) { return ObImage(vec3f(0.0), 0.0, 1.0); }
    E = p.w;
    let r = vec2f(dot(p.xyz, s1), dot(p.xyz, s2));
    let ja = vec2f(dot(a.xyz - p.xyz, s1), dot(a.xyz - p.xyz, s2)) / h; let jb = vec2f(dot(b.xyz - p.xyz, s1), dot(b.xyz - p.xyz, s2)) / h;
    let det = ja.x * jb.y - ja.y * jb.x;
    flux = 1.0 / max(abs(det), 1e-5);
    off = select(length(r), 2.0, dot(p.xyz, s) < 0.0);
    var step = -vec2f(r.x * jb.y - r.y * jb.x, ja.x * r.y - ja.y * r.x) / select(det, 1e-6, abs(det) < 1e-6);
    step *= min(1.0, reach / max(length(step), 1e-12));
    if (i < 5) { d = normalize(d + step.x * e1 + step.y * e2); }
  }
  if (off > 2e-3) { return ObImage(vec3f(0.0), 0.0, 1.0); }
  return ObImage(d, flux, (ob.true_e.w + dot(ob.true_e.xyz, d)) / E);
}
