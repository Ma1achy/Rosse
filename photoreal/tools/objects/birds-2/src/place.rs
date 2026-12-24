//! Where a bird is: water, mist, reeds, twigs, and the stuff they are made of.
use rosse_feathers::pigment::*;
use crate::{m::*, mesh::*};
/// Still water with a light ripple, and rings that spread from given points.
#[derive(Clone)] pub struct Water { pub z: f32, pub murk: f32, /** Slope of the wind's ripple. */ pub rough: f32, pub seed: f32, /** Place, age as reach (m), height (m), length of a wave (m). */ pub rings: Vec<(V, f32, f32, f32)> }
impl Water {
    pub fn high(&self, x: f32, y: f32, fine: bool) -> f32 { let mut h = 0.0; let r = self.rough; if r > 0.0 { h += r * 0.060 * noise(V(x * 2.3 + self.seed, y * 3.1, 0.3)) + r * 0.020 * noise(V(x * 7.0 + 0.4 * y, y * 9.0, self.seed)); if fine { h += r * 0.0055 * noise(V(x * 25.0 + y * 6.0, y * 31.0, self.seed + 5.0)); } }
        for (c, reach, a, l) in &self.rings { let d = (x - c.0).hypot(y - c.1); if d < reach + l { let k = 6.2831853 / l; let env = smooth(reach + l, reach - 0.5 * l, d) * smooth(-0.1 * reach, reach * 0.8, d) / (1.0 + 2.5 * d / l.max(0.02) * 0.12); h += a * env * (k * (d - reach)).cos(); } } h }
    pub fn hit(&self, o: V, d: V, _under: bool) -> f32 { if d.2.abs() < 1e-7 { return f32::MAX; } let mut t = (self.z - o.2) / d.2; if t <= 1e-6 { return f32::MAX; } if t < 60.0 { for _ in 0..3 { let p = o + d * t; let e = p.2 - self.z - self.high(p.0, p.1, false); let q = t - e / d.2; if (q - t).abs() > 0.25 * t { break; } t = q; } } if t > 1e-6 { t } else { f32::MAX } }
    pub fn normal(&self, p: V, t: f32) -> V { let e = 0.0006 + 0.0006 * t; let g = |a: f32, b: f32| self.high(p.0 + a, p.1 + b, t < 12.0); V((g(-e, 0.0) - g(e, 0.0)) / (2.0 * e), (g(0.0, -e) - g(0.0, e)) / (2.0 * e), 1.0).unit() }
}
/// Look, roughness, shine, whether light passes, normal.
pub fn stuff(k: Kind, uv: [f32; 2], p: V, n: V, who: usize, b: Bands) -> (Look, f32, f32, bool, V) {
    let bump = |s: V, deep: f32, oct: i32| { let f = |q: V| fbm(V(q.0 * s.0, q.1 * s.1, q.2 * s.2), oct); let e = 0.25 / s.0.max(s.1).max(s.2); let g = V(f(p + V(e, 0.0, 0.0)) - f(p - V(e, 0.0, 0.0)), f(p + V(0.0, e, 0.0)) - f(p - V(0.0, e, 0.0)), f(p + V(0.0, 0.0, e)) - f(p - V(0.0, 0.0, e))) * (deep / (2.0 * e)); (n - (g - n * g.dot(n))).unit() };
    let own = Rng::new(who as u64, 77).u(); let l = |d: Dose| look(&d, b, 1.0, 0.0);
    match k {
        Kind::Bark => { let a = fbm(p * 70.0, 4); let moss = smooth(0.10, 0.34, fbm(p * 26.0 + V::all(3.0), 4) + 0.30 * n.2); let d = Dose::mel(1.5 + 1.6 * sat(0.5 + a * 1.5), 0.35).mix(Dose { eu: 0.8, yellow: 0.9, ..Default::default() }, moss); (l(d), 0.75, 0.25, false, bump(V::all(230.0), 0.0016, 4)) }
        Kind::Reed => { let v = noise(V(uv[0] * 260.0, own * 9.0, 0.0)); let dead = smooth(0.62, 0.95, uv[1] + 0.35 * own); let d = Dose { eu: 0.35 + 0.15 * v, yellow: 0.75, ph: 0.10, ..Default::default() }.mix(Dose { eu: 0.25, ph: 0.22, yellow: 0.12, ..Default::default() }, dead); (l(d), 0.5, 0.5, true, n) }
        Kind::Dry => { let v = noise(V(uv[0] * 200.0, uv[1] * 9.0, own * 9.0)); (l(Dose { eu: 0.16 + 0.12 * v + 0.2 * own, ph: 0.20 + 0.15 * own, yellow: 0.12, ..Default::default() }), 0.5, 0.45, true, n) }
        Kind::Leaf => (l(Dose { eu: 0.35 + 0.3 * own, yellow: 0.9, ..Default::default() }), 0.42, 0.7, true, n),
        Kind::Far => { let a = fbm(p * 0.35, 4); (l(Dose { eu: 2.6 - 2.2 * a, yellow: 1.5, ph: 0.2, ..Default::default() }), 0.8, 0.1, false, bump(V::all(0.9), 0.5, 3)) }
        Kind::Mud => (l(Dose::mel(2.4, 0.6)), 0.5, 0.6, false, bump(V::all(60.0), 0.004, 5)),
        Kind::Stone => { let a = fbm(p * 40.0, 4); (l(Dose::mel(0.9 + a, 0.15)), 0.7, 0.4, false, bump(V::all(90.0), 0.002, 4)) }
        _ => (l(Dose::eu(1.0)), 0.6, 0.3, false, n),
    }
}
/// A twig along points with knots, bark and a few side shoots.
pub fn twig(m: &mut Mesh, pts: &[(V, f32)], seed: u64) { let from = m.p.len(); let s = seed as f32 * 3.7; m.tube(pts, V(0.0, 0.0, 1.0), 420, 56, Kind::Bark, &|u, v| { let a = v * 6.2831853; let q = V(u * 26.0, a.cos() * 1.6, a.sin() * 1.6 + s); 1.0 + 0.16 * fbm(q, 4) + 0.05 * fbm(V(u * 160.0, a.cos() * 6.0, a.sin() * 6.0 + s), 3) }); m.mark(m.who.len() - 0, 0); let _ = from; }
/// One blade: root, way it leans, height, width at the foot, how far it bends over, with a fold along the middle.
pub fn blade(m: &mut Mesh, root: V, lean: V, high: f32, wide: f32, droop: f32, kind: Kind, who: u16, thin: usize) { let start = m.who.len(); let flat = V(lean.0, lean.1, 0.0); let dir = if flat.len() < 1e-4 { V(1.0, 0.0, 0.0) } else { flat.unit() }; let side = V(-dir.1, dir.0, 0.0); m.grid(thin, 3, false, kind, &|u, v| { let a = u * u * droop; let c = root + V(0.0, 0.0, 1.0) * (high * (u - 0.28 * a * u)) + dir * (high * (flat.len() * u + 0.62 * a * u)); let w = wide * (1.0 - u.powf(2.6)) * (0.7 + 0.6 * (3.14 * (u * 0.8 + 0.1)).sin()); c + side * ((v - 0.5) * w) + dir * (0.25 * w * (1.0 - (2.0 * v - 1.0).abs())) }); m.mark(start, who); }
/// A reed: stem, leaves off both sides, a plume on some.
pub fn reed(m: &mut Mesh, root: V, high: f32, r: &mut Rng, near: bool) { let who = 1000 + (r.u() * 60000.0) as u16; let start = m.who.len(); let lean = V(r.u() - 0.5, r.u() - 0.5, 0.0) * 0.16; let k = if near { 9 } else { 5 }; let bend = V(r.u() - 0.5, r.u() - 0.5, 0.0) * 0.22; let at = |u: f32| root + V(0.0, 0.0, 1.0) * (high * u) + lean * (high * u) + bend * (high * u * u); let pts: Vec<(V, f32)> = (0..k).map(|i| { let u = i as f32 / (k - 1) as f32; (at(u), 0.0042 * (1.0 - 0.6 * u)) }).collect(); let dry = r.u() < 0.55; let kd = if dry { Kind::Dry } else { Kind::Reed }; m.tube(&pts, V(1.0, 0.0, 0.0), if near { 24 } else { 10 }, if near { 8 } else { 5 }, kd, &|_, _| 1.0); m.mark(start, who);
    let n = 5 + (r.u() * 4.0) as usize; for i in 0..n { let u = 0.22 + 0.72 * (i as f32 + r.u() * 0.6) / n as f32; let a = r.u() * 0.9 + if i % 2 == 0 { 0.0 } else { 3.14 }; let l = 0.45 + 0.25 * r.u(); blade(m, at(u), V(a.cos(), a.sin(), 0.0) * (0.16 + 0.22 * r.u()), l * (0.70 + 0.4 * r.u()), 0.012 + 0.009 * r.u(), 0.10 + 0.75 * r.u() * r.u(), kd, who, if near { 14 } else { 7 }); }
    if r.u() < 0.5 { let top = at(1.0); let start = m.who.len(); for i in 0..if near { 90 } else { 26 } { let u = r.u(); let a = 0.6 + 0.5 * r.u() - 0.25; let p = top - V(0.0, 0.0, 1.0) * (0.02) + V(0.02, 0.01, 1.0) * (u * 0.20); let d = V(a.cos() * 0.5 + 0.2 * (r.u() - 0.5), a.sin() * 0.4 + 0.3 * (r.u() - 0.5), 0.35 - 0.5 * r.u()); blade(m, p, d * 0.8, 0.055 * (1.2 - u) + 0.01, 0.0035, 1.2, Kind::Dry, who, 4); let _ = i; } m.mark(start, who); } }
