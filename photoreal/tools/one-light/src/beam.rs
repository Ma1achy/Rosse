//! A strong light's own share at unit strength: how much matter and which hard thing stand between it and a place.
//! `View`: kept by direction from the light and distance (a sun view). `Cells`: kept in cells of space.
use crate::{base::*, scene::*, store::*};

pub enum Beam { View(View), Cells(Vec<(f32, f32)>) }
pub struct View { l: Light, res: usize, nd: usize, hard: usize, column: Vec<f32>, depth: Vec<f32>, near: f32, far: f32, ax: (V, V), mid: V, wide: f32 }

pub fn oct(d: V) -> (f32, f32) {
    let s = d.0.abs() + d.1.abs() + d.2.abs();
    let (x, y) = (d.0 / s, d.1 / s);
    if d.2 >= 0. { (x, y) } else { ((1. - y.abs()) * if x >= 0. { 1. } else { -1. }, (1. - x.abs()) * if y >= 0. { 1. } else { -1. }) }
}
pub fn unoct(x: f32, y: f32) -> V {
    let z = 1. - x.abs() - y.abs();
    if z >= 0. { V(x, y, z).unit() } else { V((1. - y.abs()) * if x >= 0. { 1. } else { -1. }, (1. - x.abs()) * if y >= 0. { 1. } else { -1. }, z).unit() }
}
impl View {
    /// `res`^2 ways x `nd` distances for matter, `hard`^2 ways for the first hard thing.
    pub fn new(sc: &Scene, l: &Light, res: usize, nd: usize, hard: usize, cnt: &Count) -> View {
        let mid = sc.lo + sc.size * 0.5;
        let wide = 0.5 * sc.size.len();
        let ax = l.p.unit().frame();
        let cell = sc.h.0.min(sc.h.1).min(sc.h.2);
        // For a light inside the box: as far as its farthest corner.
        let far = if l.far { 2. * wide } else { let mut m = 0f32; for c in 0..8 { m = m.max((sc.lo + V((c & 1) as f32, (c >> 1 & 1) as f32, (c >> 2) as f32) * sc.size - l.p).len()) } m };
        let hard = if sc.sdf.is_empty() { 0 } else { hard };
        let mut v = View { l: *l, res, nd, hard, column: vec![0.; res * res * nd], depth: vec![1e9; hard * hard], near: (2. * cell).max(l.r), far, ax, mid, wide };
        let mut column = std::mem::take(&mut v.column);
        par(&mut column, nd, |s, out| {
            let i = s / nd;
            let (o, d) = v.way((i % res) as f32 + 0.5, (i / res) as f32 + 0.5, res);
            let mut t = Tally::default();
            let (mut k, mut a) = (0, 0f32);
            // Fine cells near a light, coarser ones as its ways part.
            sc.coarse(o, d, v.far, 0, if l.far { 0. } else { 2.5 / res as f32 }, &mut t, |t0, t1, rho, _, _| {
                let da = rho * (t1 - t0);
                while k < nd && v.slice(k as f32) <= t1 { out[k] = a + da * ((v.slice(k as f32) - t0) / (t1 - t0)).clamp(0., 1.); k += 1 }
                a += da;
                true
            });
            while k < nd { out[k] = a; k += 1 }
            t.rays = 1;
            cnt.add(t);
        });
        v.column = column;
        if hard > 0 {
            let mut depth = std::mem::take(&mut v.depth);
            par(&mut depth, hard, |s, out| for (j, e) in out.iter_mut().enumerate() {
                let i = s + j;
                let (o, d) = v.way((i % hard) as f32 + 0.5, (i / hard) as f32 + 0.5, hard);
                *e = sc.hit(o, d, 1e9).unwrap_or(1e9);
            });
            cnt.add(Tally { reads: hard * hard * 24, sums: 0, rays: hard * hard }); // a hard way: about 24 steps of the distance grid
            v.depth = depth;
        }
        v
    }
    fn way(&self, x: f32, y: f32, n: usize) -> (V, V) {
        let (u, v) = (2. * x / n as f32 - 1., 2. * y / n as f32 - 1.);
        if self.l.far { (self.mid + self.l.p * self.wide + self.ax.0 * (u * self.wide) + self.ax.1 * (v * self.wide), -self.l.p) } else { (self.l.p, unoct(u, v)) }
    }
    fn slice(&self, k: f32) -> f32 { if self.l.far { self.far * (k + 1.) / self.nd as f32 } else { self.near * (self.far / self.near).powf(k / (self.nd - 1) as f32) } }
    fn unslice(&self, d: f32) -> f32 { if self.l.far { d / self.far * self.nd as f32 - 1. } else { (d.max(1e-9) / self.near).ln() / (self.far / self.near).ln() * (self.nd - 1) as f32 } }
    pub fn read(&self, x: V, t: &mut Tally) -> (f32, f32) {
        let (u, v, d) = if self.l.far { let q = x - self.mid; (q.dot(self.ax.0) / self.wide, q.dot(self.ax.1) / self.wide, self.wide - q.dot(self.l.p)) }
            else { let q = x - self.l.p; let d = q.len().max(1e-6); let (a, b) = oct(q / d); (a, b, d) };
        let n = self.res;
        let c = |u: f32, n: usize| ((u * 0.5 + 0.5) * n as f32 - 0.5).clamp(0., (n - 1) as f32 - 1e-3);
        let (p, q) = (c(u, n), c(v, n));
        let (i, j) = (p as usize, q as usize);
        let k = self.unslice(d);
        // Before the first slice the column grows evenly.
        let (k0, f, scale) = if k < 0. { (0, 0., (d / self.slice(0.)).min(1.)) } else { let k = k.min((self.nd - 1) as f32 - 1e-3); let k0 = k as usize; let (a, b) = (self.slice(k0 as f32), self.slice(k0 as f32 + 1.)); (k0, ((d - a) / (b - a)).clamp(0., 1.), 1.) };
        let mut a = 0.;
        for e in 0..4 {
            let (s, w) = (e & 1, e >> 1);
            let g = (if s == 1 { p - i as f32 } else { 1. - p + i as f32 }) * (if w == 1 { q - j as f32 } else { 1. - q + j as f32 });
            let o = self.nd * (i + s + n * (j + w)) + k0;
            a += g * (self.column[o] * (1. - f) + self.column[o + 1] * f);
        }
        t.reads += 1;
        let mut see = 1.;
        if self.hard > 0 {
            let n = self.hard;
            let (p, q) = (c(u, n), c(v, n));
            let (i, j) = (p as usize, q as usize);
            let b = 1.2 * if self.l.far { 2. * self.wide / n as f32 } else { 2.2 * d / n as f32 };
            see = 0.;
            for e in 0..4 {
                let (s, w) = (e & 1, e >> 1);
                let g = (if s == 1 { p - i as f32 } else { 1. - p + i as f32 }) * (if w == 1 { q - j as f32 } else { 1. - q + j as f32 });
                see += g * (1. - smooth(b, 2.2 * b, d - self.depth[i + s + n * (j + w)]));
            }
            t.reads += 1;
        }
        (a * scale, see)
    }
    pub fn bytes(&self) -> usize { 2 * (self.column.len() + self.depth.len()) }
}
impl Beam {
    /// By cells: column and clear share at each point of a store.
    pub fn cells(sc: &Scene, st: &Store, l: &Light, cnt: &Count) -> Beam {
        let mut v = vec![(0., 0.); st.pts.len()];
        par(&mut v, 512, |s, out| {
            let mut t = Tally::default();
            for (j, e) in out.iter_mut().enumerate() {
                let x = st.pts[s + j];
                let (d, dist, _) = l.to(x);
                sc.coarse(x, d, dist, 0, 0., &mut t, |a, b, r, _, _| { e.0 += r * (b - a); true });
                e.1 = if st.ok[s + j] && sc.hit(x, d, dist).is_none() { 1. } else { 0. };
                t.reads += if sc.sdf.is_empty() { 0 } else { 24 };
                t.rays += 1;
            }
            cnt.add(t);
        });
        Beam::Cells(v)
    }
    /// Matter between, and share not hidden by hard things.
    pub fn read(&self, sc: &Scene, st: &Store, x: V, t: &mut Tally) -> (f32, f32) {
        match self {
            Beam::View(v) => v.read(x, t),
            Beam::Cells(v) => { let n = st.near(sc, x, t); t.reads += 1; n.0[..n.1].iter().fold((0., 0.), |s, &(i, w)| (s.0 + w * v[i as usize].0, s.1 + w * v[i as usize].1)) }
        }
    }
    pub fn bytes(&self) -> usize { match self { Beam::View(v) => v.bytes(), Beam::Cells(v) => 4 * v.len() } }
}
