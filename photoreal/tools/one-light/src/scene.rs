//! What every method and the truth read alike: matter on a fine grid (smooth between its points), hard things as
//! a distance grid, one list of lights as functions of the clock, a sky.
use crate::base::*;

#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Curve { Steady, Pulse { at: f32, width: f32 } }
#[derive(Clone, Copy, Debug)]
pub struct Light {
    pub id: u32,
    /// Place, or for a far light the unit direction toward it.
    pub p: V,
    /// Radius, or for a far light the sine of its half angle.
    pub r: f32,
    /// Power per steradian at strength 1, or for a far light its power per area.
    pub i: C,
    pub on: f32,
    pub far: bool,
    /// Followed by itself; the rest are grouped.
    pub strong: bool,
    /// Strong lights that brighten and dim as one (the strokes of a flash) share one stored answer.
    pub grp: u32,
    pub curve: Curve,
}
impl Light {
    pub fn new(id: u32, p: V, r: f32, i: C, strong: bool) -> Light { Light { id, p, r, i, on: 1., far: false, strong, grp: id, curve: Curve::Steady } }
    /// Strength `ago` seconds before the clock's time.
    #[inline] pub fn when(&self, ago: f32) -> f32 {
        match self.curve { Curve::Steady => self.on, Curve::Pulse { at, width } => { let x = (at - ago) / width; if x.abs() < 1. { self.on * (1. - x * x) * 0.9375 * (1. - x * x) } else { 0. } } }
    }
    /// Direction toward the light, distance, and light arriving per unit of `i` if nothing is between.
    #[inline] pub fn to(&self, x: V) -> (V, f32, f32) {
        if self.far { return (self.p, 1e9, 1.) }
        let v = self.p - x;
        let d2 = v.dot(v).max(1e-12);
        let d = d2.sqrt();
        let q = self.r * self.r / d2;
        let w = if q >= 1. { 2. / (self.r * self.r) } else if q < 1e-3 { 1. / d2 } else { 2. / (self.r * self.r) * (1. - (1. - q).sqrt()) };
        (v / d, d, w)
    }
    /// The same toward a random point of its disc.
    pub fn pick(&self, x: V, r: &mut Rng) -> (V, f32, f32) {
        let (l, d, w) = self.to(x);
        let s2 = if self.far { self.r * self.r } else { (self.r / d).powi(2) };
        if s2 >= 1. { return (l, d, w) }
        let c = 1. - r.f() * (1. - (1. - s2).sqrt());
        (around(l, c, 6.2831853 * r.f()), d, w)
    }
}
#[derive(Clone, Copy)]
pub struct Mat { pub alb: C, pub glow: C, pub mirror: f32 }

pub struct Scene {
    pub name: &'static str,
    pub lo: V, pub size: V,
    /// Matter: points along each axis, spacing.
    pub n: [usize; 3], pub h: V,
    pub rho: Vec<f32>,
    /// Loss per length at density 1, share scattered, forwardness.
    pub k: C, pub alb: C, pub g: f32,
    /// Light given off by the matter itself, two kinds with their colours (stars too many to list).
    pub glow: Option<(Vec<[f32; 2]>, [C; 2])>,
    block: Vec<bool>, nb: [usize; 3],
    /// Means over cells, each half as fine as the one before.
    pub mips: Vec<Mip>,
    pub ns: [usize; 3], pub hs: V, pub sdf: Vec<f32>,
    pub mat: fn(V, V) -> Mat,
    pub lights: Vec<Light>,
    pub sky: fn(V) -> C,
    /// Speed of light in lengths per second of the clock; 0: at once.
    pub c: f32,
    /// A loss per length everywhere, matter or not: how the choice asks a solve for its mean delay (rivals.rs `delays`).
    pub slow: f32,
    pub tree: Tree,
    pub cam: Cam,
    pub anim: fn(&mut Vec<Light>, f32),
    pub exposure: f32,
    /// Flat things with frames of their own (galaxies): light is kept in those.
    pub discs: Vec<Frame>,
    /// There is more than the flat things: the scene's own box holds the rest.
    pub rest: bool,
}
#[derive(Clone, Copy, Debug)]
pub struct Frame { pub c: V, pub ax: [V; 3], pub half: V, pub pitch: f32, /** thickness of its matter: wide steps must not smear it */ pub thin: f32 }
impl Frame {
    pub fn into(&self, p: V) -> V { let q = p - self.c; V(q.dot(self.ax[0]), q.dot(self.ax[1]), q.dot(self.ax[2])) }
    pub fn out(&self, q: V) -> V { self.c + self.ax[0] * q.0 + self.ax[1] * q.1 + self.ax[2] * q.2 }
}
pub struct Mip { pub n: [usize; 3], pub h: V, pub rho: Vec<f32>, pub glow: Vec<[f32; 2]> }
#[derive(Clone, Copy)]
pub struct Cam { pub eye: V, pub at: V, pub fov: f32 }

