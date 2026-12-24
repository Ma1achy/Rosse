//! A record grown by the shared builder (`../body`), laid along joints we choose, and handed on in the tracer's form.
use crate::{geo::*, m::*, trace::EyeLook};
use body::{bones::Fr, Body, Who};
fn u(v: body::m::V) -> V { V(v.0, v.1, v.2) } fn w(v: V) -> body::m::V { body::m::V(v.0, v.1, v.2) }
pub struct Beast { pub body: Body, pub skin: body::Skin }
/// One line of bones with the points it must pass (one more than bones) and the way its front looks along it.
pub struct Line { pub bones: Vec<usize>, pub pts: Vec<V>, pub front: Vec<V> }
pub struct Posed { pub fr: Vec<Fr>, pub pos: Vec<V>, pub nrm: Vec<V>, pub squeeze: Vec<(f32, V)> }
impl Beast {
    pub fn grow(name: &str, fine: f32, seed: u64) -> Beast { let dir = concat!(env!("CARGO_MANIFEST_DIR"), "/records/"); let read = |n: &str| std::fs::read_to_string(format!("{dir}{n}.body")).unwrap_or_else(|_| std::fs::read_to_string(format!("{dir}../../body/records/{n}.body")).unwrap()); let body = Body::grow(&read(name), &read, Who { seed, ..Default::default() }); let skin = body.skin(fine); Beast { body, skin } }
    pub fn id(&self, n: &str) -> usize { self.body.bones.get(n) }
    /// Bones NAME1 .. NAMEn with a side tag, or NAME alone.
    pub fn chain(&self, n: &str, tag: &str) -> Vec<usize> { if let Some(&i) = self.body.bones.by.get(&format!("{n}{tag}")) { return vec![i]; } let mut o = vec![]; while let Some(&i) = self.body.bones.by.get(&format!("{n}{}{tag}", o.len() + 1)) { o.push(i); } assert!(!o.is_empty(), "no bones {n}{tag}"); o }
    pub fn len(&self, i: usize) -> f32 { self.body.bones.b[i].len }
    pub fn rest(&self) -> Vec<Fr> { self.body.bones.rest() }
    /// Frames with each line's bones laid along its points; the rest hang on their parents as at rest. The builder's own `follow` finds the roll from the parent; a belly on the ground needs it given.
    pub fn lay(&self, lines: &[Line]) -> Vec<Fr> { let r = self.rest(); let mut o = r.clone(); let mut want = std::collections::HashMap::new(); for l in lines { for (k, &b) in l.bones.iter().enumerate() { want.insert(b, (l.pts[k], l.pts[k + 1], l.front[k.min(l.front.len() - 1)])); } }
        for i in 0..r.len() { if let Some(k) = self.body.bones.b[i].up { let (q, h, c) = (r[k], o[k], r[i]); let m = |v: body::m::V| h.dir(q.local(v)); o[i] = Fr { p: h.p + m(c.p - q.p), a: m(c.a), f: m(c.f), o: m(c.o) }; }
            if let Some(&(p, q, f)) = want.get(&i) { let a = (q - p).unit(); let f = (f - a * f.dot(a)).unit(); let hand = r[i].a.cross(r[i].f).dot(r[i].o) > 0.0; let s = a.cross(f) * if hand { 1.0 } else { -1.0 }; o[i] = Fr { p: w(p), a: w(a), f: w(f), o: w(s) }; } } o }
    /// Skin in a pose. The builder's volumes are laid out at `about` 0 so small numbers stay exact.
    pub fn pose(&self, fr: Vec<Fr>) -> Posed { let mv = self.body.posed(&self.skin, &fr, &[]); Posed { fr, pos: mv.p.iter().map(|p| u(*p)).collect(), nrm: mv.n.iter().map(|p| u(*p)).collect(), squeeze: mv.squeeze.iter().map(|s| (s.0, u(s.1))).collect() } }
    pub fn still(&self) -> Posed { Posed { fr: self.rest(), pos: self.skin.m.p.iter().map(|p| u(*p)).collect(), nrm: self.skin.m.n.iter().map(|p| u(*p)).collect(), squeeze: vec![(0.0, V(1.0, 0.0, 0.0)); self.skin.m.p.len()] } }
    pub fn mesh(&self, p: &Posed, kind: Kind) -> Mesh { Mesh { kind, stuff: vec![Stuff::default(); p.pos.len()], uv: vec![[0.0; 2]; p.pos.len()], pos: p.pos.clone(), nrm: p.nrm.clone(), tri: self.skin.m.t.clone() } }
    pub fn eyes(&self, fr: &[Fr], like: &EyeLook) -> Vec<EyeLook> { self.body.eyes.iter().map(|e| { let a = self.body.eye_at(e, fr); EyeLook { c: u(a.c), look: u(a.look), up: u(a.up), r: a.r, ..*like } }).collect() }
    /// Claws and other horn as one mesh.
    pub fn horn(&self, fr: &[Fr], s: Stuff) -> Mesh { let mut o = Mesh::new(Kind::Claw); for t in self.body.hard(fr, 1.0) { if t.stuff == body::parts::Stuff::Eye { continue; } let b = o.pos.len() as u32; for i in 0..t.m.p.len() { let x = t.uv[i][0]; o.put(u(t.m.p[i]), u(t.m.n[i]), Stuff { mel: s.mel * (0.55 + 0.9 * x), ..s }, t.uv[i]); } o.tri.extend(t.m.t.iter().map(|t| [t[0] + b, t[1] + b, t[2] + b])); } o }
    pub fn at(&self, fr: &[Fr], b: usize, t: f32, f: f32, o: f32) -> V { u(fr[b].at(t * self.len(b), f, o)) }
    pub fn axes(fr: &Fr) -> (V, V, V, V) { (u(fr.p), u(fr.a), u(fr.f), u(fr.o)) }
}
/// Bend a two-boned limb so that its end is at `goal`; the elbow or knee goes toward `pole`. Returns the middle joint and the end (short of the goal when it is out of reach).
pub fn reach(a: V, goal: V, l1: f32, l2: f32, pole: V) -> (V, V) { let d = goal - a; let l = d.len().max(1e-4).min((l1 + l2) * 0.999).max((l1 - l2).abs() * 1.001); let u = d.unit(); let x = (l1 * l1 - l2 * l2 + l * l) / (2.0 * l); let h = (l1 * l1 - x * x).max(0.0).sqrt(); let p = (pole - u * pole.dot(u)).unit(); (a + u * x + p * h, a + u * l) }
/// Points at given bone lengths along an even curve, from its start.
pub fn along(line: &[V], lens: &[f32]) -> Vec<V> { let c = curve(line, 400); let mut o = vec![c[0]]; let mut k = 0; let mut p = c[0]; for &l in lens { let mut left = l; while left > 0.0 { if k + 1 >= c.len() { let d = (c[c.len() - 1] - c[c.len() - 2]).unit(); p = p + d * left; break; } let s = (c[k + 1] - p).len(); if s <= left { left -= s; p = c[k + 1]; k += 1; } else { p = p + (c[k + 1] - p).unit() * left; left = 0.0; } } o.push(p); } o }
