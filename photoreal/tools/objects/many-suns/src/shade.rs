//! Sky light inside a moon's shadow. Light scattered twice or more has wandered sideways first, so under a small shadow it comes from the lit land round it.
//! `Wander`: how far, found once per air by following light backward (chance paths); `Soft`: the share of a source's light, spread by that distance, against the
//! distance from the shadow's middle. A few kilobytes, made again when the bodies move. APPROXIMATE: even air, haze taken as scattering evenly after its forward
//! peak is put back in the beam, the same spread in every direction round the shadow's line.
use crate::air::*; use crate::suns::List;
pub const Q: usize = 32;
/// Share k of the wandered light: its weight, and the part of all light nearer than its middle. Shares shrink outward: the last ones light the middle of a total eclipse.
pub fn part(k: usize) -> (f64, f64) { let (a, b, m) = (1. - k as f64 / Q as f64, 1. - (k + 1) as f64 / Q as f64, 1. - (k as f64 + 0.5) / Q as f64); (a.powi(3) - b.powi(3), 1. - m.powi(3)) }
/// Middle distances of the Q shares of the wandered light, metres across the star's direction: [kind][star height][wavelength].
/// kind 0: light on the ground from the whole sky; 1: light scattered twice or more.
#[derive(Clone)] pub struct Wander { pub el: Vec<f64>, pub q: [Vec<[[f32; NL]; Q]>; 2] }
struct R(u64); impl R { fn f(&mut self) -> f64 { self.0 ^= self.0 << 13; self.0 ^= self.0 >> 7; self.0 ^= self.0 << 17; (self.0 >> 11) as f64 / (1u64 << 53) as f64 } }
impl Wander {
    pub fn new(a: &Air, paths: usize) -> Wander {
        let el: Vec<f64> = vec![6., 20., 60.]; let ls = [0usize, 3, 6, 10, 15]; let n = el.len() * ls.len(); let got: Vec<std::sync::Mutex<[Vec<(f32, f32)>; 2]>> = (0..n * 16).map(|_| std::sync::Mutex::new([vec![], vec![]])).collect();
        par(n * 16, |job| { let k = job % n; let (e, l) = (el[k / ls.len()].to_radians(), ls[k % ls.len()]); let s = [e.cos(), 0., e.sin()]; let mut r = R(0x9E3779B97F4A7C15u64.wrapping_mul(job as u64 * 7 + 3)); let mut out = [vec![], vec![]];
            let most = (0..200).map(|i| a.local((a.top * (i as f64 / 199.).powi(2)) as f32).ext[l] as f64).fold(0., f64::max) * 1.05; let scale = 1. / most;
            for _ in 0..paths / 16 { let mut p = [0., 0., a.r + 1.]; let c = r.f().sqrt(); let t = std::f64::consts::TAU * r.f(); let q = (1. - c * c).sqrt(); let mut d = [q * t.cos(), q * t.sin(), c]; let mut w = 1f64; let mut order = 0;
                'path: for _ in 0..40 { // free flight by trial: thin air is skipped by chance, exactly
                    loop { let step = -(1. - r.f()).ln() * scale; let (b, rr) = (dot(p, d), dot(p, p)); let k = b * b - rr + a.r * a.r; let hit = if b < 0. && k > 0. { -b - k.sqrt() } else { f64::INFINITY };
                        if hit < step { p = add(p, d, hit); let u = norm(p); p = [u[0] * (a.r + 1.), u[1] * (a.r + 1.), u[2] * (a.r + 1.)]; let m = dot(u, s); w *= a.albedo[l] as f64; if m > 0. { put(&mut out, order, w * m / std::f64::consts::PI * a.lit(0., m)[l] as f64, &p, s, a.r) } let c = r.f().sqrt(); let t = std::f64::consts::TAU * r.f(); let q = (1. - c * c).sqrt(); let x = norm(cross(u, [0.3, 0.9, 0.1])); let y = cross(u, x); d = add(add([u[0] * c, u[1] * c, u[2] * c], x, q * t.cos()), y, q * t.sin()); order += 1; continue }
                        p = add(p, d, step); let z = dot(p, p).sqrt() - a.r; if z > a.top { break 'path } let o = a.local(z as f32); if r.f() * most < o.ext[l] as f64 { let sca: f64 = (0..a.scat.len()).map(|c| (o.sca[c] * a.scat[c].sca[l]) as f64).sum(); w *= sca / o.ext[l] as f64; let ms = dot(p, s) / dot(p, p).sqrt(); order += 1; put(&mut out, order, w / (4. * std::f64::consts::PI) * a.lit(z, ms)[l] as f64, &p, s, a.r); break } }
                    if w < 0.02 { break } let c = 2. * r.f() - 1.; let t = std::f64::consts::TAU * r.f(); let q = (1. - c * c).sqrt(); if order > 0 { let m = dot(p, p).sqrt() - a.r; if m > 1.5 { d = [q * t.cos(), q * t.sin(), c] } } } }
            let mut g = got[job].lock().unwrap(); *g = out });
        let mut q = [vec![[[0f32; NL]; Q]; el.len()], vec![[[0f32; NL]; Q]; el.len()]]; for kind in 0..2 { for e in 0..el.len() { let mut rows = vec![]; for i in 0..ls.len() { let mut v: Vec<(f32, f32)> = (0..16).flat_map(|b| got[b * n + e * ls.len() + i].lock().unwrap()[kind].clone()).collect(); v.sort_by(|a, b| a.0.total_cmp(&b.0)); let t: f64 = v.iter().map(|x| x.1 as f64).sum(); let mut c = 0f64; let mut k = 0; let mut o = [0f32; Q]; for x in &v { c += x.1 as f64; while k < Q && c >= t * part(k).1 { o[k] = x.0; k += 1 } } rows.push(o) }
            for l in 0..NL { let i = ls.partition_point(|x| *x <= l).clamp(1, ls.len() - 1); let f = (l - ls[i - 1]) as f32 / (ls[i] - ls[i - 1]) as f32; for k in 0..Q { q[kind][e][k][l] = rows[i - 1][k] + (rows[i][k] - rows[i - 1][k]) * f } } } } Wander { el, q }
    }
    /// Kept beside the air's tables.
    pub fn kept(a: &Air, path: &str) -> Wander { let f = format!("{path}.wander2"); let el = 3; if let Ok(b) = std::fs::read(&f) { let v: Vec<f32> = b.chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect(); if v.len() == 2 * el * Q * NL { let mut w = Wander { el: vec![6., 20., 60.], q: [vec![[[0.; NL]; Q]; el], vec![[[0.; NL]; Q]; el]] }; let mut i = 0; for k in 0..2 { for e in 0..el { for q in 0..Q { for l in 0..NL { w.q[k][e][q][l] = v[i]; i += 1 } } } } return w } }
        let w = Wander::new(a, 1_200_000); let b: Vec<u8> = w.q.iter().flatten().flatten().flatten().flat_map(|x| x.to_le_bytes()).collect(); let _ = std::fs::write(f, b); w }
}
fn put(out: &mut [Vec<(f32, f32)>; 2], order: usize, w: f64, p: &P3, s: P3, r: f64) { if w <= 0. { return } let v = add(*p, [0., 0., r], -1.); let b = dot(v, s); let x = add(v, s, -b); let d = dot(x, x).sqrt() as f32; out[0].push((d, w as f32)); if order >= 2 { out[1].push((d, w as f32)) } }
/// The spread share of one source round one cover's shadow: rows by distance from the shadow's middle line.
pub struct Soft { pub mid: P3, pub dir: P3, pub far: f64, pub at: [Vec<V>; 2] }
impl Soft {
    pub const N: usize = 96;
    /// mid: any point of the shadow's middle line; the shadow is cut where that line passes `site`; dir: toward the source; el: its height there, degrees.
    pub fn new(l: &List, i: usize, w: &Wander, mid: P3, site: P3, dir: P3, el: f64, far: f64) -> Soft {
        let mid = add(mid, dir, dot(add(site, mid, -1.), dir));
        let x = norm(cross(dir, if dir[2].abs() < 0.8 { [0., 0., 1.] } else { [1., 0., 0.] })); let n = 1024; let reach = far + 3e6; let line: Vec<V> = { let mut v = vec![ZERO; n]; let o = Out::new(&mut v); par(n, |k| unsafe { o.set(k, l.bare(add(mid, x, reach * (k as f64 / (n - 1) as f64).powi(2)), i)) }); v }; let share = |d: f64, q: usize| -> f32 { let u = (d / reach).min(1.).sqrt() * (n - 1) as f64; let k = (u as usize).min(n - 2); let f = (u - k as f64) as f32; line[k][q] + (line[k + 1][q] - line[k][q]) * f };
        let k = w.el.partition_point(|e| *e <= el).clamp(1, w.el.len() - 1); let f = ((el - w.el[k - 1]) / (w.el[k] - w.el[k - 1])).clamp(0., 1.) as f32; let make = |kind: usize| -> Vec<V> { let mut v = vec![ZERO; Self::N]; let o = Out::new(&mut v); par(Self::N, |j| { let d = far * (j as f64 / (Self::N - 1) as f64).powi(2); let mut s = ZERO; for q in 0..Q { let w1 = part(q).0 as f32; for l in 0..NL { let (a, b) = (w.q[kind][k - 1][q][l], w.q[kind][k][q][l]); let r = (a + (b - a) * f) as f64; for t in 0..12 { let c = ((t as f64 + 0.5) / 12. * std::f64::consts::PI).cos(); s[l] += w1 * share((d * d + r * r + 2. * d * r * c).max(0.).sqrt(), l) } } } for l in 0..NL { s[l] /= 12. } unsafe { o.set(j, s) } }); v }; Soft { mid, dir, far, at: [make(0), make(1)] }
    }
    #[inline] pub fn read(&self, p: P3, kind: usize) -> V { let v = add(p, self.mid, -1.); let x = add(v, self.dir, -dot(v, self.dir)); let u = (dot(x, x).sqrt() / self.far).min(1.).sqrt() * (Self::N - 1) as f64; let k = (u as usize).min(Self::N - 2); let f = (u - k as f64) as f32; let t = &self.at[kind]; let mut o = ZERO; for l in 0..NL { o[l] = t[k][l] + (t[k + 1][l] - t[k][l]) * f } o }
}
