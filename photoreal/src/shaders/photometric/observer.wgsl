// What the camera's own motion and one hole do to a ray, for every pass that needs it. The host (photometric/observer/)
// computes the block below once a frame in 64 bits. Nothing here is built or bound while the observer is off.
//
// ob_look: a direction of the ship's camera -> the direction in the star frame the light came from, the ratio g of seen
// to sent frequency, and the share of sky one unit of view holds. After relativity-2 gpu/observer.wgsl.
struct Observer {
  axis: vec4f,                 // flight direction, w = beta shown
  boost: vec4f,                // 1 - beta, gamma, gamma beta of the shown motion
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
}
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
