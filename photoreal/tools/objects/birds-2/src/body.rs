//! Flesh on bones: ellipsoids and tapered limbs that belong to bones and melt into one skin. The coat asks this skin where it is,
//! which way it faces and which way feathers grow on it.
use rosse_feathers::lie::Skin;
use crate::m::*;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Tag { Trunk, Neck, Head, Thigh, Tail }
#[derive(Clone, Copy, Debug)]
pub enum Shape { /** Tapered limb. */ Limb { a: V, b: V, ra: f32, rb: f32 }, /** Ellipsoid with its own axes. */ Egg { c: V, x: V, y: V, z: V, r: V } }
#[derive(Clone, Copy, Debug)]
pub struct Vol { pub shape: Shape, /** Way of the feathers. */ pub flow: V, pub tag: Tag, /** How softly it melts into its neighbours, m. */ pub melt: f32 }
impl Vol {
    #[inline] pub fn dist(&self, p: V) -> f32 {
        match self.shape {
            Shape::Limb { a, b, ra, rb } => { let (pa, ba) = (p - a, b - a); let h = sat(pa.dot(ba) / ba.dot(ba).max(1e-12)); (pa - ba * h).len() - (ra + (rb - ra) * h) }
            Shape::Egg { c, x, y, z, r } => { let q = p - c; let l = V(q.dot(x), q.dot(y), q.dot(z)); let u = V(l.0 / r.0, l.1 / r.1, l.2 / r.2); let w = V(u.0 / r.0, u.1 / r.1, u.2 / r.2); let (k0, k1) = (u.len(), w.len()); if k1 < 1e-9 { -r.0.min(r.1).min(r.2) } else { k0 * (k0 - 1.0) / k1 } }
        }
    }
}
/// A turned and placed frame: x forward, y left, z up.
#[derive(Clone, Copy, Debug)]
pub struct Frame { pub o: V, pub x: V, pub y: V, pub z: V }
impl Frame {
    /// Pitch lifts the front, yaw turns left, roll tips the top to the right.
    pub fn new(o: V, yaw: f32, pitch: f32, roll: f32) -> Frame { let (sy, cy) = yaw.sin_cos(); let (sp, cp) = pitch.sin_cos(); let x = V(cy * cp, sy * cp, sp); let y0 = V(-sy, cy, 0.0); let z0 = x.cross(y0); let (sr, cr) = roll.sin_cos(); Frame { o, x, y: y0 * cr + z0 * sr, z: z0 * cr - y0 * sr } }
    pub fn out(&self, p: V) -> V { self.o + self.dir(p) }
    pub fn dir(&self, p: V) -> V { self.x * p.0 + self.y * p.1 + self.z * p.2 }
    pub fn local(&self, p: V) -> V { self.back(p - self.o) }
    pub fn back(&self, q: V) -> V { V(q.dot(self.x), q.dot(self.y), q.dot(self.z)) }
}
#[derive(Clone, Debug)]
pub struct Body {
    pub vols: Vec<Vol>,
    pub trunk: Frame, /** Trunk length, m. */ pub L: f32,
    /// Eye point between the eyes; skull length.
    pub head: Frame, pub H: f32,
    /// Neck from trunk to skull, with the way its back faces.
    pub neck: Vec<(V, V)>,
    pub eyes: [(V, f32); 2],
    /// The flesh ends at the bill: a point and radius where no feathers root, by side.
    pub bill: V,
    /// Sound dish: on its face feathers fan out from the eyes.
    pub disc: f32,
    /// Trunk, neck and legs from the shared body builder, when they have been grown.
    pub flesh: Option<crate::flesh::Flesh>,
}
impl Body {
    fn blend(&self, p: V, out: &mut dyn FnMut(&Vol, f32)) -> f32 {
        let mut d = [0f32; 96]; let n = self.vols.len(); let mut lo = f32::MAX;
        for i in 0..n { d[i] = self.vols[i].dist(p); lo = lo.min(d[i]); }
        let (mut sw, mut sk) = (0.0, 0.0);
        for i in 0..n { let k = self.vols[i].melt; let w = (-(d[i] - lo) / k).exp(); sw += w; sk += w * k; }
        let k = 0.6 * sk / sw; let mut s = 0.0;
        for i in 0..n { let e = (d[i] - lo) / k; if e < 9.0 { let w = (-e).exp(); s += w; out(&self.vols[i], w); } }
        lo - k * s.ln()
    }
    /// As `blend`, but each volume is felt further off: what lies on the skin changes more slowly than its shape.
    fn wide(&self, p: V, by: f32, out: &mut dyn FnMut(&Vol, f32)) { let mut lo = f32::MAX; let mut d = [0f32; 96]; let n = self.vols.len(); for i in 0..n { d[i] = self.vols[i].dist(p); lo = lo.min(d[i]); } for i in 0..n { let e = (d[i] - lo) / (by * self.vols[i].melt); if e < 9.0 { out(&self.vols[i], (-e).exp()); } } }
    /// Share of each tag here: trunk, neck, head, thigh, tail.
    pub fn tags(&self, p: V) -> [f32; 5] { let mut t = [0.0; 5]; let mut s = 0.0; self.wide(p, 0.9, &mut |v, w| { t[v.tag as usize] += w; s += w; }); let mut t = t.map(|x| x / s);
        // near the skull it is head, whatever the neck's flesh does under it
        let k = self.skull(p); if k > t[2] && t[1] + t[2] > 0.0 { let g = (1.0 - k) / (1.0 - t[2]).max(1e-6); for i in [0, 1, 3, 4] { t[i] *= g; } t[2] = k; } t }
    /// 1 on the skull, falling to 0 a little way down the neck.
    fn skull(&self, p: V) -> f32 { let h = self.head.local(p) * (1.0 / self.H); let w = 0.16 * (self.disc > 0.0) as u32 as f32; 1.0 - smooth(0.46 + w, 0.64 + w, V(h.0 + 0.10, h.1, h.2 + 0.02).len()) }
    /// Place along the neck (0 trunk .. 1 skull) and how far toward its back (-1 throat .. 1 nape).
    pub fn on_neck(&self, p: V, n: V) -> (f32, f32) {
        let mut best = (f32::MAX, 0.0, V::all(0.0)); let m = self.neck.len() - 1;
        for i in 0..m { let (a, b) = (self.neck[i].0, self.neck[i + 1].0); let ba = b - a; let h = sat((p - a).dot(ba) / ba.dot(ba).max(1e-12)); let d = (p - a - ba * h).len(); if d < best.0 { best = (d, (i as f32 + h) / m as f32, mix(self.neck[i].1, self.neck[i + 1].1, h)); } }
        (best.1, n.dot(best.2.unit()))
    }
    /// The feathered part of the shank, which has no flesh of its own.
    fn boot(&self, v: &Vol) -> bool { self.disc > 0.0 && v.melt < 0.31 * self.vols.iter().map(|x| x.melt).fold(0.0, f32::max) }
    pub fn bounds(&self, pad: f32) -> (V, V) { let (mut a, mut b) = (V::all(1e9), V::all(-1e9)); for v in &self.vols { match v.shape { Shape::Limb { a: p, b: q, ra, rb } => { let r = V::all(ra.max(rb)); a = a.min(p - r).min(q - r); b = b.max(p + r).max(q + r); } Shape::Egg { c, r, x, y, z } => { let e = |i: usize| ((x[i] * r.0).powi(2) + (y[i] * r.1).powi(2) + (z[i] * r.2).powi(2)).sqrt(); let r = V(e(0), e(1), e(2)); a = a.min(c - r); b = b.max(c + r); } } } (a - V::all(pad), b + V::all(pad)) }
    /// Volume and middle by counting cells.
    pub fn weigh(&self, n: usize) -> (f32, V) { let (a, b) = self.bounds(0.0); let s = (b - a).0.max((b - a).1).max((b - a).2) / n as f32; let e = b - a; let (nx, ny, nz) = ((e.0 / s) as usize + 1, (e.1 / s) as usize + 1, (e.2 / s) as usize + 1); let mut v = 0.0; let mut c = V::all(0.0); for i in 0..nx { for j in 0..ny { for k in 0..nz { let p = a + V(i as f32 + 0.5, j as f32 + 0.5, k as f32 + 0.5) * s; if self.dist(p) < 0.0 { v += 1.0; c += p; } } } } (v * s * s * s, c * (1.0 / v.max(1.0))) }
}
impl Skin for Body {
    fn dist(&self, p: V) -> f32 {
        let mut d = match &self.flesh {
            None => self.blend(p, &mut |_, _| {}),
            Some(f) => { // the builder's flesh, joined softly to our head and to the blade that guides the tail coverts
                let (mut s, mut lo, mut k) = (0.0f32, f32::MAX, 1e-4); let mut e = [0f32; 96]; let mut n = 0;
                for v in &self.vols { if v.tag == Tag::Head || v.tag == Tag::Tail || (v.tag == Tag::Thigh && self.boot(v)) { e[n] = v.dist(p); if e[n] < lo { lo = e[n]; k = 0.6 * v.melt; } n += 1; } }
                for x in &e[..n] { s += (-(x - lo) / k).exp(); } let head = lo - k * s.ln(); let fl = f.at(p);
                let k = 4.0 * k; let h = (k - (head - fl).abs()).max(0.0) / k; head.min(fl) - h * h * k * 0.25 } };
        // sockets
        for (c, r) in self.eyes { let e = r * 0.96 - (p - c).len(); let k = r * 0.10; if e > d - 4.0 * k { let h = sat(0.5 + 0.5 * (e - d) / k); d = d + (e - d) * h + k * h * (1.0 - h); } }
        d
    }
    fn normal(&self, p: V) -> V { let e = self.L * 4e-4; let g = |v: V| self.dist(p + v); let (a, b, c, d) = (g(V(e, -e, -e)), g(V(-e, -e, e)), g(V(-e, e, -e)), g(V(e, e, e))); let n = V(1.0, -1.0, -1.0) * a + V(-1.0, -1.0, 1.0) * b + V(-1.0, 1.0, -1.0) * c + V(1.0, 1.0, 1.0) * d; if n.dot(n) < 1e-20 { V(0.0, 0.0, 1.0) } else { n.unit() } }
    fn flow(&self, p: V) -> V {
        let mut f = V::all(0.0); let mut s = 0.0;
        let k = 1.0 - 0.94 * self.skull(p); self.wide(p, 2.2, &mut |v, w| { let w = if v.tag == Tag::Head { w } else { w * k }; f += v.flow * w; s += w; });
        f = f * (1.0 / s);
        if self.disc > 0.0 { let h = self.head.local(p) * (1.0 / self.H); let k = smooth(0.0, 0.12, h.0); if k > 0.0 { let s = if h.1 >= 0.0 { 1.0 } else { -1.0 }; let out = V(0.0, h.1 - 0.17 * s, h.2 + 0.02); let f2 = self.head.dir(out.unit() + V(0.10, 0.0, 0.0)); f = mix(f, f2, k); } return f; }
        // on the head all feathers point away from the bill
        { let k = self.skull(p); if k > 0.0 { let h = self.head.local(p - self.bill) * (1.0 / self.H); let r = h.len().max(1e-4); let e = 1.4 * smooth(0.60, 0.12, r) / r; f = mix(f, self.head.dir(V(-1.0, e * h.1, e * h.2 - 0.10)), 0.85 * k); } }
        // round the eye, not over it
        for (c, r) in self.eyes { let d = p - c; let l = d.len(); let k = 1.0 - smooth(1.1 * r, 2.6 * r, l); if k > 0.0 { let u = d * (1.0 / l.max(1e-9)); let into = f.dot(u).min(0.0); f = f - u * (into * k * 1.15); } }
        f
    }
}
