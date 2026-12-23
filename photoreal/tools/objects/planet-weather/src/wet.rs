//! What rain does to ground: how wet a place is now, how a wet surface reflects, where water stands. No history is kept anywhere:
//! every number is a function of place and time.
use crate::drops::Fluid;

// ------------------------------------------------------------------ how wet, now
/// How wet a place is. `film` 0..1: share of the surface under a mirror of water. `pores` 0..1: how full the top millimetres are.
/// `run` m: water that has neither soaked in nor dried, as a depth over the ground it fell on; it is what fills puddles. `snow` m of water lying as snow.
#[derive(Clone, Copy, Default, Debug)] pub struct Soak { pub film: f32, pub pores: f32, pub run: f32, pub snow: f32 }
/// Memory of a place: how long film, pores and puddles last, s; soaking, mm/h. Warm wind shortens all three (OURS, from daily drying of 2 to 6 mm).
#[derive(Clone, Copy)] pub struct Memory { pub film: f64, pub pores: f64, pub pool: f64, pub soak: f64 }
pub const ROCK: Memory = Memory { film: 420., pores: 2400., pool: 9000., soak: 0.6 };
pub const SOIL: Memory = Memory { film: 240., pores: 14400., pool: 6000., soak: 4. };
pub const SAND: Memory = Memory { film: 60., pores: 9000., pool: 900., soak: 60. };
/// Weighted past of the rain, mm: int R(t - a) exp(-a / tau) da for the three memories.
pub fn soak_of(film: f64, pores: f64, pool: f64) -> Soak { Soak { film: (1. - (-film / 0.10).exp()) as f32, pores: (1. - (-pores / 1.6).exp()) as f32, run: (pool.max(0.) * 1e-3) as f32, snow: 0. } }
/// Rain of one rate that began `began` s ago and ended `ended` s ago (0: still falling). Closed form.
pub fn after(m: &Memory, rate: f64, began: f64, ended: f64) -> Soak { let g = |tau: f64, r: f64| r / 3600. * tau * ((-ended / tau).exp() - (-began / tau).exp()); soak_of(g(m.film, rate), g(m.pores, rate), g(m.pool, (rate - m.soak).max(0.))) }
/// The same for weather carried by the wind. A pattern R0 that drifts with speed u has rained on a place exactly what now lies upwind of it, so the
/// integral over the past is an integral along the wind, and an exponential memory makes it one multiply and one add a texel, walked downwind.
/// `rain` mm/h on n x n texels of `t` m; u, v m/s. Returns for each texel the integral with memory `tau` s, mm. EXACT for weather that drifts unchanged.
pub fn past(rain: &[f32], n: usize, t: f64, u: f64, v: f64, tau: f64, less: f32) -> Vec<f32> {
    let mut o = vec![0f32; n * n]; let s = u.hypot(v).max(0.05); let row = v.abs() > u.abs(); let q = u.abs().max(v.abs()) / s; let step = t / q / s; let keep = (-step / tau).exp() as f32; let gain = (tau * (1. - (-step / tau).exp()) / 3600.) as f32; let (du, dv) = (u / s / q, v / s / q); let fwd = if row { v > 0. } else { u > 0. };
    // what fell on a place `step` s ago has since been carried one row downwind, and is read there: walk from the downwind edge
    for a in 0..n { let a = if fwd { n - 1 - a } else { a }; for b in 0..n { let k = if row { a * n + b } else { b * n + a }; let r = (rain[k] - less).max(0.); let p = if fwd { a as i64 + 1 } else { a as i64 - 1 }; let z = b as f64 + (if row { du } else { dv }); let was = if p < 0 || p >= n as i64 { r * (tau / 3600.) as f32 } else { let z = z.clamp(0., n as f64 - 1.001); let j = z as usize; let f = (z - j as f64) as f32; let g = |j: usize| o[if row { p as usize * n + j } else { j * n + p as usize }]; g(j) * (1. - f) + g(j + 1) * f }; o[k] = r * gain + was * keep } } o
}

