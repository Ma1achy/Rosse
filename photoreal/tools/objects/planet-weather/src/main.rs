//! planet-weather: weather on real places.
//!   planet-weather draw NAME OUT.raw [scale] [samples]      one picture of shots.rs
//!   planet-weather film NAME DIR frames scale samples [first] [step]
//!   planet-weather grid PLACE          heights for plants.ts
//!   planet-weather tables | list
#![allow(dead_code, non_snake_case, clippy::all)]
mod air; mod bands; mod bolt; mod climate; mod drops; mod fields; mod flow; mod optics; mod places; mod shots; mod skin; mod stage; mod streak; mod wet; #[cfg(test)] mod tests; #[cfg(test)] mod tests2;
fn main() {
    let a: Vec<String> = std::env::args().collect(); let num = |i: usize, d: f32| a.get(i).and_then(|x| x.parse().ok()).unwrap_or(d);
    match a.get(1).map(|s| s.as_str()).unwrap_or("") {
        "draw" => { let sc = num(4, 1.0); let (h, s) = shots::shot(&a[2], 0.0, sc); let mut st = stage::Stage::new(h, &s.state); println!("{}: {}", a[2], st.note); let n = st.draw(s, num(5, 16.0) as usize, &a[3]); println!("{}: {n}", a[2]); }
        "film" => { let (n, sc, spp, first, step) = (num(4, 96.0) as usize, num(5, 0.5), num(6, 6.0) as usize, num(7, 0.0) as usize, num(8, 1.0) as usize); std::fs::create_dir_all(&a[3]).unwrap(); let (h, s) = shots::shot(&a[2], 0.0, sc); let mut st = stage::Stage::new(h, &s.state); drop(s); let mut k = first; while k < n { let f = format!("{}/{k:04}.raw", a[3]); if !std::path::Path::new(&f).exists() && !std::path::Path::new(&f.replace(".raw", ".png")).exists() { let mut s = shots::shot_only(&a[2], k as f32 / (n - 1) as f32); s.seed = 1; println!("{k}: {}", st.draw(s, spp, &f)); } k += step; } }
        "pools" => { let (h, s) = shots::shot(&a[2], 0.0, 0.2); stage::Stage::new(h, &s.state).pools(num(3, 20.0), &a[4]); } "grid" => places::grid(&a[2]), "tables" => shots::tables(), "land" => places::stats(), "bands" => bands::sheet(&a[2]), "list" => println!("{}", shots::NAMES.join(" ")), _ => eprintln!("draw | film | grid | tables | list"),
    }
}
