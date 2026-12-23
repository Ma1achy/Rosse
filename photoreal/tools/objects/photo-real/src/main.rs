mod air; mod bvh; mod contact; mod draw; mod m; mod noise; mod rock; mod scene; mod stone; mod tint; mod valley;
use draw::*;
// photo-real SCENE WIDTH SPP OUT [look] [detail] [step]
fn main() {
    let a: Vec<String> = std::env::args().collect(); let g = |i: usize, d: &str| a.get(i).cloned().unwrap_or(d.to_string()); let w: usize = g(2, "800").parse().unwrap(); let spp: u32 = g(3, "16").parse().unwrap(); let out = g(4, "out/a.f32"); let look = match g(5, "full").as_str() { "grey" => Look::Grey, "flat" => Look::Flat, _ => Look::Full }; let detail: f32 = g(6, "1").parse().unwrap(); let step: f32 = g(7, "0").parse().unwrap(); let h = if w == 3024 { 1890 } else { (w * 9 + 8) / 16 }; let t = std::time::Instant::now();
    let px = 36.0 / 28.0 / w as f32; let (sc, v, eye) = valley::build(px, 2.0 * (18.0f32 / 28.0).atan(), detail); let (cam, air) = valley::view(w, h, eye, step, &v); eprintln!("ready {:.1} s", t.elapsed().as_secs_f32());
    let o = draw(&sc, &air, &cam, spp, look, m::V(0.4, 0.07, 0.03)); eprintln!("{} rays a pixel, {:.1} M rays, {:.1} s", o.rays / (w * h) as u64, o.rays as f64 / 1e6, t.elapsed().as_secs_f32()); save(&out, w, h, &o.rgb);
}
