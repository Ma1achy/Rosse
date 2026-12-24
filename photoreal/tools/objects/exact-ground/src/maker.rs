//! land/maker.ts: blocks of 8 x 8 cells, with what neighbours share kept between them. Nothing kept changes an answer.
use crate::craters::*;
use crate::det::{self, max};
use crate::noise::*;
use crate::relief::*;
use std::collections::HashMap;

/// Cells and nodes a side of a block, and nodes of one.
pub const BLOCK: usize = 8;
pub const NODES: usize = BLOCK + 1;
pub const COUNT: usize = NODES * NODES;
pub type Block = [f64; COUNT];
const SLOTS: usize = 256;
const KEEP: usize = 4096;
const ROUND: f64 = 2000.0;

/// Direction of a place on a cube face. Faces 0..5 are +x -x +y -y +z -z.
#[inline] pub fn on_face(face: i32, u: f64, v: f64) -> V3 { let a = (face >> 1) as usize; let mut d = [0.0; 3]; d[a] = if face & 1 == 1 { -1.0 } else { 1.0 }; d[(a + 1) % 3] = u; d[(a + 2) % 3] = v; d }
#[inline] pub fn direction(face: i32, u: f64, v: f64) -> V3 { let d = on_face(face, u, v); let l = len(d); [d[0] / l, d[1] / l, d[2] / l] }