// ------------------------------------------------------------------ how it reflects
/// Mean Fresnel reflection of even light from outside a surface of index n (fit, under 1 % for n 1.2 to 1.6), and from inside.
pub fn even(n: f32) -> (f32, f32) { let i = -1.4399 / (n * n) + 0.7099 / n + 0.6681 + 0.0636 * n; (1. - (1. - i) * n * n, i) }
/// Reflectance of a wet surface at one wavelength from its dry one. Two effects, both physical:
/// water in the pores bends light forward from grain to grain, so it travels deeper before it turns back (scattering falls by up to 0.35 `porous`, a constant FITTED to wet sand at about half of dry; Kubelka and Munk's
/// law gives the new reflectance; after Twomey et al. 1986); and a film sends part of the light that leaves the surface back down on it (Angstrom 1925, Lekner and Dorf 1988).
pub fn wet(a: f32, w: &Soak, porous: f32, n: f32) -> f32 {
    let a = a.clamp(0.002, 0.98); let ks = (1. - a) * (1. - a) / (2. * a) / (1. - 0.35 * porous * w.pores); let b = 1. + ks - (ks * ks + 2. * ks).sqrt(); let (o, i) = even(n); let f = (1. - o) * b * (1. - i) / (1. - b * i); /* damp ground whose film has gone is still dark */ b + (f - b) * w.film
}
/// Share of `porous` for what the ground is made of.
pub const POROUS: [(&str, f32); 6] = [("rock", 0.25), ("sand", 0.75), ("soil", 0.90), ("bark", 0.85), ("leaf", 0.05), ("snow", 0.55)];
/// Fresnel reflection of unpolarised light, c the cosine to the normal, n the index.
pub fn fresnel(c: f32, n: f32) -> f32 { let c = c.clamp(0., 1.); let g = (n * n - 1. + c * c).sqrt(); let a = (g - c) / (g + c); let b = (c * (g + c) - 1.) / (c * (g - c) + 1.); 0.5 * a * a * (1. + b * b) }

// ------------------------------------------------------------------ where it stands
/// Hollows of a height map and how they nest: which spills into which, at what height, how much each holds and how much ground drains to it.
/// Built once for a page (sort, then one pass); any amount of water is then placed in time proportional to the number of hollows.
pub struct Hollows { pub n: usize, node: Vec<Node>, of: Vec<u32>, h: Vec<f32> }
struct Node { kids: Option<(u32, u32)>, up: u32, /** height at which it was born, and at which it spills */ from: f32, brim: f32, /** ground that drains here, texels (leaves) */ feed: f32, /** water at `from` and texels under it then */ v0: f64, a0: f64, own: Vec<f32>, sum: Vec<f64>, open: bool }
const OUT: u32 = 0; const NONE: u32 = u32::MAX;
impl Node { fn new(from: f32, kids: Option<(u32, u32)>, v0: f64, a0: f64) -> Node { Node { kids, up: NONE, from, brim: f32::INFINITY, feed: 0., v0, a0, own: vec![], sum: vec![], open: false } }
    /// Water (texel area x m) that stands here when the level is z.
    fn holds(&self, z: f32) -> f64 { let k = self.own.partition_point(|q| *q < z); self.v0 + self.a0 * (z - self.from) as f64 + k as f64 * z as f64 - if k > 0 { self.sum[k - 1] } else { 0. } }
    fn level(&self, v: f64) -> f32 { let (mut a, mut b) = (self.from, if self.brim.is_finite() { self.brim } else { self.from + 100. }); for _ in 0..36 { let m = 0.5 * (a + b); if self.holds(m) < v { a = m } else { b = m } } 0.5 * (a + b) } }
