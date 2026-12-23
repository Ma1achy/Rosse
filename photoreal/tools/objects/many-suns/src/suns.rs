//! The list of light sources and the one function that says what a source gives a point: `List::at`.
//! Places are in the planet's frame, metres, doubles; the planet's middle is the origin. No source is special and their order does not matter.
use crate::air::{add, dot, norm, P3, NL, V, ZERO}; use crate::share::{seen, Bite, Limb};
#[derive(Clone, Copy, PartialEq, Debug)] pub enum Kind { Emits, Reflects }
/// A source of light. `flux`: light through a square metre facing it, one `REF` away, by wavelength, over the unit the air's tables use.
#[derive(Clone)] pub struct Source { pub id: u32, pub pos: P3, pub radius: f64, pub flux: V, pub limb: Limb, /** half-axes (along `axis`, across it) over the radius, and the axis: a star pulled out by its companion */ pub pull: Option<(f64, f64, P3)>, pub kind: Kind }
/// The distance `flux` is given at: one astronomical unit.
pub const REF: f64 = 1.495_978_707e11;
/// Something round that may stand between: a moon, a planet, another star. `veil`: a planet with air lets bent, reddened light past its edge. `skip`: the source this body is.
#[derive(Clone)] pub struct Cover { pub pos: P3, pub radius: f64, pub veil: Option<std::sync::Arc<Veil>>, pub skip: Option<u32> }
/// A flat ring about the planet: thin, so it multiplies. `tau`: depth square to the ring on an even grid from r0 by dr, metres.
#[derive(Clone)] pub struct Ring { pub mid: P3, pub axis: P3, pub r0: f64, pub dr: f64, pub tau: std::sync::Arc<Vec<Vec<f32>>> }
/// What stands around the point itself: air, ground, cloud. Heights in metres, angles true (as if there were no air).
pub trait Place {
    /// Passage of light from a point source at sine `m` above level: what the shared table holds.
    fn pass(&self, z: f64, m: f64) -> V;
    /// Lowest true height angle a point source can shine from, radians (the ground's edge, bent light included). None: no planet here.
    fn edge(&self, z: f64) -> Option<f64>;
}
pub struct Bare; impl Place for Bare { fn pass(&self, _: f64, _: f64) -> V { [1.; NL] } fn edge(&self, _: f64) -> Option<f64> { None } }
/// What a source gives a point: light through a square metre facing it; where the seen part's middle is; share of the disc seen (green); half-width, radians.
#[derive(Clone, Copy)] pub struct Lit { pub e: V, pub dir: P3, pub share: f32, pub wide: f32, pub strips: u32 }
impl Lit { pub const DARK: Lit = Lit { e: ZERO, dir: [0., 0., 1.], share: 0., wide: 0., strips: 0 }; }
/// Extra shade near the point: ridge as the share of the disc's height hidden from below, thin things as a factor, leaves as bites.
#[derive(Clone, Copy)] pub struct Near<'a> { pub ridge: f32, pub thin: f32, pub leaves: &'a [Bite] }
pub const OPEN: Near = Near { ridge: 0., thin: 1., leaves: &[] };

