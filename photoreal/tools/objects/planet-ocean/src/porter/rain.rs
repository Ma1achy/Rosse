//! Rain laid over a finished picture as light, from one number: how much falls, mm an hour. Drops follow the measured law of sizes (Marshall and
//! Palmer 1948), fall at the measured speed (Atlas 1973), drift with the wind, and draw a line as long as the shutter is open. What stands
//! behind many metres of them pales by the measured loss of light in rain. A drop bends the whole sky into itself, so it is as bright as the sky's mean.
use crate::{camera::Cam, core::*}; use planet_water::noise::{grad2, hash, unit as frac};
/// Drops wider than `d` mm in a cubic metre at `r` mm an hour.
pub fn more(r: f32, d: f32) -> f32 { let l = 4.1 * r.powf(-0.21); 8000.0 / l * (-l * d).exp() }
/// Speed of fall, m/s, of a drop `d` mm wide.
pub fn falls(d: f32) -> f32 { (9.65 - 10.3 * (-0.6 * d).exp()).max(0.1) }
/// Light lost a metre.
pub fn loss(r: f32) -> f32 { 0.21e-3 * 1.45 * r.powf(0.63) }
/// `g`: one over the distance first, as `Stage::draw` gives it. `base`: height of the clouds, m. `open`: shutter, s.
pub fn rain(c: &Cam, p: &mut [V3], g: &[[f32; 5]], r: f32, wind: V3, base: f32, open: f32, seed: u32) {
    let (w, h) = (c.w, c.h); let sky: Vec<usize> = (0..w * h).filter(|&k| g[k][0] < 1e-4).collect(); if sky.is_empty() { return; }
    let mut mean = [0f32; 3]; for &k in &sky { let m = p[k][0].max(p[k][1]).max(p[k][2]); mean = add(mean, p[k], 1.0 / m.max(1e-20).max(1.0) / sky.len() as f32); }
    // the light between: from the low sky of the same column of the picture, spread wide, so that it is bright under the sun and dark away from it
    let mut low = vec![[0f32; 4]; w]; for &k in &sky { let d = unit(c.ray((k % w) as f32, (k / w) as f32)); if d[2] < 0.30 { let o = &mut low[k % w]; for z in 0..3 { o[z] += p[k][z].min(4.0 * mean[z]); } o[3] += 1.0; } }
    let wide = w / 3; let air: Vec<V3> = (0..w).map(|i| { let mut s = [0f32; 4]; for x in i.saturating_sub(wide)..(i + wide).min(w) { let f = 1.0 - (x as f32 - i as f32).abs() / wide as f32; for z in 0..4 { s[z] += f * low[x][z]; } } if s[3] > 0.0 { [s[0] / s[3], s[1] / s[3], s[2] / s[3]] } else { mean } }).collect();
    let k0 = loss(r); for j in 0..h { for i in 0..w { let k = j * w + i; let d = unit(c.ray(i as f32, j as f32)); let far = (1.0 / g[k][0].max(1e-6)).min(9000.0); let top = if d[2] > 0.004 { (base - c.z).max(1.0) / d[2] } else { 9e9 }; let az = d[1].atan2(d[0]); /* it falls in shafts */ let lean = dot(wind, c.r) / 8.0; let shaft = 1.0 + 0.8 * grad2(az * 4.0 + 4.0 * lean * d[2], 3.7, seed) + 0.25 * grad2(az * 11.0 + 11.0 * lean * d[2], 9.1, seed + 1); let t = (-k0 * shaft.max(0.45) * far.min(top)).exp(); p[k] = add(mul(p[k], t), air[i], 1.0 - t); } }
    // single drops, near enough to be drawn
    let px = c.px(); let far = 14.0f32; let half = [px * w as f32 * 0.5 * 1.1, px * h as f32 * 0.5 * 1.15]; let vol = 4.0 * half[0] * half[1] * far.powi(3) / 3.0; let n = (more(r, 0.9) * vol).min(3e6) as u32; let l = 4.1 * r.powf(-0.21); let mut thin = vec![0f32; w * h];
    for i in 0..n { let f = |j: i32| frac(hash(i as i32, j, seed as i32, 91)).max(1e-6); let z = far * f(1).powf(1.0 / 3.0); if z < 0.35 { continue; } let o = [(2.0 * f(2) - 1.0) * half[0] * z, (2.0 * f(3) - 1.0) * half[1] * z]; let d = (0.9 - f(4).ln() / l).min(5.0); let gust = 1.0 + 0.25 * (f(5) - 0.5); let v = add(mul(wind, gust), [0.0, 0.0, -falls(d)], 1.0);
        let at = add(add(mul(c.f, z), c.r, o[0]), c.u, o[1]); let see = |q: V3| { let z = dot(q, c.f); (z > 0.2).then(|| [w as f32 * 0.5 + dot(q, c.r) / z / px, h as f32 * 0.5 - dot(q, c.u) / z / px, z]) }; let (Some(a), Some(b)) = (see(at), see(add(at, v, open))) else { continue };
        let line = (b[0] - a[0]).hypot(b[1] - a[1]); let wide = (d * 1e-3 / z / px).max(1e-4); /* out of focus drops spread and fade */ let blur = (wide * wide + 0.8 + (2.2 / z).powi(2)).sqrt(); let m = (line.ceil() as usize).clamp(1, 900); let one = 0.80 * wide / blur * (wide / (wide + line / 6.0)).min(1.0).max(0.12);
        for q in 0..=m { let u = q as f32 / m as f32; let (x, y) = (mix(a[0], b[0], u), mix(a[1], b[1], u)); let s = blur.ceil() as isize; for dy in -s..=s { for dx in -s..=s { let (ix, iy) = (x as isize + dx, y as isize + dy); if ix < 0 || iy < 0 || ix >= w as isize || iy >= h as isize { continue; } let k = iy as usize * w + ix as usize; if g[k][0] * z > 1.0 { continue; } let e = ((ix as f32 + 0.5 - x).powi(2) + (iy as f32 + 0.5 - y).powi(2)) / (blur * blur); if e < 2.0 { thin[k] = 1.0 - (1.0 - thin[k]) * (1.0 - one * (-1.5 * e).exp() * (blur / line.max(1.0)).max(0.35).min(1.0)); } } } } }
    for (k, a) in thin.iter().enumerate() { p[k] = add(mul(p[k], 1.0 - a), air[k % w], 1.15 * a); }
}
#[cfg(test)] mod tests { use super::*;
    /// The law of sizes and the speeds give back the rain they were asked for, within a third.
    #[test] fn as_much_falls_as_was_asked() { for r in [5.0f32, 25.0, 60.0] { let mut s = 0.0; for i in 0..600 { let d = 0.01 * (i as f32 + 0.5); s += (more(r, d - 0.005) - more(r, d + 0.005)) * std::f32::consts::PI / 6.0 * (d * 1e-3).powi(3) * falls(d) * 3.6e6; } assert!((s / r - 1.0).abs() < 0.34, "{r}: {s}"); } }
    #[test] fn a_downpour_hides_the_far() { let see = 3.0 / loss(30.0); assert!((800.0..3000.0).contains(&see), "{see}"); }
}