const B: usize = 4;
impl Scene {
    pub fn assemble(name: &'static str, lo: V, size: V, n: [usize; 3], k: C, alb: C, g: f32, dens: impl Fn(V) -> f32 + Sync) -> Scene {
        let h = V(size.0 / (n[0] - 1) as f32, size.1 / (n[1] - 1) as f32, size.2 / (n[2] - 1) as f32);
        let mut rho = vec![0f32; n[0] * n[1] * n[2]];
        par(&mut rho, n[0] * n[1], |s, c| { let z = s / (n[0] * n[1]); for (i, v) in c.iter_mut().enumerate() { *v = dens(lo + V((i % n[0]) as f32 * h.0, (i / n[0]) as f32 * h.1, z as f32 * h.2)) } });
        let mut s = Scene { name, lo, size, n, h, rho, k, alb, g, glow: None, block: vec![], nb: [0; 3], mips: vec![], ns: [0; 3], hs: V::I, sdf: vec![],
            mat: |_, _| Mat { alb: V(0.3, 0.3, 0.3), glow: V::O, mirror: 0. }, lights: vec![], sky: |_| V::O, c: 0., slow: 0., tree: Tree::default(),
            cam: Cam { eye: V::O, at: V::I, fov: 40. }, anim: |_, _| {}, exposure: 1., discs: vec![], rest: false };
        s.index();
        s
    }
    pub fn glowing(mut self, col: [C; 2], f: impl Fn(V) -> [f32; 2] + Sync) -> Scene {
        let (n, h, lo) = (self.n, self.h, self.lo);
        let mut e = vec![[0f32; 2]; self.rho.len()];
        par(&mut e, n[0] * n[1], |s, c| { let z = s / (n[0] * n[1]); for (i, v) in c.iter_mut().enumerate() { *v = f(lo + V((i % n[0]) as f32 * h.0, (i / n[0]) as f32 * h.1, z as f32 * h.2)) } });
        self.glow = Some((e, col));
        self.index();
        self
    }
    pub fn solid(mut self, ns: [usize; 3], f: impl Fn(V) -> f32 + Sync, mat: fn(V, V) -> Mat) -> Scene {
        self.ns = ns;
        self.hs = V(self.size.0 / (ns[0] - 1) as f32, self.size.1 / (ns[1] - 1) as f32, self.size.2 / (ns[2] - 1) as f32);
        let (h, lo) = (self.hs, self.lo);
        self.sdf = vec![0.; ns[0] * ns[1] * ns[2]];
        par(&mut self.sdf, ns[0] * ns[1], |s, c| { let z = s / (ns[0] * ns[1]); for (i, v) in c.iter_mut().enumerate() { *v = f(lo + V((i % ns[0]) as f32 * h.0, (i / ns[0]) as f32 * h.1, z as f32 * h.2)) } });
        self.mat = mat;
        self
    }
    /// The same scene again, to be changed without touching the first.
    pub fn share(s: &Scene) -> Scene {
        Scene { name: s.name, lo: s.lo, size: s.size, n: s.n, h: s.h, rho: s.rho.clone(), k: s.k, alb: s.alb, g: s.g, glow: s.glow.clone(), block: s.block.clone(), nb: s.nb,
            mips: s.mips.iter().map(|m| Mip { n: m.n, h: m.h, rho: m.rho.clone(), glow: m.glow.clone() }).collect(), ns: s.ns, hs: s.hs, sdf: s.sdf.clone(), mat: s.mat, lights: s.lights.clone(), sky: s.sky, c: s.c, slow: s.slow,
            tree: Tree { nodes: s.tree.nodes.clone(), list: s.tree.list.clone() }, cam: s.cam, anim: s.anim, exposure: s.exposure, discs: s.discs.clone(), rest: s.rest }
    }
    /// Lights at the clock's time, and their tree.
    pub fn set_clock(&mut self, t: f32) { let f = self.anim; f(&mut self.lights, t); self.tree = Tree::build(self) }
    pub fn strong(&self) -> Vec<Light> { self.lights.iter().filter(|l| l.strong && l.on > 0.).copied().collect() }

