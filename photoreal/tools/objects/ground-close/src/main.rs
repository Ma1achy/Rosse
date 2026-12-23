// ground-close NAME OUT [scale] [samples]   one picture as linear light. See places.rs for names.
#![allow(non_snake_case, dead_code, clippy::all)]
mod bvh; mod draw; mod heaven; mod kinds; mod land; mod m; mod paint; mod pat; mod place; mod scene; mod scenes; mod sky; mod soil; mod stone;
use m::V;
fn main() {
    let a: Vec<String> = std::env::args().collect(); let num = |i: usize, d: f32| a.get(i).and_then(|x| x.parse().ok()).unwrap_or(d);
    match a[1].as_str() { "film" => film(&a[2], num(3, 216.0) as usize, num(4, 0.5), num(5, 6.0) as usize, num(6, 0.0) as usize), "cost" => for n in &a[2..] { cost(n) }, name => {
        let p = scenes::place(name, num(3, 1.0)).unwrap_or_else(|| panic!("no place {name}")); let t = std::time::Instant::now(); let m = scenes::make(p); println!("{name}: {}", m.note); let t1 = t.elapsed().as_secs_f32(); draw::picture(&m.world, &m.cam, num(4, 32.0) as usize, 1, &a[2]); println!("{name}: drawn in {:.0} s after {t1:.0}", t.elapsed().as_secs_f32() - t1); } }
}
/// From an aircraft's height to a hand's width: each frame is nearer by the same share. ground-close film FOLDER [frames] [scale] [samples] [first]
fn film(dir: &str, n: usize, scale: f32, spp: usize, first: usize) { std::fs::create_dir_all(dir).unwrap(); for k in first..n { let t = k as f32 / (n - 1) as f32; let t = t + 0.03 * (6.2831853 * t).sin() / 6.2831853; let d = 1500.0 * (0.1f32 / 1500.0).powf(t); let f = format!("{dir}/{k:04}.raw"); if std::path::Path::new(&f).exists() { continue; } let m = scenes::make(scenes::dive(scale, d)); draw::picture(&m.world, &m.cam, spp, 100 + k as u64, &f); println!("{k} at {d:.2} m: {}", m.note); } }
/// Counts, not times: what a 3024 x 1890 frame of a place asks of a card that draws the pieces as shared meshes at one triangle for four pixels.
fn cost(name: &str) {
    let mut p = scenes::place(name, 3024.0 / 1920.0).unwrap(); p.cam.w = 3024; p.cam.h = 1890; p.web = land::Web::Patch { at: (0.0, 0.0), half: 1.0, n: 4, far: 2.0 }; let c = p.cam; let m = scenes::make(p); let f = (c.look - c.eye).unit(); let r = f.cross(V(0.0, 0.0, 1.0)).unit(); let u = r.cross(f); let k = 1.0 / (c.fov.to_radians() * 0.5).tan(); let (mut seen, mut tris, mut px, mut full, mut bins) = (0usize, 0.0f64, 0.0f64, 0.0f64, [0usize; 5]);
    for s in &m.strewn.all { let v = s.p - c.eye; let z = v.dot(f); if z <= 0.0 { continue; } let (x, y) = (v.dot(r) / z * k, v.dot(u) / z * k * 1.6); let w = s.d / (v.len() * c.px()); let e = w / 1512.0; if x.abs() > 1.0 + e || y.abs() > 1.0 + e { continue; } seen += 1; let area = (0.45 * w * w).min(5.7e6); let faces = m.world.lib[s.shape as usize].faces() as f32; tris += (area * 2.0 / 4.0).max(24.0).min(faces) as f64; full += faces as f64; px += area as f64; bins[if w < 12.0 { 0 } else if w < 24.0 { 1 } else if w < 60.0 { 2 } else if w < 200.0 { 3 } else { 4 }] += 1; }
    let kept: usize = m.world.lib.iter().map(|b| b.faces()).sum(); println!("| {name} | {seen} | {} / {} / {} / {} / {} | {:.2} | {:.0} | {:.1} | {} | {:.0} |", bins[0], bins[1], bins[2], bins[3], bins[4], tris / 1e6, full / 1e6, px / 5.715e6, m.world.lib.len(), kept as f64 * 1.33 * 14.0 / 1e6);
}
#[cfg(test)] mod tests;