/// Source and cover as seen from a point: the cover's outline in units of the source's radius, y away from `up`'s foot.
/// Outlines keep their true nearest edge and its curve, so a cover may fill half the sky.
pub fn outline(p: P3, up: P3, src: P3, rs: f64, c: P3, rc: f64) -> Option<Bite> {
    let s = add(src, p, -1.); let ls = dot(s, s).sqrt(); let s = [s[0] / ls, s[1] / ls, s[2] / ls]; let q = add(c, p, -1.); let lq = dot(q, q).sqrt(); let ws = (rs / ls).min(1.).asin();
    if dot(q, s) - rc > ls { return None } // behind the source
    let b = dot(q, s); let flat = add(q, s, -b); let off = dot(flat, flat).sqrt(); let t = off.atan2(b); let wc = (rc / lq).min(1.).asin(); if t > ws + wc { return None }
    let r = if wc < 1.5 { wc.tan() } else { 14. } / ws; let r = r.min(2e3); let d = (t - wc) / ws + r; let ye = { let y = add(up, s, -dot(up, s)); let l = dot(y, y).sqrt(); if l < 1e-9 { let a = if s[0].abs() < 0.8 { [1., 0., 0.] } else { [0., 1., 0.] }; norm(add(a, s, -dot(a, s))) } else { [y[0] / l, y[1] / l, y[2] / l] } }; let xe = crate::air::cross(s, ye);
    let (fx, fy) = if off > 0. { (dot(flat, xe) / off, dot(flat, ye) / off) } else { (0., 1.) }; Some(Bite::round((fx * d) as f32, (fy * d) as f32, r as f32))
}
/// A stretched star's outline is an ellipse. Squaring it to a circle keeps level strips level: y' = y / py, x' = (x - k y) / px. Returns (px, py, k) in units of the radius.
fn squared(src: &Source, s: P3, up: P3) -> (f64, f64, f64) {
    let (a, b, ax) = match src.pull { None => return (1., 1., 0.), Some(v) => v }; let ye = norm(add(up, s, -dot(up, s))); let xe = crate::air::cross(s, ye); let (u, v) = (dot(ax, xe), dot(ax, ye)); let e = a * a - b * b; // squared reach along x and y, and their mix, of an ellipsoid seen from afar
    let (sxx, sxy, syy) = (b * b + e * u * u, e * u * v, b * b + e * v * v); let py = syy.sqrt(); let k = sxy / syy; ((sxx - sxy * k).max(1e-12).sqrt(), py, k)
}
fn reshape(b: Bite, q: (f64, f64, f64)) -> Bite { let (px, py, k) = (q.0 as f32, q.1 as f32, q.2 as f32); let y = b.y / py; let x = (b.x - k * b.y) / px; let (sx, sy) = (k * py, py); // d = (px dx' + k py dy', py dy')
    Bite { x, y, xx: b.xx * px * px, xy: px * (b.xx * sx + b.xy * sy), yy: b.xx * sx * sx + 2. * b.xy * sx * sy + b.yy * sy * sy } }
