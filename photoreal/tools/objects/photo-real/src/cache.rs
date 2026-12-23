// Shared part: light kept in the world. Each cell of space, for one of six facings, holds the mean light that reaches it after at least one bounce or from the sky.
// A first pass fills it with whole paths; the picture then reads it at the second meeting only, so what the eye sees directly is always traced.
use crate::{m::*, noise::*};
use std::sync::atomic::{AtomicU32, AtomicU64, Ordering::Relaxed};
const N: usize = 1 << 23; const ONE: f32 = 65536.0;
pub struct Cache { key: Vec<AtomicU32>, n: Vec<AtomicU32>, sum: Vec<[AtomicU64; 3]>, /** cell width at the eye and its growth with distance */ pub cell: f32, pub grow: f32, pub eye: V, /** light is counted in shares of this */ pub unit: f32 }
impl Cache {
    pub fn new(eye: V, cell: f32, grow: f32, unit: f32) -> Cache { Cache { key: (0..N).map(|_| AtomicU32::new(0)).collect(), n: (0..N).map(|_| AtomicU32::new(0)).collect(), sum: (0..N).map(|_| [AtomicU64::new(0), AtomicU64::new(0), AtomicU64::new(0)]).collect(), cell, grow, eye, unit } }
    /// lay 0: light from all but the sun, in the finest cells. lay k: sunlight alone, in cells of 4^k times the least width.
    fn name(&self, p: V, n: V, lay: u32) -> (usize, u32) { let r = (p - self.eye).len(); let l = if lay > 0 { 2.0 * lay as f32 } else { ((self.cell + self.grow * r) / self.cell).log2().ceil() }; let w = self.cell * l.exp2(); let (a, b, c) = (n.0.abs(), n.1.abs(), n.2.abs()); let f = if c >= a && c >= b { (n.2 > 0.0) as u32 } else if a > b { 2 + (n.0 > 0.0) as u32 } else { 4 + (n.1 > 0.0) as u32 }; let q = p * (1.0 / w); let (i, j, k) = (q.0.floor() as i32, q.1.floor() as i32, q.2.floor() as i32); let h = hash(i, j, k, f * 31 + l as u32 * 7 + 5 + lay * 1013); (h as usize & (N - 1), hash(i, k, j, f * 17 + l as u32 * 3 + 900 + lay * 2027) | 1) }
    fn find(&self, p: V, n: V, lay: u32, make: bool) -> Option<usize> { let (mut i, k) = self.name(p, n, lay); for _ in 0..12 { let q = self.key[i].load(Relaxed); if q == k { return Some(i); } if q == 0 { if !make { return None; } match self.key[i].compare_exchange(0, k, Relaxed, Relaxed) { Ok(_) => return Some(i), Err(v) if v == k => return Some(i), _ => {} } } i = (i + 1) & (N - 1); } None }
    /// Adds one sample of light arriving at p from the open side of n. Whole numbers, so the order of threads changes nothing.
    pub fn add(&self, p: V, n: V, lay: u32, l: V) { if !(l.0.is_finite() && l.1.is_finite() && l.2.is_finite()) { return; } if let Some(i) = self.find(p, n, lay, true) { let q = |x: f32| (x.max(0.0) / self.unit).min(1000.0) * ONE; self.sum[i][0].fetch_add(q(l.0) as u64, Relaxed); self.sum[i][1].fetch_add(q(l.1) as u64, Relaxed); self.sum[i][2].fetch_add(q(l.2) as u64, Relaxed); self.n[i].fetch_add(1, Relaxed); } }
    /// Mean light there, if enough paths have been.
    pub fn get(&self, p: V, n: V, lay: u32, least: u32) -> Option<V> { let i = self.find(p, n, lay, false)?; let k = self.n[i].load(Relaxed); if k < least { return None; } let g = |c: usize| self.sum[i][c].load(Relaxed) as f32 / ONE / k as f32 * self.unit; Some(V(g(0), g(1), g(2))) }
    /// Sunlight on a patch as wide as a ray that came `t` far stands for (a sixth of its length); none if the patch would be smaller than the cells.
    pub fn sun(&self, p: V, n: V, t: f32) -> Option<V> { let w = t * 0.16 / self.cell; if w < 2.0 { return None; } let k = (w.log2() * 0.5).round().max(1.0).min(4.0) as u32; self.get(p, n, k, 10).or_else(|| if k < 4 { self.get(p, n, k + 1, 10) } else { None }) }
    pub fn used(&self) -> usize { self.key.iter().filter(|k| k.load(Relaxed) != 0).count() }
}
