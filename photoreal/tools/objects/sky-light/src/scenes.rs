//! Places to look at. Shapes are grown by planet-clouds; what is chosen here is only where the sun, the eye and the clouds stand.
use crate::{base::*, field::*, grid::*, grow::Seed, noise};
#[derive(Clone, Copy)] pub struct Cam { pub o: V, pub f: V, pub fov: f32 }
pub struct Place { pub sc: Scene, pub cam: Cam, /** fine to coarse */ pub plans: Vec<Plan> }
impl Cam { pub fn at(o: V, to: V, fov: f32) -> Cam { Cam { o, f: unit(sub(to, o)), fov } }
    pub fn px(&self, w: usize) -> f32 { 2.0 * (0.5 * self.fov.to_radians()).tan() / w as f32 }
    pub fn ray(&self, x: f32, y: f32, w: usize, h: usize) -> V { let up = [0.0, 0.0, 1.0]; let r = unit(cross(self.f, up)); let u = cross(r, self.f); let k = self.px(w); unit(mad(mad(self.f, r, (x - 0.5 * w as f32) * k), u, (0.5 * h as f32 - y) * k)) } }
/// Star at elevation `el`, `az` clockwise from north, degrees.
pub fn star(el: f32, az: f32) -> V { let (e, a) = (el.to_radians(), az.to_radians()); [e.cos() * a.sin(), e.cos() * a.cos(), e.sin()] }
pub fn seed(x: f32, y: f32, base: f32, rad: f32, top: f32, life: f32, id: u32, kind: u8) -> Seed { let c = HOME; let (e, n) = crate::weather::frame(c); let r = 6371.0; let d = crate::weather::unit(crate::weather::add(crate::weather::add(c, e, x as f64 / r), n, y as f64 / r)); Seed { d, base, rad, top, life, lean: [0.12, 0.05], wind: [0.9, 0.44], id, kind } }
/// Fair-weather heaps: many small, few large (number falls as size^-1.9, planet-clouds review), closer together in rows.
pub fn heaps(half: f32, n: u32, base: f32, least: f32, most: f32, s: u32) -> Vec<Seed> { let mut v: Vec<Seed> = vec![]; let mut rng = Rng::new(s as u64, 5); let mut k = 0; while v.len() < n as usize && k < 40000 { k += 1; let (x, y) = ((rng.u() * 2.0 - 1.0) * half, (rng.u() * 2.0 - 1.0) * half); let row = noise::noise([(x * 0.33 - y * 0.18) as f64, (y * 0.12 + x * 0.05) as f64, 0.5], s); if rng.u() > 0.35 + 0.65 * smooth(-0.4, 0.6, row) { continue } let u = rng.u(); let r = (least.powf(-0.9) + u * (most.powf(-0.9) - least.powf(-0.9))).powf(-1.0 / 0.9); let p = |a: &Seed| { let (e, n) = crate::weather::frame(HOME); (crate::weather::dot(a.d, e) as f32 * 6371.0, crate::weather::dot(a.d, n) as f32 * 6371.0) }; if v.iter().any(|a| { let q = p(a); ((q.0 - x).powi(2) + (q.1 - y).powi(2)).sqrt() < 0.75 * (a.rad + r) }) { continue } let t = (0.35 + 1.75 * r) * (0.75 + 0.5 * rng.u()); v.push(seed(x, y, base, r, t, 0.30 + 0.35 * rng.u(), s * 1000 + k, 0)) } v }
pub fn place(name: &str, set: &std::collections::HashMap<String, f32>) -> Place {
    let g = |k: &str, d: f32| set.get(k).cloned().unwrap_or(d); let bend = g("bend", 0.0) > 0.0; let air = |n: &str, d: &str| Sky::load("out", n, d, bend); let r = 6371.0f64;
    match name {
        // one heap and two neighbours: the bench for most of the measures
        "heap" => { let mut sc = Scene::new(air("earth", "drop"), star(g("el", 40.0), g("az", 100.0))); let v = [seed(0.0, 0.0, 1.0, 0.85, 1.9, 0.5, 11, 0), seed(1.9, 1.5, 1.0, 0.45, 0.9, 0.45, 12, 0), seed(-1.7, 1.1, 1.0, 0.35, 0.6, 0.5, 13, 0)]; sc.clouds.push(Cloud::grow(r, 3.2, 256, 3.6, &v, 0.0)); Place { cam: Cam::at([0.0, -5.5, 1.5], [0.1, 0.0, 1.75], 42.0), plans: vec![{ let c = g("cell", 1.0); let k = |n: f32| ((n / c / 8.0).round() * 8.0) as usize; Plan { n: [k(128.0), k(128.0), k(64.0)], cell: 0.0625 * c, at: [0.0; 2], goes_on: false } }], sc } }
        "field" => { let mut sc = Scene::new(air("earth", "drop"), star(g("el", 35.0), g("az", 235.0))); sc.clouds.push(Cloud::grow(r, 9.6, 640, 3.6, &heaps(9.0, 190, 1.0, 0.16, 1.0, 7), 0.0)); Place { cam: Cam::at([0.0, -8.5, 3.1], [0.6, 0.0, 1.0], 55.0), plans: vec![Plan { n: [192, 192, 40], cell: 0.1, at: [0.0; 2], goes_on: false }, Plan { n: [96, 96, 24], cell: 0.5, at: [0.0; 2], goes_on: false }], sc } }
        "tower" => { let mut sc = Scene::new(air("sea", "drop"), star(g("el", 18.0), g("az", 262.0))); sc.sea = true; let mut v = vec![seed(0.0, 3.0, 0.9, 3.4, 9.6, 0.45, 21, 1)]; v.extend(heaps(12.0, 60, 0.9, 0.35, 1.3, 9)); sc.clouds.push(Cloud::grow(r, 14.0, 448, 12.0, &v, 0.0)); Place { cam: Cam::at([-1.0, -26.0, 3.0], [0.0, 3.0, 5.2], 34.0), plans: vec![Plan { n: [176, 176, 80], cell: 0.16 * g("cell", 1.0), at: [0.0; 2], goes_on: false }, Plan { n: [96, 96, 20], cell: 0.8, at: [0.0; 2], goes_on: false }], sc } }
        // the same heap with the sun behind it
        "rim" => { let mut p = place("heap", &[("el".to_string(), g("el", 22.0)), ("az".to_string(), g("az", 8.0)), ("cell".to_string(), g("cell", 1.0))].into_iter().collect()); p.cam = Cam::at([0.0, -4.2, 1.2], [0.1, 0.0, 1.9], 50.0); p }
        // a heap after sunset
        "dusk" => { let mut p = place("heap", &[("el".to_string(), g("el", -2.5)), ("az".to_string(), g("az", 60.0)), ("cell".to_string(), g("cell", 1.0))].into_iter().collect()); p.cam = Cam::at([0.0, -4.6, 1.2], [0.1, 0.0, 2.0], 50.0); p }
        // moonlight: a full moon is a sun 400,000 times fainter, and its rock is redder than sunlight; the air's own glow and the stars beside it
        "moon" => { let mut p = place("heap", &[("el".to_string(), g("el", 35.0)), ("az".to_string(), g("az", 130.0)), ("cell".to_string(), g("cell", 1.0))].into_iter().collect()); let e = p.sc.sky.e; p.sc.suns[0].e = bmap(|b| e[b] * 2.5e-6 * [0.85, 0.92, 1.05, 1.13][b]); p.sc.night = NIGHT; p }
        // under a storm's base, looking up and out
        "under" => { let mut p = place("tower", &[("el".to_string(), g("el", 35.0)), ("az".to_string(), g("az", 200.0)), ("cell".to_string(), g("cell", 1.0))].into_iter().collect()); p.cam = Cam::at([-6.0, -3.0, 0.05], [0.0, 4.0, 2.6], 75.0); p }
        // the storm at night, lit from inside
        "flash" => { let mut p = place("tower", &[("el".to_string(), -30.0), ("az".to_string(), 262.0), ("cell".to_string(), g("cell", 1.0))].into_iter().collect()); p.sc.night = NIGHT; let v = [[0.3f32, 2.4, 6.4], [0.1, 2.9, 5.6], [0.6, 3.3, 5.0], [0.4, 3.6, 4.2], [0.9, 3.9, 3.6]]; // about 1 MJ of visible light in a frame of a fiftieth of a second, spread over 0.35 um
            for i in 0..4 { p.sc.sparks.push(Spark { a: v[i], b: v[i + 1], w: bk([1.25, 1.12, 0.9, 0.8], 1e6 * 50.0 / 0.35 / 4.0 * 1e-6) }) } p }
        // inside a bank of fog 180 m deep, thinning unevenly toward its top
        "fog" => { let mut sc = Scene::new(air("valley", "fogdrop"), star(g("el", 20.0), g("az", 40.0))); sc.dense.push(Dense::new(DROP, [-3.0, -3.0, 0.0], [0.025, 0.025, 0.008], [240, 240, 40], false, |q| { let p = |s: f64, k: u32| noise::noise([q[0] as f64 / s, q[1] as f64 / s, q[2] as f64 / s * 1.6], k); let top = 0.18 + 0.05 * p(0.9, 3) + 0.03 * p(0.35, 4) + 0.015 * p(0.14, 5); let edge = smooth(3.0, 2.4, q[0].abs().max(q[1].abs())); 22.0 * edge * smooth(0.0, 0.05, top - q[2]) * (1.0 + 0.5 * p(0.25, 6)).max(0.1) })); Place { cam: Cam::at([0.0, 0.0, g("h", 0.09)], [0.55, 0.65, g("h", 0.09) + 0.16], 80.0), plans: vec![Plan { n: [128, 128, 24], cell: 0.04 * g("cell", 1.0), at: [0.0; 2], goes_on: false }], sc } }
        _ => panic!("no place called {name}") }
}
/// Airglow and stars overhead, W m^-2 sr^-1 um^-1 (about 2e-4 cd/m2; planet-aurora owns the real one).
pub const NIGHT: B = [1.0e-6, 1.1e-6, 1.6e-6, 1.7e-6];
/// Solves the blocks, coarse to fine. `by`: lines (this job's), six (axes only, `most` passes from the clear sky, no coarse start), cold (26 lines, the same),
/// p1, fld (diffusion), dark (nothing scattered in the cloud: sky and ground seen through it once).
pub fn light(p: &Place, even: bool, tol: f32, most: usize, by: &str) -> Vec<Level> { let mut v: Vec<Level> = vec![]; for q in p.plans.iter().rev() { let up = v.last(); let mut l = Level::build(&p.sc, *q, up, even); match by {
    "six" | "cold" => for _ in 0..most { l.pass(up, true, by == "six"); }, "p1" | "fld" => { fn go(l: &mut Level, f: bool) { if let Some(mut c) = l.coarse() { go(&mut c, f); l.lift(&c) } crate::diffuse::solve(l, f, 60) } go(&mut l, by == "fld") }
    "dark" => { for x in l.q0.iter_mut() { *x = B0 } for x in l.q1.iter_mut() { *x = M0 } for x in l.opt.iter_mut() { x.s = B0; x.g = B0 } l.sweep(up); } _ => l.settle(up, tol, most) } v.push(l) } v.reverse(); v }
