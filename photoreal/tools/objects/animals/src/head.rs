//! What turns a tapering loft into a face: cheek, brow, lids round a real eyeball, nostrils, the line of the mouth. All in the head's own axes (u forward, y left, v up).
use crate::{deer::*, loft::*, m::*};
fn egg(p: V, c: V, r: V) -> f32 { let q = p - c; let a = V(q.0 / r.0, q.1 / r.1, q.2 / r.2); let k = a.len(); let g = V(a.0 / r.0, a.1 / r.1, a.2 / r.2).len(); if g < 1e-9 { -r.0.min(r.1).min(r.2) } else { k * (k - 1.0) / g } }
fn bar(p: V, a: V, b: V, r: f32) -> f32 { let e = b - a; let t = sat((p - a).dot(e) / e.dot(e)); (p - a - e * t).len() - r }
/// Axes of the eye opening: outward, along the slit, across it.
pub fn eye_axes() -> (V, V, V) { let o = V(0.30, 0.94, 0.17).unit(); let l = V(0.93, 0.0, -0.36); let l = (l - o * l.dot(o)).unit(); (o, l, l.cross(o).unit()) }
/// Adds the face to a distance d already found for the head's loft. p in head axes (not scaled), both sides folded to y >= 0.
pub fn face(pl: &Plan, q: V, d: f32) -> f32 {
    let p = V(q.0, q.1.abs(), q.2); let mut d = d; let m = pl.muzzle;
    d = melt(d, egg(p, V(0.066, 0.034, -0.022), V(0.050, 0.0185, 0.036)), 0.022);     // chewing muscle
    d = melt(d, bar(p, V(0.150, 0.0345, 0.006), V(0.060, 0.0475, 0.006), 0.0065), 0.018); // cheek bone below the eye
    d = melt(d, bar(p, V(0.255, 0.0, 0.0235 * m), V(0.17, 0.0, 0.036), 0.006), 0.016);      // bridge of the nose
    let e = pl.eye; let (o, l, u) = eye_axes(); d = melt(d, (p - e).len() - (pl.eye_r + 0.0036), 0.014);
    d = melt(d, bar(p, e + u * 0.0175 - l * 0.010 + o * 0.004, e + u * 0.0165 + l * 0.012 + o * 0.004, 0.0062), 0.010); // brow
    let r = (p - e - o * pl.eye_r * 0.95) - V::all(0.0); let (a, b, c) = (r.dot(l), r.dot(u), r.dot(o)); let slit = egg(V(a, b + 0.0008 + 6.0 * a * a, c), V::all(0.0), V(0.0152, 0.0106, 0.0150)); d = carve(d, slit, 0.0022);
    d = carve(d, bar(p, e + l * 0.0165 + o * 0.0125, e + l * 0.0245 + o * 0.0085 - u * 0.0035, 0.0011), 0.0035); // tear corner
    // nose: swollen rims round comma-shaped nostrils, a groove between
    d = melt(d, egg(p, V(0.280, 0.0155 * m, 0.0035), V(0.0145, 0.0115, 0.0135)), 0.010);
    d = carve(d, egg(p, V(0.2915, 0.0195 * m, 0.0035), V(0.0085, 0.0060, 0.0052)), 0.0030); d = carve(d, bar(p, V(0.286, 0.0240 * m, 0.0055), V(0.2755, 0.0268 * m, 0.0085), 0.0017), 0.0030);
    d = carve(d, bar(p, V(0.304, 0.0, 0.006), V(0.301, 0.0, -0.013), 0.0010), 0.0030);
    // mouth: a line from the tip back under the cheek, the lower lip set in
    let mx = |x: f32| -0.0150 - 0.0010 * ((0.300 - x) / 0.09) + 0.004 * smooth(0.225, 0.205, x); let along = V(p.0, p.1, p.2 - mx(p.0)); if p.0 > 0.195 { let w = along.2.abs(); let g = (w - 0.0009).max(-(d + 0.0032)).max(0.208 - p.0); d = carve(d, g, 0.0026); }
    d
}
