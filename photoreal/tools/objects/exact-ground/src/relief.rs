//! land/relief.ts: the wide shape of a world, and what its height hangs on.
use crate::craters::{basins, exposure, Crater, CraterLaw};
use crate::det::{self, max, min, sq};
use crate::noise::*;
use std::sync::OnceLock;

/// What a sphere's land is made from. `seed` is a whole number.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Land { pub seed: i32, pub gravity: f64, pub oldest_gyr: f64 }
#[derive(Clone, Debug)]
pub struct Firm { pub land: Land, pub radius: f64, pub law: CraterLaw, pub low: V3, pub basins: Vec<Crater> }
pub fn firm(land: Land, radius: f64) -> Firm {
    let law = CraterLaw { g: land.gravity, mars: true, wear: 2.0, dmin: 6.0, wet: Some((exposure(3.55), exposure(3.75))) };
    let late = exposure(3.7);
    let mut wide = basins(radius, exposure(land.oldest_gyr), &law, land.seed.wrapping_add(900));
    wide.retain(|k| k.r < 2e5 || k.n1 > late);
    Firm { land, radius, law, low: unit([0.25, -0.1, 0.95]), basins: wide }
}
/// Width of a texel in the middle of a face, m.
pub fn texel_m(radius: f64, level: i32) -> f64 { radius / (32.0 * det::two(level)) }

struct Shapes { bulge: V3, shields: [(V3, f64, f64); 5], pole: V3, ahead: V3 }
fn shapes() -> &'static Shapes {
    static S: OnceLock<Shapes> = OnceLock::new();
    S.get_or_init(|| {
        let bulge = unit([-0.62, -0.75, 0.12]);
        let east = unit(cross([0.0, 0.0, 1.0], bulge));
        let north = cross(bulge, east);
        let shields = [[-0.46, 0.3, 15500.0, 0.088], [-0.05, -0.12, 11500.0, 0.062], [0.03, 0.05, 10500.0, 0.058], [0.12, 0.22, 11000.0, 0.064], [-0.1, 0.62, 5200.0, 0.12]]
            .map(|[x, y, h, r]| (unit(add(bulge, add(scale(east, x), scale(north, y)))), h, r));
        let pole = unit(cross(bulge, unit(add(east, scale(north, -0.12)))));
        Shapes { bulge, shields, pole, ahead: unit(cross(pole, bulge)) }
    })
}
fn warp(d: V3, f: f64, a: f64, s: i32) -> V3 {
    let q = scale(d, f);
    let mut o = [0.0; 3];
    let mut k = 1.0;
    for i in 0..3 {
        o[0] += noise(q[0] * k, q[1] * k, q[2] * k, s.wrapping_add(i)) / k;
        o[1] += noise(q[0] * k + 31.0, q[1] * k, q[2] * k, s.wrapping_add(7 + i)) / k;
        o[2] += noise(q[0] * k, q[1] * k + 17.0, q[2] * k, s.wrapping_add(13 + i)) / k;
        k *= 2.0;
    }
    unit(add(d, scale(o, a)))
}
/// Height, relief and age: what varies over kilometres.
pub fn macro_(w: &Firm, d: V3) -> V3 {
    let (s, sh) = (w.land.seed, shapes());
    let n = |f: f64, seed: i32| noise(d[0] * f, d[1] * f, d[2] * f, s.wrapping_add(seed));
    let low = smooth(0.03, 0.17, dot(warp(d, 2.2, 0.16, s), w.low) - 0.12);
    let mut h = mix(1800.0, -3900.0, low) + mix(500.0, 180.0, low) * fbm(d, 0.7, 1.0, 0.8, 0.02, s.wrapping_add(5), 0.01);
    let mut age = exposure(mix(w.land.oldest_gyr, w.land.oldest_gyr - 0.6, low));
    let mut relief = mix(0.35, 0.05, low);
    let bulge = det::exp(-sq(det::acos(clamp(dot(d, sh.bulge), -1.0, 1.0)) / 0.62));
    h += 5600.0 * bulge;
    age = mix(age, exposure(2.6), smooth(0.25, 0.7, bulge));
    relief *= 1.0 - 0.8 * smooth(0.2, 0.7, bulge);
    let foot = 1.0 + 0.05 * n(20.0, 33);
    for &(at, height, radius) in &sh.shields {
        let t = det::acos(clamp(dot(d, at), -1.0, 1.0)) / radius * foot;
        if t > 1.25 { continue; }
        let up = 0.5 * (1.0 - t + (sq(1.0 - t) + 0.006).sqrt()) * smooth(1.25, 1.05, t);
        let cone = height * det::pow(up, 0.85);
        let pit = height * (0.13 * smooth(0.17, 0.13, t) + 0.04 * smooth(0.09, 0.07, t));
        h += min(cone, height * det::pow(0.86, 0.85)) - pit;
        age = mix(age, exposure(0.6), smooth(1.2 + 0.15 * n(14.0, 34), 0.8, t));
        relief *= smooth(0.9, 1.2, t);
    }
    let along = det::atan2(dot(d, sh.ahead), dot(d, sh.bulge));
    let off = det::asin(clamp(dot(d, sh.pole), -1.0, 1.0)) + 0.016 * n(9.0, 55) + 0.008 * n(23.0, 56);
    let half = 0.028 * smooth(0.3, 0.55, along) * smooth(1.32, 0.9, along) * (1.0 + 0.45 * noise(along * 9.0, 0.5, 0.5, s.wrapping_add(57)));
    let cut = if half > 0.001 { smooth(half + 0.0035, half - 0.0055, off.abs() + 0.0032 * n(90.0, 65) + 0.0016 * n(260.0, 66).abs()) } else { 0.0 };
    h -= 6800.0 * cut * smooth(0.3, 0.6, along);
    age = mix(age, exposure(0.7), cut);
    relief = max(relief, 0.55 * smooth(0.0, 0.2, cut) * smooth(1.0, 0.7, cut));
    [h, relief, age]
}
/// Catmull-Rom weights.
pub fn cubic(t: f64) -> [f64; 4] { [((-0.5 * t + 1.0) * t - 0.5) * t, (1.5 * t - 2.5) * t * t + 1.0, ((-1.5 * t + 2.0) * t + 0.5) * t, (0.5 * t - 0.5) * t * t] }
