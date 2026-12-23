//! Stand-in ground for judging air: mountains worn by rivers beside a sea. `planet-land` owns real land.
use crate::air::{par, Out};
pub fn hash(mut x: u64) -> f32 { x = x.wrapping_mul(0x9E3779B97F4A7C15); x ^= x >> 32; x = x.wrapping_mul(0xD6E8FEB86659FD93); x ^= x >> 32; x = x.wrapping_mul(0xD6E8FEB86659FD93); (x >> 40) as f32 / 16777216. }
fn h3(x: i64, y: i64, z: i64, s: u64) -> f32 { hash((x as u64).wrapping_mul(73856093) ^ (y as u64).wrapping_mul(0x4F9939F51) ^ (z as u64).wrapping_mul(0x1657D5B37) ^ s.wrapping_mul(0x9E3779B185)) }
/// Value noise, smooth to second order, in -1..1.
pub fn noise(p: [f64; 3], s: u64) -> f32 { let i = [p[0].floor(), p[1].floor(), p[2].floor()]; let f = |a: f64| { let a = a as f32; a * a * a * (a * (a * 6. - 15.) + 10.) }; let (u, v, w) = (f(p[0] - i[0]), f(p[1] - i[1]), f(p[2] - i[2])); let (x, y, z) = (i[0] as i64, i[1] as i64, i[2] as i64); let l = |a: f32, b: f32, t: f32| a + (b - a) * t; let g = |dx, dy, dz| h3(x + dx, y + dy, z + dz, s); 2. * l(l(l(g(0, 0, 0), g(1, 0, 0), u), l(g(0, 1, 0), g(1, 1, 0), u), v), l(l(g(0, 0, 1), g(1, 0, 1), u), l(g(0, 1, 1), g(1, 1, 1), u), v), w) - 1. }
pub fn fbm(p: [f64; 3], oct: f32, s: u64) -> f32 { let mut a = 0.; let mut k = 0.5; let mut q = p; let mut o = oct; let mut i = 0; while o > 0. { a += k * o.min(1.) * noise(q, s + i); k *= 0.5; o -= 1.; i += 1; let (x, y) = (q[0] * 1.6 - q[1] * 1.2, q[0] * 1.2 + q[1] * 1.6); q = [x + 17.3, y + 5.1, q[2] * 2.03 + 3.7] } a }

