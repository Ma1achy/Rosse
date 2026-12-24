//! Experiment B: ways of making a chase end as the plan says. Numbers here; pictures and clips in `film`.
use rosse_exact_minds::{block::*, chase::*, company::*, places};
use rosse_motion::m::*;
pub struct Grazing { pub n: usize, pub seed: u64, pub a: V, pub b: V }
impl Script for Grazing {
    fn count(&self) -> usize { self.n }
    fn law(&self) -> Law { Law { gap: 2.8, speed: 1.2, fast: 12.0, pull: 1.8, with: 0.8, off: 1.6, whim: 0.4, lag: 0.2, ground: true } }
    fn plain(&self, i: usize, step: i64) -> Plain { let q = places::on_ground(i, 3.0); let own = V(wander(step as f64 / 400.0, self.seed ^ i as u64), wander(step as f64 / 400.0, self.seed ^ i as u64 ^ 99), 0.0) * 0.6; Plain { p: q + own + if step < CALM + 300 { self.a } else { self.b }, v: O, here: true } }
    fn whim(&self, i: usize, step: i64) -> V { V(wander(step as f64 / 60.0, self.seed ^ i as u64 ^ 7), wander(step as f64 / 60.0, self.seed ^ i as u64 ^ 8), 0.0) }
    fn threats(&self, _: i64) -> Vec<Threat> { vec![] }
    fn frights(&self, _: i64, _: i64) -> Vec<(i64, i64)> { vec![] }
    fn slope(&self, _: V) -> V { O }
}
fn main() {
    let total = 160u64;
    let one = |seed: u64, way: u8, caught: bool| {
        let dir = TAU * chance(seed, 1); let b = V(dir.dcos(), dir.dsin(), 0.0) * 130.0;
        let s = Grazing { n: 16, seed, a: O, b }; let target = (hash(seed, 2) % 16) as usize;
        // where a plan that knows nothing of the chase might put its end: 70 to 130 m off, about towards the gathering place, 6 to 13 s after the burst
        let e = turn(b.unit(), Z, 0.9 * (chance(seed, 3) - 0.5)) * (70.0 + 60.0 * chance(seed, 4)); let te = 6.0 + 4.0 + 6.0 * chance(seed, 5);
        let way = match way { 0 => Way::Free, 1 => Way::Field(e, te), 2 => Way::Nearest(e, te), _ => Way::Told };
        let h = Hunt { seed, target, caught, way, a: O, b }; let r = h.solve(&s, 0); (h, r, e, te)
    };
    for (w, name) in ["free", "field", "nearest", "told"].iter().enumerate() { for caught in [true, false] {
        if w == 0 && !caught { continue; }
        let t0 = std::time::Instant::now();
        let rs: Vec<_> = std::thread::scope(|s| { let hs: Vec<_> = (0..4u64).map(|q| { let one = &one; s.spawn(move || (0..total).filter(|x| x % 4 == q).map(|x| one(x * 17 + 3, w as u8, caught)).collect::<Vec<_>>()) }).collect(); hs.into_iter().flat_map(|h| h.join().unwrap()).collect() });
        let ms = t0.elapsed().as_secs_f64() * 4e3 / total as f64;
        let right = rs.iter().filter(|(_, r, ..)| r.right).count();
        let q = |f: &dyn Fn(&(Hunt, Run, V, f64)) -> f64, p: f64| { let mut v: Vec<f64> = rs.iter().map(f).collect(); v.sort_by(|a, b| a.partial_cmp(b).unwrap()); v[((v.len() - 1) as f64 * p) as usize] };
        let top_side = |x: &(Hunt, Run, V, f64)| { let r = &x.1; let i = x.0.target; let mut m = 0.0f64; for st in r.burst..r.over { let (a, b) = (r.one(i, st), r.one(i, st + 1)); let acc = (b.v - a.v) * 30.0; if a.v.len() > 2.0 { m = m.max(acc.off(a.v.unit()).len()); } } m };
        let miss = |x: &(Hunt, Run, V, f64)| (x.1.one(x.0.target, x.1.over).p - x.2).flat().len();
        let late = |x: &(Hunt, Run, V, f64)| ((x.1.over - CALM) as f64 * H - x.3).abs();
        let meet = |x: &(Hunt, Run, V, f64)| (x.1.one(x.0.target, x.1.over).p - x.1.one(x.1.n, x.1.over).p).len();
        let long = |x: &(Hunt, Run, V, f64)| (x.1.over - x.1.burst) as f64 * H;
        let home = |x: &(Hunt, Run, V, f64)| { let s = Grazing { n: 16, seed: x.0.seed, a: x.0.a, b: x.0.b }; (0..16).filter(|i| x.1.catch.is_none() || *i != x.0.target).map(|i| (x.1.one(i, LONG).p - s.plain(i, LONG).p).len()).fold(0.0, f64::max) };
        println!("{name:8} plan: {:7} right {right:3}/{total} | chase {:4.1} s ({:.1}..{:.1}) | place missed by {:5.1} / {:5.1} m, moment by {:4.1} / {:4.1} s | hunter to prey at the end {:5.2} m (99 %: {:.1}) | hardest turn {:4.1} / {:4.1} m/s2 | herd off its places at the end {:.2} / {:.2} m | {:.0} tries (95 %: {:.0}), {ms:.1} ms each", if w == 0 { "none" } else if caught { "caught" } else { "escapes" }, q(&long, 0.5), q(&long, 0.05), q(&long, 0.95), q(&miss, 0.5), q(&miss, 0.95), q(&late, 0.5), q(&late, 0.95), q(&meet, 0.5), q(&meet, 0.99), q(&top_side, 0.5), q(&top_side, 0.99), q(&home, 0.5), q(&home, 1.0), q(&|x| x.1.tried as f64, 0.5), q(&|x| x.1.tried as f64, 0.95));
    } }
}
