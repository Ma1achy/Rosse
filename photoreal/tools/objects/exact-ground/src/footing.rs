//! land/footing.ts: height and slope towards a direction, blocks, and bounds for bodies that are swept.
use crate::det::{max, min};
use crate::maker::*;
use crate::noise::V3;
use crate::relief::*;
use std::collections::HashMap;
use std::rc::Rc;

/// A square of ground: the face, its number along u and v, and where in it a place lies, 0 to 1 each way.
#[derive(Clone, Copy, Debug, PartialEq)] pub struct Cell { pub face: i32, pub i: i32, pub j: i32, pub p: f64, pub q: f64 }
#[derive(Clone, Copy, Debug, PartialEq)] pub struct Bound { pub low: f64, pub high: f64 }
const KEEP: usize = 4096;
type Name = (i32, i32, i32);
pub struct Footing { pub level: i32, pub cell_m: f64, /** cells a side of a face */ pub across: i32, pub maker: Maker, blocks: HashMap<Name, Rc<Block>>, last: Option<(Name, Rc<Block>)> }

pub fn level_of(radius: f64) -> i32 { let mut l = 0; while texel_m(radius, l) > 1.4142135623730951 { l += 1; } l }
pub fn face_of(d: V3) -> (i32, f64, f64) {
    let m = d.map(f64::abs);
    let a = if m[0] >= m[1] && m[0] >= m[2] { 0 } else if m[1] >= m[2] { 1 } else { 2 };
    (2 * a as i32 + (d[a] < 0.0) as i32, d[(a + 1) % 3] / m[a], d[(a + 2) % 3] / m[a])
}
impl Footing {
    pub fn new(w: Firm) -> Footing { let level = level_of(w.radius); Footing { level, cell_m: texel_m(w.radius, level), across: 64 << level, maker: Maker::new(w, level), blocks: HashMap::new(), last: None } }
    /// Heights of the 9 x 9 nodes of a block of 8 x 8 cells, along u first, m.
    pub fn block(&mut self, face: i32, a: i32, b: i32) -> Rc<Block> {
        let key = (face, a, b);
        if let Some((k, h)) = &self.last { if *k == key { return h.clone(); } }
        let h = match self.blocks.get(&key) { Some(h) => h.clone(), None => { let h = Rc::new(self.maker.block(face, a, b)); self.put(key, h.clone()); h } };
        self.last = Some((key, h.clone()));
        h
    }
    /// Lays in a block made elsewhere for the same world.
    pub fn put(&mut self, name: (i32, i32, i32), h: Rc<Block>) { if self.blocks.len() >= KEEP { self.blocks.clear(); } self.blocks.insert(name, h); }
    /// The cell under `d`, of any length but 0.
    pub fn cell(&self, d: V3) -> Cell {
        let (face, u, v) = face_of(d);
        let (n, most) = (self.across as f64 / 2.0, self.across as f64 - 1.0);
        let (x, y) = ((u + 1.0) * n, (v + 1.0) * n);
        let (i, j) = (max(0.0, min(x.floor(), most)), max(0.0, min(y.floor(), most)));
        Cell { face, i: i as i32, j: j as i32, p: x - i, q: y - j }
    }
    fn corners(&mut self, face: i32, i: i32, j: i32) -> [f64; 4] { let h = self.block(face, i >> 3, j >> 3); let o = (j & 7) as usize * NODES + (i & 7) as usize; [h[o], h[o + 1], h[o + NODES], h[o + NODES + 1]] }
    /// Height over the sphere, m, and the way the ground rises, a vector as long as the tangent of the slope.
    pub fn at(&mut self, d: V3) -> (f64, V3) {
        let Cell { face, i, j, p, q } = self.cell(d);
        let [h00, h10, h01, h11] = self.corners(face, i, j);
        let hu = (h10 - h00) * (1.0 - q) + (h11 - h01) * q;
        let hv = (h01 - h00) * (1.0 - p) + (h11 - h10) * p;
        let (n, r) = (self.across as f64 / 2.0, self.maker.w.radius);
        let at = |s: i32, t: i32| direction(face, (i + s) as f64 / n - 1.0, (j + t) as f64 / n - 1.0);
        let (c, e, f) = (at(0, 0), at(1, 0), at(0, 1));
        let ev: V3 = [(e[0] - c[0]) * r, (e[1] - c[1]) * r, (e[2] - c[2]) * r];
        let fv: V3 = [(f[0] - c[0]) * r, (f[1] - c[1]) * r, (f[2] - c[2]) * r];
        let dot = crate::noise::dot;
        let (ee, ff, ef) = (dot(ev, ev), dot(fv, fv), dot(ev, fv));
        let det = ee * ff - ef * ef;
        let (s, t) = ((hu * ff - hv * ef) / det, (hv * ee - hu * ef) / det);
        ((h00 * (1.0 - p) + h10 * p) * (1.0 - q) + (h01 * (1.0 - p) + h11 * p) * q, [ev[0] * s + fv[0] * t, ev[1] * s + fv[1] * t, ev[2] * s + fv[2] * t])
    }
    /// No height that `at` gives inside the cell lies outside these, m.
    pub fn bound(&mut self, face: i32, i: i32, j: i32) -> Bound { let [a, b, c, d] = self.corners(face, i, j); Bound { low: min(min(a, b), min(c, d)) - 1e-9, high: max(max(a, b), max(c, d)) + 1e-9 } }
    /// The same over a whole block.
    pub fn bound_block(&mut self, face: i32, a: i32, b: i32) -> Bound { let h = self.block(face, a, b); let (mut low, mut high) = (h[0], h[0]); for &x in h.iter() { low = min(low, x); high = max(high, x); } Bound { low: low - 1e-9, high: high + 1e-9 } }
}
