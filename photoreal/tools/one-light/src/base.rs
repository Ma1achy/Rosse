//! Small maths, seeded chance, threads, harmonics.
use std::ops::*;
use std::sync::atomic::{AtomicUsize, Ordering};

#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct V(pub f32, pub f32, pub f32);
/// Three bands of light.
pub type C = V;
impl Add for V { type Output = V; #[inline] fn add(self, o: V) -> V { V(self.0 + o.0, self.1 + o.1, self.2 + o.2) } }
impl Sub for V { type Output = V; #[inline] fn sub(self, o: V) -> V { V(self.0 - o.0, self.1 - o.1, self.2 - o.2) } }
impl Mul<f32> for V { type Output = V; #[inline] fn mul(self, o: f32) -> V { V(self.0 * o, self.1 * o, self.2 * o) } }
impl Mul<V> for V { type Output = V; #[inline] fn mul(self, o: V) -> V { V(self.0 * o.0, self.1 * o.1, self.2 * o.2) } }
impl Div<f32> for V { type Output = V; #[inline] fn div(self, o: f32) -> V { self * (1. / o) } }
impl Neg for V { type Output = V; #[inline] fn neg(self) -> V { V(-self.0, -self.1, -self.2) } }
impl AddAssign for V { #[inline] fn add_assign(&mut self, o: V) { *self = *self + o } }
impl V {
    pub const O: V = V(0., 0., 0.);
    pub const I: V = V(1., 1., 1.);
    #[inline] pub fn dot(self, o: V) -> f32 { self.0 * o.0 + self.1 * o.1 + self.2 * o.2 }
    #[inline] pub fn len(self) -> f32 { self.dot(self).sqrt() }
    #[inline] pub fn unit(self) -> V { self / self.len().max(1e-20) }
    pub fn cross(self, o: V) -> V { V(self.1 * o.2 - self.2 * o.1, self.2 * o.0 - self.0 * o.2, self.0 * o.1 - self.1 * o.0) }
    #[inline] pub fn at(self, i: usize) -> f32 { [self.0, self.1, self.2][i] }
    #[inline] pub fn set(&mut self, i: usize, x: f32) { match i { 0 => self.0 = x, 1 => self.1 = x, _ => self.2 = x } }
    #[inline] pub fn exp(self) -> V { V(self.0.exp(), self.1.exp(), self.2.exp()) }
    #[inline] pub fn max(self) -> f32 { self.0.max(self.1).max(self.2) }
    #[inline] pub fn sum(self) -> f32 { self.0 + self.1 + self.2 }
    pub fn map(self, f: impl Fn(f32) -> f32) -> V { V(f(self.0), f(self.1), f(self.2)) }
    /// Two axes at right angles to a unit vector.
    pub fn frame(self) -> (V, V) {
        let a = if self.0.abs() > 0.7 { V(0., 1., 0.) } else { V(1., 0., 0.) };
        let u = self.cross(a).unit();
        (u, self.cross(u))
    }
}

pub fn hash(mut x: u64) -> u64 {
    x = (x ^ (x >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27)).wrapping_mul(0x94d049bb133111eb);
    x ^ (x >> 31)
}
/// Chance from (address, number): never a stream shared between threads.
pub struct Rng(u64);
impl Rng {
    pub fn new(a: u64, b: u64) -> Rng { Rng(hash(hash(a.wrapping_add(0x9e3779b97f4a7c15)) ^ b.wrapping_mul(0xd1342543de82ef95))) }
    #[inline] pub fn f(&mut self) -> f32 {
        self.0 = self.0.wrapping_add(0x9e3779b97f4a7c15);
        (hash(self.0) >> 40) as f32 / 16777216.
    }
}
pub fn h3(x: i32, y: i32, z: i32, seed: u64) -> f32 {
    (hash((x as u32 as u64) | ((y as u32 as u64) << 21) ^ ((z as u32 as u64) << 42) ^ hash(seed)) >> 40) as f32 / 16777216.
}
pub fn noise(p: V, seed: u64) -> f32 {
    let (i, j, k) = (p.0.floor(), p.1.floor(), p.2.floor());
    let s = |t: f32| t * t * (3. - 2. * t);
    let (u, v, w) = (s(p.0 - i), s(p.1 - j), s(p.2 - k));
    let (i, j, k) = (i as i32, j as i32, k as i32);
    let mut t = 0.;
    for c in 0..8 {
        let (a, b, d) = (c & 1, c >> 1 & 1, c >> 2);
        t += h3(i + a, j + b, k + d, seed) * if a == 1 { u } else { 1. - u } * if b == 1 { v } else { 1. - v } * if d == 1 { w } else { 1. - w };
    }
    t
}
/// Sum of octaves, mean .5.
pub fn fbm(p: V, oct: usize, seed: u64) -> f32 {
    let (mut a, mut s, mut n, mut q) = (0.5, 0., 0., p);
    for o in 0..oct { s += a * noise(q, seed + o as u64); n += a; a *= 0.5; q = V(q.1 * 2.03 + 7.1, q.2 * 2.03 - 3.7, q.0 * 2.03 + 1.9); }
    s / n
}
pub fn smooth(a: f32, b: f32, x: f32) -> f32 { let t = ((x - a) / (b - a)).clamp(0., 1.); t * t * (3. - 2. * t) }

pub fn threads() -> usize { std::thread::available_parallelism().map(|n| n.get()).unwrap_or(4) }
/// Fill a list in chunks on all threads; the result does not depend on their number.
pub fn par<T: Send, F: Fn(usize, &mut [T]) + Sync>(v: &mut [T], chunk: usize, f: F) {
    let list = std::sync::Mutex::new(v.chunks_mut(chunk).enumerate());
    std::thread::scope(|s| for _ in 0..threads() {
        s.spawn(|| loop {
            let n = list.lock().unwrap().next();
            match n { Some((i, c)) => f(i * chunk, c), None => break }
        });
    });
}

/// What a method spends: reads of stored numbers (one filtered read = 1) and sums over lights.
#[derive(Default)]
pub struct Count { pub reads: AtomicUsize, pub sums: AtomicUsize, pub rays: AtomicUsize }
#[derive(Clone, Copy, Default, Debug)]
pub struct Tally { pub reads: usize, pub sums: usize, pub rays: usize }
impl Count {
    pub fn add(&self, t: Tally) { self.reads.fetch_add(t.reads, Ordering::Relaxed); self.sums.fetch_add(t.sums, Ordering::Relaxed); self.rays.fetch_add(t.rays, Ordering::Relaxed); }
    pub fn get(&self) -> Tally { Tally { reads: self.reads.load(Ordering::Relaxed), sums: self.sums.load(Ordering::Relaxed), rays: self.rays.load(Ordering::Relaxed) } }
}

/// Real harmonics to degree 2.
#[inline] pub fn ylm(d: V) -> [f32; 9] {
    let V(x, y, z) = d;
    [0.28209479, 0.48860251 * y, 0.48860251 * z, 0.48860251 * x, 1.09254843 * x * y, 1.09254843 * y * z,
        0.31539157 * (3. * z * z - 1.), 1.09254843 * x * z, 0.54627422 * (x * x - y * y)]
}
pub const DEG: [usize; 9] = [0, 1, 1, 1, 2, 2, 2, 2, 2];
pub type Sh = [V; 9];
pub const SH0: Sh = [V::O; 9];
/// Radiance times solid angle arriving from direction `d`.
#[inline] pub fn sh_add(s: &mut Sh, d: V, c: C, nc: usize) { let y = ylm(d); for i in 0..nc { s[i] += c * y[i] } }
/// Sum over degrees with a weight for each: a phase function's moments or a cosine lobe's.
#[inline] pub fn sh_eval(s: &Sh, d: V, w: [f32; 3], nc: usize) -> C {
    let y = ylm(d);
    let mut t = V::O;
    for i in 0..nc { t += s[i] * (y[i] * w[DEG[i]]) }
    t.map(|x| x.max(0.))
}
pub const COS: [f32; 3] = [1., 2. / 3., 0.25]; // cosine lobe over pi
pub fn hg(g: f32, c: f32) -> f32 { let q = 1. + g * g - 2. * g * c; 0.07957747 * (1. - g * g) / (q * q.sqrt()) }
pub fn hg_pick(g: f32, d: V, r: &mut Rng) -> V {
    let u = r.f();
    let c = if g.abs() < 1e-3 { 1. - 2. * u } else { let q = (1. - g * g) / (1. - g + 2. * g * u); ((1. + g * g - q * q) / (2. * g)).clamp(-1., 1.) };
    around(d, c, 6.2831853 * r.f())
}
pub fn around(d: V, c: f32, a: f32) -> V { let (u, v) = d.frame(); let s = (1. - c * c).max(0.).sqrt(); (d * c + u * (s * a.cos()) + v * (s * a.sin())).unit() }
/// Even directions, the same each time.
pub fn sphere(n: usize) -> Vec<V> {
    (0..n).map(|i| { let z = 1. - (2 * i + 1) as f32 / n as f32; let a = 2.3999632 * i as f32; let s = (1. - z * z).sqrt(); V(s * a.cos(), s * a.sin(), z) }).collect()
}