    fn index(&mut self) {
        let n = self.n;
        self.nb = [(n[0] - 2) / B + 1, (n[1] - 2) / B + 1, (n[2] - 2) / B + 1];
        let nb = self.nb;
        self.block = vec![false; nb[0] * nb[1] * nb[2]];
        for z in 0..n[2] { for y in 0..n[1] { for x in 0..n[0] {
            let i = x + n[0] * (y + n[1] * z);
            if self.rho[i] > 0. || self.glow.as_ref().map_or(false, |g| g.0[i][0] + g.0[i][1] > 0.) {
                let r = |v: usize, m: usize| (v.max(1) - 1) / B..=(v / B).min(m - 1);
                for c in r(z, nb[2]) { for b in r(y, nb[1]) { for a in r(x, nb[0]) { self.block[a + nb[0] * (b + nb[1] * c)] = true } } }
            }
        } } }
        // Cell means, then halves.
        self.mips.clear();
        let m = [n[0] - 1, n[1] - 1, n[2] - 1];
        let at = |x: usize, y: usize, z: usize| x + n[0] * (y + n[1] * z);
        let mut rho = vec![0f32; m[0] * m[1] * m[2]];
        let mut glow = vec![[0f32; 2]; if self.glow.is_some() { rho.len() } else { 0 }];
        for z in 0..m[2] { for y in 0..m[1] { for x in 0..m[0] { for c in 0..8 {
            let (i, o) = (at(x + (c & 1), y + (c >> 1 & 1), z + (c >> 2)), x + m[0] * (y + m[1] * z));
            rho[o] += self.rho[i] / 8.;
            if let Some(g) = &self.glow { glow[o][0] += g.0[i][0] / 8.; glow[o][1] += g.0[i][1] / 8.; }
        } } } }
        self.mips.push(Mip { n: m, h: self.h, rho, glow });
        while self.mips.last().unwrap().n.iter().any(|&x| x > 4) && self.mips.len() < 7 {
            let a = self.mips.last().unwrap();
            let q = [(a.n[0] + 1) / 2, (a.n[1] + 1) / 2, (a.n[2] + 1) / 2];
            let mut rho = vec![0f32; q[0] * q[1] * q[2]];
            let mut glow = vec![[0f32; 2]; if a.glow.is_empty() { 0 } else { rho.len() }];
            for z in 0..a.n[2] { for y in 0..a.n[1] { for x in 0..a.n[0] {
                let (i, o) = (x + a.n[0] * (y + a.n[1] * z), x / 2 + q[0] * (y / 2 + q[1] * (z / 2)));
                rho[o] += a.rho[i] / 8.;
                if !glow.is_empty() { glow[o][0] += a.glow[i][0] / 8.; glow[o][1] += a.glow[i][1] / 8.; }
            } } }
            let b = Mip { n: q, h: a.h * 2., rho, glow };
            self.mips.push(b);
        }
    }

