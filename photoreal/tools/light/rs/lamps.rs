// Lamps at night: windows, lanterns, fires, living light. Each stands in the scene as a small round body with a true strength; every surface and every haze asks one of them, picked by what it would give there.
// Strengths are in the scene's own light times m2: light on a face square to it at distance d is i / d^2. With the sun above the air at 20, one unit of light is about 6.4 klx, so a lamp of F lumens all round has i = F / (4 pi 6400).
use crate::m::*;
#[derive(Clone, Copy, Debug)] pub struct Lamp { pub p: V, pub r: f32, pub i: V }
#[derive(Default)] pub struct Lamps { pub l: Vec<Lamp>, cell: f32, grid: std::collections::HashMap<(i32, i32, i32), Vec<u32>>, sum: Vec<f32> }
impl Lamps {
    pub fn new(l: Vec<Lamp>) -> Lamps { let cell = 24.0; let mut o = Lamps { cell, ..Default::default() }; let mut s = 0.0; for (k, q) in l.iter().enumerate() { let c = o.at(q.p); for a in -1..2 { for b in -1..2 { for d in -1..2 { o.grid.entry((c.0 + a, c.1 + b, c.2 + d)).or_default().push(k as u32); } } } s += q.i.lum(); o.sum.push(s); } o.l = l; o }
    /// `x y z r red green blue` for each.
    pub fn read(q: &[f32], gain: f32) -> Vec<Lamp> { q.chunks_exact(7).map(|c| Lamp { p: V(c[0], c[1], c[2]), r: c[3].max(1e-3), i: V(c[4], c[5], c[6]) * gain }).collect() }
    fn at(&self, p: V) -> (i32, i32, i32) { let g = |x: f32| (x / self.cell).floor() as i32; (g(p.0), g(p.1), g(p.2)) }
    pub fn any(&self) -> bool { !self.l.is_empty() }
    /// One lamp and the factor that makes it stand for all of them. Exact on the mean: up to 12 lamps are all weighed; of more, 8 are drawn (half from those near, half by strength) and weighed (resampled importance, Talbot 2005, PRIOR).
    pub fn pick(&self, p: V, r: &mut Rng, worth: impl Fn(&Lamp) -> f32) -> Option<(usize, f32)> {
        let n = self.l.len(); if n == 0 { return None; } let w = |k: usize| { let l = &self.l[k]; let q = l.p - p; worth(l).max(0.0) / (q.dot(q) + l.r * l.r) };
        let (mut s, mut best) = (0.0f32, None); if n <= 12 { for k in 0..n { let v = w(k); s += v; if v > 0.0 && r.u() * s < v { best = Some((k, v)); } } return best.map(|(k, v)| (k, s / v)); }
        let near = self.grid.get(&self.at(p)).map(|v| &v[..]).unwrap_or(&[]); let a = if near.is_empty() { 0.0 } else { 0.5 }; let tot = *self.sum.last().unwrap(); const M: usize = 8;
        for _ in 0..M { let k = if r.u() < a { near[((r.u() * near.len() as f32) as usize).min(near.len() - 1)] as usize } else { let u = r.u() * tot; self.sum.partition_point(|s| *s <= u).min(n - 1) }; let q = (1.0 - a) * self.l[k].i.lum() / tot + if a > 0.0 && near.binary_search(&(k as u32)).is_ok() { a / near.len() as f32 } else { 0.0 }; let v = w(k); let c = v / (q * M as f32); s += c; if c > 0.0 && r.u() * s < c { best = Some((k, v)); } }
        best.map(|(k, v)| (k, s / v))
    }
}
#[cfg(test)] mod tests { use super::*;
    /// What the picked lamps give on the mean is what all of them give.
    #[test] fn one_stands_for_all() { for n in [5usize, 300] { let mut r = Rng::new(1, 2); let l: Vec<Lamp> = (0..n).map(|_| Lamp { p: V(r.u() * 200.0 - 100.0, r.u() * 200.0 - 100.0, 3.0), r: 0.1, i: V::all(0.2 + r.u()) }).collect(); let q = Lamps::new(l); let p = V(4.0, -7.0, 0.0); let give = |l: &Lamp| { let d = l.p - p; l.i.lum() * d.2 / d.len() / (d.dot(d) + l.r * l.r) }; let all: f32 = q.l.iter().map(give).sum(); let m = 60000; let mut s = 0.0f64; for _ in 0..m { if let Some((k, w)) = q.pick(p, &mut r, |l| l.i.lum() * (l.p - p).2 / (l.p - p).len()) { s += (give(&q.l[k]) * w) as f64; } } let e = s as f32 / m as f32 / all; assert!((e - 1.0).abs() < 0.03, "{n}: {e}"); } }
}
