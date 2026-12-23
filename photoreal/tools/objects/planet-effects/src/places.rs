//! The places: the shared grounds and waters with a shared sky over them. What is chosen here is only where the eye and the lights stand.
use crate::{draw::*, heaven::*, m::*, scenes, scenes2::{self, Args}};
use std::sync::Arc;
/// Sets the sky every place asks for next. Keys: sky=FILE sunaz=BEARING moon=ACROSS,UP,RADIUS (a body before the first light, in units of its radius) wide=times the lights' width.
pub fn wish(a: &Args, d: &str) { let f = a.s("sky").unwrap_or(d.into()); let (m, mut lamps) = load(&format!("{}/out/sky/{f}.sky", env!("CARGO_MANIFEST_DIR"))); if let Some(s) = a.s("moon") { let q: Vec<f32> = s.split(',').map(|x| x.parse().unwrap()).collect(); lamps[0].bite = Some((q[0], q[1], q[2])); } let left = lamps[0].left(); let k = if lamps.len() == 1 { left } else { 1.0 }; for l in &mut lamps { l.r *= a.f("wide", 1.0); } lamps.retain(|l| l.e.lum() > 0.0); *WISH.lock().unwrap() = Some(Wish { map: Arc::new(m), lamps, az: a.s("sunaz").map(|x| x.parse().unwrap()), keep: V::all(k), add: V::default() }); }
fn dry(p: scenes::Place) -> (River, Cam) { let cam = p.cam; let m = scenes::make(p); println!("{}", m.note); (River { w: m.world, s: None, spray: vec![], cliff: None, stain: V::all(1.0), veil: 1.0 }, cam) }
fn aim(p: &mut scenes::Place, e: V, l: V, fov: f32, far: f32, scale: f32) { let z = (p.base)(e.0, e.1); let c = Cam { eye: V(e.0, e.1, z + e.2), look: V(l.0, l.1, z + l.2), fov, lens: 0.0, focus: 1.0, w: (1920.0 * scale) as usize, h: (1200.0 * scale) as usize }; p.cam = c; p.web = crate::scenes::rings(&c, e.2, far); }
pub fn place(name: &str, a: &Args) -> (River, Cam) { let s = a.f("scale", 0.84); let (r, mut c) = match name {
        "forest" => { wish(a, "noon"); let mut p = scenes::place("forest-floor", s).unwrap(); aim(&mut p, V(a.f("ex", 0.0), a.f("ey", 0.0), a.f("ez", 1.55)), V(a.f("lx", 3.0), a.f("ly", 10.0), a.f("lz", 1.7)), a.f("fov", 64.0), 70.0, s); dry(p) }
        "snow" => { wish(a, "low"); dry(scenes::place("snow", s).unwrap()) }
        "canyon" => { wish(a, "noon"); let v = scenes2::make("canyon-bank", a); (v.river, v.cam) }
        "river" => { wish(a, "noon"); let v = scenes2::make(&a.s("view").unwrap_or("torrent-bank".into()), a); println!("{}", v.note); (v.river, v.cam) }
        _ => { wish(a, "noon"); dry(scenes::place(name, s).unwrap_or_else(|| panic!("no place {name}"))) } };
    if let Some(w) = a.s("w") { let w: usize = w.parse().unwrap(); c.h = (w as f32 * c.h as f32 / c.w as f32) as usize; c.w = w; } (r, c) }
