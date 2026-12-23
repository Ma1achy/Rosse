// The scene file written by ../kit.ts, and rays through it. A plant is a list of parts; a part is one shared mesh or a volume of leaf cover.
use crate::{bvh::*, m::*};
use std::collections::HashMap;
pub struct Tex { pub w: usize, pub h: usize, pub d: Vec<u8> }
impl Tex { /// albedo (square-root coded) and height, wrapping, bilinear
    pub fn at(&self, u: f32, v: f32) -> [f32; 4] { let (x, y) = ((u - u.floor()) * self.w as f32 - 0.5, (v - v.floor()) * self.h as f32 - 0.5); let (i, j) = (x.floor(), y.floor()); let (p, q) = (x - i, y - j); let (w, h) = (self.w as i32, self.h as i32); let g = |a: i32, b: i32, c: usize| self.d[((b.rem_euclid(h) * w + a.rem_euclid(w)) * 4) as usize + c] as f32 / 255.0; let mut o = [0.0; 4]; for c in 0..4 { let (i, j) = (i as i32, j as i32); o[c] = (g(i, j, c) * (1.0 - p) + g(i + 1, j, c) * p) * (1.0 - q) + (g(i, j + 1, c) * (1.0 - p) + g(i + 1, j + 1, c) * p) * q; } o } }
