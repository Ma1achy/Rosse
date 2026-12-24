#![allow(dead_code)]
//! Spacecraft from tasks. The light core, the mesh strokes, the globe with its air, the reader of records and the station's parts are those of space-builders, by path, not copied.
#[path = "../../space-builders/src/record.rs"] mod record;
#[path = "../../space-builders/src/math.rs"] mod math;
#[path = "../../space-builders/src/mesh.rs"] mod mesh;
#[path = "../../space-builders/src/bvh.rs"] mod bvh;
#[path = "../../space-builders/src/globe.rs"] mod globe;
#[path = "../../space-builders/src/trace.rs"] mod trace;
#[path = "../../space-builders/src/parts.rs"] mod parts;
#[path = "../../space-builders/src/land.rs"] mod land;
#[path = "../../space-builders/src/budget.rs"] mod budget;
#[cfg(test)] mod tests; mod det; mod size; mod mats; mod skin; mod kit; mod fire; mod pad; mod grow; mod ship; mod small; mod traffic; mod scenes; mod mix; mod table;
use std::io::Write; use record::J;
fn main() {
    let a: Vec<String> = std::env::args().collect(); if a.len() > 1 && a[1] == "table" { println!("{}", table::table()); return } if a.len() > 1 && a[1] == "cost" { println!("{}", table::cost()); return } if a.len() > 1 && a[1] == "traffic" { println!("{}", traffic::table(&[("people", J::Nil)])); return } if a.len() > 2 && a[1] == "kin" { mix::sheets(&a[2]); return } if a.len() > 2 && a[1] == "flat" { table::flat(&a[2]); return } if a.len() < 3 { println!("craft SCENE OUT.f32 [key=value ...]"); return }
    let mut o = std::collections::BTreeMap::new(); for s in &a[3..] { let (k, v) = s.split_once('=').expect("key=value"); o.insert(k.to_string(), v.to_string()); } let g = |k: &str, d: f64| o.get(k).map_or(d, |v| v.parse().unwrap()); let band = match o.get("band").map(|s| s.as_str()).unwrap_or("vis") { "near" => mats::BandKind::Near, "thermal" => mats::BandKind::Thermal, _ => mats::BandKind::Visible };
    let t = std::time::Instant::now(); let (mut s, cam) = scenes::scene(&a[1], &o); s.ready(); let (own, all) = s.tris(); eprintln!("{}: {} meshes, {} placed, {} own triangles, {} seen; {:.1} s to grow", a[1], s.meshes.len(), s.inst.len(), own, all, t.elapsed().as_secs_f64());
    let shot = trace::Shot { w: g("w", 1920.0) as usize, h: g("h", 1080.0) as usize, spp: g("spp", 32.0) as usize, bounces: g("bounces", 4.0) as usize, cap: g("cap", 60.0), band }; let (p, av) = s.draw(&cam, &shot, 1); let n = g("calm", 0.0) as usize; let p = if n > 0 { trace::calm(&p, &av, shot.w, shot.h, n, g("hold", 1.6) as f32) } else { p };
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap()); f.write_all(&(shot.w as u32).to_le_bytes()).unwrap(); f.write_all(&(shot.h as u32).to_le_bytes()).unwrap(); for q in &p { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } } eprintln!("{:.1} s", t.elapsed().as_secs_f64());
}