type Held = Option<((i32, i32, i32), Vec<Strewn>)>;
struct Layer { q: Octave, held: Vec<Held>, range: Option<[i32; 6]>, list: Vec<Strewn>, parents: bool }
struct Oct { l: f64, w: f64, o: f64, wave: Wave }
pub struct Maker {
    pub w: Firm,
    n: f64, dmin: f64, smooth: bool, q: f64,
    layers: Vec<Layer>, folds: Vec<Oct>, rough: Vec<Oct>,
    coarse: HashMap<(i32, i32, i32), V3>,
    threw: HashMap<(u32, u64), (V3, Vec<Strewn>)>,
    weight: Vec<([f64; 16], usize)>,
    some: Vec<Crater>, wide: Vec<Crater>, g: Ground,
}
impl Maker {
    pub fn new(w: Firm, level: i32) -> Maker {
        let r = w.radius;
        let texel = texel_m(r, level);
        let dmin = 2.0 * texel;
        let seed = w.land.seed;
        let layers = octaves(r, exposure(w.land.oldest_gyr), &w.law, dmin).into_iter().map(|q| Layer { parents: !(2.001 * q.d / 1000.0 * 18.0 / (18000.0 * 1.62 / w.law.g / 1000.0) < 25.0), q, held: vec![None; SLOTS], range: None, list: vec![] }).collect();
        let (mut folds, mut rough) = (vec![], vec![]);
        let (mut l, mut o) = (48000.0, 0);
        while l >= 40.0 { folds.push(Oct { l, w: shown(l, texel), o: o as f64, wave: Wave::new(seed.wrapping_add(100 + o * 57)) }); o += 1; l *= 0.49; }
        (l, o) = (40.0, 0);
        while l >= 0.01 && shown(l, texel) > 0.0 { rough.push(Oct { l, w: shown(l, texel), o: o as f64, wave: Wave::new(seed.wrapping_add(130 + o * 131)) }); o += 1; l /= 2.0; }
        let weight = (0..COUNT).map(|i| {
            let (x, y) = ((i % NODES) as f64 / 8.0, (i / NODES) as f64 / 8.0);
            let (a, b) = (x.floor(), y.floor());
            let (wx, wy) = (cubic(x - a), cubic(y - b));
            (std::array::from_fn(|k| wx[k & 3] * wy[k >> 2]), b as usize * 5 + a as usize)
        }).collect();
        Maker { n: 32.0 * det::two(level), dmin, smooth: !(texel * 64.0 > r / 160.0), q: det::pow(2.0, -0.8), layers, folds, rough, coarse: HashMap::new(), threw: HashMap::new(), weight, some: vec![], wide: vec![], g: Ground::default(), w }
    }
    /// Heights of its 9 x 9 nodes, m, along u first.
    pub fn block(&mut self, face: i32, a: i32, b: i32) -> Block {
        let (n, r) = (self.n, self.w.radius);
        let (x0, y0) = (a as f64 * 8.0, b as f64 * 8.0);
        let dirs: [V3; COUNT] = std::array::from_fn(|i| direction(face, (x0 + (i % NODES) as f64) / n - 1.0, (y0 + (i / NODES) as f64) / n - 1.0));
        let p = dirs.map(|d| scale(d, r));
        let m = self.broad(face, a, b, &dirs);
        self.craters(&p);
        let texel = self.dmin / 2.0;
        let mut out = [0.0; COUNT];
        let mut g = std::mem::take(&mut self.g);
        for i in 0..COUNT {
            let (at, [h, rough, age]) = (p[i], m[i]);
            g.h = 0.0; g.cover.clear();
            for c in &self.some {
                let e = [at[0] - c.c[0], at[1] - c.c[1], at[2] - c.c[2]];
                let q = e[0] * e[0] + e[1] * e[1] + e[2] * e[2];
                if q < REACH * REACH * c.r * c.r { stamp(c, q.sqrt(), e, texel, &mut g, age); }
            }
            out[i] = h + g.h + self.ridges(at, 700.0 * max(rough, 0.03)) + self.fbm(at, 0.5 * (0.35 + rough));
        }
        self.g = g;
        out
    }
    fn ridges(&mut self, p: V3, mut a: f64) -> f64 {
        let (mut s, mut g) = (0.0, [0.0; 3]);
        for f in &mut self.folds {
            let damp = 1.0 / (1.0 + 1.6 * (g[0] * g[0] + g[1] * g[1] + g[2] * g[2]));
            if f.w > 0.0 {
                let (n, rise) = f.wave.at::<true>(p[0] / f.l + f.o * 0.7, p[1] / f.l + f.o * 0.3, p[2] / f.l);
                let r = (n * n + 0.01).sqrt();
                let k = -n / r * a / f.l;
                s += f.w * damp * a * (0.8 - r);
                for i in 0..3 { g[i] += k * rise[i]; }
            }
            a *= self.q;
        }
        s
    }
    fn fbm(&mut self, p: V3, mut a: f64) -> f64 {
        let mut s = 0.0;
        for f in &mut self.rough { s += f.w * a * f.wave.at::<false>(p[0] / f.l + 0.37 * f.o, p[1] / f.l + 0.71 * f.o, p[2] / f.l + 0.13 * f.o).0; a *= self.q; }
        s
    }
    /// Height, relief and age at every node, from every eighth node of the face.
    fn broad(&mut self, face: i32, a: i32, b: i32, dirs: &[V3; COUNT]) -> [V3; COUNT] {
        if !self.smooth { return dirs.map(|d| macro_(&self.w, d)); }
        let g: [V3; 25] = std::array::from_fn(|i| self.node(face, a - 1 + (i % 5) as i32, b - 1 + (i / 5) as i32));
        std::array::from_fn(|i| {
            let (z, first) = &self.weight[i];
            let mut o = [0.0; 3];
            for q in 0..16 { let k = &g[first + (q >> 2) * 5 + (q & 3)]; for f in 0..3 { o[f] += z[q] * k[f]; } }
            [o[0], max(o[1], 0.0), max(o[2], 0.0)]
        })
    }
    fn node(&mut self, face: i32, x: i32, y: i32) -> V3 {
        if let Some(o) = self.coarse.get(&(face, x, y)) { return *o; }
        let o = macro_(&self.w, direction(face, x as f64 * 8.0 / self.n - 1.0, y as f64 * 8.0 / self.n - 1.0));
        if self.coarse.len() >= KEEP { self.coarse.clear(); }
        self.coarse.insert((face, x, y), o);
        o
    }
    /// Those that reach the block, largest first, into `some`.
    fn craters(&mut self, p: &[V3; COUNT]) {
        let c = p[COUNT / 2];
        let mut r = 0.0;
        for i in [0, BLOCK, COUNT - NODES, COUNT - 1] { r = max(r, off(p[i], c)); }
        r *= 1.02;
        let Maker { w, some, wide, layers, threw, dmin, .. } = self;
        let (dmin, rad) = (*dmin, w.radius);
        some.clear(); wide.clear();
        for k in &w.basins { if off(k.c, c) < r + REACH * k.r { some.push(*k); if throws(k, dmin) { wide.push(*k); } } }
        for t in layers.iter_mut() {
            let q = r + REACH * t.q.d;
            t.look(c, q, w);
            for k in &mut t.list {
                let far = off(k.v, c);
                let near = far < r + REACH * (k.d / 2.0);
                if far > q || !(near || t.parents) { continue; }
                let made = *k.made.get_or_insert_with(|| make(k.v, k.d, k.n1, &w.law, k.id));
                if near { some.push(made); }
                if t.parents && throws(&made, dmin) { wide.push(made); }
            }
        }
        for k in wide.iter() {
            let key = (k.id, k.r.to_bits());
            if !matches!(threw.get(&key), Some((at, _)) if off(*at, c) <= 0.9 * ROUND) {
                if threw.len() >= 256 { threw.clear(); }
                let mut near = thrown(k, rad, dmin, c, r + ROUND);
                near.retain(|s| off(s.v, c) < r + 1.5 * s.d + ROUND);
                threw.insert(key, (c, near));
            }
            for t in &mut threw.get_mut(&key).unwrap().1 {
                let far = off(t.v, c);
                if !(far > r + 1.5 * t.d) && far < r + REACH * (t.d / 2.0) { some.push(*t.made.get_or_insert_with(|| make_thrown(&Strewn { made: None, ..*t }, &w.law))); }
            }
        }
        some.sort_by(|a, b| b.r.partial_cmp(&a.r).unwrap().then(a.id.cmp(&b.id)));
    }
}
impl Layer {
    /// Fills `list` with the craters of every cell that the ball (c, q) and the shell about it touch.
    fn look(&mut self, c: V3, q: f64, w: &Firm) {
        let (s, h) = (self.q.s, self.q.h);
        let lo = |x: f64| ((x - q - h) / s).floor() as i32;
        let hi = |x: f64| ((x + q + h) / s).floor() as i32;
        let e = [lo(c[0]), hi(c[0]), lo(c[1]), hi(c[1]), lo(c[2]), hi(c[2])];
        if self.range == Some(e) { return; }
        self.range = Some(e);
        self.list.clear();
        for z in e[4]..=e[5] { for y in e[2]..=e[3] { for x in e[0]..=e[1] {
            let slot = &mut self.held[hash4(x, y, z, 0) as usize & (SLOTS - 1)];
            if !matches!(slot, Some((at, _)) if *at == (x, y, z)) { *slot = Some(((x, y, z), cell(&self.q, x, y, z, w.radius, &w.law, w.land.seed.wrapping_add(901)))); }
            self.list.extend_from_slice(&slot.as_ref().unwrap().1);
        } } }
    }
}
