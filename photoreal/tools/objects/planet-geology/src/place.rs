//! Finds places by what made them, and the table of views.
/// Bump to choose places anew.
pub const MARK: u32 = 4;
use crate::{globe::*, grid::*, m::*, noise::hash, plates::*};
/// The best place on the round for a wanted thing: a score from the maps, highest wins, ties by cell number.
pub fn find(g: &Globe, what: &str) -> D3 {
    let s = &g.s; let n = g.n; let w = &g.w; let rough = |i: usize| { let mut a = (9e9f32, -9e9f32); for q in g.net.nb[i] { if q != u32::MAX { let h = w.h[q as usize]; a = (a.0.min(h), a.1.max(h)) } } a.1 - a.0 };
    if let Some(p) = what.strip_prefix('@') { let v: Vec<f64> = p.split(',').map(|x| x.parse::<f64>().unwrap() * std::f64::consts::PI / 180.0).collect(); return [cos(v[1]) * cos(v[0]), cos(v[1]) * sin(v[0]), sin(v[1])] }
    if what == "shield" || what == "cone" || what == "patera" { let k = match what { "shield" => 0, "cone" => 1, _ => 2 }; let v = s.vents.iter().filter(|v| v.kind == k && v.d[2].abs() < 0.75 && (k != 1 || w.h[cell_of(n, f3(v.d))] > 200.0 && s.rd(&s.trench, f3(v.d)) > 0.0)).max_by(|a, b| a.vol.partial_cmp(&b.vol).unwrap()).unwrap(); return v.d }
    if what == "block" { return s.blocks.iter().filter(|b| b.d[2].abs() < 0.7 && b.long < 2.6e5).max_by(|a, b| a.high.partial_cmp(&b.high).unwrap()).unwrap().d }
    if what == "ridge" { return s.cracks.iter().filter(|b| b.mid[2].abs() < 0.6 && b.kind == 1).max_by(|a, b| (a.high * a.when).partial_cmp(&(b.high * b.when)).unwrap()).unwrap().mid }
    // arcs and chains: the tallest young cone with the most company
    if what == "arc" || what == "chain" { let sea = what == "arc"; let v: Vec<&Vent> = s.vents.iter().filter(|v| v.kind == 1 && v.age < 1.7 && (s.rd(&s.thick, f3(v.d)) < 14.0) == sea && v.d[2].abs() < 0.7 && s.rd(&s.trench, f3(v.d)) > 0.0).collect(); let c = cos(2.6e5 / s.rc.radius); let f = |v: &Vent| { let t = s.rc.t_at(f3(v.d), 1500.0); let k = v.d; v.vol.min(400.0) * 0.004 / (1.0 + v.age) + 0.35 * s.vents.iter().filter(|o| o.kind == 1 && o.age < 1.7 && ddot(o.d, k) > c).count() as f32 - if sea { 0.0 } else { (t - 281.0).abs() * 0.12 } }; return v.iter().max_by(|a, b| f(a).partial_cmp(&f(b)).unwrap()).unwrap().d }
    let score = |i: usize| -> f32 { let d = g.dir[i]; let h = w.h[i]; let lat = d[2].abs(); let r = |a: &Vec<f32>| s.rd(a, d); let rain = runoff(&s.rc, d); let t = s.rc.t_at(d, h); let a = w.a[i]; let j = (hash(i as i32, 1, 1, 3) & 1023) as f32 * 1e-3;
        match what {
            "belt" => { if h < 1500.0 || lat > 0.62 || w.ice[i] > 0.0 { return -9.0 } rough(i) * 1e-3 + uplift(s, d) * 0.02 + r(&s.strain) * 0.05 + h * 2e-4 - (t - 283.0).abs() * 0.12 }
            "arc" => { if lat > 0.6 { return -9.0 } let x = r(&s.trench); if (x - 2.2e5).abs() > 5e4 || r(&s.thick) > 17.0 { return -9.0 } h.min(900.0) * 1e-3 + r(&s.speed) * 0.02 + j * 0.2 }
            "rift" => { if r(&s.rift).abs() > 2.5e4 || h < 50.0 { return -9.0 } r(&s.open) + (w.lake[i] > 5.0) as i32 as f32 * 2.0 + rough(i) * 5e-4 - (t - 292.0).abs() * 0.15 }
            "folds" => { let x = r(&s.fold); if h < 200.0 || h > 2500.0 || lat > 0.75 || !(-1.2e5..6e4).contains(&x) { return -9.0 } (33.0 - a).min(0.0) * -0.10 + 2.0 * smooth(0.45, 0.1, rain) + r(&s.cover) * 3e-4 + rough(i) * 6e-4 - r(&s.bared) * 2e-4 }
            "canyon" => { let x = r(&s.fold); if h < 300.0 || lat > 0.7 || x < 1e5 || a < 33.5 { return -9.0 } 2.6 * smooth(0.35, 0.05, rain) + rough(i) * 2.5e-3 + s.lift(d) * 1.2e-3 + r(&s.cover).min(2500.0) * 4e-4 + a * 0.04 }
            "coast" => { if !(0.0..900.0).contains(&h) || !(0.55..0.85).contains(&lat) || r(&s.trench).abs() < 6e5 { return -9.0 } let sea = g.net.nb[i].iter().filter(|q| **q != u32::MAX && w.h[**q as usize] <= 0.0).count() as f32; if sea < 1.0 { return -9.0 } rough(i) * 4e-3 + a.min(34.0) * 0.12 - (sea - 3.0).abs() * 0.3 }
            "chain" => { let x = r(&s.trench); if (x - 2.2e5).abs() > 4e4 || r(&s.thick) < 25.0 || h < 300.0 || lat > 0.7 { return -9.0 } h * 1e-4 - (t - 281.0).abs() * 0.12 + r(&s.speed) * 0.02 + (w.laid.lava[i] < 3.0) as i32 as f32 }
            "plain" => { if lat > 0.6 || w.laid.lava[i] < 1e8 { return -9.0 } -rough(i) * 1e-3 + j * 0.3 + s.rd(&s.fresh, d) * 2.0 }
            _ => panic!("no such place: {what}") } };
    let mut b = (-1e9, 0); for i in 0..g.dir.len() { let v = score(i); if v > b.0 { b = (v, i) } } d3(g.dir[b.1])
}
/// name, world, place, half widths of the squares (km), distance back from it (m), bearing looked along (deg), height over ground (m), aim point: height over its ground (m), width of view (deg), star: bearing (deg from north), rise (deg)
pub struct View { pub name: &'static str, pub world: &'static str, pub what: &'static str, pub half: &'static [f64], pub back: f64, pub look: f64, pub alt: f64, pub aim: f64, pub fov: f64, pub az: f64, pub el: f64 }
const fn v(name: &'static str, world: &'static str, what: &'static str, half: &'static [f64], back: f64, look: f64, alt: f64, aim: f64, fov: f64, az: f64, el: f64) -> View { View { name, world, what, half, back, look, alt, aim, fov, az, el } }
pub const VIEWS: &[View] = &[
    v("belt-100km", "terra", "belt", &[620.0, 140.0], 1.9e5, 20.0, 1.0e5, 0.0, 52.0, 285.0, 24.0), v("belt-10km", "terra", "belt", &[620.0, 140.0, 32.0], 1.8e4, 20.0, 9.0e3, 0.0, 55.0, 285.0, 24.0), v("belt-1km", "terra", "belt", &[620.0, 140.0, 32.0, 6.5], 3.0e3, 20.0, 1.0e3, 0.0, 58.0, 285.0, 24.0), v("belt-stand", "terra", "belt", &[620.0, 140.0, 32.0, 6.5, 1.3], 420.0, 20.0, 1.8, 30.0, 62.0, 285.0, 24.0),
    v("arc", "terra", "arc", &[420.0, 90.0, 24.0], 5.2e4, 60.0, 1.0e4, 0.0, 55.0, 130.0, 22.0), v("rift", "terra", "rift", &[420.0, 110.0, 34.0], 6.0e4, 10.0, 1.4e4, 0.0, 58.0, 275.0, 26.0), v("folds", "terra", "folds", &[420.0, 100.0, 26.0], 3.0e4, 40.0, 1.1e4, 0.0, 58.0, 300.0, 28.0), v("canyon", "terra", "canyon", &[420.0, 90.0, 20.0, 4.6], 3.4e3, 70.0, 700.0, -150.0, 60.0, 200.0, 32.0), v("canyon-stand", "terra", "canyon", &[420.0, 90.0, 20.0, 4.6, 1.0], 500.0, 70.0, 1.8, -60.0, 64.0, 200.0, 32.0),
    v("chain", "terra", "chain", &[420.0, 90.0, 24.0], 3.0e4, 0.0, 6.0e3, 600.0, 50.0, 110.0, 20.0), v("coast", "terra", "coast", &[420.0, 90.0, 22.0], 2.4e4, 30.0, 7.0e3, 0.0, 58.0, 250.0, 24.0),
    v("ice", "rime", "ridge", &[260.0, 60.0, 14.0], 1.7e4, 30.0, 4.5e3, 0.0, 55.0, 140.0, 18.0), v("ice-low", "rime", "ridge", &[260.0, 60.0, 14.0, 3.0], 1.9e3, 30.0, 260.0, 0.0, 60.0, 140.0, 18.0), v("craters", "anvil", "plain", &[400.0, 90.0, 20.0], 3.0e4, 30.0, 7.0e3, 0.0, 58.0, 100.0, 14.0), v("craters-stand", "anvil", "plain", &[400.0, 90.0, 20.0, 4.5, 1.0], 300.0, 30.0, 1.8, 0.0, 62.0, 100.0, 14.0),
    v("forge-mountain", "forge", "block", &[400.0, 120.0, 30.0], 9.0e4, 30.0, 2.4e4, 2000.0, 58.0, 110.0, 16.0), v("rust-shield", "rust", "shield", &[900.0, 220.0], 7.0e5, 10.0, 2.6e5, 0.0, 55.0, 280.0, 14.0),
];

