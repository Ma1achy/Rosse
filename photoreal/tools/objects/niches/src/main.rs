//! Niches: plants, coats and odd corners from the conditions of each place. See photoreal/docs/objects/niches.md.
#![allow(dead_code, non_snake_case)]
#[path = "../../planet-climate/src/m.rs"] mod m; #[path = "../../planet-climate/src/noise.rs"] mod noise; #[path = "../../planet-climate/src/grid.rs"] mod grid; #[path = "../../planet-climate/src/record.rs"] mod record; #[path = "../../planet-climate/src/climate.rs"] mod climate; #[path = "../../planet-climate/src/rivers.rs"] mod rivers; #[path = "../../planet-climate/src/planet.rs"] mod planet; #[path = "../../planet-climate/src/life.rs"] mod life; #[path = "../../planet-climate/src/optics.rs"] mod optics; #[path = "../../planet-climate/src/maps.rs"] mod maps;
mod field; mod kinds; mod lands; mod pattern; mod place; mod rock; mod rule; mod scene; mod shape; mod tint;
#[cfg(test)] mod tests;
fn main() { let a: Vec<String> = std::env::args().collect(); let cmd = a.get(1).map(|s| s.as_str()).unwrap_or(""); match cmd {
    // land NAME OUT : a made-up land solved, told in words and written for dress.ts, with maps of what grows
    "land" => { let l = lands::named(&a[2]); let t = std::time::Instant::now(); let o = scene::build(&*l, false); println!("{}: {:.1} s, {} plants", a[2], t.elapsed().as_secs_f64(), o.plants.len()); for f in &o.lv { print!("{} m: {}", f.shape.h.dx, scene::tell(f)) } if let Some(p) = a.get(3) { scene::write(p, &*l, &o); for (q, f) in o.lv.iter().enumerate() { plan(&format!("{p}-{q}.ppm"), f) } } }
    _ => println!("niches land NAME [OUT]"), } }
/// A map from straight above, shaded.
fn plan(path: &str, f: &field::Field) { let n = f.shape.h.n; let mut b = format!("P6\n{n} {n}\n255\n").into_bytes(); for j in (0..n).rev() { for i in 0..n { let k = j * n + i; let (x, y) = f.shape.h.xy(k); let c = tint::above(&f.cells[k], noise::noise([x / (f.shape.h.dx as f64 * 6.0), y / (f.shape.h.dx as f64 * 6.0), 1.0], 3)); let l = (0.8 + 0.6 * (f.shape.gx[k] - f.shape.gy[k])).clamp(0.25, 1.5); for q in 0..3 { let v = (c[q] * l * 2.4).clamp(0.0, 1.0).powf(1.0 / 2.2); b.push((v * 255.0) as u8) } } } std::fs::write(path, b).unwrap(); }