    #[inline] pub fn density(&self, p: V) -> f32 {
        let (q, n) = (p - self.lo, self.n);
        let (x, y, z) = ((q.0 / self.h.0).clamp(0., (n[0] - 1) as f32 - 1e-3), (q.1 / self.h.1).clamp(0., (n[1] - 1) as f32 - 1e-3), (q.2 / self.h.2).clamp(0., (n[2] - 1) as f32 - 1e-3));
        tri(&self.rho, n, x, y, z)
    }
    pub fn emission(&self, p: V) -> C {
        let Some((e, col)) = &self.glow else { return V::O };
        let (q, n) = (p - self.lo, self.n);
        let (x, y, z) = ((q.0 / self.h.0).clamp(0., (n[0] - 1) as f32 - 1e-3), (q.1 / self.h.1).clamp(0., (n[1] - 1) as f32 - 1e-3), (q.2 / self.h.2).clamp(0., (n[2] - 1) as f32 - 1e-3));
        let (i, j, k) = (x as usize, y as usize, z as usize);
        let (u, v, w) = (x - i as f32, y - j as f32, z - k as f32);
        let mut t = [0f32; 2];
        for c in 0..8 {
            let (a, b, d) = (c & 1, c >> 1 & 1, c >> 2);
            let f = (if a == 1 { u } else { 1. - u }) * (if b == 1 { v } else { 1. - v }) * (if d == 1 { w } else { 1. - w });
            let s = e[i + a + n[0] * (j + b + n[1] * (k + d))];
            t[0] += f * s[0]; t[1] += f * s[1];
        }
        col[0] * t[0] + col[1] * t[1]
    }
    #[inline] pub fn dist(&self, p: V) -> f32 {
        if self.sdf.is_empty() { return 1e9 }
        let (q, n) = (p - self.lo, self.ns);
        let (x, y, z) = ((q.0 / self.hs.0).clamp(0., (n[0] - 1) as f32 - 1e-3), (q.1 / self.hs.1).clamp(0., (n[1] - 1) as f32 - 1e-3), (q.2 / self.hs.2).clamp(0., (n[2] - 1) as f32 - 1e-3));
        tri(&self.sdf, n, x, y, z)
    }
    pub fn normal(&self, p: V) -> V {
        let e = self.hs.0.min(self.hs.2) * 0.6;
        V(self.dist(p + V(e, 0., 0.)) - self.dist(p - V(e, 0., 0.)), self.dist(p + V(0., e, 0.)) - self.dist(p - V(0., e, 0.)), self.dist(p + V(0., 0., e)) - self.dist(p - V(0., 0., e))).unit()
    }
    /// Stretch of a ray inside the box.
    pub fn span(&self, o: V, d: V, far: f32) -> Option<(f32, f32)> {
        let (mut a, mut b) = (0f32, far);
        for i in 0..3 {
            let (q, r) = (self.lo.at(i) - o.at(i), 1. / if d.at(i).abs() < 1e-12 { 1e-12 } else { d.at(i) });
            let (s, t) = (q * r, (q + self.size.at(i)) * r);
            a = a.max(s.min(t)); b = b.min(s.max(t));
        }
        if a < b { Some((a, b)) } else { None }
    }
    /// First hard thing along a ray.
    pub fn hit(&self, o: V, d: V, far: f32) -> Option<f32> {
        if self.sdf.is_empty() { return None }
        let (a, b) = self.span(o, d, far)?;
        // Never less than a part of a cell: the grid holds nothing thinner, and a crossing is then found between two steps.
        let e = self.hs.0.min(self.hs.1).min(self.hs.2) * 0.4;
        let (mut t, mut s) = (a, self.dist(o + d * a));
        if s <= 0. { return Some(t) }
        while t < b {
            let u = (t + (s * 0.95).max(e)).min(b + 1e-3);
            let v = self.dist(o + d * u);
            if v <= 0. {
                let (mut p, mut q, mut x, mut y) = (t, u, s, v);
                for _ in 0..4 { let m = p + (q - p) * (x / (x - y)).clamp(0.05, 0.95); let z = self.dist(o + d * m); if z > 0. { p = m; x = z } else { q = m; y = z } }
                return Some(p);
            }
            t = u; s = v;
        }
        None
    }
    /// Walk the matter cell by cell: `f(t0, t1, density at start, middle, end)`; stops when it says false.
    #[inline] pub fn walk(&self, o: V, d: V, t0: f32, t1: f32, mut f: impl FnMut(f32, f32, f32, f32, f32) -> bool) {
        let Some((a, b)) = self.span(o, d, t1) else { return };
        let a = a.max(t0);
        if a >= b { return }
        let n = self.n;
        let q = o - self.lo;
        let (mut c, mut next, mut step, mut dt) = ([0i32; 3], [0f32; 3], [0i32; 3], [0f32; 3]);
        for i in 0..3 {
            let (di, hi) = (d.at(i), self.h.at(i));
            let x = (q.at(i) + di * (a + 1e-5 * hi)) / hi;
            c[i] = (x.floor() as i32).clamp(0, n[i] as i32 - 2);
            if di.abs() < 1e-9 { next[i] = 1e30; dt[i] = 1e30; continue }
            step[i] = if di > 0. { 1 } else { -1 };
            dt[i] = hi / di.abs();
            next[i] = ((c[i] + (di > 0.) as i32) as f32 * hi - q.at(i)) / di;
        }
        let mut t = a;
        let mut last = -1f32;
        let glow = self.glow.is_some();
        loop {
            let i = if next[0] < next[1] { if next[0] < next[2] { 0 } else { 2 } } else if next[1] < next[2] { 1 } else { 2 };
            let e = next[i].min(b);
            let bi = [c[0] as usize / B, c[1] as usize / B, c[2] as usize / B];
            if self.block[bi[0] + self.nb[0] * (bi[1] + self.nb[1] * bi[2])] {
                if e > t {
                    let r0 = if last >= 0. { last } else { self.density(o + d * t) };
                    let rm = self.density(o + d * (0.5 * (t + e)));
                    let r1 = self.density(o + d * e);
                    last = r1;
                    if (glow || r0 + rm + r1 > 0.) && !f(t, e, r0, rm, r1) { return }
                }
            } else { last = -1. }
            if e >= b { return }
            t = t.max(e);
            c[i] += step[i];
            if c[i] < 0 || c[i] > n[i] as i32 - 2 { return }
            next[i] += dt[i];
        }
    }
    /// Box of the scene as a frame.
    pub fn frame(&self) -> Frame { Frame { c: self.lo + self.size * 0.5, ax: [V(1., 0., 0.), V(0., 1., 0.), V(0., 0., 1.)], half: self.size * 0.5, pitch: 0., thin: 1e9 } }
    /// The matter with a share g^2 of each turn's forward peak counted as no turn (Joseph, Wiscombe, Weinman 1976): loss, share scattered, moments.
    pub fn eased(&self) -> (C, C, [f32; 3]) {
        let f = self.g * self.g;
        let k = V(self.k.0 * (1. - self.alb.0 * f), self.k.1 * (1. - self.alb.1 * f), self.k.2 * (1. - self.alb.2 * f));
        let a = self.alb.map(|a| a * (1. - f) / (1. - a * f));
        (k, a, [1., self.g / (1. + self.g), 0.])
    }
    /// Matter between two places of a ray.
    pub fn column(&self, o: V, d: V, t0: f32, t1: f32) -> f32 { let mut s = 0.; self.walk(o, d, t0, t1, |a, b, x, y, z| { s += (b - a) * (x + 4. * y + z) / 6.; true }); s }
    /// Share let through; none past a hard thing.
    pub fn through(&self, o: V, d: V, far: f32) -> C {
        if self.hit(o, d, far).is_some() { return V::O }
        (-(self.k * self.column(o, d, 0., far))).exp()
    }
    /// The same from the coarser means: steps grow with distance. `f(t0, t1, density, level)`.
    pub fn coarse(&self, o: V, d: V, far: f32, first: usize, spread: f32, cnt: &mut Tally, mut f: impl FnMut(f32, f32, f32, &Mip, usize) -> bool) {
        let Some((a, b)) = self.span(o, d, far) else { return };
        let mut t = a;
        while t < b {
            let base = self.h.0.min(self.h.1).min(self.h.2);
            let mut l = (((t * spread / base).max(1.)).log2() as usize).max(first).min(self.mips.len() - 1);
            let mut stop = b;
            for f in &self.discs {
                let (z, w) = ((o + d * t - f.c).dot(f.ax[2]), d.dot(f.ax[2]));
                let edge = 2.5 * f.thin;
                if z.abs() <= edge { l = l.min((f.thin / base).max(1.).log2() as usize) } else if z * w < 0. { stop = stop.min(t + (z.abs() - edge * 0.98) / w.abs()) }
            }
            let m = &self.mips[l];
            // Step: the way through about one cell, so that flat cells are crossed quickly along their long side.
            let st = 0.9 / ((d.0 / m.h.0).abs().max((d.1 / m.h.1).abs()).max((d.2 / m.h.2).abs()));
            let e = (t + st).min(stop);
            let q = o + d * (0.5 * (t + e)) - self.lo;
            let i = ((q.0 / m.h.0) as usize).min(m.n[0] - 1) + m.n[0] * (((q.1 / m.h.1) as usize).min(m.n[1] - 1) + m.n[1] * ((q.2 / m.h.2) as usize).min(m.n[2] - 1));
            cnt.reads += 1;
            if !f(t, e, m.rho[i], m, i) { return }
            t = e;
        }
    }
    pub fn ray(&self, x: f32, y: f32, w: f32, h: f32) -> (V, V) {
        let f = (self.cam.at - self.cam.eye).unit();
        let r = f.cross(V(0., 0., 1.)).unit();
        let u = r.cross(f);
        let s = (self.cam.fov.to_radians() / 2.).tan() * 2. / w;
        (self.cam.eye, (f + r * ((x - w / 2.) * s) + u * ((h / 2. - y) * s)).unit())
    }
}
#[inline] fn tri(a: &[f32], n: [usize; 3], x: f32, y: f32, z: f32) -> f32 {
    let (i, j, k) = (x as usize, y as usize, z as usize);
    let (u, v, w) = (x - i as f32, y - j as f32, z - k as f32);
    let o = i + n[0] * (j + n[1] * k);
    let (p, q) = (n[0], n[0] * n[1]);
    let s = &a[o..o + p + q + 2];
    let m = |a: f32, b: f32, t: f32| a + (b - a) * t;
    m(m(m(s[0], s[1], u), m(s[p], s[p + 1], u), v), m(m(s[q], s[q + 1], u), m(s[q + p], s[q + p + 1], u), v), w)
}