#[derive(Clone, Default)] pub struct List { pub suns: Vec<Source>, pub covers: Vec<Cover>, pub rings: Vec<Ring>, pub fine: usize }
/// Work done, for the cost tables: questions asked, sources below the ground's edge, answers that needed strips, strips, table reads. Only with the feature `count`.
#[cfg(feature = "count")] pub static WORK: [std::sync::atomic::AtomicU64; 5] = [const { std::sync::atomic::AtomicU64::new(0) }; 5];
#[inline(always)] fn tally(_i: usize, _n: u64) { #[cfg(feature = "count")] WORK[_i].fetch_add(_n, std::sync::atomic::Ordering::Relaxed); }
impl List {
    /// THE question everything asks: what source `i` gives point `p` at height `z`.
    pub fn at(&self, w: &dyn Place, p: P3, z: f64, i: usize, near: Near) -> Lit { self.with(&|z, m| w.pass(z, m), &|z| w.edge(z), p, z, i, near) }
    pub fn with(&self, pass: &dyn Fn(f64, f64) -> V, edge: &dyn Fn(f64) -> Option<f64>, p: P3, z: f64, i: usize, near: Near) -> Lit {
        tally(0, 1); let src = &self.suns[i]; let v = add(src.pos, p, -1.); let d = dot(v, v).sqrt(); let s = [v[0] / d, v[1] / d, v[2] / d]; let rr = dot(p, p).sqrt(); let up = if rr > 0. { [p[0] / rr, p[1] / rr, p[2] / rr] } else { [0., 0., 1.] }; let wide = (src.radius / d).min(1.).asin(); let el = dot(up, s).clamp(-1., 1.).asin();
        if near.thin <= 0. || near.ridge >= 1. { return Lit { dir: s, wide: wide as f32, ..Lit::DARK } } let sq = squared(src, s, up); let tall = wide * sq.1;
        let mut floor = -1. + 2. * near.ridge; let mut low = false; if let Some(e) = edge(z) { let f = ((e - el) / tall) as f32; if f >= 1. { tally(1, 1); return Lit { dir: s, wide: wide as f32, ..Lit::DARK } } floor = floor.max(f); low = ((e - el) / tall) > -12. || wide > 0.02 }
        let mut b = [Bite::round(0., 0., 1.); crate::share::MOST]; let mut n = 0; let mut veil = [1f32; NL]; for c in &self.covers { if c.skip == Some(src.id) { continue } if let Some(q) = &c.veil { if let Some(k) = q.pass(p, src.pos, wide, c.pos) { for l in 0..NL { veil[l] *= k[l] } } } else if let Some(o) = outline(p, up, src.pos, src.radius, c.pos, c.radius) { if n < b.len() { b[n] = if src.pull.is_some() { reshape(o, sq) } else { o }; n += 1 } } } for q in near.leaves { if n < b.len() { b[n] = *q; n += 1 } }
        let through = |y: f32| pass(z, (el + y as f64 * tall).min(std::f64::consts::FRAC_PI_2).sin()); let part = seen(&src.limb, floor, &b[..n], if low { Some(&through) } else { None }, self.fine.max(1)); let even = if low { [1.; NL] } else { pass(z, el.sin()) };
        if part.strips > 0 { tally(2, 1); tally(3, part.strips as u64) } tally(4, if low { part.strips as u64 } else { 1 }); let mut k = near.thin * ((REF / d).powi(2) * sq.0 * sq.1) as f32; for r in &self.rings { k *= r.pass(p, s, wide) } let mut e = ZERO; for l in 0..NL { e[l] = src.flux[l] * k * veil[l] * part.light[l] * even[l] } let q = NL / 2; let share = part.share * veil[q] * near.thin; Lit { e, dir: norm(add(s, up, part.y as f64 * tall)), share, wide: wide as f32, strips: part.strips }
    }
    /// Share of the disc left by moons and planets alone, no ground, air or cloud: for smooth fields (`shade.rs`).
    pub fn bare(&self, p: P3, i: usize) -> V { let q = self.with(&|_, _| [1.; NL], &|_| None, p, 0., i, OPEN); let v = add(self.suns[i].pos, p, -1.); let k = (dot(v, v) / (REF * REF)) as f32; let mut o = ZERO; for l in 0..NL { o[l] = if self.suns[i].flux[l] > 0. { q.e[l] * k / self.suns[i].flux[l] } else { q.share } } o }
    /// Order by light at a point, strongest first, for the wavelengths weighed by `eye`; share of the total each gives. A source below `least` fades to the coarse path, and its light is kept.
    pub fn rank(&self, p: P3, eye: &V) -> Vec<(usize, f32)> { let y: Vec<f32> = self.suns.iter().map(|s| { let v = add(s.pos, p, -1.); let k = (REF * REF / dot(v, v)) as f32; (0..NL).map(|l| s.flux[l] * eye[l]).sum::<f32>() * k }).collect(); let t: f32 = y.iter().sum(); let mut o: Vec<_> = y.iter().map(|v| v / t.max(1e-30)).enumerate().collect(); o.sort_by(|a, b| b.1.total_cmp(&a.1).then(self.suns[a.0].id.cmp(&self.suns[b.0].id))); o }
}
/// How much of a source's shadows are drawn in full, from its share of the light: 1 above 2 %, 0 below 0.5 %, smooth between.
pub fn detail(share: f32) -> f32 { let t = ((share.max(1e-9).ln() - 0.005f32.ln()) / 4f32.ln()).clamp(0., 1.); t * t * (3. - 2. * t) }
impl Ring { /// Passage through the ring toward s, averaged over the source's blur where it lands.
    pub fn pass(&self, p: P3, s: P3, wide: f64) -> f32 { let q = add(p, self.mid, -1.); let (h, m) = (dot(q, self.axis), dot(s, self.axis)); if m.abs() < 1e-6 || h * m >= 0. { return 1. } let t = -h / m; let x = add(q, s, t); let r = dot(x, x).sqrt(); let n = self.tau[0].len() as f64; let u = (r - self.r0) / self.dr; if u < -2. || u > n + 2. { return 1. } // levels hold passage straight through, averaged; slant acts as a power
        let rad = [x[0] / r, x[1] / r, x[2] / r]; let c = dot(rad, s); let blur = t * wide * (1. + (c / m).powi(2)).sqrt() * 1.2 / self.dr; let lv = blur.max(1.).log2().min(self.tau.len() as f64 - 1.001); let (i, f) = (lv as usize, lv.fract() as f32); let get = |i: usize| -> f32 { let v = &self.tau[i]; let u = (u + 0.5) / (1u64 << i) as f64 - 0.5; let j = u.floor(); let g = (u - j) as f32; let at = |j: f64| if j < 0. || j >= v.len() as f64 { 1. } else { v[j as usize] }; at(j) + (at(j + 1.) - at(j)) * g }; let a = get(i); let b = get((i + 1).min(self.tau.len() - 1)); (a + (b - a) * f).max(1e-30).powf(1. / m.abs() as f32) }
    /// Mip levels of straight passage from depths.
    pub fn levels(tau: &[f32]) -> Vec<Vec<f32>> { let mut o = vec![tau.iter().map(|t| (-t).exp()).collect::<Vec<f32>>()]; while o[o.len() - 1].len() > 8 { let v = &o[o.len() - 1]; o.push(v.chunks(2).map(|c| c.iter().sum::<f32>() / c.len() as f32).collect()) } o }
}
/// Light that gets past a planet with air to a place far behind it, against the angle between star and planet. For a point of light the bent ray by height z at closest
/// approach turns by `bend` and keeps `tr`; a beam that spreads thins as t dt / (b db / D^2). Kept as passage for a point; the star's width is summed when it is read.
pub struct Veil { pub radius: f64, /** distance the table was made for */ pub dist: f64, pub t0: f64, pub t1: f64, pub at: Vec<V> }
impl Veil {
    /// `limb`: rows (height, bend in radians, passage) from the ground up through the air.
    pub fn new(radius: f64, dist: f64, limb: &[(f64, f64, V)]) -> Veil { let top = limb[limb.len() - 1].0; let t1 = (radius + top) / dist * 1.0001; let n = 512; let mut at = vec![ZERO; n]; let t0 = t1 / n as f64; // light landed in bins of true angle: no caustic can blow up
        for w in limb.windows(2) { let m = 64; for j in 0..m { let f = (j as f64 + 0.5) / m as f64; let z = w[0].0 + (w[1].0 - w[0].0) * f; let b = radius + z; let db = (w[1].0 - w[0].0) / m as f64; let bend = w[0].1 + (w[1].1 - w[0].1) * f; let t = (b / dist - bend).abs(); let k = (t / t0) as usize; if k >= n { continue } let ring = b * db / (dist * dist) / ((k as f64 + 0.5) * t0 * t0); for l in 0..NL { at[k][l] += (ring as f32) * (w[0].2[l].max(1e-30).ln() * (1. - f as f32) + w[1].2[l].max(1e-30).ln() * f as f32).exp() } } }
        Veil { radius, dist, t0, t1, at } }
    fn point(&self, t: f64) -> V { if t >= self.t1 - self.t0 { return [1.; NL] } let u = (t / self.t0 - 0.5).max(0.); let i = (u as usize).min(self.at.len() - 2); let f = (u - i as f64).min(1.) as f32; let mut o = ZERO; for l in 0..NL { o[l] = self.at[i][l] + (self.at[i + 1][l] - self.at[i][l]) * f } o }
    /// Mean over the star's face; None when the star is clear of the planet and its air.
    pub fn pass(&self, p: P3, src: P3, wide: f64, mid: P3) -> Option<V> { let (s, c) = (norm(add(src, p, -1.)), add(mid, p, -1.)); let b = dot(c, s); if b <= 0. { return None } let x = add(c, s, -b); let t = dot(x, x).sqrt().atan2(b); if t > self.t1 + wide { return None } let mut o = ZERO; let mut w = 0.; for i in 0..6 { let r = ((i as f64 + 0.5) / 6.).sqrt(); let mu = (1. - r * r).sqrt(); let k = (1. - 0.6 * (1. - mu)) as f32; for j in 0..12 { let a = (j as f64 + 0.5) / 12. * std::f64::consts::PI; let q = (t * t + (r * wide).powi(2) + 2. * t * r * wide * a.cos()).max(0.).sqrt(); let v = self.point(q); w += k; for l in 0..NL { o[l] += k * v[l] } } } for l in 0..NL { o[l] /= w } Some(o) }
}
