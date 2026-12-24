//! Where light is kept: points in space with a few numbers each. Even blocks, boxes that halve where there is
//! something to see, or a disc's own rings; all read through the same call.
use crate::{base::*, scene::*};

pub enum Kind {
    Even { n: [usize; 3] },
    /// Boxes of 4 x 4 x 4 cells with 5 x 5 x 5 points; `kids` 0: a leaf. `at`: first point, or none where nothing is.
    Boxes { root: [usize; 3], nodes: Vec<Bx> },
    /// Arm phase x log radius x height (today's galaxy table): even in angle after the arms are unwound.
    Rings { n: [usize; 3], r0: f32, ln: f32, hz: f32 },
}
#[derive(Clone, Copy)]
pub struct Bx { pub lo: V, pub cell: V, pub kids: u32, pub at: u32, pub depth: u8 }
/// Height of a disc's cells over their width.
pub const FLAT: f32 = 0.13;
const NONE: u32 = u32::MAX;
pub struct Store {
    pub parts: Vec<(Frame, Kind, usize)>,
    pub pts: Vec<V>,
    /// Width of the cells round each point.
    pub side: Vec<f32>,
    pub ok: Vec<bool>,
    /// Weigh points by whether the way to them is clear.
    pub guard: bool,
}
pub type Near = ([(u32, f32); 8], usize);

