// ground-close NAME OUT [scale] [samples]   one picture as linear light. See places.rs for names.
#![allow(non_snake_case, dead_code, clippy::all)]
mod bvh; mod draw; mod heaven; mod kinds; mod land; mod m; mod paint; mod pat; mod place; mod scene; mod scenes; mod sky; mod soil; mod stone;
fn main() { let a: Vec<String> = std::env::args().collect(); let scale = a.get(3).and_then(|x| x.parse().ok()).unwrap_or(1.0); let spp = a.get(4).and_then(|x| x.parse().ok()).unwrap_or(32); let p = scenes::place(&a[1], scale).unwrap_or_else(|| panic!("no place {}", a[1])); let t = std::time::Instant::now(); let m = scenes::make(p); println!("{}: {}", a[1], m.note); let t1 = t.elapsed().as_secs_f32(); draw::picture(&m.world, &m.cam, spp, 1, &a[2]); println!("{}: drawn in {:.0} s after {:.0}", a[1], t.elapsed().as_secs_f32() - t1, t1); }
#[cfg(test)] mod tests { use super::*; use stone::*;
    #[test] fn time_shapes() { for (i, k) in kinds::KINDS.iter().enumerate() { let t = std::time::Instant::now(); let s = Solid::new(i, 5, 0.3, Past { round: 0.0, wind: 0.0, age: 0.5 }); let m = mesh(&s, 120); println!("{:22} {:6.2} s {} faces", k.name, t.elapsed().as_secs_f32(), m.idx.len()); assert!(m.idx.len() > 500); } }
}