impl Hollows {
    pub fn new(h: &[f32], n: usize) -> Hollows {
        let m = n * n; let mut order: Vec<u32> = (0..m as u32).collect(); order.sort_unstable_by(|a, b| h[*a as usize].total_cmp(&h[*b as usize]).then(a.cmp(b)));
        let mut node = vec![Node::new(f32::NEG_INFINITY, None, 0., 0.)]; node[0].open = true; let mut root: Vec<u32> = vec![0]; let mut of = vec![NONE; m]; let mut leaf = vec![NONE; m];
        fn find(r: &mut Vec<u32>, mut a: u32) -> u32 { while r[a as usize] != a { r[a as usize] = r[r[a as usize] as usize]; a = r[a as usize] } a }
        for &c in &order { let c = c as usize; let (x, y) = (c % n, c / n); let z = h[c]; let mut seen: [u32; 9] = [NONE; 9]; let mut k = 0; let (mut best, mut to) = (0f32, NONE);
            if x == 0 || y == 0 || x + 1 == n || y + 1 == n { seen[0] = OUT; k = 1; to = OUT; best = 1e9 }
            for (dx, dy, w) in [(-1i32, 0i32, 1f32), (1, 0, 1.), (0, -1, 1.), (0, 1, 1.), (-1, -1, 0.7071), (1, -1, 0.7071), (-1, 1, 0.7071), (1, 1, 0.7071)] { let (a, b) = (x as i32 + dx, y as i32 + dy); if a < 0 || b < 0 || a >= n as i32 || b >= n as i32 { continue } let q = b as usize * n + a as usize; if of[q] == NONE { continue } let r = find(&mut root, of[q]); if !seen[..k].contains(&r) { seen[k] = r; k += 1 } let s = (z - h[q]) * w; if s > best || to == NONE { best = s; to = leaf[q] } }
            let me = if k == 0 { let id = node.len() as u32; node.push(Node::new(z, None, 0., 0.)); root.push(id); to = id; id } else { let mut a = seen[0]; for i in 1..k { let b = seen[i]; let (oa, ob) = (node[a as usize].open, node[b as usize].open); if oa && ob { root[b.max(a) as usize] = a.min(b); a = a.min(b); continue }
                    if oa || ob { let (o, s) = if oa { (a, b) } else { (b, a) }; node[s as usize].brim = z; root[s as usize] = o; a = o; continue }
                    let id = node.len() as u32; let f = |q: &Node| (q.holds(z), q.a0 + q.own.len() as f64); let (va, vb) = (f(&node[a as usize]), f(&node[b as usize])); node.push(Node::new(z, Some((a, b)), va.0 + vb.0, va.1 + vb.1)); root.push(id); for q in [a, b] { node[q as usize].brim = z; node[q as usize].up = id; root[q as usize] = id } a = id } a };
            of[c] = me; leaf[c] = to; if to != OUT { node[to as usize].feed += 1. } if !node[me as usize].open { let q = &mut node[me as usize]; let s = q.sum.last().copied().unwrap_or(0.) + z as f64; q.own.push(z); q.sum.push(s) } }
        Hollows { n, node, of, h: h.to_vec() }
    }
    pub fn count(&self) -> usize { self.node.len() - 1 }
    /// Height of the water over every texel when `run` metres have run off the ground (NaN: none stands there). What does not fit runs over the brim into the neighbour,
    /// and two full neighbours become one: puddles grow, join, and shrink from their edges as `run` falls.
    pub fn fill(&self, run: f32) -> Vec<f32> {
        let k = self.node.len(); let mut take = vec![0f64; k]; let mut level = vec![f32::NAN; k]; let cap: Vec<f64> = self.node.iter().map(|q| if q.brim.is_finite() { q.holds(q.brim) } else { 0. }).collect();
        for i in 1..k { let q = &self.node[i]; if let Some((a, b)) = q.kids { take[i] = take[a as usize] + take[b as usize] } else { take[i] = (q.feed * run) as f64 } }
        for i in (1..k).rev() { let q = &self.node[i]; if q.open { continue } let v = if q.up == NONE { take[i].min(cap[i]) } else { take[i] }; take[i] = v; if q.up != NONE && !level[q.up as usize].is_nan() { level[i] = level[q.up as usize]; continue }
            match q.kids { Some((a, b)) if v < q.v0 - 1e-9 => { let (a, b) = (a as usize, b as usize); let (mut x, mut y) = (take[a], take[b]); let s = v / (x + y).max(1e-12); x *= s; y *= s; if x > cap[a] { y += x - cap[a]; x = cap[a] } if y > cap[b] { x = (x + y - cap[b]).min(cap[a]); y = cap[b] } take[a] = x; take[b] = y } _ => if v > 0. { level[i] = q.level(v) } } }
        (0..self.n * self.n).map(|c| { let l = level[self.of[c] as usize]; if self.of[c] != OUT && l > self.h[c] { l } else { f32::NAN } }).collect()
    }
}

