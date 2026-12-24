//! A strong light's own share at unit strength: how much matter and which hard thing stand between it and a place.
//! `View`: kept by direction from the light and distance (a sun view). `Cells`: kept in cells of space.
use crate::{base::*, scene::*, store::*};

pub enum Beam { View(View), Cells(Vec<(f32, f32)>) }
pub struct View { l: Light, res: usize, nd: usize, hard: usize, column: Vec<f32>, reach: Vec<[f32; 2]>, depth: Vec<f32>, near: f32, far: f32, ax: (V, V), mid: V, wide: f32 }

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
        let mut v = View { l: *l, res, nd, hard, column: vec![0.; res * res * nd], reach: vec![[0., 0.]; res * res], depth: vec![1e9; hard * hard], near: (2. * cell).max(l.r), far, ax, mid, wide };
        // Where each way first meets matter and last leaves it: its slices lie between, so that a thin sheet gets them all.
        let mut reach = std::mem::take(&mut v.reach);
        par(&mut reach, 64, |s, out| {
            for (j, e) in out.iter_mut().enumerate() {
                let i = s + j;
                let (o, d) = v.way((i % res) as f32 + 0.5, (i / res) as f32 + 0.5, res);
                // The middle 99 hundredths of the matter: a smooth measure, where first and last cells would jump.
                let all = sc.column(o, d, 0., v.far);
                *e = [0., 0.];
                if all > 0. {
                    let (mut a, mut got) = (0f32, false);
                    sc.walk(o, d, 0., v.far, |t0, t1, p, q, r| {
                        let da = (t1 - t0) * (p + 4. * q + r) / 6.;
                        let at = |g: f32| t0 + (t1 - t0) * ((g - a) / da).clamp(0., 1.);
                        if !got && a + da >= 0.005 * all { e[0] = at(0.005 * all); got = true }
                        if a + da >= 0.995 * all { e[1] = at(0.995 * all); return false }
                        a += da;
                        true
                    });
                }
            }
        });
        // Ways that meet nothing take the mean reach of their neighbours, so that reading between them stays smooth.
        for _ in 0..res {
            let old = reach.clone();
            let mut left = false;
            for i in 0..res * res { if old[i][1] > 0. { continue } left = true;
                let (mut a, mut n) = ([0f32; 2], 0.);
                for d in 0..9 { let (x, y) = ((i % res) as i32 + d % 3 - 1, (i / res) as i32 + d / 3 - 1); if x < 0 || y < 0 || x >= res as i32 || y >= res as i32 { continue } let q = old[x as usize + res * y as usize]; if q[1] > 0. { a[0] += q[0]; a[1] += q[1]; n += 1. } }
                if n > 0. { reach[i] = [a[0] / n, a[1] / n] } }
            if !left { break }
        }
        for e in reach.iter_mut() { if e[1] <= 0. { *e = [0., far] } }
        v.reach = reach;
        let mut column = std::mem::take(&mut v.column);
        par(&mut column, nd, |s, out| {
            let i = s / nd;
            let (o, d) = v.way((i % res) as f32 + 0.5, (i / res) as f32 + 0.5, res);
            let mut t = Tally::default();
            let (mut k, mut a) = (0, 0f32);
            let r = v.reach[i];
            sc.walk(o, d, 0., v.far, |t0, t1, p, q, w| {
                t.reads += 1;
                let da = (t1 - t0) * (p + 4. * q + w) / 6.;
                while k < nd && v.slice(r, k as f32) <= t1 { out[k] = a + da * ((v.slice(r, k as f32) - t0) / (t1 - t0)).clamp(0., 1.); k += 1 }
                a += da;
                true
            });
            while k < nd { out[k] = a; k += 1 }
            // Ends meet the whole: nothing before the first slice, all behind the last.
            out[0] = 0.; out[nd - 1] = a;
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
    /// Slice k of a way that has matter from r[0] to r[1]: even for a far light, closer together near a lamp.
    fn slice(&self, r: [f32; 2], k: f32) -> f32 { let q = k / (self.nd - 1) as f32; let l = r[1] - r[0]; if self.l.far { r[0] + l * q } else { let s = l / (r[0] + self.near); r[0] + l * ((1. + s).powf(q) - 1.) / s } }
    fn unslice(&self, r: [f32; 2], d: f32) -> f32 { let l = (r[1] - r[0]).max(1e-9); let q = ((d - r[0]) / l).clamp(0., 1.); (self.nd - 1) as f32 * if self.l.far { q } else { let s = l / (r[0] + self.near); (1. + q * s).ln() / (1. + s).ln() } }
    pub fn read(&self, x: V, t: &mut Tally) -> (f32, f32) {
        let (u, v, d) = if self.l.far { let q = x - self.mid; (q.dot(self.ax.0) / self.wide, q.dot(self.ax.1) / self.wide, self.wide - q.dot(self.l.p)) }
            else { let q = x - self.l.p; let d = q.len().max(1e-6); let (a, b) = oct(q / d); (a, b, d) };
        let n = self.res;
        let c = |u: f32, n: usize| ((u * 0.5 + 0.5) * n as f32 - 0.5).clamp(0., (n - 1) as f32 - 1e-3);
        let (p, q) = (c(u, n), c(v, n));
        let (i, j) = (p as usize, q as usize);
        let w4 = |e: usize| ((if e & 1 == 1 { p - i as f32 } else { 1. - p + i as f32 }) * (if e >> 1 == 1 { q - j as f32 } else { 1. - q + j as f32 }), i + (e & 1) + n * (j + (e >> 1)));
        let mut r = [0f32; 2];
        for e in 0..4 { let (g, o) = w4(e); r[0] += g * self.reach[o][0]; r[1] += g * self.reach[o][1] }
        let k = self.unslice(r, d).min((self.nd - 1) as f32 - 1e-3);
        let k0 = k as usize;
        let (lo, hi) = (self.slice(r, k0 as f32), self.slice(r, k0 as f32 + 1.));
        let f = ((d - lo) / (hi - lo).max(1e-9)).clamp(0., 1.);
        let mut a = 0.;
        for e in 0..4 { let (g, o) = w4(e); a += g * (self.column[o * self.nd + k0] * (1. - f) + self.column[o * self.nd + k0 + 1] * f) }
        t.reads += 2;
        let mut see = 1.;
        if self.hard > 0 {
            let n = self.hard;
            let (p, q) = (c(u, n), c(v, n));
            let (i, j) = (p as usize, q as usize);
            let b = 0.8 * if self.l.far { 2. * self.wide / n as f32 } else { 2.2 * d / n as f32 };
            see = 0.;
            for e in 0..4 {
                let (s, w) = (e & 1, e >> 1);
                let g = (if s == 1 { p - i as f32 } else { 1. - p + i as f32 }) * (if w == 1 { q - j as f32 } else { 1. - q + j as f32 });
                see += g * (1. - smooth(b, 2.2 * b, d - self.depth[i + s + n * (j + w)]));
            }
            t.reads += 1;
        }
        (a, see)
    }
    pub fn bytes(&self) -> usize { 2 * (self.column.len() + self.depth.len() + 2 * self.reach.len()) }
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
    /// Width of one of a view's hard ways at a place: readers on a surface step off it by about that.
    pub fn grain(&self, x: V) -> f32 { match self { Beam::View(v) if v.hard > 0 => if v.l.far { 2. * v.wide / v.hard as f32 } else { 2.2 * (x - v.l.p).len() / v.hard as f32 }, _ => 0. } }
    /// Matter between, and share not hidden by hard things.
    pub fn read(&self, sc: &Scene, st: &Store, x: V, t: &mut Tally) -> (f32, f32) {
        match self {
            Beam::View(v) => v.read(x, t),
            Beam::Cells(v) => { let n = st.near(sc, x, t); t.reads += 1; n.0[..n.1].iter().fold((0., 0.), |s, &(i, w)| (s.0 + w * v[i as usize].0, s.1 + w * v[i as usize].1)) }
        }
    }
    pub fn bytes(&self) -> usize { match self { Beam::View(v) => v.bytes(), Beam::Cells(v) => 4 * v.len() } }
}