#[derive(Clone, Copy)] pub struct Mat { pub kind: u32, pub refl: V, pub tran: V, pub rough: f32, pub f0: f32, pub vein: u32, pub nv: f32, pub tex: usize, pub bump: f32, pub moss: f32 }
pub struct Mesh { tri: Vec<[f32; 9]>, pub idx: Vec<[u32; 3]>, pub mat: Vec<u32>, pub pos: Vec<V>, pub nrm: Vec<V>, pub uv: Vec<[f32; 2]>, pub col: Vec<[u8; 4]>, b: Bvh }
pub struct Vol { n: [usize; 3], lo: V, hi: V, dens: Vec<f32>, pub col: Vec<[u8; 4]>, pub leaf: usize, pub wood: usize }
pub struct Part { id: u32, inv: M, tint: V }
pub struct Obj { parts: Vec<Part>, b: Bvh }
pub struct Inst { obj: u32, inv: M, tint: V }
pub struct Scene { pub tex: Vec<Tex>, pub mat: Vec<Mat>, pub mesh: Vec<Mesh>, pub vol: Vec<Vol>, pub obj: Vec<Obj>, pub inst: Vec<Inst>, b: Bvh, pub tris: u64 }
#[derive(Clone, Copy)] pub struct Hit { pub t: f32, pub inst: u32, pub part: u32, pub tri: u32, pub u: f32, pub v: f32 }
/// What a hit is made of, in world space.
pub struct Surf { pub mat: Mat, pub n: V, pub ng: V, pub uv: [f32; 2], pub col: V, pub du: V, pub dv: V, pub local: V, pub open: f32, pub vol: bool }
struct Rd<'a> { d: &'a [u8], o: usize }
impl Rd<'_> { fn u(&mut self) -> u32 { let v = u32::from_le_bytes(self.d[self.o..self.o + 4].try_into().unwrap()); self.o += 4; v } fn f(&mut self) -> f32 { f32::from_bits(self.u()) } fn v(&mut self) -> V { V(self.f(), self.f(), self.f()) } fn m(&mut self) -> M { let mut m = [0.0; 12]; for x in m.iter_mut() { *x = self.f(); } M(m) } fn by(&mut self, n: usize) -> Vec<u8> { let v = self.d[self.o..self.o + n].to_vec(); self.o += (n + 3) & !3; v } }
fn moved(b: &Box3, m: &M) -> Box3 { let mut o = Box3::NONE; for k in 0..8 { o.pt(m.pt(V(if k & 1 > 0 { b.a.0 } else { b.b.0 }, if k & 2 > 0 { b.a.1 } else { b.b.1 }, if k & 4 > 0 { b.a.2 } else { b.b.2 }))); } o }
impl Scene {
    pub fn read(path: &str) -> Scene {
        let d = std::fs::read(path).expect("scene file"); let mut r = Rd { d: &d, o: 4 }; assert_eq!(&d[..4], b"LIV1");
        let n = r.u(); let tex = (0..n).map(|_| { let (w, h) = (r.u() as usize, r.u() as usize); Tex { w, h, d: r.by(w * h * 4) } }).collect();
        let n = r.u(); let mat = (0..n).map(|_| { let m = Mat { kind: r.f() as u32, refl: r.v(), tran: r.v(), rough: r.f(), f0: r.f(), vein: r.f() as u32, nv: r.f(), tex: r.f() as usize, bump: r.f(), moss: r.f() }; r.f(); r.f(); m }).collect();
        let n = r.u(); let mut raw = vec![]; for _ in 0..n { let (nv, nt) = (r.u() as usize, r.u() as usize); let pos: Vec<V> = (0..nv).map(|_| r.v()).collect(); let nrm: Vec<V> = (0..nv).map(|_| r.v()).collect(); let uv: Vec<[f32; 2]> = (0..nv).map(|_| [r.f(), r.f()]).collect(); let c = r.by(nv * 4); let col = c.chunks(4).map(|c| [c[0], c[1], c[2], c[3]]).collect::<Vec<_>>(); let idx: Vec<[u32; 3]> = (0..nt).map(|_| [r.u(), r.u(), r.u()]).collect(); let mat: Vec<u32> = (0..nt).map(|_| r.u()).collect(); raw.push(Some((pos, nrm, uv, col, idx, mat))); }
        let total = raw.len(); let slot = std::sync::Mutex::new(raw.into_iter().enumerate().collect::<Vec<_>>()); let out = std::sync::Mutex::new((0..total).map(|_| None).collect::<Vec<Option<Mesh>>>());
        std::thread::scope(|s| { for _ in 0..4 { s.spawn(|| loop { let j = slot.lock().unwrap().pop(); let Some((i, Some((pos, nrm, uv, col, idx, mat)))) = j else { break }; let bx: Vec<Box3> = idx.iter().map(|t| { let mut b = Box3::NONE; for &k in t { b.pt(pos[k as usize]); } b }).collect(); let b = Bvh::new(&bx, 4);
            let idx: Vec<[u32; 3]> = b.order.iter().map(|&i| idx[i as usize]).collect(); let mat = b.order.iter().map(|&i| mat[i as usize]).collect(); let tri = idx.iter().map(|t| { let (a, b, c) = (pos[t[0] as usize], pos[t[1] as usize], pos[t[2] as usize]); let (e, f) = (b - a, c - a); [a.0, a.1, a.2, e.0, e.1, e.2, f.0, f.1, f.2] }).collect(); out.lock().unwrap()[i] = Some(Mesh { tri, idx, mat, pos, nrm, uv, col, b }); }); } });
        let mesh: Vec<Mesh> = out.into_inner().unwrap().into_iter().map(|m| m.unwrap()).collect();
        let n = r.u(); let vol: Vec<Vol> = (0..n).map(|_| { let q = [r.u() as usize, r.u() as usize, r.u() as usize]; let (leaf, wood) = (r.u() as usize, r.u() as usize); let (lo, hi) = (r.v(), r.v()); let c = q[0] * q[1] * q[2]; let dens = (0..c).map(|_| r.f()).collect(); let b = r.by(c * 4); Vol { n: q, lo, hi, dens, col: b.chunks(4).map(|c| [c[0], c[1], c[2], c[3]]).collect(), leaf, wood } }).collect();
        let mut tc: Vec<u64> = vec![]; let n = r.u(); let obj: Vec<Obj> = (0..n).map(|_| { let k = r.u(); let mut bx = vec![]; let mut c = 0; let parts: Vec<Part> = (0..k).map(|_| { let id = r.u(); let m = r.m(); let t = r.v(); let b = if id >> 31 == 1 { let v = &vol[(id & 0x7fffffff) as usize]; Box3 { a: v.lo, b: v.hi } } else { c += mesh[id as usize].idx.len() as u64; mesh[id as usize].b.all }; bx.push(moved(&b, &m)); Part { id, inv: m.inv(), tint: t } }).collect(); tc.push(c); Obj { parts, b: Bvh::new(&bx, 1) } }).collect();
        let n = r.u(); let mut bx = Vec::with_capacity(n as usize); let mut tris = 0; let inst: Vec<Inst> = (0..n).map(|_| { let o = r.u(); let m = r.m(); let t = r.v(); bx.push(moved(&obj[o as usize].b.all, &m)); tris += tc[o as usize]; Inst { obj: o, inv: m.inv(), tint: t } }).collect(); let b = Bvh::new(&bx, 1); Scene { tex, mat, mesh, vol, obj, inst, b, tris }
    }
    /// Nearest hit, or any hit when ANY.
    pub fn trace<const ANY: bool>(&self, o: V, d: V, tmin: f32, tmax: f32, rng: &mut Rng) -> Option<Hit> {
        let mut best: Option<Hit> = None; let mut far = tmax;
        self.b.walk(o, d, tmin, &mut far, |ii, _, far| { let iid = self.b.order[ii]; let I = &self.inst[iid as usize]; let (o1, d1) = (I.inv.pt(o), I.inv.dir(d)); let ob = &self.obj[I.obj as usize];
            ob.b.walk(o1, d1, tmin, far, |pi, _, far| { let pid = ob.b.order[pi]; let P = &ob.parts[pid as usize]; let (o2, d2) = (P.inv.pt(o1), P.inv.dir(d1));
                if P.id >> 31 == 1 { let v = &self.vol[(P.id & 0x7fffffff) as usize]; if let Some((t, c)) = v.pass(o2, d2, tmin, *far, rng) { *far = t; best = Some(Hit { t, inst: iid, part: pid, tri: c, u: rng.u(), v: rng.u() }); return ANY; } return false; }
                let m = &self.mesh[P.id as usize]; m.b.walk(o2, d2, tmin, far, |f, n, far| { for k in f..f + n { let q = &m.tri[k]; let (a, e, g) = (V(q[0], q[1], q[2]), V(q[3], q[4], q[5]), V(q[6], q[7], q[8])); let p = d2.cross(g); let det = e.dot(p); if det == 0.0 { continue; } let iv = 1.0 / det; let s = o2 - a; let u = s.dot(p) * iv; if !(u >= 0.0 && u <= 1.0) { continue; } let c = s.cross(e); let v = d2.dot(c) * iv; if !(v >= 0.0 && u + v <= 1.0) { continue; } let t = g.dot(c) * iv; if t > tmin && t < *far { if ANY && self.mat[m.mat[k] as usize].kind == 3 { continue; } *far = t; best = Some(Hit { t, inst: iid, part: pid, tri: k as u32, u, v }); if ANY { return true; } } } false }) }) });
        best
    }
    pub fn surf(&self, h: &Hit, o: V, d: V) -> Surf {
        let I = &self.inst[h.inst as usize]; let P = &self.obj[I.obj as usize].parts[h.part as usize]; let back = |n: V| I.inv.tdir(P.inv.tdir(n)); let tint = P.tint * I.tint; let local = I.inv.pt(o + d * h.t);
        if P.id >> 31 == 1 { let v = &self.vol[(P.id & 0x7fffffff) as usize]; let c = v.col[h.tri as usize]; let z = 1.0 - 2.0 * h.u; let r = (1.0 - z * z).max(0.0).sqrt(); let a = 6.2831853 * h.v; let mut n = V(r * a.cos(), r * a.sin(), z * 1.35).unit(); let wood = ((h.tri.wrapping_mul(2654435761) >> 8) ^ (h.u * 4096.0) as u32) & 255 < c[3] as u32; if n.dot(d) > 0.0 { n = -n; } let m = self.mat[if wood { v.wood } else { v.leaf }]; return Surf { mat: Mat { vein: 0, bump: 0.0, ..m }, n, ng: n, uv: [0.0, 0.0], col: if wood { V::all(1.0) } else { V(c[0] as f32, c[1] as f32, c[2] as f32) * (1.0 / 128.0) * tint }, du: V(0.0, 0.0, 0.0), dv: V(0.0, 0.0, 0.0), local, open: 1.0, vol: true }; }
        let m = &self.mesh[P.id as usize]; let t = m.idx[h.tri as usize]; let w = [1.0 - h.u - h.v, h.u, h.v]; let mut n = V(0.0, 0.0, 0.0); let mut uv = [0.0; 2]; let mut c = [0f32; 4]; for k in 0..3 { let i = t[k] as usize; n += m.nrm[i] * w[k]; uv[0] += m.uv[i][0] * w[k]; uv[1] += m.uv[i][1] * w[k]; for q in 0..4 { c[q] += m.col[i][q] as f32 * w[k] / 128.0; } }
        let q = &m.tri[h.tri as usize]; let (e, f) = (V(q[3], q[4], q[5]), V(q[6], q[7], q[8])); let mut ng = back(e.cross(f)).unit(); let mut n = back(n).unit(); let (a, b, cc) = (m.uv[t[0] as usize], m.uv[t[1] as usize], m.uv[t[2] as usize]); let (x1, y1, x2, y2) = (b[0] - a[0], b[1] - a[1], cc[0] - a[0], cc[1] - a[1]); let det = x1 * y2 - x2 * y1; let (mut du, mut dv) = (V(0.0, 0.0, 0.0), V(0.0, 0.0, 0.0)); if det.abs() > 1e-20 { du = (e * y2 - f * y1) * (1.0 / det); dv = (f * x1 - e * x2) * (1.0 / det); let fw = |v: V| { let p = P.inv.inv().dir(v); I.inv.inv().dir(p) }; if self.mat[m.mat[h.tri as usize] as usize].kind == 1 { du = fw(du); dv = fw(dv); } }
        if ng.dot(d) > 0.0 { ng = -ng; } if n.dot(ng) < 0.0 { n = -n; }
        let mat = self.mat[m.mat[h.tri as usize] as usize]; Surf { mat, n, ng, uv, col: V(c[0], c[1], c[2]) * tint, du, dv, local, open: c[3], vol: false }
    }
}
impl Vol {
    fn pass(&self, o: V, d: V, tmin: f32, tmax: f32, rng: &mut Rng) -> Option<(f32, u32)> {
        let (mut a, mut b) = (tmin, tmax); for k in 0..3 { let i = 1.0 / if d[k].abs() < 1e-12 { 1e-12 } else { d[k] }; let (x, y) = ((self.lo[k] - o[k]) * i, (self.hi[k] - o[k]) * i); a = a.max(x.min(y)); b = b.min(x.max(y)); } if a >= b { return None; }
        let s = self.hi - self.lo; let l = d.len(); let mut left = -(1.0 - rng.u()).max(1e-9).ln(); let p = o + d * (a + 1e-5 * (b - a)) - self.lo; let mut c = [0i32; 3]; let mut nx = [0f32; 3]; let mut st = [0f32; 3]; let mut di = [0i32; 3];
        for k in 0..3 { let w = s[k] / self.n[k] as f32; c[k] = ((p[k] / w) as i32).max(0).min(self.n[k] as i32 - 1); let q = if d[k].abs() < 1e-12 { 1e-12 } else { d[k] }; di[k] = if q > 0.0 { 1 } else { -1 }; st[k] = (w / q).abs(); nx[k] = (self.lo[k] + w * (c[k] + (q > 0.0) as i32) as f32 - o[k]) / q; }
        let mut t = a; loop { let k = if nx[0] < nx[1] { if nx[0] < nx[2] { 0 } else { 2 } } else if nx[1] < nx[2] { 1 } else { 2 }; let e = nx[k].min(b); let i = (c[2] as usize * self.n[1] + c[1] as usize) * self.n[0] + c[0] as usize; let sg = self.dens[i]; let step = sg * (e - t).max(0.0) * l; if step >= left { return Some((t + left / (sg * l), i as u32)); } left -= step; t = e; if t >= b { return None; } nx[k] += st[k]; c[k] += di[k]; if c[k] < 0 || c[k] >= self.n[k] as i32 { return None; } }
    }
}
#[allow(dead_code)] pub type Names = HashMap<String, usize>;
