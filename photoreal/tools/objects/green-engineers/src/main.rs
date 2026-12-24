//! green SCENE OUT.f32 [key=value ...]: offline drawings of the little green engineers. Bodies come from the shared builder, light and triangles from the shared tracer of space-builders, rockets from the little system; none of them is changed here.
#![allow(dead_code)]
#[path = "../../little-system/shared/space-builders/src/bvh.rs"] mod bvh; #[path = "../../little-system/shared/space-builders/src/globe.rs"] mod globe; #[path = "../../little-system/shared/space-builders/src/mats.rs"] mod mats; #[path = "../../little-system/shared/space-builders/src/math.rs"] mod math;
#[path = "../../little-system/shared/space-builders/src/mesh.rs"] mod mesh; #[path = "../../little-system/shared/space-builders/src/skin.rs"] mod skin; #[path = "../../little-system/shared/space-builders/src/trace.rs"] mod trace;
#[path = "../../little-system/draw/src/fume.rs"] mod fume; #[path = "../../little-system/draw/src/land.rs"] mod land; #[path = "../../little-system/draw/src/orb.rs"] mod orb; #[path = "../../little-system/draw/src/scenes.rs"] mod scenes; #[path = "../../little-system/draw/src/stuff.rs"] mod stuff;
mod face; mod figure; mod gear; mod paint; mod places; mod work;
use std::io::Write;
fn main() {
    let a: Vec<String> = std::env::args().collect(); let o: places::O = a[3..].iter().map(|s| { let (k, v) = s.split_once('=').unwrap_or((s, "1")); (k.into(), v.into()) }).collect(); let g = |k: &str, d: f64| places::g(&o, k, d); let t = std::time::Instant::now();
    if a[1] == "list" { for i in 1..80 { let p = figure::Person::of(i); println!("{i:3} {:26} {:?} {:?} m{} old{:.1} age{:.1} cond{:+.1} brow{} tache{} {}{}{} cou{:.1} fool{:.1} {:?}", p.name, p.hair, p.shade, p.male, p.old, p.age, p.cond, p.brows, p.tache, if p.glasses { "glasses " } else { "" }, if p.freckles { "freckles " } else { "" }, if p.lash { "lash" } else { "" }, p.courage, p.fool, p.cloth); } return; }
    if a[1] == "reach" { println!("{}", figure::reach(&figure::Person::of(16), "upper.l 0", false, math::v(0.125, -0.195, 0.665))); return; }
    if a[1] == "cost" { figure::cost(); return; }
    let (mut s, cam) = places::scene(&a[1], &o); s.ready(); let (own, all) = s.tris(); let grown = t.elapsed().as_secs_f64(); let shot = trace::Shot { w: g("w", 1200.0) as usize, h: g("h", 800.0) as usize, spp: g("spp", 24.0) as usize, bounces: g("bounces", 3.0) as usize, cap: g("cap", 60.0), band: mats::BandKind::Visible };
    let (p, av) = s.draw(&cam, &shot, g("roll", 1.0) as u64); let n = g("calm", 0.0) as usize; let p = if n > 0 { trace::calm(&p, &av, shot.w, shot.h, n, g("hold", 1.0) as f32) } else { p };
    let mut f = std::io::BufWriter::new(std::fs::File::create(&a[2]).unwrap()); f.write_all(&(shot.w as u32).to_le_bytes()).unwrap(); f.write_all(&(shot.h as u32).to_le_bytes()).unwrap(); for q in &p { for c in q { f.write_all(&c.to_le_bytes()).unwrap() } } eprintln!("{}: {own} own triangles, {all} seen, grown in {grown:.1} s, done in {:.1} s", a[1], t.elapsed().as_secs_f64());
}