impl Store {
    pub fn finish(sc: &Scene, parts: Vec<(Frame, Kind, usize)>, pts: Vec<V>, side: Vec<f32>, guard: bool) -> Store {
        let ok = pts.iter().map(|&p| sc.dist(p) > 0.).collect();
        Store { parts, pts, side, ok, guard }
    }
    /// An even block of about `count` points.
    pub fn even(sc: &Scene, count: usize, guard: bool) -> Store {
        let f = sc.frame();
        let mut s = (sc.size.0 * sc.size.1 * sc.size.2 / count as f32).cbrt();
        let mut n;
        loop { n = [((sc.size.0 / s) as usize).max(2), ((sc.size.1 / s) as usize).max(2), ((sc.size.2 / s) as usize).max(2)]; if n[0] * n[1] * n[2] <= count { break } s *= 1.01 }
        let h = V(sc.size.0 / n[0] as f32, sc.size.1 / n[1] as f32, sc.size.2 / n[2] as f32);
        let pts = (0..n[0] * n[1] * n[2]).map(|i| sc.lo + V((i % n[0]) as f32 + 0.5, (i / n[0] % n[1]) as f32 + 0.5, (i / n[0] / n[1]) as f32 + 0.5) * h).collect::<Vec<_>>();
        let side = vec![h.max(); pts.len()];
        Store::finish(sc, vec![(f, Kind::Even { n }, 0)], pts, side, guard)
    }
    /// Boxes halved where matter changes most, at hard things and at lamps, until `count` points are used.
    pub fn boxes(sc: &Scene, count: usize, guard: bool) -> Store {
        let mut frames = sc.discs.clone();
        if frames.is_empty() || sc.rest { frames.push(sc.frame()) }
        let (mut parts, mut pts, mut side) = (vec![], vec![], vec![]);
        for f in &frames {
            let share = count / frames.len();
            // First boxes about even in size, flat where the thing is flat.
            let flat = if f.pitch == 0. { 1. } else { FLAT };
            let big = f.half.0.max(f.half.1) * 2. / 3.;
            let root = [(f.half.0 * 2. / big).ceil() as usize, (f.half.1 * 2. / big).ceil() as usize, (f.half.2 * 2. / (big * flat)).ceil() as usize];
            let c0 = V(f.half.0 * 2. / root[0] as f32, f.half.1 * 2. / root[1] as f32, f.half.2 * 2. / root[2] as f32) / 4.;
            let mut nodes: Vec<Bx> = vec![];
            for z in 0..root[2] { for y in 0..root[1] { for x in 0..root[0] { nodes.push(Bx { lo: V(x as f32, y as f32, z as f32) * c0 * 4. - f.half, cell: c0, kids: 0, at: 0, depth: 0 }) } } }
            let need = |b: &Bx| -> f32 {
                // What a finer box could show: change of matter in depth across it, walls, lamps.
                let c = f.out(b.lo + b.cell * 2.);
                let s = b.cell * 4.;
                let r = 0.5 * s.len();
                let (mut lo, mut hi, mut hard, mut any) = (1e9f32, 0f32, false, false);
                let m = 6;
                for i in 0..m * m * m {
                    let q = f.out(b.lo + V((i % m) as f32 + 0.5, (i / m % m) as f32 + 0.5, (i / m / m) as f32 + 0.5) * s / m as f32);
                    let (a, e) = (sc.density(q), sc.dist(q));
                    if e > 0. { lo = lo.min(a); hi = hi.max(a); any = true }
                    if e.abs() < s.max() / m as f32 { hard = true }
                }
                if !any || (hi <= 0. && !hard) { return 0. }
                let mut v = (hi - lo) * sc.k.max() * s.max() + 0.02 * hi * sc.k.max() * s.max() + if hard { 0.6 * s.max() / f.half.max() } else { 0. };
                let mut lamps = 0.;
                for l in &sc.tree.nodes { if l.kids.is_empty() && (l.p - c).len() < r { lamps += 1. } }
                for l in sc.lights.iter().filter(|l| l.strong && !l.far) { if (l.p - c).len() < 1.5 * r { lamps += 2. } }
                if hard || hi > 0. { v *= 1. + f32::min(lamps, 4.) }
                v
            };
            let mut heap = std::collections::BinaryHeap::new();
            let key = |v: f32, i: usize| ((v * 1e6) as u64, std::cmp::Reverse(i));
            let mut used = 0;
            for i in 0..nodes.len() { let v = need(&nodes[i]); if v > 0. { heap.push(key(v, i)); used += 125 } else { nodes[i].at = NONE } }
            while used + 1000 < share {
                let Some((_, std::cmp::Reverse(i))) = heap.pop() else { break };
                let b = nodes[i];
                if b.depth >= 7 { continue }
                let first = nodes.len();
                nodes[i].kids = first as u32;
                used -= 125;
                for c in 0..8 {
                    let k = Bx { lo: b.lo + V((c & 1) as f32, (c >> 1 & 1) as f32, (c >> 2) as f32) * b.cell * 2., cell: b.cell / 2., kids: 0, at: 0, depth: b.depth + 1 };
                    let v = need(&k);
                    let j = nodes.len();
                    nodes.push(k);
                    if v > 0. { heap.push(key(v, j)); used += 125 } else { nodes[j].at = NONE }
                }
            }
            let start = pts.len();
            for b in nodes.iter_mut() {
                if b.kids > 0 || b.at == NONE { continue }
                b.at = (pts.len() - start) as u32;
                for i in 0..125 { pts.push(f.out(b.lo + V((i % 5) as f32, (i / 5 % 5) as f32, (i / 25) as f32) * b.cell)); side.push(b.cell.max()) }
            }
            parts.push((*f, Kind::Boxes { root, nodes }, start));
        }
        Store::finish(sc, parts, pts, side, guard)
    }
    /// Today's galaxy table: 64 x 64 x 12 for each galaxy.
    pub fn rings(sc: &Scene, n: [usize; 3]) -> Store {
        let (mut parts, mut pts, mut side) = (vec![], vec![], vec![]);
        for f in &sc.discs {
            let (r0, r1, hz) = (f.half.0 * 0.012, f.half.0 * 1.35, f.half.2 * 0.16);
            let ln = (r1 / r0).ln();
            parts.push((*f, Kind::Rings { n, r0, ln, hz }, pts.len()));
            for z in 0..n[2] { for y in 0..n[1] { for x in 0..n[0] {
                let r = r0 * (ln * (y as f32 + 0.5) / n[1] as f32).exp();
                let a = 6.2831853 * (x as f32 + 0.5) / n[0] as f32 + r.ln() / f.pitch.tan();
                let q = 2. * (z as f32 + 0.5) / n[2] as f32 - 1.;
                pts.push(f.out(V(r * a.cos(), r * a.sin(), hz * q / (1.0001 - q.abs()) * 0.7)));
                side.push(r * ln / n[1] as f32);
            } } }
        }
        Store::finish(sc, parts, pts, side, false)
    }