pub struct Land { pub n: usize, pub cell: f64, pub h: Vec<f32>, pub flow: Vec<f32>, pub sea: bool, pub shade: Option<(Vec<f32>, Vec<f32>)>, pub max: f32, pub rough: f32 }
impl Land {
    pub fn new(sea: bool, height: f32, seed: u64, dir: &str) -> Land {
        let (n, cell) = (1024usize, 80f64); let path = format!("{dir}/land4-{}-{}-{}.bin", sea as u8, height, seed); let size = n * n;
        let (h, flow) = if let Ok(b) = std::fs::read(&path) { let f: Vec<f32> = b.chunks(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect(); (f[..size].to_vec(), f[size..].to_vec()) } else { let (h, a) = erode(n, cell, sea, height, seed); let mut b: Vec<u8> = vec![]; for v in h.iter().chain(&a) { b.extend(v.to_le_bytes()) } std::fs::write(&path, b).unwrap(); (h, a) };
        let max = h.iter().cloned().fold(0., f32::max) + 60.; Land { n, cell, h, flow, sea, shade: None, max, rough: 1. }
    }
    pub fn span(&self) -> f64 { self.n as f64 * self.cell }
    #[inline] fn uv(&self, x: f64, y: f64) -> Option<(usize, usize, f32, f32)> { let l = self.span(); let (mut u, mut v) = (x + l * 0.5, y + l * 0.5); if self.sea { if u < 0. || v < 0. || u >= l || v >= l { return None } } else { u = u.rem_euclid(2. * l); if u >= l { u = 2. * l - u } v = v.rem_euclid(2. * l); if v >= l { v = 2. * l - v } } let (u, v) = (u / self.cell, v / self.cell); let (i, j) = ((u as usize).min(self.n - 2), (v as usize).min(self.n - 2)); Some((i, j, (u - i as f64) as f32, (v - j as f64) as f32)) }
    fn read(&self, m: &[f32], x: f64, y: f64) -> Option<f32> { let (i, j, u, v) = self.uv(x, y)?; let k = j * self.n + i; let (a, b) = (m[k] + (m[k + 1] - m[k]) * u, m[k + self.n] + (m[k + self.n + 1] - m[k + self.n]) * u); Some(a + (b - a) * v) }
    /// Smooth cubic read, so 80 m cells do not show as facets.
    pub fn base(&self, x: f64, y: f64) -> f32 { let (i, j, u, v) = match self.uv(x, y) { Some(a) => a, None => return -60. }; let w = |t: f32| [(1. - t).powi(3) / 6., (3. * t * t * t - 6. * t * t + 4.) / 6., (-3. * t * t * t + 3. * t * t + 3. * t + 1.) / 6., t * t * t / 6.]; let (a, b) = (w(u), w(v)); let mut o = 0.; for q in 0..4 { let y = (j + q).saturating_sub(1).min(self.n - 1); for p in 0..4 { let x = (i + p).saturating_sub(1).min(self.n - 1); o += a[p] * b[q] * self.h[y * self.n + x] } } o }
    /// Height with detail down to `foot` metres.
    pub fn height(&self, x: f64, y: f64, foot: f64) -> f32 { let b = self.base(x, y); if b < -20. { return b } let oct = ((220. / foot).log2() as f32).clamp(0., 8.); if oct <= 0. { return b } let k = (0.10 + b.max(0.) / 1500.).min(1.) * self.rough; let r = fbm([x / 220., y / 220., 0.], oct, 77); let g = 1. - 2. * fbm([x / 700. + 9., y / 700., 3.], (oct + 1.5).min(6.), 78).abs(); b + k * (34. * r + 38. * (g - 0.6)) }
    pub fn stream(&self, x: f64, y: f64) -> f32 { self.read(&self.flow, x, y).unwrap_or(0.) }
    /// Height of the shadow's top over every cell, for the star's lower and upper edge: one read per air sample afterwards.
    pub fn shadows(&mut self, el: f64, az: f64, rho: f64) {
        let n = self.n; let one = |e: f64| -> Vec<f32> { let (dx, dy) = (az.cos(), az.sin()); let k = dx.abs().max(dy.abs()); let (sx, sy) = (dx / k, dy / k); let drop = (e.tan() * self.cell / k) as f32; let mut s = self.h.clone(); let row = dy.abs() > dx.abs(); let fwd = if row { sy > 0. } else { sx > 0. };
            for a in 1..n { let a = if fwd { n - 1 - a } else { a }; let p = if fwd { a + 1 } else { a - 1 }; for b in 0..n { let q = (b as f64 + if row { sx } else { sy }).clamp(0., (n - 1) as f64); let i = (q as usize).min(n - 2); let f = (q - i as f64) as f32; let g = |i: usize| if row { s[p * n + i] } else { s[i * n + p] }; let v = g(i) + (g(i + 1) - g(i)) * f - drop; let k = if row { a * n + b } else { b * n + a }; if v > s[k] { s[k] = v } } } s };
        self.shade = Some((one(el - rho), one(el + rho)));
    }
    /// Share of the star's face seen from a point.
    #[inline] pub fn sunlit(&self, x: f64, y: f64, z: f32) -> f32 { match &self.shade { None => 1., Some((lo, hi)) => { if z > self.max * 3. { return 1. } let (i, j, u, v) = match self.uv(x, y) { Some(a) => a, None => return 1. }; let k = j * self.n + i; let g = |m: &[f32]| { let (a, b) = (m[k] + (m[k + 1] - m[k]) * u, m[k + self.n] + (m[k + self.n + 1] - m[k + self.n]) * u); a + (b - a) * v }; let (a, b) = (g(hi), g(lo)); let t = ((z - a + 3.) / (b - a + 12.)).clamp(0., 1.); t * t * (3. - 2. * t) } } }
}
/// Uplift against river cutting (stream power law, solved implicitly down the drainage tree).
fn erode(n: usize, cell: f64, sea: bool, height: f32, seed: u64) -> (Vec<f32>, Vec<f32>) {
    let size = n * n; let l = n as f64 * cell; let mut up = vec![0f32; size]; let o = Out::new(&mut up);
    par(n, |j| for i in 0..n { let (x, y) = (i as f64 * cell - l / 2., j as f64 * cell - l / 2.); let w = fbm([x / 14e3, y / 14e3, 1.], 5., seed); let bay = (y / 7500.).powi(2).min(5.) * 4200. + 2500. + 9000. * w as f64; let land = if sea { ((bay - x) / 5000.).clamp(-1., 1.) } else { 1. }; let r = (0.5 + 1.3 * fbm([x / 21e3, y / 21e3, 7.], 4., seed + 9)).clamp(0.12, 1.3); let inland = if sea { (((bay - x) / 9000.).clamp(0.02, 1.) * (0.25 + 0.75 * (y / 9000.).powi(2).max(((-x - 6000.) / 14000.).clamp(0., 1.)).min(1.))) as f32 } else { 1. }; unsafe { o.set(j * n + i, if land > 0. { land.powf(0.5) as f32 * r * inland } else { -1. }) } });
    let mut h: Vec<f32> = (0..size).map(|k| if up[k] < 0. { -50. } else { 5. + 20. * hash(k as u64 + seed) }).collect(); let mut area = vec![0f32; size]; let nb = [(1i64, 0i64, 1f32), (-1, 0, 1.), (0, 1, 1.), (0, -1, 1.), (1, 1, 1.4142), (-1, 1, 1.4142), (1, -1, 1.4142), (-1, -1, 1.4142)];
    for it in 0..70 {
        // fill hollows from the outlets inward, which also gives the order to visit cells
        let mut heap = std::collections::BinaryHeap::new(); let mut seen = vec![false; size]; let mut order: Vec<u32> = Vec::with_capacity(size); let mut to = vec![u32::MAX; size];
        for k in 0..size { let (i, j) = (k % n, k / n); if up[k] < 0. || i == 0 || j == 0 || i == n - 1 || j == n - 1 { seen[k] = true; heap.push((std::cmp::Reverse((h[k] * 1000.) as i64), k as u32)) } }
        while let Some((std::cmp::Reverse(_), k)) = heap.pop() { order.push(k); let (i, j) = ((k as usize % n) as i64, (k as usize / n) as i64); for (a, b, _) in nb { let (x, y) = (i + a, j + b); if x < 0 || y < 0 || x >= n as i64 || y >= n as i64 { continue } let q = (y * n as i64 + x) as usize; if !seen[q] { seen[q] = true; to[q] = k; if h[q] <= h[k as usize] { h[q] = h[k as usize] + 0.002 } heap.push((std::cmp::Reverse((h[q] * 1000.) as i64), q as u32)) } } }
        for &k in &order { let k = k as usize; if to[k] == u32::MAX { continue } let (i, j) = ((k % n) as i64, (k / n) as i64); let mut best = 0.; for (a, b, d) in nb { let (x, y) = (i + a, j + b); if x < 0 || y < 0 || x >= n as i64 || y >= n as i64 { continue } let q = (y * n as i64 + x) as usize; let s = (h[k] - h[q]) / d * (0.75 + 0.5 * hash((k * 9 + q) as u64)); if s > best { best = s; to[k] = q as u32 } } }
        area.iter_mut().for_each(|a| *a = 1.); for &k in order.iter().rev() { let t = to[k as usize]; if t != u32::MAX { area[t as usize] += area[k as usize] } }
        let dt = 1.; for &k in &order { let k = k as usize; if to[k] == u32::MAX { continue } let q = to[k] as usize; let d = if (q as i64 - k as i64).abs() == 1 || (q as i64 - k as i64).abs() == n as i64 { 1. } else { 1.4142 }; let f = dt * 0.44 * area[k].sqrt() / d; let base = h[q].max(0.); let v = (h[k] + dt * height * up[k].max(0.) * 0.035 + f * base) / (1. + f); let lim = base + 0.95 * d * cell as f32; h[k] = if v > lim { lim } else { v } }
        for _ in 0..2 { let c = h.clone(); for j in 1..n - 1 { for i in 1..n - 1 { let k = j * n + i; if up[k] > 0. { h[k] = c[k] + 0.14 * (c[k - 1] + c[k + 1] + c[k - n] + c[k + n] - 4. * c[k]) } } } }
    }
    (h, area)
}
