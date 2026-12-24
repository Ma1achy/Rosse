//! Experiment A, second half: the law as chosen, in blocks. How far apart are two blocks where they meet, with and without the longer run-up before a fright, and what is left of the liveliness?
use rosse_exact_minds::{block::*, company::*, places};
use rosse_motion::m::*;
use std::sync::Mutex;
#[derive(Clone)]
struct Test { open: Vec<V>, law: Law, flat: f64, n: usize, seed: u64, scare: Option<i64>, errands: f64 }
fn sec(s: i64) -> f64 { s as f64 / 30.0 }
impl Test {
    fn mid(&self, t: f64) -> (V, V) { let u = self.law.speed; let w = 0.21; let a = 0.45 * u / w; let ph = TAU * chance(self.seed, 7); (V(0.9 * u * t, a * (w * t + ph).dsin(), 0.0), V(0.9 * u, a * w * (w * t + ph).dcos(), 0.0)) }
    fn slot(&self, i: usize, t: f64) -> V {
        let g = self.law.gap; let s = self.seed ^ (i as u64 * 977 + 5);
        let q = if self.law.ground { places::on_ground(i, g) } else { self.open[i] };
        let e = places::errand(q, g, t, self.seed) * (self.errands * g); let own = |d: u64| 0.25 * g * wander(t * 0.12, s ^ d);
        q + V(e.0 + own(1), e.1 + own(2), if self.law.ground { 0.0 } else { e.2 + 0.4 * own(3) })
    }
}
impl Script for Test {
    fn count(&self) -> usize { self.n }
    fn law(&self) -> Law { self.law }
    fn plain(&self, i: usize, step: i64) -> Plain { let at = |t: f64| { let (p, v) = self.mid(t); let f = v.unit(); let s = V(-f.1, f.0, 0.0); let q = self.slot(i, t); p + f * q.0 + s * q.1 + Z * q.2 }; let (t, h) = (sec(step), 1e-3); Plain { p: at(t), v: (at(t + h) - at(t - h)) * (0.5 / h), here: true } }
    fn whim(&self, i: usize, step: i64) -> V { let t = sec(step); let s = self.seed ^ (i as u64 * 7 + 1); V(wander(t * 0.5, s), wander(t * 0.5, s ^ 0x55), 0.5 * wander(t * 0.5, s ^ 0xAA)) }
    fn threats(&self, step: i64) -> Vec<Threat> { let Some(s) = self.scare else { return vec![] }; if (step - s).abs() > 90 { return vec![]; } let (p, v) = self.mid(sec(s)); let a = v.1.datan2(v.0) + 1.1 + chance(self.seed, 3); let hv = V(a.dcos(), a.dsin(), 0.0) * (0.8 * self.law.fast); vec![Threat { p: p + hv * sec(step - s), v: hv, fear: 5.0 * self.law.gap * smooth(90.0, 60.0, (step - s).abs() as f64) }] }
    fn frights(&self, from: i64, to: i64) -> Vec<(i64, i64)> { self.scare.iter().map(|s| (s - 90, s + 90)).filter(|(b, e)| *e >= from && *b <= to).collect() }
    fn slope(&self, p: V) -> V { if !self.law.ground { return O; } let h = |x: f64, y: f64| 0.55 * (x * 0.30 + 0.4).dsin() * (y * 0.26).dcos() + 0.16 * (x * 0.9 + y * 0.6).dsin() + 0.05 * (x * 2.3 - y * 1.9).dsin(); let e = 0.05; V(h(p.0 - e, p.1) - h(p.0 + e, p.1), h(p.0, p.1 - e) - h(p.0, p.1 + e), 0.0) * (3.0 / (2.0 * e)) }
}
fn quant(a: &mut Vec<f64>, q: f64) -> f64 { a.sort_by(|x, y| x.partial_cmp(y).unwrap()); a[((a.len() - 1) as f64 * q) as usize] }
fn main() {
    let base = [("herd", Law { gap: 2.6, speed: 1.2, fast: 9.0, pull: 1.4, with: 0.8, off: 1.6, whim: 0.5, lag: 0.20, ground: true }, 0.0), ("flock", Law { gap: 1.2, speed: 9.0, fast: 16.0, pull: 1.4, with: 0.8, off: 5.0, whim: 3.0, lag: 0.08, ground: false }, 0.45), ("shoal", Law { gap: 0.30, speed: 0.6, fast: 2.2, pull: 1.4, with: 0.8, off: 0.8, whim: 0.35, lag: 0.08, ground: false }, 0.5)];
    let mut jobs = vec![];
    for (name, law, flat) in base { for pull in [1.4, 1.8] { for errands in [0.0, 0.9] { for scare in [false, true] { for longer in [false, true] { if longer != scare { continue; } if (errands == 0.0) || (pull != 1.8 && scare) { continue; } for n in [2usize, 8, 24, 64] { jobs.push((name, Law { pull, ..law }, flat, errands, scare, longer, n)); } } } } } }
    println!("gap between two blocks at the join over 40 seeds (frights at every second from 12 s before to 2 s after), mm: median / 99 % / worst member; then the worst added speed of the blend, mm/s; then liveliness against a stiff formation");
    let out = Mutex::new(vec![]); let next = std::sync::atomic::AtomicUsize::new(0);
    std::thread::scope(|s| for _ in 0..4 { s.spawn(|| loop {
        let j = next.fetch_add(1, std::sync::atomic::Ordering::Relaxed); if j >= jobs.len() { break; }
        let (name, law, flat, errands, scare, longer, n) = jobs[j];
        let mut g = vec![]; let mut dv = 0.0f64; let (mut off, mut spd, mut c, mut cn, mut m) = (0.0, 0.0, 0.0, 0.0, 0.0);
        for seed in 0..40u64 {
            let t = Test { open: places::in_the_open(n, 1.15 * law.gap, f64::max(flat, 0.1)), law, flat, n, seed: seed * 31 + 5, scare: scare.then_some(240 - 360 + (seed as i64 % 15) * 30), errands };
            let mk = |k: i64| if longer || !scare { Block::new(&t, k) } else { Block::from(&t, k, (k - 1) * BLOCK) };
            let (a, b) = (mk(0), mk(1));
            // the blend's weight is a half in the middle of the join
            for i in 0..n { for st in [210, 225, 240] { let (x, y) = (a.one(i, st), b.one(i, st)); let e = (x.p - y.p).len(); if st == 225 { g.push(e * 1e3); } dv = dv.max(e * 1.875 + (x.v - y.v).len() * 0.5); } }
            let rigid = |i: usize, st: i64| { let mut r = t.clone(); r.errands = 0.0; let q = r.plain(i, st); q };
            for st in (0..240).step_by(20) { let st = st as i64; let e: Vec<(V, V)> = (0..n).map(|i| { let (o, r) = (a.one(i, st), rigid(i, st)); (o.p - r.p, o.v - r.v) }).collect(); for i in 0..n { off += e[i].0.dot(e[i].0); spd += e[i].1.dot(e[i].1); m += 1.0; for j in 0..i { if (a.one(i, st).p - a.one(j, st).p).len() < 1.6 * law.gap { c += e[i].1.dot(e[j].1) / (e[i].1.len() * e[j].1.len() + 1e-12); cn += 1.0; } } } }
        }
        let r = format!("{name:5} pull {:.1} errands {errands:.1} {:9} {:14} n={n:2} | {:8.3} {:8.2} {:8.1} | {:7.1} | off {:.2} gaps, speed {:.2} of usual, alike {:.2}", law.pull, if scare { "startled" } else { "calm" }, if longer { "longer run-up" } else { "8 s" }, quant(&mut g, 0.5), quant(&mut g, 0.99), quant(&mut g, 1.0), dv * 1e3, (off / m as f64).sqrt() / law.gap, (spd / m as f64).sqrt() / law.speed, c / f64::max(cn, 1.0));
        out.lock().unwrap().push((j, r));
    }); });
    let mut o = out.into_inner().unwrap(); o.sort(); for (_, r) in o { println!("{r}"); }
}