    /// The points round a place and their weights.
    pub fn near(&self, sc: &Scene, p: V, t: &mut Tally) -> Near { self.near_for(sc, p, self.guard, t) }
    pub fn near_for(&self, sc: &Scene, p: V, guard: bool, t: &mut Tally) -> Near {
        let mut best = (0, 1e30f32, V::O);
        // The first thing whose own frame holds the place, or the nearest.
        for (i, (f, _, _)) in self.parts.iter().enumerate() {
            let q = f.into(p);
            let m = (q.0 / f.half.0).abs().max((q.1 / f.half.1).abs()).max((q.2 / f.half.2).abs());
            if m < best.1 { best = (i, m, q) }
            if m <= 1. && sc.rest { break }
        }
        let (f, kind, off) = &self.parts[best.0];
        let q = best.2;
        let mut out: Near = ([(0, 0.); 8], 0);
        let mut put = |i: usize, w: f32| if w > 0. { out.0[out.1] = ((off + i) as u32, w); out.1 += 1 };
        match kind {
            Kind::Even { n } => {
                let g = |a: usize| (((q.at(a) / f.half.at(a) * 0.5 + 0.5) * n[a] as f32) - 0.5).clamp(0., (n[a] - 1) as f32 - 1e-3);
                let (x, y, z) = (g(0), g(1), g(2));
                let (i, j, k) = (x as usize, y as usize, z as usize);
                let (u, v, w) = (x - i as f32, y - j as f32, z - k as f32);
                for c in 0..8 { let (a, b, d) = (c & 1, c >> 1 & 1, c >> 2); put(i + a + n[0] * (j + b + n[1] * (k + d)), (if a == 1 { u } else { 1. - u }) * (if b == 1 { v } else { 1. - v }) * (if d == 1 { w } else { 1. - w })) }
            }
            Kind::Boxes { root, nodes } => {
                // On a chip: a table by place gives the box in two reads (engine: the octree's own index), not a walk.
                t.reads += 2;
                let g = |a: usize| (((q.at(a) / f.half.at(a) * 0.5 + 0.5) * root[a] as f32) as usize).min(root[a] - 1);
                let mut i = g(0) + root[0] * (g(1) + root[1] * g(2));
                loop {
                    let b = &nodes[i];
                    if b.kids == 0 { break }
                    let v = (q - b.lo) * V(1. / b.cell.0, 1. / b.cell.1, 1. / b.cell.2);
                    i = b.kids as usize + (v.0 >= 2.) as usize + 2 * (v.1 >= 2.) as usize + 4 * (v.2 >= 2.) as usize;
                }
                let b = &nodes[i];
                if b.at == NONE { return out }
                let v = (q - b.lo) * V(1. / b.cell.0, 1. / b.cell.1, 1. / b.cell.2);
                let c = |x: f32| x.clamp(0., 3.9999);
                let (x, y, z) = (c(v.0), c(v.1), c(v.2));
                let (i, j, k) = (x as usize, y as usize, z as usize);
                let (u, v, w) = (x - i as f32, y - j as f32, z - k as f32);
                for c in 0..8 { let (a, e, d) = (c & 1, c >> 1 & 1, c >> 2); put(b.at as usize + i + a + 5 * (j + e + 5 * (k + d)), (if a == 1 { u } else { 1. - u }) * (if e == 1 { v } else { 1. - v }) * (if d == 1 { w } else { 1. - w })) }
            }
            Kind::Rings { n, r0, ln, hz } => {
                let r = (q.0 * q.0 + q.1 * q.1).sqrt().max(1e-6);
                let ph = (q.1.atan2(q.0) - r.max(*r0).ln() / f.pitch.tan()) / 6.2831853;
                let x = (ph - ph.floor()) * n[0] as f32 - 0.5 + n[0] as f32;
                let y = ((r / r0).ln() / ln * n[1] as f32 - 0.5).clamp(0., (n[1] - 1) as f32 - 1e-3);
                let s = q.2 / (hz * 0.7);
                let z = ((s / (1. + s.abs()) * 0.5 + 0.5) * n[2] as f32 - 0.5).clamp(0., (n[2] - 1) as f32 - 1e-3);
                let (i, j, k) = (x as usize, y as usize, z as usize);
                let (u, v, w) = (x - i as f32, y - j as f32, z - k as f32);
                for c in 0..8 { let (a, b, d) = (c & 1, c >> 1 & 1, c >> 2); put((i + a) % n[0] + n[0] * (j + b + n[1] * (k + d)), (if a == 1 { u } else { 1. - u }) * (if b == 1 { v } else { 1. - v }) * (if d == 1 { w } else { 1. - w })) }
            }
        }
        if !sc.sdf.is_empty() {
            let mut s = 0.;
            for e in out.0[..out.1].iter_mut() {
                let i = e.0 as usize;
                if !self.ok[i] { e.1 *= 1e-6 }
                else if guard { let v = self.pts[i] - p; t.reads += 3; if sc.dist(p + v * 0.25) <= 0. || sc.dist(p + v * 0.5) <= 0. || sc.dist(p + v * 0.75) <= 0. { e.1 *= 1e-4 } }
                s += e.1;
            }
            if s > 0. { for e in out.0[..out.1].iter_mut() { e.1 /= s } }
        }
        out
    }
}
#[inline] pub fn mix(f: &[Sh], n: &Near, nc: usize) -> Sh {
    let mut s = SH0;
    for &(i, w) in &n.0[..n.1] { let a = &f[i as usize]; for c in 0..nc { s[c] += a[c] * w } }
    s
}
