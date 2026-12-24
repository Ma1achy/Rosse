//! Places and pictures.
use crate::{body::*, calm, earth, g::*, light::Sky, mesh::*, trace::*};
use std::collections::HashMap;
pub struct Opt(pub HashMap<String, String>);
impl Opt { pub fn f(&self, k: &str, d: f32) -> f32 { self.0.get(k).map_or(d, |v| v.parse().unwrap()) } pub fn s<'a>(&'a self, k: &str, d: &'a str) -> &'a str { self.0.get(k).map_or(d, |v| v.as_str()) } }
pub struct View { pub sc: Scene, pub sky: Sky, pub cam: Cam, pub cloud: Option<Cloud> }
pub fn shot(name: &str, out: &str, o: &Opt) { let t = std::time::Instant::now(); let mut v = make(name, o); v.sc.close(); let t1 = t.elapsed().as_secs_f32(); let (a, b) = v.sc.tris(); let (w, h) = (o.f("w", 800.0) as usize, o.f("h", 600.0) as usize);
    let band = match o.s("band", "seen") { "uv" => Band::Uv, "ir" => Band::Ir, "heat" => Band::Heat, _ => Band::Seen };
    let f = Shot { sc: &v.sc, sky: &v.sky, cam: v.cam, w, h, spp: o.f("spp", 32.0) as usize, band, cloud: v.cloud, air: 12.0, seed: o.f("noise", 1.0) as u64, no_inside: o.f("inside", 1.0) == 0.0, no_sun: o.f("sun", 1.0) == 0.0 }.draw(); let t2 = t.elapsed().as_secs_f32(); let c = calm::calm(&f, if band == Band::Heat { 0.0 } else { o.f("calm", 1.0) }, o.f("reach", 5.0) as i32); calm::npy(&format!("{out}.npy"), w, h, &c); println!("{name}: {:.2} M triangles kept, {:.1} M placed, {} bodies; made {t1:.1} s, drawn {:.1} s, calmed {:.1} s", a as f32 * 1e-6, b as f64 * 1e-6, v.sc.inst.len(), t2 - t1, t.elapsed().as_secs_f32() - t2) }
fn make(name: &str, o: &Opt) -> View { match name {
    // one kind on a plain grey floor
    "study" => { let mut sc = Scene::default(); let rec = earth::kind(o.s("kind", "fly-agaric")); let m = mats(&mut sc, &rec); let floor = sc.mat(Mat::solid([0.2; 5], 0.9)); let mut f = Mesh::default(); f.grid(2, 2, false, false, floor, |i, j| (V((i as f32 - 0.5) * 4000.0, (j as f32 - 0.5) * 4000.0, 0.0), [0.0; 4])); sc.once(f, M::ID);
        let ages = [0.12, 0.33, 0.5, 0.78]; let n = o.f("n", 1.0) as usize; let s = rec.r.max(rec.h * 0.7); for i in 0..n { let age = if n == 1 { o.f("age", 0.5) } else { ages[i % 4] }; let out = V(0.0, -1.0, 0.0); let (b, _) = build(&rec, m, One { seed: o.f("seed", 1.0) as u64 + i as u64, age, fine: o.f("fine", 0.3), out, ..One::default() }); sc.once(b, M::at(V((i as f32 - (n as f32 - 1.0) * 0.5) * s * 2.2, 0.0, if rec.fan > 0.0 { rec.r * 0.8 } else { 0.0 }))); }
        let d = o.f("dist", 6.0) * s; let el = o.f("up", 8.0).to_radians(); let at = V(0.0, 0.0, o.f("at", 0.75) * rec.h.max(rec.r * 0.8)); let eye = at + V(0.0, -el.cos(), el.sin()) * d; View { sc, sky: Sky::new(o.f("sunel", 35.0), o.f("sunaz", 235.0), 0.12, 0.0, 1.0), cam: Cam { eye, to: at, lens: o.f("lens", 70.0), stop: 16.0, sharp: at, roll: 0.0 }, cloud: None } }
    x => panic!("no view {x}") } }
