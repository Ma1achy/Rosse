//! The sky over a place, with the interface ../ground-close/src/heaven.rs has, so that every shared place is lit through it. The difference: a map made by sky/ (sky-light's and planet-air's light, planet-clouds' clouds)
//! and a list of lights, any number. Units: a white card facing the Sun above the air gets V(20, 19.6, 18.4) in the three nodes, as in the shared places.
use crate::{m::*, sky::Sky};
use std::sync::{Arc, Mutex};
/// Wavelengths of the three nodes, um.
pub const NODES: [f32; 3] = [0.610, 0.550, 0.465];
const UNIT: V = V(20.0, 19.6, 18.4);
/// Four bands (429, 473, 561, 627 nm) to the three nodes, straight lines between.
pub fn nodes(b: &[f32]) -> V { V(0.258 * b[2] + 0.742 * b[3], 0.125 * b[1] + 0.875 * b[2], 0.182 * b[0] + 0.818 * b[1]) }
/// A light: where, how much through a square metre facing it here, half-width; a body before it, in units of its radius: place across and up, radius; edge darkening.
#[derive(Clone, Copy, Debug)] pub struct Lamp { pub dir: V, pub e: V, pub r: f32, pub bite: Option<(f32, f32, f32)>, pub limb: f32 }
impl Lamp {
    /// A point of the disc and how bright it is against the disc's mean: 0 behind the body in front.
    pub fn point(&self, u: f32, v: f32) -> (V, f32) { let q = u.sqrt(); let t = 6.2831853 * v; let (x, y) = (q * t.cos(), q * t.sin()); let z = self.dir; let r = V(-z.1, z.0, 0.0).unit(); let r = if r.len() < 0.5 { V(1.0, 0.0, 0.0) } else { r }; let up = z.cross(r); let d = (z + (r * x + up * y) * self.r).unit(); let mu = (1.0 - q * q).max(0.0).sqrt(); let l = (1.0 - self.limb * (1.0 - mu)) / (1.0 - self.limb / 3.0); (d, match self.bite { Some((a, b, c)) if (x - a).hypot(y - b) < c => 0.0, _ => l }) }
    /// Share of the disc's light left past the body in front (sum over the disc; `many-suns` has the closed form).
    pub fn left(&self) -> f32 { if self.bite.is_none() { return 1.0; } let n = 4096; (0..n).map(|i| self.point((i as f32 + 0.5) / n as f32, (i as f32 * 0.61803399).fract()).1).sum::<f32>() / n as f32 }
    /// Radiance of the disc in a direction, 0 outside it.
    pub fn disc(&self, d: V) -> V { let c = d.dot(self.dir); if c < 1.0 - 0.6 * self.r * self.r { return V::default(); } let z = self.dir; let r = V(-z.1, z.0, 0.0).unit(); let up = z.cross(r); let (x, y) = (d.dot(r) / self.r, d.dot(up) / self.r); let q = x * x + y * y; if q > 1.0 { return V::default(); } if let Some((a, b, c)) = self.bite { if (x - a).hypot(y - b) < c { return V::default(); } } let l = (1.0 - self.limb * (1.0 - (1.0 - q).sqrt())) / (1.0 - self.limb / 3.0); self.e * (l / (3.14159265 * self.r * self.r)) }
}
pub struct Map { pub w: usize, pub h: usize, pub d: Vec<V>, /** loss per metre at the ground, thickness of the haze, m */ pub loss: V, pub thick: f32 }
impl Map { pub fn at(&self, d: V, turn: f32) -> V { let el = d.2.clamp(0.0, 1.0).asin() * 0.63661977; let y = el.sqrt() * self.h as f32 - 0.5; let x = ((d.1.atan2(d.0) - turn) / 6.2831853).rem_euclid(1.0) * self.w as f32 - 0.5; let (i, j) = (x.floor(), y.max(0.0).floor()); let (p, q) = (x - i, sat(y - j)); let g = |a: i32, b: i32| self.d[(b.min(self.h as i32 - 1) as usize) * self.w + a.rem_euclid(self.w as i32) as usize]; let (i, j) = (i as i32, j as i32); mix(mix(g(i, j), g(i + 1, j), p), mix(g(i, j + 1), g(i + 1, j + 1), p), q) } }
pub enum Dome { Earth(Sky), /** zenith, horizon, colour round the star, strength of that glow, haze per m, its colour */ Dusty { top: V, low: V, glow: V, haze: f32, hue: V }, Black { fill: V }, Map { map: Arc<Map>, turn: f32, /** light added to the whole map and share kept of it */ add: V, keep: V } }
pub struct Heaven { pub dome: Dome, pub sun: V, /** light of the star square to it, at the ground */ pub e: V, pub mean: V, pub sunr: f32, pub lamps: Vec<Lamp> }
/// The sky every place asks for next: file, bearing wish (None: the place's own), body before the first light.
#[derive(Clone)] pub struct Wish { pub map: Arc<Map>, pub lamps: Vec<Lamp>, pub az: Option<f32>, pub keep: V, pub add: V }
pub static WISH: Mutex<Option<Wish>> = Mutex::new(None);
pub fn load(p: &str) -> (Map, Vec<Lamp>) { let b = std::fs::read(p).unwrap_or_else(|e| panic!("{p}: {e}")); let f: Vec<f32> = b.chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect(); let (w, h, n) = (f[0] as usize, f[1] as usize, f[2] as usize); let e0 = nodes(&f[8..12]); let u = V(UNIT.0 / e0.0, UNIT.1 / e0.1, UNIT.2 / e0.2); let lamps = (0..n).map(|i| { let q = &f[12 + 11 * i..]; Lamp { dir: V(q[0], q[1], q[2]), e: nodes(&q[3..7]) * u, r: 0.00465, bite: None, limb: 0.6 } }).collect(); let at = 12 + 11 * n; let d = f[at..].chunks_exact(4).map(|c| nodes(c) * u).collect(); (Map { w, h, d, loss: nodes(&f[3..7]) * 1e-3, thick: f[7] * 1000.0 }, lamps) }
fn turned(d: V, a: f32) -> V { V(d.0 * a.cos() - d.1 * a.sin(), d.0 * a.sin() + d.1 * a.cos(), d.2) }
impl Heaven {
    pub fn plain(dome: Dome, sun: V, e: V, sunr: f32) -> Heaven { Heaven { lamps: vec![Lamp { dir: sun, e, r: sunr, bite: None, limb: 0.6 }], dome, sun, e, mean: V::default(), sunr } }
    pub fn earth(az: f32, el: f32, haze: f32, cover: f32, seed: f32) -> Heaven {
        if let Some(w) = WISH.lock().unwrap().clone() { let turn = w.az.unwrap_or(az).to_radians(); let lamps: Vec<Lamp> = w.lamps.iter().map(|l| { let mut l = *l; l.dir = turned(l.dir, turn); let k = l.left(); if k < 1.0 { l.e = l.e * k; } l }).collect(); let q = lamps[0]; let mut h = Heaven { sun: q.dir, e: q.e, sunr: q.r, mean: V::default(), dome: Dome::Map { map: w.map, turn, add: w.add, keep: w.keep }, lamps }; h.measure(); return h; }
        let (a, e) = (az.to_radians(), el.to_radians()); let mut s = Sky::new(V(a.cos() * e.cos(), a.sin() * e.cos(), e.sin()), V(20.0, 19.6, 18.4), 1.0, haze, cover); s.wind = seed; let mut h = Heaven::plain(Dome::Black { fill: V::default() }, s.sun, s.e, 0.0056); h.mean = s.mean; h.dome = Dome::Earth(s); h }
    pub fn other(az: f32, el: f32, e: V, dome: Dome, sunr: f32) -> Heaven { let (a, h) = (az.to_radians(), el.to_radians()); let mut o = Heaven::plain(dome, V(a.cos() * h.cos(), a.sin() * h.cos(), h.sin()), e, sunr); o.measure(); o }
    fn measure(&mut self) { let mut m = V::default(); let n = 4000; for i in 0..n { let u = (i as f32 + 0.5) / n as f32; let r = u.sqrt(); let t = i as f32 * 2.3999632; m += self.at(V(r * t.cos(), r * t.sin(), (1.0 - u).sqrt()), false) * (1.0 / n as f32); } self.mean = m; }
    pub fn at(&self, d: V, fine: bool) -> V { crate::band::sky(self.seen(d, fine), d.2) }
    /// The sky's visible light.
    fn seen(&self, d: V, fine: bool) -> V { match &self.dome { Dome::Earth(s) => s.at(d, fine), Dome::Map { map, turn, add, keep } => map.at(d, *turn) * *keep + *add, Dome::Dusty { top, low, glow, .. } => { let c = d.dot(self.sun); let z = d.2.max(0.0); mix(*low, *top, z.powf(0.55)) + *glow * ((1.0 - c.min(1.0)) * -4.5).exp() + *glow * (2.2 * ((1.0 - c.min(1.0)) * -40.0).exp()) }, Dome::Black { fill } => *fill } }
    /// Share passing and light added by clear air along a ray of length t from height z. The light a long level way ends in is the sky's own just over the horizon in that direction.
    pub fn air(&self, d: V, t: f32, z: f32) -> (V, V) { match &self.dome { Dome::Earth(s) => s.air(d, t, z), Dome::Map { map, .. } => { let a = d.2 / map.thick; let x = a * t; let l = (-z.max(0.0) / map.thick).exp() * if x.abs() < 1e-3 { t } else { (1.0 - (-x).exp()) / a }; let tr = (map.loss * -l.min(1e7)).exp(); let tr = match crate::band::now() { 0 => tr, 1 => V(tr.0.powf(0.35), tr.0.powf(0.42), tr.0.powf(0.55)), _ => V::all((-1.2e-4 * l.min(1e7)).exp()) }; let far = self.at(V(d.0, d.1, 0.035).unit(), false); (tr, far * (V::all(1.0) - tr)) }
        Dome::Dusty { haze, hue, low, .. } => { let k = -haze * t; let tr = V((k * hue.0).exp(), (k * hue.1).exp(), (k * hue.2).exp()); let h = self.at(V(d.0, d.1, 0.02).unit(), false); (tr, mix(h, *low, 0.4) * (V::all(1.0) - tr)) }, Dome::Black { .. } => (V::all(1.0), V::default()) } }
}
