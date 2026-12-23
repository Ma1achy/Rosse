#![allow(warnings)]
//! The sky of a place as a map by direction, for any list of lights. The light, air and cloud are sky-light's, planet-air's and planet-clouds' own code, compiled in by path and unchanged.
//! effects-sky OUT.sky AIRDIR air=earth drop=drop suns=EL:AZ:GAIN[:KELVIN][,...] [heaps=N big= base= seed=] [ice=DEPTH] [night=1] [w= h=]
//! OUT: w, h, number of lights; air at the ground (loss by band, 1/km, thickness in km); for each light: direction, beam at the ground by band, beam above the air by band, angular radius; then the map: 4 bands, light
//! W m^-2 um^-1 sr^-1, rows of elevation 90 v^2 degrees, columns of azimuth from x toward y.
#[path = "../../../planet-air/src/air.rs"] mod air;
#[path = "../../../planet-air/edge/src/glow.rs"] mod glow;
#[path = "../../../planet-clouds/src/m.rs"] mod m;
#[path = "../../../planet-clouds/src/noise.rs"] mod noise;
#[path = "../../../planet-clouds/src/gcm.rs"] mod gcm;
#[path = "../../../planet-clouds/src/weather.rs"] mod weather;
#[path = "../../../planet-clouds/src/clouds.rs"] mod clouds;
#[path = "../../../planet-clouds/src/cyclone.rs"] mod cyclone;
#[path = "../../../planet-clouds/src/grow.rs"] mod grow;
#[path = "../../../planet-clouds/src/relief.rs"] mod relief;
#[path = "../../../planet-clouds/src/fog.rs"] mod fog;
#[path = "../../../sky-light/src/base.rs"] mod base;
#[path = "../../../sky-light/src/ice.rs"] mod ice;
#[path = "../../../sky-light/src/phase.rs"] mod phase;
#[path = "../../../sky-light/src/field.rs"] mod field;
#[path = "../../../sky-light/src/truth.rs"] mod truth;
#[path = "../../../sky-light/src/grid.rs"] mod grid;
#[path = "../../../sky-light/src/diffuse.rs"] mod diffuse;
#[path = "../../../sky-light/src/look.rs"] mod look;
#[path = "../../../sky-light/src/scenes.rs"] mod scenes;
use base::*; use look::*; use std::collections::HashMap;
pub fn writef(p: &str, v: &[f32]) { let mut b = Vec::with_capacity(v.len() * 4); for x in v { b.extend(x.to_le_bytes()) } let _ = std::fs::write(p, b); }
const LAM: [f32; 4] = [0.429, 0.473, 0.561, 0.627];
fn planck(l: f32, t: f32) -> f32 { 1.0 / (l.powi(5) * ((14387.8 / (l * t)).exp() - 1.0)) }
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect(); let set: HashMap<String, String> = a.iter().filter_map(|s| s.split_once('=').map(|(k, v)| (k.into(), v.into()))).collect();
    let g = |k: &str, d: f32| set.get(k).and_then(|v| v.parse().ok()).unwrap_or(d); let t = |k: &str, d: &str| set.get(k).cloned().unwrap_or(d.into());
    let t0 = std::time::Instant::now(); let sky = field::Sky::load(&a[1], &t("air", "earth"), &t("drop", "drop"), false); let list: Vec<Vec<f32>> = t("suns", "48:0:1").split(',').map(|s| s.split(':').map(|x| x.parse().unwrap()).collect()).collect();
    let dir = |el: f32, az: f32| -> V { let (e, a) = (el.to_radians(), az.to_radians()); [e.cos() * a.cos(), e.cos() * a.sin(), e.sin()] };
    let e0 = sky.e; let mut sc = field::Scene::new(sky, dir(list[0][0], list[0][1])); sc.suns.clear();
    for s in &list { let k = s.get(3).cloned().unwrap_or(5772.0); let r = bmap(|b| planck(LAM[b], k) / planck(LAM[b], 5772.0)); let m = r[2]; sc.suns.push(field::Sun { d: dir(s[0], s[1]), e: bmap(|b| e0[b] * s[2] * r[b] / m) }) }
    if g("night", 0.0) > 0.0 { sc.night = scenes::NIGHT; sc.shells = true }
    let heaps = g("heaps", 0.0) as u32; let r = 6371.0; if heaps > 0 { let mut v = scenes::heaps(15.0, heaps, g("base", 1.3), 0.22, g("big", 1.1), g("seed", 7.0) as u32); let c = g("clear", 1.6); v.retain(|s| { let (e, n) = weather::frame(field::HOME); let (x, y) = (weather::dot(s.d, e) as f32 * 6371.0, weather::dot(s.d, n) as f32 * 6371.0); // the beam at the place itself stays open: only heaps off the line to each light are kept
            sc.suns.iter().all(|q| { let k = g("base", 1.3) / q.d[2].max(0.05); (x - q.d[0] * k).hypot(y - q.d[1] * k) > s.rad + c * 0.6 }) }); sc.clouds.push(field::Cloud::grow(r, 15.5, g("vox", 520.0) as usize, 3.6, &v, 0.0)) }
    let deep = g("ice", 0.0); if deep > 0.0 { let p = |s: f64, k: u32, q: V| noise::noise([q[0] as f64 / s, q[1] as f64 / (0.35 * s), 0.3], k); sc.dense.push(field::Dense::new(field::ICE, [-40.0, -40.0, 8.0], [0.2, 0.2, 0.25], [400, 400, 6], false, |q| { let w = 0.7 * p(11.0, 31, q) + 0.45 * p(3.7, 32, q) + 0.3 * p(1.3, 33, q) + 0.2 * p(0.6, 34, q); deep / 1.0 * (0.45 + 1.1 * smooth(-0.5, 0.9, w)) * smooth(8.0, 8.3, q[2]) * smooth(9.4, 9.0, q[2]) })) }
    let place = scenes::Place { cam: scenes::Cam::at([0.0, 0.0, 0.002], [1.0, 0.0, 0.1], 60.0), plans: if heaps > 0 { vec![grid::Plan { n: [160, 160, 40], cell: 0.1 * g("cell", 1.0) * 1.2, at: [0.0; 2], goes_on: false, flat: 1.0 }, grid::Plan { n: [96, 96, 16], cell: 0.4, at: [0.0; 2], goes_on: false, flat: 1.0 }] } else { vec![grid::Plan { n: [96, 96, 24], cell: 0.9, at: [0.0; 2], goes_on: false, flat: 0.5 }] }, sc };
    let levels = scenes::light(&place, false, 0.0015, 40, "lines"); let t1 = t0.elapsed().as_secs_f32(); let lit = Lit { sc: &place.sc, levels: &levels, how: How::Grid(true), fine: g("fine", 1.0), near: 6, dense: true, count: None, disc: false };
    let (w, h) = (g("w", 1024.0) as usize, g("h", 384.0) as usize); let mut d = vec![0f32; w * h * 4]; let n = g("spp", 2.0) as usize; let o = place.cam.o; let base = -g("dip", 0.0);
    fill(&mut d, 4, |i, c| { let mut q = Rng::new(i as u64, 9); let j = q.u(); for s in 0..n { let (x, y) = ((s as f32 * 0.7548777 + 0.5 + j).fract(), (s as f32 * 0.5698403 + 0.5).fract()); let v = ((i / w) as f32 + y) / h as f32; let el = (90.0 * v * v).max(0.02); let az = ((i % w) as f32 + x) / w as f32 * 360.0; let l = lit.ray(o, dir(el, az), 6.0 / w as f32, (j + s as f32 * 0.618034).fract(), 0).0; for b in 0..4 { c[b] += l[b] / n as f32 } } });
    let mut out = vec![w as f32, h as f32, place.sc.suns.len() as f32]; let node = place.sc.sky.node(0.002); out.extend(node.ext); out.push(place.sc.sky.scale(0.002)); out.extend(e0); for (i, s) in place.sc.suns.iter().enumerate() { let b = bmul(place.sc.sky.sun(o, s.d), s.e); let deep = levels[0].depth(o); println!("light {i}: at the ground {:.1?}, cloud before it {:.2}", b, if i == 0 { deep[0] } else { 0.0 }); out.extend(s.d); out.extend(b); out.extend(s.e) } out.extend(&d); writef(&a[0], &out);
    let mut m = B0; let mut k = 0.0; for j in 0..h { let v = (j as f32 + 0.5) / h as f32; let el = (90.0 * v * v).to_radians(); let q = el.sin() * el.cos() * v; k += q * w as f32; for i in 0..w { for b in 0..4 { m[b] += q * d[(j * w + i) * 4 + b] } } } println!("sky on a level card / pi {:.2?}; light {t1:.0} s, all {:.0} s", bk(m, 1.0 / k), t0.elapsed().as_secs_f32());
}
