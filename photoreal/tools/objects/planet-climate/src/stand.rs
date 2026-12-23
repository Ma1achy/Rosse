//! Where single plants stand. One answer for every distance: on a page seen from the air the same trees are domes in the height, near the eye they are grown plants, and far off they
//! are the share of ground they cover. Places come from jittered lattices and the seed alone; how many stand follows the cover the rules gave.
use crate::m::*;
#[derive(Clone, Copy, Debug)] pub struct Stem { pub x: f64, pub y: f64, /** crown radius and height, m */ pub r: f32, pub tall: f32, pub needle: bool, pub id: u32 }
fn h2(i: i64, j: i64, s: u32) -> u32 { crate::noise::hash(i as i32, j as i32, (i >> 32) as i32 ^ 71, s) }
#[inline] fn u(h: u32, k: u32) -> f32 { let x = h.wrapping_mul(0x9e3779b1).wrapping_add(k.wrapping_mul(0x85ebca6b)); let x = (x ^ (x >> 15)).wrapping_mul(0x2c1b3c6d); let x = (x ^ (x >> 13)).wrapping_mul(0x297a2d39); ((x ^ (x >> 16)) >> 8) as f32 / 16777216.0 }
/// Crown radius a grown tree of this height has.
pub fn crown(tall: f32, needle: bool) -> f32 { if needle { 0.45 + 0.125 * tall } else { 0.5 + 0.235 * tall } }
/// What the stand needs from the cover at a place: share under trees, height of the wood, share of needle trees.
#[derive(Clone, Copy, Default)] pub struct Want { pub tree: f32, pub tall: f32, pub needle: f32, /** how far out from the waterline the kind here can stand, m: 0 for all but mangrove and the like */ pub wade: f32 }
/// Metres above the waterline a foot must have: a belt the usual floods keep clear, uneven from tree to tree, wider for tall wood. Kinds that wade have none.
pub fn clear(w: Want, id: u32) -> f32 { if w.wade > 0.0 { -w.wade } else { 1.2 + (1.0 + 0.12 * w.tall) * 2.0 * u(id, 8) } }
pub const STEPS: [f64; 4] = [8.6, 4.8, 2.7, 1.5];
/// The stem of one lattice cell, if there is one. `want` is asked at the stem's own place.
pub fn stem(k: usize, i: i64, j: i64, seed: u32, want: &dyn Fn(f64, f64) -> Want, /* metres from the waterline at that very point, never a map cell's mean */ bank: &dyn Fn(f64, f64) -> f32) -> Option<Stem> {
    let g = STEPS[k]; let h = h2(i, j, seed + 97 * k as u32); let x = (i as f64 + 0.12 + 0.76 * u(h, 1) as f64) * g; let y = (j as f64 + 0.12 + 0.76 * u(h, 2) as f64) * g; let w = want(x, y); if w.tree < 0.004 { return None } let needle = u(h, 3) < w.needle; let big = 0.72 + 0.5 * u(h, 4); let tall = w.tall * big * if needle { 1.12 } else { 1.0 }; let r = crown(tall, needle) * (0.85 + 0.3 * u(h, 5));
    // each size of crown has its own lattice; between two sizes both are half filled
    let rc = crown(w.tall, needle).max(0.6); let at = (ln(6.4 / rc) / 0.58).clamp(0.0, 3.0); let share = (1.0 - (at - k as f32).abs()).max(0.0); if share <= 0.0 { return None } let fill = -ln(1.0 - w.tree.min(0.965)) * (g * g) as f32 / (3.1416 * r * r); if u(h, 6) > fill * share { return None } if bank(x, y) < clear(w, h) { return None } Some(Stem { x, y, r, tall, needle, id: h })
}
/// Height of crowns above the ground at a place, how far out on the crown it lies (0 middle, 1 rim), whose it is.
pub fn dome(x: f64, y: f64, seed: u32, here: Want, want: &dyn Fn(f64, f64) -> Want, bank: &dyn Fn(f64, f64) -> f32) -> Option<(f32, f32, u32, bool)> { if here.tree < 0.003 { return None } let mut best: Option<(f32, f32, u32, bool)> = None; let rc = crown(here.tall, here.needle > 0.5).max(0.6); let at = (ln(6.4 / rc) / 0.58).clamp(0.0, 3.0);
    for k in 0..4 { if (at - k as f32).abs() >= 1.35 { continue } let g = STEPS[k]; let (i, j) = ((x / g).floor() as i64, (y / g).floor() as i64); for b in -1..=1 { for a in -1..=1 { if let Some(s) = stem(k, i + a, j + b, seed, want, bank) { let d = (((x - s.x).powi(2) + (y - s.y).powi(2)).sqrt()) as f32 / s.r; if d < 1.0 { let z = if s.needle { s.tall * (0.12 + 0.88 * (1.0 - d)) } else { s.tall * (0.42 + 0.58 * (1.0 - d * d).sqrt()) }; if best.map_or(true, |q| z > q.0) { best = Some((z, d, s.id, s.needle)) } } } } } } best }
