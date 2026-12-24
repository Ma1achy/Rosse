//! Experiment A: how fast does a group lose the memory of its start? Same company, same plan, started from the plan's plain pose 1 to 32 s before the join, against one started 64 s before.
use rosse_exact_minds::company::*;
use rosse_motion::{group::{Group, Rule}, m::*};

#[derive(Clone, Copy)]
struct Kind { name: &'static str, law: Law, flat: f64, len: f64 }
fn kinds() -> [Kind; 3] {
    [
        Kind { name: "herd", law: Law { gap: 2.6, speed: 1.2, fast: 9.0, pull: 1.0, with: 0.8, off: 1.6, whim: 0.5, lag: 0.20, ground: true }, flat: 0.0, len: 1.6 },
        Kind { name: "flock", law: Law { gap: 1.2, speed: 9.0, fast: 16.0, pull: 1.0, with: 0.8, off: 5.0, whim: 3.0, lag: 0.08, ground: false }, flat: 0.45, len: 0.35 },
        Kind { name: "shoal", law: Law { gap: 0.30, speed: 0.6, fast: 2.2, pull: 1.0, with: 0.8, off: 0.8, whim: 0.35, lag: 0.08, ground: false }, flat: 0.5, len: 0.2 },
    ]
}
struct Test { k: Kind, n: usize, seed: u64, scare: Option<f64>, rough: bool, places: bool }
impl Test {
    fn mid(&self, t: f64) -> (V, V) {
        let u = self.k.law.speed; let w = 0.21; let a = 0.45 * u / w;
        let ph = TAU * chance(self.seed, 7);
        (V(0.9 * u * t, a * (w * t + ph).dsin(), 0.0), V(0.9 * u, a * w * (w * t + ph).dcos(), 0.0))
    }
    fn slot(&self, i: usize, t: f64) -> V {
        let g = self.k.law.gap; let s = self.seed ^ (i as u64 * 977 + 5);
        let d = |q: u64| 0.45 * g * wander(t * 0.12, s ^ q);
        let n = self.n as f64; let x = i as f64 + 0.5;
        let a = TAU * frac(x * 0.6180339887498949);
        if self.k.law.ground { let r = 0.62 * g * n.sqrt() * (x / n).sqrt(); V(1.3 * r * a.dcos() + d(1), 0.8 * r * a.dsin() + d(2), 0.0) }
        else { let r = 0.62 * g * n.dcbrt() * (x / n).dcbrt() / self.k.flat.dcbrt(); let z = 2.0 * frac(x * 0.7548776662466927) - 1.0; let c = (1.0 - z * z).sqrt(); V(1.3 * r * c * a.dcos() + d(1), r * c * a.dsin() + d(2), self.k.flat * r * z + 0.4 * d(3)) }
    }
    fn plain(&self, i: usize, t: f64) -> Plain {
        let at = |t: f64| { let (p, v) = self.mid(t); let f = v.unit(); let s = V(-f.1, f.0, 0.0); let q = self.slot(i, t); p + f * q.0 + s * q.1 + Z * q.2 };
        let h = 1e-3; Plain { p: at(t), v: (at(t + h) - at(t - h)) * (0.5 / h), here: true }
    }
    fn threat(&self, t: f64) -> Vec<Threat> {
        let Some(ts) = self.scare else { return vec![] };
        if (t - ts).abs() > 4.0 { return vec![]; }
        let (p, v) = self.mid(ts); let a = v.1.datan2(v.0) + 1.1 + chance(self.seed, 3); let d = V(a.dcos(), a.dsin(), 0.0);
        let hv = d * (0.8 * self.k.law.fast); let (_, v) = (p, v);
        vec![Threat { p: p + (hv + v * 0.0) * (t - ts), v: hv, fear: 5.0 * self.k.law.gap }]
    }
    fn land(p: V) -> V { // push down the slope, m/s^2, of rough ground
        let h = |x: f64, y: f64| 0.55 * (x * 0.30 + 0.4).dsin() * (y * 0.26).dcos() + 0.16 * (x * 0.9 + y * 0.6).dsin() + 0.05 * (x * 2.3 - y * 1.9).dsin();
        let e = 0.05; V(h(p.0 - e, p.1) - h(p.0 + e, p.1), h(p.0, p.1 - e) - h(p.0, p.1 + e), 0.0) * (3.0 / (2.0 * e))
    }
    /// States at each step from -lead to `to` seconds; steps counted from the join.
    fn run(&self, lead: i64, to: i64) -> Vec<Vec<One>> {
        let from = -lead * 30; let mut out = vec![];
        let mut a: Vec<One> = (0..self.n).map(|i| { let q = self.plain(i, from as f64 / 30.0); One { p: q.p, v: q.v, a: O } }).collect(); let mut b = vec![];
        for n in from..=to * 30 {
            if n >= -30 { out.push(a.clone()); }
            let t = n as f64 / 30.0;
            let pl: Vec<Plain> = (0..self.n).map(|i| if self.places { self.plain(i, t + H) } else { let (p, v) = self.mid(t + H); Plain { p, v, here: true } }).collect();
            let whim = |i: usize| { let s = self.seed ^ (i as u64 * 7 + 1); V(wander(t * 0.5, s), wander(t * 0.5, s ^ 0x55), 0.5 * wander(t * 0.5, s ^ 0xAA)) };
            self.k.law.step(&a, &mut b, &|i| pl[i], &whim, &self.threat(t), &|p| if self.rough && self.k.law.ground { Test::land(p) } else { O });
            std::mem::swap(&mut a, &mut b);
        }
        out
    }
    /// The law as it stands in `group.rs`, bound for the plan's middle.
    fn old(&self, lead: i64, to: i64) -> Vec<Vec<One>> {
        let from = -lead * 30; let l = self.k.law; let mut out = vec![];
        let r = Rule { len: self.k.len, gap: l.gap / self.k.len, speed: l.speed, fast: l.fast, turn: 4.0, flat: self.k.flat.max(0.1), fear: 5.0 * l.gap };
        let mut g = Group::new(r, self.n, O, X, self.seed); g.tick = from;
        for i in 0..self.n { let q = self.plain(i, from as f64 / 30.0); let o = &mut g.m[i]; o.p = q.p; o.v = q.v; o.p0 = q.p; o.v0 = q.v; o.a = O; o.alarm = 0.0; }
        for n in from..=to * 30 {
            if n >= -30 { out.push(g.m.iter().map(|o| One { p: o.p, v: o.v, a: o.a }).collect()); }
            let t = n as f64 / 30.0; let (p, v) = self.mid(t); let rad = 0.6 * l.gap * (self.n as f64).sqrt() + l.gap;
            let th: Vec<(V, V)> = self.threat(t).iter().map(|h| (h.p, h.v)).collect();
            g.step(&|q| v + (p - q) * (l.speed / rad), &th, &|_| O);
        }
        out
    }
}
fn far(a: &[One], b: &[One]) -> (f64, f64, f64) {
    let n = a.len() as f64; let mut s = 0.0; let (mut m, mut v) = (0.0f64, 0.0f64);
    for (x, y) in a.iter().zip(b) { let d = (x.p - y.p).len(); s += d * d; m = m.max(d); v = v.max((x.v - y.v).len()); }
    ((s / n).sqrt(), m, v)
}
fn med(mut a: Vec<f64>) -> f64 { a.sort_by(|x, y| x.partial_cmp(y).unwrap()); a[a.len() / 2] }
fn main() {
    let leads = [1i64, 2, 4, 8, 16, 32]; let seeds = 24u64;
    let only = std::env::args().nth(1).unwrap_or_default();
    println!("median over {seeds} seeds of the rms gap at the join, and in brackets the worst member of any seed; metres");
    for k in kinds() {
        println!("\n## {}: gap {} m, {} m/s", k.name, k.law.gap, k.law.speed);
        for (label, pull, places, old) in [("group.rs as it stands", 0.0, false, true), ("no places, only the middle", 0.35, false, false), ("places, pull 0.5", 0.5, true, false), ("places, pull 1.0", 1.0, true, false), ("places, pull 1.4", 1.4, true, false), ("places, pull 2.0", 2.0, true, false)] {
            if !only.is_empty() && !label.contains(&only) { continue; }
            for (mood, scare) in [("calm", None), ("startled 6 s before", Some(-6.0)), ("startled 1 s before", Some(-1.0))] {
                for n in [2usize, 8, 24, 64] {
                    if n != 64 && n != 8 && scare.is_some() { continue; }
                    let mut row = format!("{label:27} {mood:20} n={n:2}"); let mut kk = k; kk.law.pull = pull;
                    let runs: Vec<Vec<Vec<Vec<One>>>> = (0..seeds).map(|s| { let t = Test { k: kk, n, seed: s * 31 + 5, scare, rough: true, places }; leads.iter().chain(&[64]).map(|l| if old { t.old(*l, 2) } else { t.run(*l, 2) }).collect() }).collect();
                    for (q, _) in leads.iter().enumerate() {
                        let at = |r: &Vec<Vec<Vec<One>>>| { let a = &r[q]; let b = &r[leads.len()]; let j = a.len() - 61; far(&a[j], &b[b.len() - 61]) };
                        let f: Vec<_> = runs.iter().map(at).collect();
                        row += &format!(" {:8.1e}({:7.1e})", med(f.iter().map(|x| x.0).collect()), f.iter().map(|x| x.1).fold(0.0, f64::max));
                    }
                    // liveliness: how far from its place, how unlike the plan its speed is, how alike neighbours' errands are
                    let (mut o, mut dv, mut c, mut cn, mut m) = (0.0, 0.0, 0.0, 0.0, 0.0);
                    for (s, r) in runs.iter().enumerate() { let t = Test { k: kk, n, seed: s as u64 * 31 + 5, scare, rough: true, places }; let r = &r[leads.len()]; for (q, st) in r.iter().enumerate().step_by(15) { let tm = q as f64 / 30.0 - 1.0; let pl: Vec<Plain> = (0..n).map(|i| t.plain(i, tm)).collect(); for i in 0..n { let e = st[i].v - pl[i].v; o += (st[i].p - pl[i].p).dot(st[i].p - pl[i].p); dv += e.dot(e); m += 1.0; for j in 0..i { if (st[i].p - st[j].p).len() < 1.6 * k.law.gap { let f = st[j].v - pl[j].v; c += e.dot(f) / (e.len() * f.len() + 1e-12); cn += 1.0; } } } } }
                    println!("{row} | off {:.2} dv {:.2} alike {:.2}", (o / m as f64).sqrt(), (dv / m as f64).sqrt(), c / f64::max(cn, 1.0));
                }
            }
        }
    }
}
