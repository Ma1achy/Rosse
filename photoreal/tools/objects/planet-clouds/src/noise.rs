//! Seeded noise. Positions are doubles, split into cell and fraction before any single-precision work, so a planet has no far-from-origin jitter.
#[inline(always)] pub fn hash(x: i32, y: i32, z: i32, s: u32) -> u32 {
    let mut h = (x as u32).wrapping_mul(0x8da6b343) ^ (y as u32).wrapping_mul(0xd8163841) ^ (z as u32).wrapping_mul(0xcb1ab31f) ^ s.wrapping_mul(0x9e3779b9);
    h ^= h >> 15; h = h.wrapping_mul(0x2c1b3c6d); h ^= h >> 12; h = h.wrapping_mul(0x297a2d39); h ^ (h >> 15)
}
#[inline(always)] fn g(h: u32, x: f32, y: f32, z: f32) -> f32 {
    // eight random bits an axis: smoother statistics than twelve fixed directions
    let a = ((h & 1023) as f32) * (2.0 / 1023.0) - 1.0; let b = (((h >> 10) & 1023) as f32) * (2.0 / 1023.0) - 1.0; let c = (((h >> 20) & 1023) as f32) * (2.0 / 1023.0) - 1.0; a * x + b * y + c * z
}
/// Gradient noise, mean 0, variance 1 (scale measured in the tests).
#[inline] pub fn noise(p: [f64; 3], s: u32) -> f32 {
    let (fx, fy, fz) = (p[0].floor(), p[1].floor(), p[2].floor()); let (i, j, k) = (fx as i32, fy as i32, fz as i32); let (x, y, z) = ((p[0] - fx) as f32, (p[1] - fy) as f32, (p[2] - fz) as f32);
    let w = |t: f32| t * t * t * (t * (t * 6.0 - 15.0) + 10.0); let (u, v, q) = (w(x), w(y), w(z)); let l = |a: f32, b: f32, t: f32| a + (b - a) * t;
    let c = |a: i32, b: i32, d: i32| g(hash(i + a, j + b, k + d, s), x - a as f32, y - b as f32, z - d as f32);
    3.52 * l(l(l(c(0, 0, 0), c(1, 0, 0), u), l(c(0, 1, 0), c(1, 1, 0), u), v), l(l(c(0, 0, 1), c(1, 0, 1), u), l(c(0, 1, 1), c(1, 1, 1), u), v), q)
}
#[inline] pub fn sc(p: [f64; 3], f: f64) -> [f64; 3] { [p[0] * f, p[1] * f, p[2] * f] }
/// Octaves of wavelength `long` down to `cut`, amplitude ~ wavelength^h. Returns the sum and the variance of what was left out
/// down to `short`, both on the scale where the full sum has variance 1. The last octave fades in, so nothing pops.
pub fn fbm(p: [f64; 3], long: f64, short: f64, cut: f64, h: f64, s: u32) -> (f32, f32) {
    let (mut l, mut sum, mut tot, mut lost, mut o) = (long, 0f64, 0f64, 0f64, 0u32); let r = 2.03; let k = r_pow(r, -h); let mut a = 1f64;
    while l >= short { tot += a * a; let w = ((l / cut - 1.6) / 1.6).clamp(0.0, 1.0); if w > 0.0 { let q = sc(p, 1.0 / l); sum += a * w * noise([q[0] + 17.3 * o as f64, q[1] - 9.1 * o as f64, q[2] + 4.7 * o as f64], s + o * 131) as f64; } lost += a * a * (1.0 - w * w); a *= k; l /= r; o += 1; }
    let n = tot.max(1e-9); ((sum / n.sqrt()) as f32, (lost / n) as f32)
}
fn r_pow(r: f64, e: f64) -> f64 { (r.ln() * e).exp() }
/// Distances to the nearest and second nearest scattered points (cell units), and the nearest one's hash.
pub fn worley(p: [f64; 3], s: u32) -> (f32, f32, u32) {
    let (fx, fy, fz) = (p[0].floor(), p[1].floor(), p[2].floor()); let (i, j, k) = (fx as i32, fy as i32, fz as i32); let (x, y, z) = ((p[0] - fx) as f32, (p[1] - fy) as f32, (p[2] - fz) as f32); let (mut a, mut b, mut id) = (9f32, 9f32, 0u32);
    for dz in -1..=1 { for dy in -1..=1 { for dx in -1..=1 { let h = hash(i + dx, j + dy, k + dz, s); let u = dx as f32 + (h & 1023) as f32 / 1023.0 - x; let v = dy as f32 + ((h >> 10) & 1023) as f32 / 1023.0 - y; let w = dz as f32 + ((h >> 20) & 1023) as f32 / 1023.0 - z; let d = u * u + v * v + w * w; if d < a { b = a; a = d; id = h } else if d < b { b = d } } } }
    (a.sqrt(), b.sqrt(), id)
}
/// Standard normal cumulative (logistic fit, error under 0.01) and its inverse.
#[inline] pub fn cdf(x: f32) -> f32 { 1.0 / (1.0 + (-1.5976 * x - 0.07056 * x * x * x).exp()) }
pub fn quantile(p: f32) -> f32 { let p = p.clamp(0.001, 0.999); let (q, s) = if p < 0.5 { (p, -1.0) } else { (1.0 - p, 1.0) }; let t = (-2.0 * q.ln()).sqrt(); s * (t - (2.30753 + 0.27061 * t) / (1.0 + 0.99229 * t + 0.04481 * t * t)) }
/// Mean of max(a + sqrt(v) n, 0) over the noise n that is not drawn.
#[inline] pub fn soft(a: f32, v: f32) -> f32 { if v < 1e-6 { return a.max(0.0) } let s = v.sqrt(); let x = a / s; if x > 5.0 { return a } if x < -5.0 { return 0.0 } s * (0.398_942_3 * (-0.5 * x * x).exp()) + a * cdf(x) }