// ------------------------------------------------------------------ rings on water
/// Slopes of still water under falling drops: a repeating tile of n x n texels of `t` m, made new for any time from the drops of the last second.
pub struct Rings { pub n: usize, pub t: f64, pub mips: Vec<Vec<[f32; 2]>>, /** mean square slope of the tile along one axis, and what each mip has kept */ pub all: f32, pub kept: Vec<f32>, pub drops: usize }
/// Slope of one ring by distance and age, for a drop of 1 kg m/s-free unit energy: rows of age.
pub struct Ring { nr: usize, nt: usize, dr: f64, dt: f64, v: Vec<f32> }
fn j1(x: f64) -> f64 { let a = x.abs(); let r = if a < 8. { let y = x * x; x * (72362614232. + y * (-7895059235. + y * (242396853.1 + y * (-2972611.439 + y * (15704.4826 - 30.16036606 * y))))) / (144725228442. + y * (2300535178. + y * (18583304.74 + y * (99447.43394 + y * (376.9991397 + y))))) } else { let z = 8. / a; let y = z * z; let q = a - 2.356194491; let p = 1. + y * (0.183105e-2 + y * (-0.3516396496e-4 + y * 0.2457520174e-5)); let s = 0.04687499995 + y * (-0.2002690873e-3 + y * 0.8449199096e-5); (0.636619772 / a).sqrt() * (q.cos() * p - z * q.sin() * s) * x.signum() }; r }
impl Ring {
    /// Linear waves of gravity and surface tension on water `deep` m deep, started by a push over the drop's own width (Lamb's impulse; EXACT for small waves),
    /// damped by viscosity `nu` m2/s. Scaled so that the whole wave holds one joule.
    pub fn new(f: &Fluid, d: f64, deep: f64, nu: f64) -> Ring { let (nr, nt, dr, dt) = (160usize, 64usize, 0.0012, 0.011); let a = 1.3 * d; let g = f.g; let s = f.sigma / f.rho; let nk = 420; let dk = 2200. / nk as f64; let ks: Vec<(f64, f64, f64)> = (0..nk).map(|i| { let k = (i as f64 + 0.5) * dk; let w = ((g * k + s * k * k * k) * (k * deep).tanh()).sqrt(); /* impulse: elevation grows as k tanh(kh) / w sin(wt) */ (k, w, (-(k * a).powi(2) / 4.).exp() * k * (k * deep).tanh() / w * k * dk) }).collect(); let mut v = vec![0f32; nr * nt];
        for j in 0..nt { let t = (j as f64 + 0.5) * dt; for i in 0..nr { let r = i as f64 * dr; let mut e = 0.; for &(k, w, c) in &ks { let q = 2. * nu * k * k * t; if q > 12. { break } e -= c * k * j1(k * r) * (w * t).sin() * (-q).exp() } v[j * nr + i] = e as f32 } }
        // energy: twice that in the spectrum's potential part, 2 pi k dk (rho g + sigma k^2) |A|^2 / 2 with sin^2 -> 1/2, doubled for motion
        let e: f64 = ks.iter().map(|&(k, _, c)| { let am = c / (k * dk); std::f64::consts::TAU * k * dk * (f.rho * g + f.sigma * k * k) * am * am * 0.5 }).sum(); let q = (1. / e).sqrt() as f32; for x in v.iter_mut() { *x *= q } Ring { nr, nt, dr, dt, v } }
    pub fn slope(&self, r: f64, t: f64) -> f32 { let (u, w) = (r / self.dr, (t / self.dt - 0.5).max(0.)); let (i, j) = (u as usize, w as usize); if i + 1 >= self.nr || j + 1 >= self.nt { return 0. } let (a, b) = ((u - i as f64) as f32, (w - j as f64) as f32); let g = |i: usize, j: usize| self.v[j * self.nr + i]; (g(i, j) * (1. - a) + g(i + 1, j) * a) * (1. - b) + (g(i, j + 1) * (1. - a) + g(i + 1, j + 1) * a) * b }
}
pub fn hash(a: u32, b: u32) -> u32 { let mut h = a.wrapping_mul(0x9e3779b9) ^ b.wrapping_mul(0x85ebca6b); h ^= h >> 15; h = h.wrapping_mul(0x2c1b3c6d); h ^= h >> 12; h = h.wrapping_mul(0x297a2d39); h ^ (h >> 15) }
pub fn rnd(a: u32, b: u32) -> f64 { hash(a, b) as f64 / 4294967296. }
/// Share of a drop's motion that goes into waves which travel away (OURS; the rest is splash, swirl and heat).
pub const TO_WAVES: f64 = 0.02;
/// Sizes of drops that make rings of their own, and the number of a class that lands on one m2 in a second.
pub fn classes(f: &Fluid, r: f64) -> Vec<(f64, f64)> { let (n0, l) = f.sizes(r); let top = f.largest(); let k = 6; (0..k).map(|i| { let (a, b) = (0.12 * top * (8.3f64).powf(i as f64 / k as f64), 0.12 * top * (8.3f64).powf((i + 1) as f64 / k as f64)); let d = (a * b).sqrt(); (d, n0 / l * ((-l * a).exp() - (-l * b).exp()) * f.fall(d)) }).collect() }
impl Rings {
    pub fn new(f: &Fluid, ring: &[Ring], rate: f64, time: f64, n: usize, t: f64) -> Rings {
        let size = n as f64 * t; let mut m = vec![[0f32; 2]; n * n]; let mut drops = 0; for (c, (d, per)) in classes(f, rate).into_iter().enumerate() { let g = &ring[c]; let life = g.dt * g.nt as f64; let flow = per * size * size; if flow <= 0. { continue } let (a, b) = (((time - life) * flow).floor() as i64, (time * flow).ceil() as i64); let e = (TO_WAVES * 0.5 * f.rho * std::f64::consts::PI / 6. * d.powi(3) * f.fall(d).powi(2)).sqrt() as f32;
            for i in a..b { let id = i as u32; let s = 77 + c as u32 * 5; let age = time - (i as f64 + rnd(id, s)) / flow; if age <= 0. || age >= life { continue } drops += 1; let (x, y) = (rnd(id, s + 1) * n as f64, rnd(id, s + 2) * n as f64); let j = ((age / g.dt) as usize).min(g.nt - 1); /* how far this ring reaches */ let reach = ((0.02 + age * 0.55).min(g.dr * (g.nr - 2) as f64) / t).min(n as f64 * 0.49) as i64; let _ = j; for v in -reach..=reach { for u in -reach..=reach { let (qx, qy) = (x.floor() + u as f64 + 0.5 - x, y.floor() + v as f64 + 0.5 - y); let r = qx.hypot(qy); if r > reach as f64 || r < 0.3 { continue } let q = g.slope(r * t, age) * e; let k = ((y as i64 + v).rem_euclid(n as i64) as usize) * n + (x as i64 + u).rem_euclid(n as i64) as usize; m[k][0] += q * (qx / r) as f32; m[k][1] += q * (qy / r) as f32 } } } }
        let var = |m: &Vec<[f32; 2]>| m.iter().map(|q| q[0] * q[0] + q[1] * q[1]).sum::<f32>() / m.len() as f32 * 0.5; let mut mips = vec![m]; let mut k = n; while k > 4 { let p = mips.last().unwrap(); let h = k / 2; mips.push((0..h * h).map(|q| { let (x, y) = (q % h * 2, q / h * 2); let mut o = [0f32; 2]; for a in 0..2 { o[a] = 0.25 * (p[y * k + x][a] + p[y * k + x + 1][a] + p[(y + 1) * k + x][a] + p[(y + 1) * k + x + 1][a]) } o }).collect()); k = h } let kept: Vec<f32> = mips.iter().map(var).collect(); Rings { n, t, all: kept[0], kept, mips, drops }
    }
    /// Slopes at a place for a footprint, and the mean square slope along one axis that the footprint hides.
    pub fn at(&self, x: f64, y: f64, fp: f64) -> ([f32; 2], f32) { let l = (fp / self.t).log2().clamp(0., self.mips.len() as f64 - 1.001); let i = l as usize; let f = (l - i as f64) as f32; let g = |i: usize| -> [f32; 2] { let n = self.n >> i; let s = self.t * (1 << i) as f64; let (u, v) = (x / s - 0.5, y / s - 0.5); let (a, b) = (u.floor(), v.floor()); let (fu, fv) = ((u - a) as f32, (v - b) as f32); let q = |p: i64, r: i64| self.mips[i][(r.rem_euclid(n as i64) as usize) * n + p.rem_euclid(n as i64) as usize]; let (a, b) = (a as i64, b as i64); let (c, d, e, h) = (q(a, b), q(a + 1, b), q(a, b + 1), q(a + 1, b + 1)); [0, 1].map(|k| (c[k] * (1. - fu) + d[k] * fu) * (1. - fv) + (e[k] * (1. - fu) + h[k] * fu) * fv) }; let (a, b) = (g(i), g(i + 1)); ([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f], (self.all - self.kept[i] - (self.kept[i + 1] - self.kept[i]) * f).max(0.)) }
}
