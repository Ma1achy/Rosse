//! Experiment A, third part: how far apart two body blocks are where they meet, foot by foot, for a member of a herd that grazes, walks, and runs.
#[path = "ends.rs"] #[allow(dead_code)] mod ends;
use rosse_exact_minds::{body::*, chase::*, company::*, time::*};
use rosse_motion::{m::*, sample::deer, walk::*};
struct Walk { kind: u8, seed: u64 }
impl Track for Walk {
    fn one(&self, s: i64) -> One {
        let at = |t: f64| match self.kind { // 0 a step or two every 12 s, 1 walking, 2 trot and run up and down in speed
            0 => { let k = (t / 12.0).floor(); let u = t - 12.0 * k; let p = |k: f64| V(1.6 * k, 0.9 * wander(k * 0.77, self.seed), 0.0); mixv(p(k), p(k + 1.0), ease(u / 2.6)) }
            1 => V(1.25 * t + 0.5 * (0.5 * t).dsin(), 3.0 * (0.25 * t).dsin(), 0.0),
            _ => V(6.0 * t + 12.0 * (0.3 * t).dsin(), 14.0 * (0.21 * t).dsin(), 0.0) };
        let t = s as f64 / 30.0; let h = 1e-3; One { p: at(t), v: (at(t + h) - at(t - h)) * (0.5 / h), a: (at(t + h) + at(t - h) - at(t) * 2.0) * (1.0 / (h * h)) }
    }
    fn face(&self, s: i64) -> V { let k = (s as f64 / 360.0).floor(); let a = if self.kind > 0 { 0.0 } else { (0.9 * (wander((k + 1.0) * 0.77, self.seed) - wander(k * 0.77, self.seed))).datan2(1.6) }; V(a.dcos(), a.dsin(), 0.0) }
    fn mood(&self, s: i64) -> Order { Order { graze: if self.kind == 0 { smooth(3.0, 4.0, (s as f64 / 30.0).rem_euclid(12.0)) } else { 0.0 }, hurry: if self.kind == 2 { 1.0 } else { 0.0 }, ..Order::default() } }
}
struct Chased<'a>(&'a Run, usize);
impl Track for Chased<'_> { fn one(&self, s: i64) -> One { self.0.one(self.1, s.clamp(0, LONG)) } fn face(&self, _: i64) -> V { X } fn mood(&self, _: i64) -> Order { Order { hurry: 1.0, ..Order::default() } } }
fn main2() {
    let land = |x: f64, y: f64| 0.55 * (x * 0.30 + 0.4).dsin() * (y * 0.26).dcos() + 0.16 * (x * 0.9 + y * 0.6).dsin();
    let run = { let s = ends::Grazing { n: 16, seed: 71, a: O, b: V(130.0, 0.0, 0.0) }; Hunt { seed: 71, target: 3, caught: true, way: Way::Told, a: O, b: s.b }.solve(&s, 0) };
    for (name, kind) in [("grazing", 0u8), ("walking", 1), ("running", 2), ("chased, 16 of a herd", 9)] {
        let (mut p, mut z, mut up, mut n, mut slip, mut worst_step) = (vec![], vec![], 0, 0, 0.0f64, 0.0f64);
        for seed in 0..16u64 {
            let w = Walk { kind, seed: seed * 7 + 1 }; let c = Chased(&run, seed as usize); let tr: &dyn Track = if kind == 9 { &c } else { &w };
            let fresh = || Walker::new(deer(0.9, 55.0), seed, 9.81, 0.0, 0.0, 0.0, &land);
            let q = Poser::new(tr, seed, &fresh, &land);
            for k in 1..if kind == 9 { 14 } else { 6 } { let (a, b) = q.both(k); for (x, y) in a.feet.iter().zip(&b.feet) { let d = (x.p - y.p).len() * 1e3; n += 1; if x.down != y.down { up += 1; } if d > 5.0 && std::env::var("WHY").is_ok() { println!("{name} seed {seed} block {k} foot at {:.2},{:.2} air {:.2} and {:.2},{:.2} air {:.2}; speed {:.2}", x.p.0, x.p.1, x.air, y.p.0, y.p.1, y.air, tr.one(k * PIN + PIN).v.len()); } p.push(d); } z.push((a.trunk - b.trunk).len() * 1e3); }
            // and as seen: planted feet that slide, and jumps of any joint beyond its own smooth way, at 60 pictures a second
            let q = Poser::new(tr, seed, &fresh, &land); let mut was: Vec<Frame> = vec![];
            for i in 0..60 * 12 { let f = q.at(T::milli(4000).add_milli(i * 1000 / 60)); if let Some(o) = was.last() { for (x, y) in o.feet.iter().zip(&f.feet) { if x.down && y.down { slip = slip.max((x.p - y.p).len() * 1e3); } } } was.push(f); if was.len() > 3 { was.remove(0); } if was.len() == 3 { let c = (was[0].trunk + was[2].trunk - was[1].trunk * 2.0).len(); worst_step = worst_step.max(c * 1e3); } }
        }
        p.sort_by(|a, b| a.partial_cmp(b).unwrap()); z.sort_by(|a, b| a.partial_cmp(b).unwrap()); let q = |v: &Vec<f64>, x: f64| v[((v.len() - 1) as f64 * x) as usize];
        println!("{name:22} feet apart {:.3} / {:.1} / {:.1} mm (median, 95 %, worst), one up and the other down {:.1} %; trunk {:.3} / {:.2} mm; as shown a planted foot slides at most {slip:.2} mm a picture; hardest kink of the trunk {worst_step:.1} mm", q(&p, 0.5), q(&p, 0.95), q(&p, 1.0), 100.0 * up as f64 / n as f64, q(&z, 0.5), q(&z, 1.0));
    }
}
fn main() { let land = |x: f64, y: f64| 0.55 * (x * 0.30 + 0.4).dsin() * (y * 0.26).dcos() + 0.16 * (x * 0.9 + y * 0.6).dsin();
 let w = Walk { kind: 1, seed: 4 * 7 + 1 }; let fresh = || Walker::new(deer(0.9, 55.0), 4, 9.81, 0.0, 0.0, 0.0, &land); let q = Poser::new(&w, 4, &fresh, &land);
 for m in (130..470).step_by(10) { let (a, b, r) = q.pair(1, m); let s = |f: &Frame| f.feet.iter().map(|x| format!("{:.2}/{:.2}", x.p.0, x.air)).collect::<Vec<_>>().join(" "); println!("{m} ph {:.2} rate {:.2} yaw {:.2} v {:.2} | {} | {}", r.phase, r.rate, r.yaw, r.v, s(&a), s(&b)); } }
