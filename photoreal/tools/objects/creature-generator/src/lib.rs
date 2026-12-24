//! A world in, its animals and plants out, moving. See README.md.
pub mod dress; pub mod form; pub mod gait; pub mod go; pub mod judge; pub mod kin; pub mod pic; pub mod plant; pub mod rig; pub mod sheet; pub mod taste; pub mod web; pub mod world;
use ::body::{body::{Body, Skin, Who}, m::V, skin::Moved, bones::Fr};
pub const RECORDS: &str = concat!(env!("CARGO_MANIFEST_DIR"), "/../body/records");
/// Reads a record by name from the shared builder's folder, for `use` lines.
pub fn shelf(n: &str) -> String { std::fs::read_to_string(format!("{RECORDS}/{n}.body")).unwrap_or_else(|e| panic!("{n}: {e}")) }
/// A grown animal that can be asked for at any moment.
pub struct Animal { pub name: String, pub b: Body, pub s: Skin, pub rig: rig::Rig, pub col: Vec<V>, pub light: f32, pub sail: V, pub horn: V, pub lids: V }
impl Animal {
    pub fn grow(text: &str, who: Who, fine: f32, density: f64, g: f64) -> Animal { let b = Body::grow(text, &shelf, who); let s = b.skin(fine_for(&b, fine)); let (c, v) = rig::middle(&s.m.p, &s.m.t); let rig = rig::Rig::new(&b, c, v * density, g, who.seed); let col = vec![V::all(0.42); s.m.p.len()]; Animal { name: b.name.clone(), b, s, rig, col, light: 0.15, sail: V::all(0.34), horn: V(0.12, 0.10, 0.08), lids: V::all(0.4) } }
    /// Skin and hard parts laid on a set of bones. `press` rounds of settling the skin on the flesh; 0 is quick and good enough at a distance.
    pub fn sheets(&self, fr: &[Fr], press: usize) -> Vec<pic::Sheet> { let mv: Moved = if press > 0 { self.b.posed_with(&self.s, fr, &[], press, 0.0) } else { let rest = self.b.bones.rest(); let p: Vec<V> = self.s.m.p.iter().zip(&self.s.b.w).map(|(p, w)| ::body::skin::carry(*p, w, &rest, fr)).collect(); let n = ::body::mesh::normals(&p, &self.s.m.t); Moved { p, n, squeeze: vec![] } }; let mut o = vec![pic::Sheet { p: mv.p, n: mv.n, t: self.s.m.t.clone(), c: self.col.clone(), gloss: self.light, thin: 0.0 }]; for h in self.b.hard(fr, 1.5) { let c = match h.stuff { ::body::parts::Stuff::Eye => V::all(0.02), ::body::parts::Stuff::Ear => self.sail * 0.8, _ => self.horn }; o.push(pic::Sheet { c: vec![c; h.m.p.len()], p: h.m.p, n: h.m.n, t: h.m.t, gloss: 0.6, thin: 0.0 }); } let c = self.sail; o.extend(web::sheets(&self.b, fr, &|_, v| c * (1.0 - 0.35 * v), 0.35)); o }
}

/// The coarsest skin that still catches every leg and neck: at least two cells across the thinnest.
fn fine_for(b: &Body, fine: f32) -> f32 { let mut w = f32::MAX; for l in b.lines.iter().filter(|l| l.kind == "loft" && l.or("on", 1.0) > 0.5) { if !["limb", "neck", "tail", "arm", "hand", "toe"].iter().any(|k| l.name.contains(k)) { continue; } let n = l.sub.len(); for q in &l.sub[..n - (n / 8).max(1)] { if let Some(x) = q.words.get(3).and_then(|x| x.parse::<f32>().ok()) { w = w.min(if l.name.contains("toe") || l.name.contains("hand") { 1.4 * x } else { x }); } } } if w == f32::MAX { fine } else { fine.min((1.05 * w / b.cell).max(0.7)) } }
