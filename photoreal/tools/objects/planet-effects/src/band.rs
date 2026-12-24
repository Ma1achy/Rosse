//! The same frame in other light. Three nodes a band: 0 visible (610, 550, 465 nm), 1 near infrared (1030, 860, 750 nm), 2 thermal (10 um, one number). Shapes, shadows and stored-light places do not change; what things send back or give off does.
//! Leaves, water, ice and heat follow their own laws. Rock and soil are EXTRAPOLATED: the shared places still store them as visible colour, so their near infrared is the red end carried on, and no mineral band can show.
use crate::m::*; use std::sync::atomic::{AtomicU8, Ordering::Relaxed};
static B: AtomicU8 = AtomicU8::new(0); static AIR: std::sync::RwLock<(f32, f32)> = std::sync::RwLock::new((289.0, 4.0));
pub fn set(b: u8, air_c: f32, wind: f32) { B.store(b, Relaxed); *AIR.write().unwrap() = (air_c + 273.15, wind); }
#[inline] pub fn now() -> u8 { B.load(Relaxed) }
#[derive(Clone, Copy, PartialEq)] pub enum Of { Leaf, Bark, Snow, Rock }
/// Reflected and let through, by band.
pub fn sent(k: Of, c: V, t: V) -> (V, V) { match now() { 0 => (c, t), 1 => match k { Of::Leaf => { let y = 0.86 + 0.6 * (c.1 - 0.10).clamp(-0.08, 0.12); (V(0.43, 0.45, 0.42) * y, V(0.45, 0.47, 0.42) * y) } Of::Bark => (V(0.36, 0.33, 0.27) * (0.6 + 4.0 * c.1).min(1.5), V::default()), Of::Snow => (V(0.76, 0.91, 0.955) * (c.1 / 0.93).min(1.0), V::default()), // grains of 0.3 mm: exp(-3.4 sqrt(absorption x size)), ice constants of the review
        Of::Rock => { let r = c.0.max(0.01); let g = (c.0 / c.2.max(0.01)).clamp(1.0, 3.0).powf(0.35); (V(r * g * 1.10, r * g * 1.05, r * (0.5 + 0.5 * g)).min(V::all(0.8)), V::default()) } },
    _ => (V::all(match k { Of::Leaf | Of::Bark => 0.03, Of::Snow => 0.015, Of::Rock => 0.06 }), V::default()) } }
/// Sunlight and sky by band, from the visible: the sky is mostly light turned by gas and falls as wavelength^-4, haze and cloud stay.
pub fn sky(c: V, up: f32) -> V { match now() { 0 => c, 1 => { let gas = ((c.2 - c.0) / 1.56).max(0.0); let rest = (c.0 - 0.52 * gas).max(0.0); V(rest * 0.80 + gas * 0.042, rest * 0.90 + gas * 0.086, rest * 0.95 + gas * 0.15) } _ => { let (t, _) = *AIR.read().unwrap(); let cloud = ((c.0 / c.2.max(1e-9)) - 0.75).clamp(0.0, 0.25) * 4.0; heat(t - (3.0 + 58.0 * up.max(0.0).powf(0.55)) * (1.0 - 0.8 * cloud)) } } }
pub fn lamp(e: V) -> V { match now() { 0 => e, 1 => { let k = (e.0 / 20.0).clamp(0.0, 1.0).powf(0.45) * 20.0; V(k, k * 0.985, k * 0.96) } _ => V::default() } }
/// Glow at 10 um against that of a black body at 300 K, times 6 (a middling place then meters as a day scene).
pub fn heat(t: f32) -> V { V::all(6.0 * ((1438.78f32 / 300.0).exp() - 1.0) / ((1438.78 / t.max(60.0)).exp() - 1.0)) }
/// Skin temperature in balance: sun taken in, heat lost to the sky, and to the air by its wind. No lag (stated).
pub fn skin(k: Of, sun: f32, albedo: f32, wet: bool) -> f32 { let (t, u) = *AIR.read().unwrap(); let h = match k { Of::Leaf => 32.0 + 14.0 * u, _ => 9.0 + 5.5 * u }; let got = sun * 69.4 * (1.0 - albedo) * match k { Of::Leaf => 0.6, Of::Snow => 0.7, _ => 0.72 }; let dt = (got - 75.0) / (h + 5.5); let dt = if wet { dt.min(0.0) * 0.4 - 1.5 } else { dt }; let s = t + dt; if k == Of::Snow { s.min(273.15) } else { s } }
/// Loss in water, 1/m, near infrared (pure water; RECALLED).
pub fn water(o: &planet_water::Optics, l: f32) -> V { match now() { 0 => { let v = o.through(l); V(v[0], v[1], v[2]) } 1 => V((-18.0 * l).exp(), (-4.3 * l).exp(), (-2.6 * l).exp()), _ => V::default() } }
pub fn deep(o: &planet_water::Optics) -> V { match now() { 0 => V(o.deep[0], o.deep[1], o.deep[2]), 1 => V(3e-4, 1e-3, 2e-3), _ => V::default() } }
