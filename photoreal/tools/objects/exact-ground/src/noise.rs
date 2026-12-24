//! land/noise.ts: hashed gradient noise and random streams.
use crate::det::{self, TAU};
use std::sync::OnceLock;
pub type V3 = [f64; 3];
#[inline(always)] pub fn clamp(x: f64, a: f64, b: f64) -> f64 { if x < a { a } else if x > b { b } else { x } }
#[inline(always)] pub fn sat(x: f64) -> f64 { if x < 0.0 { 0.0 } else if x > 1.0 { 1.0 } else { x } }
#[inline(always)] pub fn mix(a: f64, b: f64, t: f64) -> f64 { a + (b - a) * t }
#[inline(always)] pub fn smooth(a: f64, b: f64, x: f64) -> f64 { let t = sat((x - a) / (b - a)); t * t * (3.0 - 2.0 * t) }
#[inline(always)] pub fn dot(a: V3, b: V3) -> f64 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
#[inline(always)] pub fn len(a: V3) -> f64 { (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt() }
#[inline(always)] pub fn scale(a: V3, s: f64) -> V3 { [a[0] * s, a[1] * s, a[2] * s] }
#[inline(always)] pub fn add(a: V3, b: V3) -> V3 { [a[0] + b[0], a[1] + b[1], a[2] + b[2]] }
pub fn unit(a: V3) -> V3 { let l = len(a); scale(a, 1.0 / if l == 0.0 { 1.0 } else { l }) }
pub fn cross(a: V3, b: V3) -> V3 { [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] }
#[inline(always)] pub fn off(a: V3, b: V3) -> f64 { det::hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) }
/// `x | 0` of the TypeScript, for whole numbers of any size a double holds.
#[inline(always)] pub fn whole(x: f64) -> i32 { x as i64 as i32 }

const KX: u32 = 0x8da6b343; const KY: u32 = 0xd8163841; const KZ: u32 = 0xcb1ab31f; const KW: u32 = 0x165667b1;
#[inline(always)] fn sum4(x: i32, y: i32, z: i32, w: i32) -> u32 { (x as u32).wrapping_mul(KX).wrapping_add((y as u32).wrapping_mul(KY)).wrapping_add((z as u32).wrapping_mul(KZ)).wrapping_add((w as u32).wrapping_mul(KW)) }
#[inline(always)] fn stir(mut h: u32) -> u32 { h = (h ^ (h >> 15)).wrapping_mul(0x2c1b3c6d); h = (h ^ (h >> 12)).wrapping_mul(0x297a2d39); h ^ (h >> 15) }
#[inline] pub fn hash4(x: i32, y: i32, z: i32, w: i32) -> u32 { stir(sum4(x, y, z, w)) }

/// A short stream of numbers in [0, 1) from one hash.
pub struct Rand(u32);
impl Rand {
    pub fn new(s: u32) -> Rand { Rand(s) }
    fn next(&mut self) { self.0 = self.0.wrapping_mul(0x2c9277b5).wrapping_add(0x3c6ef35f); }
    pub fn u(&mut self) -> f64 {
        self.next();
        let mut h = self.0;
        h = (h ^ (h >> 16)).wrapping_mul(0x7feb352d);
        h = (h ^ (h >> 15)).wrapping_mul(0x4cf5ad43);
        (h ^ (h >> 16)) as f64 / 4294967296.0
    }
    /// Leaves out `n` numbers.
    pub fn skip(&mut self, n: u32) { for _ in 0..n { self.next(); } }
    pub fn n(&mut self) -> f64 { let a = (-2.0 * det::log(1.0 - self.u())).sqrt(); a * det::cos(TAU * self.u()) }
    pub fn dir(&mut self) -> V3 { let z = 2.0 * self.u() - 1.0; let a = TAU * self.u(); let r = (1.0 - z * z).sqrt(); [r * det::cos(a), r * det::sin(a), z] }
    pub fn poisson(&mut self, m: f64) -> i32 {
        if m > 60.0 { return det::max(0.0, det::round(m + m.sqrt() * self.n())) as i32; }
        let l = det::exp(-m);
        let mut k = 0;
        let mut p = self.u();
        while p > l { k += 1; p *= self.u(); }
        k
    }
}

const UNIT_VARIANCE: f64 = 5.2423;
fn ways() -> &'static [V3; 256] {
    static G: OnceLock<[V3; 256]> = OnceLock::new();
    G.get_or_init(|| std::array::from_fn(|i| { let z = 1.0 - (2 * i + 1) as f64 / 256.0; let a = i as f64 * 2.399963229728653; let r = (1.0 - z * z).sqrt(); [r * det::cos(a), r * det::sin(a), z] }))
}
const STEP: [u32; 8] = { let mut s = [0u32; 8]; let mut c = 0; while c < 8 { if c & 1 == 1 { s[c] = s[c].wrapping_add(KX); } if c & 2 == 2 { s[c] = s[c].wrapping_add(KY); } if c & 4 == 4 { s[c] = s[c].wrapping_add(KZ); } c += 1; } s };

