//! How the sea meets the land. Design, laws and numbers: `photoreal/docs/objects/living-coast.md`.
pub mod det; pub mod m; pub mod noise; pub mod relief; pub mod mass; pub mod map;
use map::*;
/// `coast map NAME`: the solved map as raw floats, for looking at.
pub fn main(a: &[String]) {
    let out = a.get(3).cloned().unwrap_or("out/map.f32".into()); let isle = a.get(2).map_or(false, |x| x == "isle");
    let bed = move |x: f32, y: f32| if isle { let r = x.hypot(y); let z = -10.0f32; if r < 60.0 { 5.0 } else { z.max(-(r - 60.0) * 0.12) } } else { let y = y; -(x * 0.03) + if (y - 20.0).abs() < 20.0 { -0.4 } else { 0.0 } + 0.9 * (-((x - 90.0) / 20.0).powi(2)).exp() * if (y - 20.0).abs() < 25.0 { 0.0 } else { 1.0 } }.max(-12.0);
    let hard = move |_: f32, _: f32| if isle { 1.0 } else { 0.0 }; let t = std::time::Instant::now(); let m = Map::solve(&Input { n: 500, cx: if isle { 0.0 } else { 220.0 }, cy: 0.0, half: 260.0, swell: Swell { hs: 1.5, period: 9.0, dir: 3.3 }, bed: &bed, hard: &hard, g: 9.81 }); eprintln!("{} steps {:.1} s, {:016x}", m.steps, t.elapsed().as_secs_f32(), m.stamp());
    std::fs::create_dir_all("out").unwrap(); std::fs::write(out, m.p.d.iter().flat_map(|m| m.iter().flat_map(|v| v.to_le_bytes())).collect::<Vec<u8>>()).unwrap();
}