/// The weak lights summed over boxes that halve: the light columns of the engine's one octree.
#[derive(Default)]
pub struct Tree { pub nodes: Vec<Node>, pub list: Vec<Light> }
#[derive(Clone, Debug)]
pub struct Node { /** place of the member nearest the middle: a middle can lie inside a wall */ pub p: V, pub i: C, pub wide: f32, pub side: f32, pub kids: Vec<u32>, pub from: u32, pub to: u32 }
impl Tree {
    pub fn build(sc: &Scene) -> Tree {
        let mut t = Tree { nodes: vec![], list: sc.lights.iter().filter(|l| !l.strong).copied().collect() };
        if t.list.is_empty() { return t }
        let side = sc.size.max();
        let key = |p: V| { let q = (p - sc.lo) / side; let mut k = 0u64; for b in (0..12).rev() { for a in 0..3 { k = k << 1 | ((q.at(a).clamp(0., 0.99999) * 4096.) as u64 >> b & 1) } } k };
        t.list.sort_by_key(|l| (key(l.p), l.id));
        let keys: Vec<u64> = t.list.iter().map(|l| key(l.p)).collect();
        let n = keys.len();
        t.node(&keys, 0, n, 0, side);
        t
    }
    fn node(&mut self, keys: &[u64], a: usize, b: usize, depth: usize, side: f32) -> u32 {
        let me = self.nodes.len();
        self.nodes.push(Node { p: V::O, i: V::O, wide: 0., side, kids: vec![], from: a as u32, to: b as u32 });
        if b - a > 1 && depth < 12 {
            let sh = 3 * (11 - depth);
            let mut s = a;
            while s < b { let c = keys[s] >> sh; let mut e = s; while e < b && keys[e] >> sh == c { e += 1 } let k = self.node(keys, s, e, depth + 1, side / 2.); self.nodes[me].kids.push(k); s = e }
            // A box with one full child is that child.
            if self.nodes[me].kids.len() == 1 { let k = self.nodes[me].kids[0] as usize; let c = self.nodes[k].clone(); self.nodes[me] = c; return me as u32 }
        }
        let (mut i, mut p, mut w) = (V::O, V::O, 0.);
        // Places by full strength: a lamp that dims or goes out moves nothing and leaves the tree as it is.
        for l in &self.list[a..b] { i += l.i * l.on; p += l.p * l.i.sum(); w += l.i.sum() }
        p = p / w.max(1e-30);
        p = self.list[a..b].iter().map(|l| l.p).min_by(|x, y| (*x - p).len().total_cmp(&(*y - p).len())).unwrap();
        let wide = self.list[a..b].iter().map(|l| (l.p - p).len() + l.r).fold(0., f32::max);
        let m = &mut self.nodes[me];
        m.p = p; m.i = i; m.wide = wide;
        me as u32
    }
    /// One weak light by chance, about as often as it matters at `x`, and that chance.
    pub fn pick(&self, x: V, r: &mut Rng) -> Option<(Light, f32)> {
        if self.nodes.is_empty() { return None }
        let (mut at, mut pr) = (0usize, 1f32);
        loop {
            let m = &self.nodes[at];
            if m.kids.is_empty() { let n = (m.to - m.from) as f32; let j = m.from as usize + ((r.f() * n) as usize).min(n as usize - 1); return Some((self.list[j], pr / n)) }
            let w: Vec<f32> = m.kids.iter().map(|&k| { let c = &self.nodes[k as usize]; let v = c.p - x; (c.i.sum() + 1e-20) / v.dot(v).max(c.wide * c.wide).max(1e-6) }).collect();
            let s: f32 = w.iter().sum();
            let (mut u, mut j) = (r.f() * s, 0);
            while j + 1 < w.len() && u > w[j] { u -= w[j]; j += 1 }
            pr *= w[j] / s;
            at = m.kids[j] as usize;
        }
    }
    /// The fixed cut: groups whose width over distance is under `open`; the same for the same place, no chance in it.
    pub fn cut(&self, x: V, open: f32, f: &mut impl FnMut(&Node)) {
        if self.nodes.is_empty() { return }
        let mut st = vec![0u32];
        while let Some(k) = st.pop() {
            let m = &self.nodes[k as usize];
            let v = m.p - x;
            if m.kids.is_empty() || m.wide * m.wide < open * open * v.dot(v) { f(m) } else { st.extend(m.kids.iter()) }
        }
    }
}