/// Gradient noise of unit variance for points that follow each other closely: the eight corners are kept while the points stay in one cell.
pub struct Wave { seed: i32, cell: Option<(i32, i32, i32)>, g: [V3; 8] }
impl Wave {
    pub fn new(seed: i32) -> Wave { Wave { seed, cell: None, g: [[0.0; 3]; 8] } }
    #[inline(always)] fn enter(&mut self, x: f64, y: f64, z: f64) {
        let c = (whole(x), whole(y), whole(z));
        if self.cell == Some(c) { return; }
        self.cell = Some(c);
        let h = sum4(c.0, c.1, c.2, self.seed);
        let t = ways();
        for k in 0..8 { self.g[k] = t[(stir(h.wrapping_add(STEP[k])) & 255) as usize]; }
    }
    /// Its value, and with `RISE` its gradient per cell.
    #[inline] pub fn at<const RISE: bool>(&mut self, x: f64, y: f64, z: f64) -> (f64, V3) {
        let (ix, iy, iz) = (x.floor(), y.floor(), z.floor());
        self.enter(ix, iy, iz);
        let (fx, fy, fz) = (x - ix, y - iy, z - iz);
        let fade = |f: f64| f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
        let (u, v, w) = (fade(fx), fade(fy), fade(fz));
        let (u0, v0, w0, x1, y1, z1) = (1.0 - u, 1.0 - v, 1.0 - w, fx - 1.0, fy - 1.0, fz - 1.0);
        let g = &self.g;
        let d = |g: &V3, x: f64, y: f64, z: f64| g[0] * x + g[1] * y + g[2] * z;
        let a = [d(&g[0], fx, fy, fz), d(&g[1], x1, fy, fz), d(&g[2], fx, y1, fz), d(&g[3], x1, y1, fz), d(&g[4], fx, fy, z1), d(&g[5], x1, fy, z1), d(&g[6], fx, y1, z1), d(&g[7], x1, y1, z1)];
        let k = [u0 * v0 * w0, u * v0 * w0, u0 * v * w0, u * v * w0, u0 * v0 * w, u * v0 * w, u0 * v * w, u * v * w];
        let mut rise = [0.0; 3];
        if RISE {
            let slope = |f: f64| 30.0 * f * f * (f - 1.0) * (f - 1.0);
            let (du, dv, dw) = (slope(fx), slope(fy), slope(fz));
            let p = [du * v0 * w0, du * v * w0, du * v0 * w, du * v * w];
            let q = [dv * u0 * w0, dv * u * w0, dv * u0 * w, dv * u * w];
            let r = [dw * u0 * v0, dw * u * v0, dw * u0 * v, dw * u * v];
            let e = |i: usize, t: [f64; 8]| { let mut s = k[0] * g[0][i] + t[0] * a[0]; for c in 1..8 { s += k[c] * g[c][i] + t[c] * a[c]; } s * UNIT_VARIANCE };
            rise = [e(0, [-p[0], p[0], -p[1], p[1], -p[2], p[2], -p[3], p[3]]), e(1, [-q[0], -q[1], q[0], q[1], -q[2], -q[3], q[2], q[3]]), e(2, [-r[0], -r[1], -r[2], -r[3], r[0], r[1], r[2], r[3]])];
        }
        let mut s = k[0] * a[0];
        for c in 1..8 { s += k[c] * a[c]; }
        (s * UNIT_VARIANCE, rise)
    }
}
/// The value alone, of any one point.
pub fn noise(x: f64, y: f64, z: f64, seed: i32) -> f64 { Wave::new(seed).at::<false>(x, y, z).0 }

/// Weight of a wave of this length on texels of this size: 1 above four texels, 0 below two.
pub fn shown(wave: f64, texel: f64) -> f64 { smooth(2.0, 4.0, wave / texel) }
/// Octaves from wavelength l0 down to the texel, rms a0 (l / l0)^H.
pub fn fbm(p: V3, l0: f64, a0: f64, h: f64, texel: f64, seed: i32, lmin: f64) -> f64 {
    let q = det::pow(2.0, -h);
    let (mut s, mut o, mut l, mut a) = (0.0, 0, l0, a0);
    while l >= lmin {
        let w = shown(l, texel); let f = o as f64;
        if w > 0.0 { s += w * a * noise(p[0] / l + 0.37 * f, p[1] / l + 0.71 * f, p[2] / l + 0.13 * f, seed.wrapping_add(o * 131)); }
        o += 1; l /= 2.0; a *= q;
    }
    s
}
