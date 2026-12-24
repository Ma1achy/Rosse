//! Systems of stars and a planet as nested pairs on closed-form orbits, and the rules that say which layouts last.
//! Lengths in metres, masses in suns, times in seconds. Everything follows from the tree and the time.
use crate::air::{add, cross, dot, norm, P3};
pub const AU: f64 = 1.495_978_707e11; pub const RSUN: f64 = 6.957e8; pub const GM: f64 = 1.327_124_4e20;
/// Size, roundness, tilt, turn of the node, turn of the nearest point, share of the orbit gone at t = 0.
#[derive(Clone, Copy, Debug)] pub struct Orbit { pub a: f64, pub e: f64, pub inc: f64, pub node: f64, pub peri: f64, pub phase: f64 }
#[derive(Clone, Copy, Debug)] pub struct Body { pub id: u32, pub mass: f64, pub radius: f64, /** kelvin; 0 for a dark body */ pub temp: f64 }
#[derive(Clone, Debug)] pub enum Node { Body(Body), Pair(Box<Node>, Box<Node>, Orbit) }
/// Eccentric anomaly from the mean one: Newton from a good start, a fixed number of steps, so every machine gives the same answer.
pub fn kepler(m: f64, e: f64) -> f64 { let t = std::f64::consts::TAU; let m = (m + t / 2.).rem_euclid(t) - t / 2.; let mut x = m + e * m.sin() * (1. + e * m.cos()); if e > 0.8 { x = if m == 0. { 0. } else { std::f64::consts::PI * m.signum() } } for _ in 0..12 { let f = x - e * x.sin() - m; let g = 1. - e * x.cos(); let h = e * x.sin(); let d = -f / g; x += -f / (g + 0.5 * d * h) } x }
impl Orbit {
    pub fn period(&self, mass: f64) -> f64 { std::f64::consts::TAU * (self.a.powi(3) / (GM * mass)).sqrt() }
    /// The orbit's own axes: toward the nearest point, a quarter turn on, and square to the plane.
    pub fn axes(&self) -> (P3, P3, P3) { let (so, co) = self.node.sin_cos(); let (si, ci) = self.inc.sin_cos(); let (sw, cw) = self.peri.sin_cos(); ([co * cw - so * sw * ci, so * cw + co * sw * ci, sw * si], [-co * sw - so * cw * ci, -so * sw + co * cw * ci, cw * si], [so * si, -co * si, ci]) }
    /// Second body as seen from the first.
    pub fn at(&self, mass: f64, t: f64) -> P3 { let m = std::f64::consts::TAU * (self.phase + t / self.period(mass)); let x = kepler(m, self.e); let (p, q, _) = self.axes(); let (u, v) = (self.a * (x.cos() - self.e), self.a * (1. - self.e * self.e).sqrt() * x.sin()); [p[0] * u + q[0] * v, p[1] * u + q[1] * v, p[2] * u + q[2] * v] }
}
impl Node {
    pub fn body(id: u32, mass: f64, radius: f64, temp: f64) -> Node { Node::Body(Body { id, mass, radius, temp }) }
    pub fn pair(a: Node, b: Node, o: Orbit) -> Node { Node::Pair(Box::new(a), Box::new(b), o) }
    pub fn mass(&self) -> f64 { match self { Node::Body(b) => b.mass, Node::Pair(a, b, _) => a.mass() + b.mass() } }
    /// Every body and its place at time t, the system's middle at the origin.
    pub fn places(&self, t: f64) -> Vec<(Body, P3)> { let mut o = vec![]; self.walk(t, [0.; 3], &mut o); o }
    fn walk(&self, t: f64, c: P3, o: &mut Vec<(Body, P3)>) { match self { Node::Body(b) => o.push((*b, c)), Node::Pair(a, b, q) => { let (ma, mb) = (a.mass(), b.mass()); let m = ma + mb; let d = q.at(m, t); a.walk(t, add(c, d, -mb / m), o); b.walk(t, add(c, d, ma / m), o) } } }
    /// Whether the layout lasts; None if it does, else the first rule broken.
    pub fn trouble(&self) -> Option<String> {
        let (a, b, o) = match self { Node::Body(_) => return None, Node::Pair(a, b, o) => (a, b, o) }; if let Some(t) = a.trouble().or_else(|| b.trouble()) { return Some(t) }
        for (inner, other) in [(a, b), (b, a)] { if let Node::Pair(x, y, q) = &**inner { let small = [x, y].into_iter().find(|n| n.mass() < 0.01 * inner.mass()); let mi = q.inc; let _ = mi; let tilt = dot(q.axes().2, o.axes().2).clamp(-1., 1.).acos();
            if small.is_some() { let host = inner.mass(); let mu = other.mass() / (host + other.mass()); let lim = circumstellar(mu, o.e) * o.a; if q.a * (1. + q.e) > lim { return Some(format!("planet at {:.3} AU round one star, limit {:.3} AU", q.a / AU, lim / AU)) } }
            else if other.mass() < 0.01 * inner.mass() { let m = x.mass().min(y.mass()) / inner.mass(); let lim = circumbinary(m, q.e) * q.a; if o.a * (1. - o.e) < lim { return Some(format!("planet at {:.3} AU round a pair, limit {:.3} AU", o.a / AU, lim / AU)) } }
            else { let r = triple(other.mass() / inner.mass(), o.e, tilt); if o.a / q.a < r { return Some(format!("triple: ratio of orbits {:.2}, needs {:.2}", o.a / q.a, r)) } } } }
        let (p, q) = (a.reach(), b.reach()); if p + q > o.a * (1. - o.e) { return Some("bodies touch".into()) } None
    }
    fn reach(&self) -> f64 { match self { Node::Body(b) => b.radius, Node::Pair(a, b, o) => { let m = a.mass() + b.mass(); (o.a * (1. + o.e) * b.mass() / m + a.reach()).max(o.a * (1. + o.e) * a.mass() / m + b.reach()) } } }
}
/// Widest lasting orbit of a planet round one star of a pair, over the pair's size (Holman and Wiegert 1999, their eq. 1; mu .1-.9, e to .8).
pub fn circumstellar(mu: f64, e: f64) -> f64 { 0.464 - 0.380 * mu - 0.631 * e + 0.586 * mu * e + 0.150 * e * e - 0.198 * mu * e * e }
/// Closest lasting orbit of a planet round both stars, over the pair's size (their eq. 3; mu .1-.5, e to .7).
pub fn circumbinary(mu: f64, e: f64) -> f64 { 1.60 + 5.10 * e - 2.22 * e * e + 4.12 * mu - 4.27 * e * mu - 5.09 * mu * mu + 4.61 * e * e * mu * mu }
/// Least ratio of outer to inner orbit of a lasting triple (Mardling and Aarseth 2001), q = outer mass over the inner pair's, tilt between the orbits.
pub fn triple(q: f64, e: f64, tilt: f64) -> f64 { 2.8 / (1. - e) * ((1. + q) * (1. + e) / (1. - e).sqrt()).powf(0.4) * (1. - 0.3 * tilt / std::f64::consts::PI) }
/// Radius (suns), temperature (K) of an ordinary star from its mass: rough main-sequence powers (PRIOR), good to some 10 %.
pub fn dwarf(m: f64) -> (f64, f64) { let r = if m < 1. { m.powf(0.85) } else { m.powf(0.6) }; let l = if m < 0.43 { 0.23 * m.powf(2.3) } else { m.powi(4) }; (r, 5772. * (l / (r * r)).powf(0.25)) }
/// A cheap seeded stream.
pub struct Rand(pub u64); impl Rand { pub fn next(&mut self) -> f64 { self.0 = self.0.wrapping_add(0x9E3779B97F4A7C15); let mut z = self.0; z = (z ^ (z >> 30)).wrapping_mul(0xBF58476D1CE4E5B9); z = (z ^ (z >> 27)).wrapping_mul(0x94D049BB133111EB); (z ^ (z >> 31)) as f64 / u64::MAX as f64 } pub fn norm(&mut self) -> f64 { (-2. * self.next().max(1e-300).ln()).sqrt() * (std::f64::consts::TAU * self.next()).cos() } }
/// Stars alone, from a seed, near-solar first star: 54 % single, 34 % double, 9 % triple, 3 % more; periods round 10^5.03 days with a spread of 2.28 in the log
/// (Raghavan and others 2010). Layouts that would not last are drawn again: that is the only sorting.
pub fn seeded(seed: u64) -> Node { let mut r = Rand(seed.wrapping_mul(0xD1342543DE82EF95) ^ 0x5851F42D4C957F2D); let m0 = 0.7 + 0.5 * r.next(); let u = r.next(); let n = if u < 0.54 { 1 } else if u < 0.88 { 2 } else if u < 0.97 { 3 } else { 4 }; of(&mut r, m0, n) }
pub fn of(r: &mut Rand, m0: f64, n: usize) -> Node {
    let star = |id: u32, m: f64| { let (q, t) = dwarf(m); Node::body(id, m, q * RSUN, t) }; if n == 1 { return star(0, m0) }
    loop { let mut left: Vec<Node> = (0..n).map(|i| star(i as u32, if i == 0 { m0 } else { m0 * (0.1 + 0.9 * r.next()) })).collect(); let mut p: Vec<f64> = (1..n).map(|_| loop { let q = 5.03 + 2.28 * r.norm(); if q > 0. && q < 9. { break q } }).collect(); p.sort_by(|a, b| a.total_cmp(b));
        for (k, q) in p.iter().enumerate() { let a = left.remove(0); let i = if left.len() > 1 && k == 0 && r.next() < 0.3 { 1 } else { 0 }; let b = left.remove(i); let m = a.mass() + b.mass(); let t = 10f64.powf(*q) * 86400.; let e = if *q < 1.1 { 0. } else { 0.9 * r.next() }; let lean = if *q < 4. { 0.15 } else { 1.2 } * r.next(); let o = Orbit { a: (GM * m * (t / std::f64::consts::TAU).powi(2)).cbrt(), e, inc: lean, node: 6.283 * r.next(), peri: 6.283 * r.next(), phase: r.next() }; left.insert(0, Node::pair(a, b, o)); if k == 0 && i == 1 { let c = left.remove(1); left.push(c) } }
        let s = left.remove(0); if s.trouble().is_none() { return s } }
}
/// Reach of a star's own grip over the pair's distance (Eggleton 1983); q: its mass over the other's.
pub fn roche(q: f64) -> f64 { let c = q.cbrt(); 0.49 * c * c / (0.6 * c * c + (1. + c).ln()) }
/// Half-axes of a star pulled by a companion of mass ratio q = other / this at distance d: along the line, across it. First order in the tide, middle-heavy star.
pub fn pulled(radius: f64, q: f64, d: f64) -> (f64, f64) { let t = q * (radius / d).powi(3); (1. + t, 1. - 0.5 * t) }
/// A frame turning with a planet: `spin` rad/s about `pole`, noon meridian at `turn` for t = 0. Rows are the planet's x, y, z axes.
#[derive(Clone, Copy)] pub struct Spin { pub pole: P3, pub rate: f64, pub turn: f64 }
impl Spin { pub fn frame(&self, t: f64) -> [P3; 3] { let z = norm(self.pole); let a = if z[2].abs() > 0.9 { [1., 0., 0.] } else { [0., 0., 1.] }; let x0 = norm(add(a, z, -dot(a, z))); let y0 = cross(z, x0); let (s, c) = (self.turn + self.rate * t).sin_cos(); let x = [x0[0] * c + y0[0] * s, x0[1] * c + y0[1] * s, x0[2] * c + y0[2] * s]; [x, cross(z, x), z] } pub fn seen_from(&self, t: f64, v: P3) -> P3 { let f = self.frame(t); [dot(f[0], v), dot(f[1], v), dot(f[2], v)] } }
