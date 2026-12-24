mod budget; mod bvh; mod far; mod globe; mod great; mod mats; mod math; mod mesh; mod land; mod places; mod parts; mod record; mod scenes; mod skin; mod trace; #[cfg(test)] mod tests;
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect(); if a.len() < 2 || a[1] == "budget" { println!("{}", budget::table()); return }
    // builders SCENE OUT.f32 [w=1920 h=1080 spp=32 bounces=4 band=vis|near|thermal calm=3 key=value ...]
    let mut o = std::collections::BTreeMap::new(); for s in &a[3..] { let (k, v) = s.split_once('=').expect("key=value"); o.insert(k.to_string(), v.to_string()); } let g = |k: &str, d: f64| o.get(k).map_or(d, |v| v.parse().unwrap()); let band = match o.get("band").map(|s| s.as_str()).unwrap_or("vis") { "near" => mats::BandKind::Near, "thermal" => mats::BandKind::Thermal, _ => mats::BandKind::Visible };
    let t = std::time::Instant::now(); let (mut s, cam) = scenes::scene(&a[1], &o); s.ready(); let (own, all) = s.tris(); eprintln!("{}: {} meshes, {} placed, {} own triangles, {} seen; {:.1} s to grow", a[1], s.meshes.len(), s.inst.len(), own, all, t.elapsed().as_secs_f64());
    let shot = trace::Shot { w: g("w", 1920.0) as usize, h: g("h", 1080.0) as usize, spp: g("spp", 32.0) as usize, bounces: g("bounces", 4.0) as usize, cap: g("cap", 60.0), band }; let (p, av) = s.draw(&cam, &shot, 1); let n = g("calm", 0.0) as usize; let p = if n > 0 { trace::calm(&p, &av, shot.w, shot.h, n, g("hold", 1.6) as f32) } else { p };
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap()); f.write_all(&(shot.w as u32).to_le_bytes()).unwrap(); f.write_all(&(shot.h as u32).to_le_bytes()).unwrap(); for q in &p { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } } if g("depth", 0.0) > 0.0 { let mut f = std::io::BufWriter::new(std::fs::File::create(format!("{}.aov", a[2])).unwrap()); for q in &av { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } } } eprintln!("{:.1} s", t.elapsed().as_secs_f64());
}
