//! little-draw SCENE OUT.f32 [key=value ...]: offline drawings of the little system. Light, triangles and materials are the shared tracer of space-builders, untouched; what is here is only what is new.
#![allow(dead_code)]
#[path = "../../shared/space-builders/src/bvh.rs"] mod bvh; #[path = "../../shared/space-builders/src/globe.rs"] mod globe; #[path = "../../shared/space-builders/src/mats.rs"] mod mats; #[path = "../../shared/space-builders/src/math.rs"] mod math;
#[path = "../../shared/space-builders/src/mesh.rs"] mod mesh; #[path = "../../shared/space-builders/src/skin.rs"] mod skin; #[path = "../../shared/space-builders/src/trace.rs"] mod trace;
mod fume; mod land; mod orb; mod scenes; mod stuff;
use std::{collections::BTreeMap, io::Write};
fn main() {
    let a: Vec<String> = std::env::args().collect(); let o: BTreeMap<String, String> = a[3..].iter().map(|s| { let (k, v) = s.split_once('=').expect("key=value"); (k.into(), v.into()) }).collect(); let g = |k: &str, d: f64| o.get(k).map_or(d, |v| v.parse().unwrap());
    let band = match o.get("band").map(|s| s.as_str()).unwrap_or("vis") { "near" => mats::BandKind::Near, "thermal" => mats::BandKind::Thermal, _ => mats::BandKind::Visible }; let t = std::time::Instant::now(); let (mut s, cam) = scenes::scene(&a[1], &o, band); s.ready(); let (own, all) = s.tris();
    let shot = trace::Shot { w: g("w", 1920.0) as usize, h: g("h", 1080.0) as usize, spp: g("spp", 16.0) as usize, bounces: g("bounces", 3.0) as usize, cap: g("cap", 60.0), band }; let grown = t.elapsed().as_secs_f64(); let (p, av) = s.draw(&cam, &shot, g("roll", 1.0) as u64); let n = g("calm", 0.0) as usize; let p = if n > 0 { trace::calm(&p, &av, shot.w, shot.h, n, g("hold", 1.0) as f32) } else { p };
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap()); f.write_all(&(shot.w as u32).to_le_bytes()).unwrap(); f.write_all(&(shot.h as u32).to_le_bytes()).unwrap(); for q in &p { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } } eprintln!("{}: {own} own triangles, {all} seen, grown in {grown:.1} s, done in {:.1} s", a[1], t.elapsed().as_secs_f64());
}