/// Bearing along a row of volcanoes: toward the most company.
pub fn along(g: &Globe, d: D3) -> f64 { let e = dunit(dcross([0.0, 0.0, 1.0], d)); let n = dcross(d, e); let v: Vec<f64> = g.s.vents.iter().filter(|v| v.kind == 1 && v.age < 1.7).filter_map(|v| { let w = ddot(v.d, d); if w > cos(3.2e5 / g.s.rc.radius) && w < cos(1.5e4 / g.s.rc.radius) { Some(ddot(v.d, e).atan2(ddot(v.d, n))) } else { None } }).collect(); let mut b = (0, 0.0); for a in &v { let c = v.iter().filter(|x| (*x - a).cos() > 0.9).count(); if c > b.0 { b = (c, *a) } } b.1 }
/// Moves from a 20 km cell to the thing itself: the best spot on the second square, by relief close round it.
pub fn closer(st: &crate::patch::Site, what: &str) -> D3 {
    let p = st.p.last().unwrap(); let w = p.w; let r = ((if what == "canyon" { 1400.0 } else { 3000.0 }) / p.dx).ceil().max(2.0) as i64; let mut b = (-1e9f32, st.f.d); let lim = w as i64 / 5;
    for y in (lim..w as i64 - lim).step_by(3) { for x in (lim..w as i64 - lim).step_by(3) { let (mut lo, mut hi, mut wet, mut sea) = (9e9f32, -9e9f32, 0f32, 0f32); let mut m = 0.0; for j in (-r..=r).step_by(2) { for i in (-r..=r).step_by(2) { let k = ((y + j) * w as i64 + x + i) as usize; lo = lo.min(p.h[k]); hi = hi.max(p.h[k]); wet = wet.max(p.a[k]); sea += (p.h[k] <= 0.0) as i32 as f32; m += 1.0 } } let c = p.h[(y * w as i64 + x) as usize]; let sea = sea / m; let far = (((x - w as i64 / 2).pow(2) + (y - w as i64 / 2).pow(2)) as f32).sqrt() / w as f32; let v = match what { "canyon" => (hi - lo) * 1e-3 + 0.03 * wet, "belt" => (hi - lo) * 1e-3 + c * 2e-4, "coast" => { if !(0.2..0.6).contains(&sea) { continue } (hi - lo) * 4e-3 + 0.05 * wet - (sea - 0.4).abs() } "folds" => (hi - lo) * 1e-3 + (c > 50.0) as i32 as f32, "rift" => (hi - lo) * 1e-3 + sea.min(0.3), _ => return st.f.d } - 0.8 * far; if v > b.0 { b = (v, st.f.dir((x as f64 + 0.5) * p.dx - p.half, (y as f64 + 0.5) * p.dx - p.half)) } } } b.1
}
