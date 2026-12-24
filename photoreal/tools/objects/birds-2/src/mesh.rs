//! Surfaces that are not feathers: skin, horn, eyes, legs, twigs, stems.
use rosse_feathers::lie::Skin;
use crate::{body::*, m::*};
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Kind { /** Skin under the coat. */ Skin, Bill, Mouth, Lid, Eye, Leg, Claw, Web, Bark, Reed, Dry, Leaf, Drop, Mud, Stone, /** Trees and hedges far out of focus. */ Far }
#[derive(Default, Clone)]
pub struct Mesh { pub p: Vec<V>, pub n: Vec<V>, /** Two numbers for the surface's own pattern. */ pub uv: Vec<[f32; 2]>, pub f: Vec<[u32; 3]>, pub kind: Vec<Kind>, /** Which bird, or which stem. */ pub who: Vec<u16> }
impl Mesh {
    pub fn join(&mut self, o: Mesh) { let k = self.p.len() as u32; self.p.extend(o.p); self.n.extend(o.n); self.uv.extend(o.uv); self.f.extend(o.f.into_iter().map(|t| [t[0] + k, t[1] + k, t[2] + k])); self.kind.extend(o.kind); self.who.extend(o.who); }
    pub fn vert(&mut self, p: V, n: V, u: f32, v: f32) -> u32 { self.p.push(p); self.n.push(n); self.uv.push([u, v]); self.p.len() as u32 - 1 }
    pub fn tri(&mut self, a: u32, b: u32, c: u32, k: Kind) { self.f.push([a, b, c]); self.kind.push(k); self.who.push(0); }
    /// A grid of points; normals from the grid itself. `ring` closes it round v.
    pub fn grid(&mut self, nu: usize, nv: usize, ring: bool, kind: Kind, f: &dyn Fn(f32, f32) -> V) {
        let base = self.p.len() as u32; let den = if ring { nv } else { nv - 1 } as f32;
        let pts: Vec<V> = (0..nu * nv).map(|i| f((i / nv) as f32 / (nu - 1) as f32, (i % nv) as f32 / den)).collect();
        let g = |i: usize, j: i32| pts[i * nv + if ring { j.rem_euclid(nv as i32) } else { j.clamp(0, nv as i32 - 1) } as usize];
        for i in 0..nu { for j in 0..nv { let jj = j as i32; let du = g((i + 1).min(nu - 1), jj) - g(i.max(1) - 1, jj); let dv = g(i, jj + 1) - g(i, jj - 1); let mut n = du.cross(dv); if n.dot(n) < 1e-24 { let i2 = if i == 0 { 1 } else { nu - 2 }; n = (g((i2 + 1).min(nu - 1), jj) - g(i2.max(1) - 1, jj)).cross(g(i2, jj + 1) - g(i2, jj - 1)); } self.vert(pts[i * nv + j], n.unit(), i as f32 / (nu - 1) as f32, j as f32 / den); } }
        for i in 0..nu - 1 { for j in 0..if ring { nv } else { nv - 1 } { let q = |a: usize, b: usize| base + (a * nv + b % nv) as u32; self.tri(q(i, j), q(i + 1, j), q(i + 1, j + 1), kind); self.tri(q(i, j), q(i + 1, j + 1), q(i, j + 1), kind); } }
    }
    /// A tube through points with radii; `swell(u, v)` changes the radius (scales, joints), v runs round from the front.
    pub fn tube(&mut self, pts: &[(V, f32)], front: V, nu: usize, nv: usize, kind: Kind, swell: &dyn Fn(f32, f32) -> f32) {
        let m = pts.len() - 1;
        let at = |u: f32| { let x = sat(u) * m as f32; let i = (x as usize).min(m - 1); let t = x - i as f32; let g = |i: i32| pts[i.clamp(0, m as i32) as usize]; let (a, b, c, d) = (g(i as i32 - 1), g(i as i32), g(i as i32 + 1), g(i as i32 + 2)); let (t2, t3) = (t * t, t * t * t); let w = [-0.5 * t + t2 - 0.5 * t3, 1.0 - 2.5 * t2 + 1.5 * t3, 0.5 * t + 2.0 * t2 - 1.5 * t3, 0.5 * t3 - 0.5 * t2]; (a.0 * w[0] + b.0 * w[1] + c.0 * w[2] + d.0 * w[3], (a.1 * w[0] + b.1 * w[1] + c.1 * w[2] + d.1 * w[3]).max(1e-6)) };
        self.grid(nu, nv, true, kind, &|u, v| { let (p, r) = at(u); let t = (at(u + 0.01).0 - at(u - 0.01).0).unit(); let f = (front - t * front.dot(t)).unit(); let s = t.cross(f); let a = v * std::f32::consts::TAU; p + (f * a.cos() + s * a.sin()) * (r * swell(u, v)) });
    }
    pub fn mark(&mut self, from: usize, who: u16) { for w in &mut self.who[from..] { *w = who; } }
}
/// The skin as triangles: one point in each cell that the surface crosses.
pub fn skin(b: &Body, cells: usize) -> Mesh {
    let (lo, hi) = b.bounds(b.L * 0.16); let e = hi - lo; let s = e.0.max(e.1).max(e.2) / cells as f32;
    let n = [(e.0 / s) as usize + 2, (e.1 / s) as usize + 2, (e.2 / s) as usize + 2]; let id = |i: usize, j: usize, k: usize| (i * n[1] + j) * n[2] + k;
    let at = |i: usize, j: usize, k: usize| lo + V(i as f32, j as f32, k as f32) * s;
    let layers = rosse_feathers::plume::par(n[0], |i| { let mut o = vec![0f32; n[1] * n[2]]; for j in 0..n[1] { let mut k = 0; while k < n[2] { let d = b.dist(at(i, j, k)); o[j * n[2] + k] = d; /* far away nothing can cross */ let jump = ((d.abs() / s) * 0.3) as usize; for q in 1..jump.min(n[2] - k) { o[j * n[2] + k + q] = d; } k += jump.max(1); } } o });
    let v: Vec<f32> = layers.concat(); let mut m = Mesh::default(); let mut cell = vec![u32::MAX; v.len()];
    for i in 0..n[0] - 1 { for j in 0..n[1] - 1 { for k in 0..n[2] - 1 {
        let c: Vec<(V, f32)> = (0..8).map(|q| { let (a, b2, c2) = (i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2)); (at(a, b2, c2), v[id(a, b2, c2)]) }).collect(); let neg = c.iter().filter(|x| x.1 < 0.0).count(); if neg == 0 || neg == 8 { continue; }
        let mut p = V::all(0.0); let mut w = 0.0; for a in 0..8usize { for bit in [1usize, 2, 4] { let b2 = a | bit; if b2 != a && (c[a].1 < 0.0) != (c[b2].1 < 0.0) { let t = c[a].1 / (c[a].1 - c[b2].1); p += mix(c[a].0, c[b2].0, t); w += 1.0; } } } let p = p * (1.0 / w); cell[id(i, j, k)] = m.vert(p, b.normal(p), 0.0, 0.0);
    } } }
    for i in 1..n[0] - 1 { for j in 1..n[1] - 1 { for k in 1..n[2] - 1 { let a = v[id(i, j, k)]; let mut face = |o: f32, q: [usize; 4]| { if (a < 0.0) != (o < 0.0) { let c = q.map(|x| cell[x]); if c.iter().all(|x| *x != u32::MAX) { m.tri(c[0], c[1], c[2], Kind::Skin); m.tri(c[0], c[2], c[3], Kind::Skin); } } };
        face(v[id(i + 1, j, k)], [id(i, j - 1, k - 1), id(i, j, k - 1), id(i, j, k), id(i, j - 1, k)]); face(v[id(i, j + 1, k)], [id(i - 1, j, k - 1), id(i, j, k - 1), id(i, j, k), id(i - 1, j, k)]); face(v[id(i, j, k + 1)], [id(i - 1, j - 1, k), id(i, j - 1, k), id(i, j, k), id(i - 1, j, k)]); } } }
    m
}
