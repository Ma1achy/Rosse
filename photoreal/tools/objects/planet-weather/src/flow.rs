//! Where water stands and runs on a patch of real ground: hollows filled (wet.rs), threads down the slopes, soaking by soil, the damp and the silt they leave.
use crate::{air::rows, wet::Hollows}; use ground_close::m::*;
/// A soil: saturated conductivity mm/h and wetting-front suction mm (Rawls and others 1993 as reprinted by the Texas transport department's drainage manual: SEARCH), spare pore share, height water climbs m (PRIOR), silt.
#[derive(Clone, Copy)] pub struct Soil { pub ks: f64, pub suck: f64, pub room: f64, pub climb: f32, pub silt: f32 }
pub const SAND: Soil = Soil { ks: 236.0, suck: 50.0, room: 0.35, climb: 0.03, silt: 0.05 };
pub const LOAM: Soil = Soil { ks: 13.0, suck: 89.0, room: 0.25, climb: 0.10, silt: 0.6 };
/// Trodden or sun-baked loam: a tenth of the open soil's (PRIOR).
pub const TRACK: Soil = Soil { ks: 1.3, suck: 110.0, room: 0.12, climb: 0.10, silt: 1.0 };
pub const CLAY: Soil = Soil { ks: 0.5, suck: 316.0, room: 0.15, climb: 0.16, silt: 1.0 };
pub const PEAT: Soil = Soil { ks: 2.0, suck: 60.0, room: 0.08, climb: 0.12, silt: 0.25 };
pub const ROCK: Soil = Soil { ks: 0.2, suck: 10.0, room: 0.02, climb: 0.01, silt: 0.05 };
impl Soil {
    /// Green and Ampt 1911: after `h` hours of rain `r` mm/h, how much has soaked in and how much runs, mm. Steps of a minute.
    pub fn soak(&self, r: f64, h: f64) -> (f64, f64) { let (mut f, mut run) = (0.0f64, 0.0); let n = (h * 60.0).ceil().max(1.0) as usize; let dt = h / n as f64; for _ in 0..n { let cap = if f > 0.0 { self.ks * (1.0 + self.suck * self.room / f) } else { f64::INFINITY }; let i = r.min(cap); f += i * dt; run += (r - i) * dt; } (f, run) }
    /// Water left standing after the rain, as depth over the ground: pools leak at a fiftieth of the open rate once their floor is sealed by silt (PRIOR), and evaporate.
    pub fn left(&self, run: f64, h: f64, dry: f64) -> f64 { (run - h * (0.02 * self.ks + dry) * 0.25).max(0.0) }
}
pub struct Flow { pub n: usize, pub cell: f32, pub at: (f32, f32), pub h: Vec<f32>, /** water surface, or far below */ pub level: Vec<f32>, /** height over the nearest water, m (big: none near) */ pub over: Vec<f32>, /** once under water */ pub mark: Vec<f32>, /** -1 on crests .. 1 in hollows */ pub hollow: Vec<f32>, /** m2 of ground that drains through */ pub area: Vec<f32>, pub way: Vec<[f32; 2]>, pub climb: f32, pub wet_share: f32 }
const DRY: f32 = -1e6;
impl Flow {
    /// `run`: standing water now, m over the ground; `peak`: the most there was; `rate`: m/s that runs off now.
    pub fn new(h: Vec<f32>, n: usize, cell: f32, at: (f32, f32), soil: &Soil, run: f32, peak: f32, rate: f32) -> Flow {
        let tree = Hollows::new(&h, n); let full = tree.fill(if run > 0.0 { run } else { 1e-9 }); let mark: Vec<f32> = if peak > run { tree.fill(peak).iter().zip(&h).map(|(l, z)| if l.is_nan() { 0.0 } else { (l - z).max(1e-4) }).collect() } else { full.iter().map(|l| if l.is_nan() { 0.0 } else { 1e-4 }).collect() };
        let mut level: Vec<f32> = full.iter().map(|l| if l.is_nan() || run <= 0.0 { DRY } else { *l }).collect();
        // drainage over the brim-full ground: every cell hands its water to the lowest neighbour, highest first
        let brim = tree.fill(10.0); let top: Vec<f32> = brim.iter().zip(&h).map(|(l, z)| if l.is_nan() { *z } else { *l }).collect(); let mut order: Vec<u32> = (0..(n * n) as u32).collect(); order.sort_unstable_by(|a, b| top[*b as usize].total_cmp(&top[*a as usize])); let mut area = vec![cell * cell; n * n]; let mut way = vec![[0f32; 2]; n * n]; let mut slope = vec![0f32; n * n];
        for &c in &order { let c = c as usize; let (x, y) = (c % n, c / n); if x == 0 || y == 0 || x + 1 == n || y + 1 == n { continue; } let (mut b, mut to, mut dir) = (0f32, c, [0f32; 2]); for (dx, dy) in [(-1i32, 0i32), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1)] { let q = (y as i32 + dy) as usize * n + (x as i32 + dx) as usize; let l = ((dx * dx + dy * dy) as f32).sqrt(); let s = (top[c] - top[q]) / (l * cell); if s > b { b = s; to = q; dir = [dx as f32 / l, dy as f32 / l]; } } if to != c { area[to] += area[c]; way[c] = dir; slope[c] = b; } }
        // threads: depth and width of a small stream by Manning's law, n = .05 for rough beds (PRIOR)
        if rate > 0.0 { for c in 0..n * n { let q = area[c] * rate; if q < 1.2e-6 * (cell / 0.01).max(1.0).powi(2) || slope[c] <= 1e-4 { continue; } let wide = (3.2 * q.powf(0.42)).max(0.012); let deep = (q / wide * 0.05 / slope[c].sqrt()).powf(0.6).min(0.35 * wide); let l = h[c] + deep; let r = (0.5 * wide / cell).ceil().min(12.0) as i64; let (x, y) = ((c % n) as i64, (c / n) as i64); for j in -r..=r { for i in -r..=r { let (a, b) = (x + i, y + j); if a < 0 || b < 0 || a >= n as i64 || b >= n as i64 || (i * i + j * j) as f32 * cell * cell > 0.3 * wide * wide { continue; } let k = b as usize * n + a as usize; if h[k] < l && level[k] < l { level[k] = l; } } } } }
        // the nearest water's height is carried outward over the dry ground, with the way to it
        let mut near = level.clone(); let mut far: Vec<f32> = level.iter().zip(&h).map(|(l, z)| if l > z { 0.0 } else { 1e6 }).collect(); for pass in 0..2 { for q in 0..n * n { let c = if pass == 0 { q } else { n * n - 1 - q }; let (x, y) = (c % n, c / n); for (dx, dy) in [(-1i64, 0i64), (0, -1), (-1, -1), (1, -1)] { let (dx, dy) = if pass == 0 { (dx, dy) } else { (-dx, -dy) }; let (a, b) = (x as i64 + dx, y as i64 + dy); if a < 0 || b < 0 || a >= n as i64 || b >= n as i64 { continue; } let k = b as usize * n + a as usize; let w = far[k] + cell * ((dx * dx + dy * dy) as f32).sqrt(); if w < far[c] { far[c] = w; near[c] = near[k]; } } } }
        let over: Vec<f32> = (0..n * n).map(|c| if near[c] < -1e5 { 9.0 } else { (h[c] - near[c]).max(0.0) + 0.25 * far[c].min(30.0) }).collect(); let wet_share = far.iter().filter(|x| **x == 0.0).count() as f32 / (n * n) as f32;
        for c in 0..n * n { if far[c] > 0.0 { level[c] = if far[c] < 3.5 * cell { near[c].min(h[c] - 2e-4) } else { h[c] - 0.03 }; } }
        // small shelter: height against the mean of the ground round it, at two sizes
        let mut hollow = vec![0f32; n * n]; for (r, w) in [((0.06 / cell).max(2.0) as i64, 0.5f32), ((0.4 / cell).max(4.0) as i64, 0.5)] { let b = blur(&h, n, r); let dev = { let mut s = 0.0f64; for i in 0..n * n { s += ((b[i] - h[i]) as f64).powi(2); } (s / (n * n) as f64).sqrt() as f32 }.max(1e-6); for i in 0..n * n { hollow[i] += w * ((b[i] - h[i]) / (1.5 * dev)).max(-1.0).min(1.0); } }
        Flow { n, cell, at, h, level, over, mark, hollow, area, way, climb: soil.climb, wet_share }
    }
    #[inline] pub fn get(&self, f: &[f32], x: f32, y: f32) -> Option<f32> { let m = 0.5 * self.n as f32; let (u, v) = ((x - self.at.0) / self.cell + m - 0.5, (y - self.at.1) / self.cell + m - 0.5); if u < 0.0 || v < 0.0 || u >= self.n as f32 - 1.0 || v >= self.n as f32 - 1.0 { return None; } let (i, j) = (u as usize, v as usize); let (a, b) = (u - i as f32, v - j as f32); let o = j * self.n + i; Some((f[o] * (1.0 - a) + f[o + 1] * a) * (1.0 - b) + (f[o + self.n] * (1.0 - a) + f[o + self.n + 1] * a) * b) }
    /// 0 at the middle of the patch, 1 at its rim: the far patch takes over there.
    pub fn rim(&self, x: f32, y: f32) -> f32 { let m = 0.5 * self.n as f32 * self.cell; ((x - self.at.0).abs().max((y - self.at.1).abs()) / m).min(1.0) }
}
pub fn blur(h: &[f32], n: usize, r: i64) -> Vec<f32> { let one = |src: &[f32]| -> Vec<f32> { rows(n, n, |j, o: &mut [f32]| { let q = &src[j * n..(j + 1) * n]; let at = |i: i64| q[i.max(0).min(n as i64 - 1) as usize]; let mut s = 0.0f64; for i in -r..=r { s += at(i) as f64; } for i in 0..n { o[i] = (s / (2 * r + 1) as f64) as f32; s += (at(i as i64 + r + 1) - at(i as i64 - r)) as f64; } }) }; let flip = |a: &[f32]| -> Vec<f32> { rows(n, n, |j, o: &mut [f32]| for i in 0..n { o[i] = a[i * n + j]; }) }; let mut a = h.to_vec(); for _ in 0..2 { a = flip(&one(&flip(&one(&a)))); } a }
