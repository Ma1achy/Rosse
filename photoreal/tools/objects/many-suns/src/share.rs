//! How much of a star's disc is seen, and in which colour, when solid things stand in front of it.
//!
//! The disc is the unit circle, y up (away from the ground), x level. Everything is cut into level strips, because the air in front of the
//! disc changes with height and with nothing else. Along a strip the limb-darkened light has a closed form, so only y is summed.
//!   light = [whole strips above the floor] - [stretches hidden by covers], overlapping stretches joined first.
//! Each sum runs only over the heights it needs, with nodes y = c + e sin(t): the square-root ends of a disc and of a round cover are then smooth.
use crate::air::{NL, V, ZERO};
const HP: f32 = std::f32::consts::FRAC_PI_2;
/// Gauss-Legendre on -1..1, eight and six nodes (halves; the rest by symmetry).
const G8: [(f32, f32); 4] = [(0.183_434_64, 0.362_683_78), (0.525_532_4, 0.313_706_65), (0.796_666_5, 0.222_381_03), (0.960_289_86, 0.101_228_54)];
/// Limb darkening: I(mu) = 1 - a (1 - mu) - b (1 - mu)^2, a and b by wavelength.
#[derive(Clone, Copy)] pub struct Limb { pub a: V, pub b: V }
impl Limb {
    pub const NONE: Limb = Limb { a: ZERO, b: ZERO };
    /// Mean of I over the disc.
    #[inline] pub fn mean(&self, l: usize) -> f32 { 1. - self.a[l] / 3. - self.b[l] / 6. }
    /// Brightness at distance r (0..1) from the middle, over the disc's mean.
    #[inline] pub fn at(&self, r2: f32, l: usize) -> f32 { let m = 1. - (1. - r2).max(0.).sqrt(); (1. - self.a[l] * m - self.b[l] * m * m) / self.mean(l) }
}
/// A solid cover: the ellipse q(d) = xx dx^2 + 2 xy dx dy + yy dy^2 <= 1 about (x, y), in units of the star's radius.
#[derive(Clone, Copy, Debug)] pub struct Bite { pub x: f32, pub y: f32, pub xx: f32, pub xy: f32, pub yy: f32 }
impl Bite {
    pub fn round(x: f32, y: f32, r: f32) -> Bite { let k = 1. / (r * r); Bite { x, y, xx: k, xy: 0., yy: k } }
    /// Half-axes p, q, the first turned by `t` from level.
    pub fn oval(x: f32, y: f32, p: f32, q: f32, t: f32) -> Bite { let (s, c) = t.sin_cos(); let (p, q) = (1. / (p * p), 1. / (q * q)); Bite { x, y, xx: p * c * c + q * s * s, xy: (p - q) * s * c, yy: p * s * s + q * c * c } }
    #[inline] pub fn reach(&self) -> f32 { (self.xx / (self.xx * self.yy - self.xy * self.xy).max(1e-30)).sqrt() }
    /// Lowest and highest place where it covers the disc. Exact for a round cover: its own top, the disc's top, or where the two rims cross.
    #[inline] pub fn span(&self) -> (f32, f32) {
        let r = self.reach(); let (a, b) = ((self.y - r).max(-1.), (self.y + r).min(1.)); if self.xy.abs() > 1e-6 * self.xx || (self.xx - self.yy).abs() > 1e-6 * self.xx { return (a, b) }
        let d2 = self.x * self.x + self.y * self.y; let d = d2.sqrt(); if d >= 1. + r { return (1., -1.) } if d <= (1. - r).abs() || d < 1e-6 { return (a, b) }
        // distance of the crossing line from the disc's middle, written so that a huge cover keeps its digits
        let m = (0.5 * (1. + (d - r) * (d + r)) / d).clamp(-1., 1.); let h = (1. - m * m).max(0.).sqrt(); let (ux, uy) = (self.x / d, self.y / d); let (p, q) = (m * uy - h * ux.abs(), m * uy + h * ux.abs());
        let top = if self.x * self.x + (self.y + r).powi(2) <= 1. { self.y + r } else if self.x * self.x + (1. - self.y).powi(2) <= r * r { 1. } else { q }; let low = if self.x * self.x + (self.y - r).powi(2) <= 1. { self.y - r } else if self.x * self.x + (1. + self.y).powi(2) <= r * r { -1. } else { p }; (low, top)
    }
    /// The stretch it hides of the level line at y.
    #[inline] pub fn chord(&self, y: f32) -> Option<(f32, f32)> { let d = y - self.y; let k = self.xy * d / self.xx; let q = k * k - (self.yy * d * d - 1.) / self.xx; if q <= 0. { return None } let q = q.sqrt(); Some((self.x - k - q, self.x - k + q)) }
    #[inline] pub fn holds(&self, x: f32, y: f32) -> bool { let (a, b) = (x - self.x, y - self.y); self.xx * a * a + 2. * self.xy * a * b + self.yy * b * b <= 1. }
}
/// Integrals along a strip from its middle to x: of 1, mu and mu^2. h2 = 1 - y^2.
#[inline] fn run(x: f32, h2: f32) -> [f32; 3] { let h = h2.max(1e-12).sqrt(); let x = x.clamp(-h, h); [x, 0.5 * (x * (h2 - x * x).max(0.).sqrt() + h2 * (x / h).clamp(-1., 1.).asin()), h2 * x - x * x * x / 3.] }
#[inline] fn bright(m: [f32; 3], l: &Limb, i: usize) -> f32 { (1. - l.a[i] - l.b[i]) * m[0] + (l.a[i] + 2. * l.b[i]) * m[1] - l.b[i] * m[2] }
/// Covers joined at once. The shader takes 24; the reference more, so that what the shader leaves out can be seen.
pub const MOST: usize = 96;
/// What one strip loses to the covers: stretches sorted and joined, then the three integrals over what is hidden.
#[inline] fn hidden(y: f32, bites: &[Bite]) -> [f32; 3] {
    let h2 = 1. - y * y; if h2 <= 0. { return [0.; 3] } let h = h2.sqrt(); let mut s = [(0f32, 0f32); MOST]; let mut n = 0;
    for b in bites.iter().take(MOST) { if let Some((p, q)) = b.chord(y) { let (p, q) = (p.max(-h), q.min(h)); if q > p { let mut i = n; while i > 0 && s[i - 1].0 > p { s[i] = s[i - 1]; i -= 1 } s[i] = (p, q); n += 1 } } }
    let mut o = [0f32; 3]; let mut i = 0; while i < n { let (p, mut q) = s[i]; i += 1; while i < n && s[i].0 <= q { q = q.max(s[i].1); i += 1 } let (a, b) = (run(p, h2), run(q, h2)); for k in 0..3 { o[k] += b[k] - a[k] } } o
}
/// Light of the disc, summed: by wavelength, and the height of its middle.
pub struct Seen { pub light: V, pub y: f32, /** the same without the air, green: the share of the disc itself */ pub share: f32, /** strips worked out */ pub strips: u32 }
/// `floor`: heights below this are hidden (ground, ridge); `pass(y)`: passage through the air for light from height y on the disc, None if it is even.
/// `fine`: 1 for the picture; more cuts every sum into that many parts (the reference).
pub fn seen(limb: &Limb, floor: f32, bites: &[Bite], pass: Option<&dyn Fn(f32) -> V>, fine: usize) -> Seen {
    let mut o = Seen { light: ZERO, y: 0., share: 0., strips: 0 }; if floor >= 1. { return o } let lo = floor.max(-1.); let mut mass = 0f32; let mid = NL / 2; let norm: V = std::array::from_fn(|l| 1. / (std::f32::consts::PI * limb.mean(l)));
    let mut add = |y0: f32, y1: f32, part: &dyn Fn(f32) -> [f32; 3], sign: f32| {
        let (c, e) = (0.5 * (y0 + y1), 0.5 * (y1 - y0)); let k = HP / fine as f32;
        for j in 0..fine { let t0 = -HP + (2 * j + 1) as f32 * k; for (x, w) in G8 { for s in [-1f32, 1.] {
            let t = t0 + s * x * k; let y = c + e * t.sin(); let m = part(y); o.strips += 1; let w = sign * w * k * e * t.cos(); let p = pass.map(|f| f(y)).unwrap_or([1.; NL]);
            for l in 0..NL { let q = w * bright(m, limb, l) * norm[l] * p[l]; o.light[l] += q; if l == mid { mass += q; o.y += q * y; o.share += w * bright(m, limb, l) * norm[l] } } } } } };
    // an even, whole disc is known without a sum
    let whole = lo <= -1. && pass.is_none(); if !whole { add(lo, 1., &|y| { let h2 = 1. - y * y; let r = run(1., h2); [2. * r[0], 2. * r[1], 2. * r[2]] }, 1.) }
    let (mut a, mut b) = (1f32, lo); for q in bites { let (p, r) = q.span(); a = a.min(p); b = b.max(r) } let (a, b) = (a.max(lo), b.min(1.));
    if !bites.is_empty() && b > a {
        // one cover has smooth ends; several have ends of their own inside the range, so the range is cut there; many are simply cut in three
        let mut cut = [a; 10]; let mut n = 1;
        if bites.len() > 4 { cut[1] = a + (b - a) / 3.; cut[2] = b - (b - a) / 3.; n = 3 } else if bites.len() > 1 { for q in bites { let (p, r) = q.span(); for y in [p, r] { if y > a && y < b { let mut i = n; while i > 1 && cut[i - 1] > y { cut[i] = cut[i - 1]; i -= 1 } cut[i] = y; n += 1 } } } } cut[n] = b;
        for i in 0..n { if cut[i + 1] - cut[i] > 1e-6 { add(cut[i], cut[i + 1], &|y| hidden(y, bites), -1.) } }
    }
    if whole { mass += 1.; o.share += 1.; for l in 0..NL { o.light[l] += 1. } }
    o.y = if mass > 1e-9 { (o.y / mass).clamp(-1., 1.) } else { 0. }; for l in 0..NL { o.light[l] = o.light[l].max(0.) } if o.share < 2e-6 { o.share = 0.; o.light = ZERO } /* what is left of rounding at full cover */ o
}
