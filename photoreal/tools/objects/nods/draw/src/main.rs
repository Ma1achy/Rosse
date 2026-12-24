//! Offline drawings of the nods. Light, shapes, stuff, worlds and nets come from the shared maker of space-builders; only the shapes and scenes here are new.
#![allow(dead_code)]
#[path = "../../../space-builders/src/bvh.rs"] mod bvh;
#[path = "../../../space-builders/src/globe.rs"] mod globe;
#[path = "../../../space-builders/src/land.rs"] mod land;
#[path = "../../../space-builders/src/mats.rs"] mod mats;
#[path = "../../../space-builders/src/math.rs"] mod math;
#[path = "../../../space-builders/src/mesh.rs"] mod mesh;
#[path = "../../../space-builders/src/skin.rs"] mod skin;
#[path = "../../../space-builders/src/trace.rs"] mod trace;
mod kit;
mod shapes;
mod well;
mod small;
use std::io::Write;
/// nods SCENE OUT.f32 [w=1920 h=1080 spp=32 bounces=4 band=vis|near|thermal calm=2 hold=0.8 key=value ...]
fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.len() < 3 { for n in well::ALL.iter().chain(small::ALL) { println!("{}", n.0) } return }
    let mut o = kit::O::new();
    for s in &a[3..] { let (k, v) = s.split_once('=').expect("key=value"); o.insert(k.to_string(), v.to_string()); }
    let g = |k: &str, d: f64| kit::g(&o, k, d);
    let band = match o.get("band").map(|s| s.as_str()) { Some("near") => mats::BandKind::Near, Some("thermal") => mats::BandKind::Thermal, _ => mats::BandKind::Visible };
    let t = std::time::Instant::now();
    let make = well::ALL.iter().chain(small::ALL).find(|n| n.0 == a[1]).unwrap_or_else(|| panic!("no scene {}", a[1])).1;
    let (mut s, cam) = make(&o);
    s.ready();
    let shot = trace::Shot { w: g("w", 1920.0) as usize, h: g("h", 1080.0) as usize, spp: g("spp", 32.0) as usize, bounces: g("bounces", 4.0) as usize, cap: g("cap", 60.0), band };
    let (p, av) = s.draw(&cam, &shot, 1);
    let n = g("calm", 2.0) as usize;
    let p = if n > 0 { trace::calm(&p, &av, shot.w, shot.h, n, g("hold", 0.8) as f32) } else { p };
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap());
    f.write_all(&(shot.w as u32).to_le_bytes()).unwrap(); f.write_all(&(shot.h as u32).to_le_bytes()).unwrap();
    for q in &p { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } }
    eprintln!("{} {} triangles {:.1} s", a[1], s.tris().1, t.elapsed().as_secs_f64());
}
