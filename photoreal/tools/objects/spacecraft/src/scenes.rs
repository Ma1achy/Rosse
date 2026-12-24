//! Places and views.
use crate::{globe::*, grow::*, math::*, mats::*, mesh::*, record::*, size::{self, *}, trace::*};
use std::collections::BTreeMap;
pub type O = BTreeMap<String, String>;
pub const AU: f64 = 1.495978707e11;
pub fn g(o: &O, k: &str, d: f64) -> f64 { o.get(k).map_or(d, |v| v.parse().unwrap()) }
pub fn cam(eye: V, look: V, up: V, lens: f64) -> Cam { Cam { eye, look, up, lens, open: 0.0, sharp: 10.0 } }
pub fn sun(d: V, au: f64) -> Sun { Sun { at: d.norm() * (AU * au), rad: 6.957e8, temp: 5772.0, share: 1.0 } }
pub fn text(p: &str) -> String { std::fs::read_to_string(p).unwrap_or_else(|e| panic!("{p}: {e}")) }
pub fn home() -> String { std::env::var("RECORDS").unwrap_or_else(|_| format!("{}/records", env!("CARGO_MANIFEST_DIR"))) }
/// A record of ours joined with the people it names, theirs or one of space-builders'.
pub fn load(id: &str, more: &[(String, String)]) -> (J, Rec) { let mut j = J::read(&text(&format!("{}/{id}.json", home()))).unwrap_or_else(|e| panic!("{id}: {e}")); for (k, x) in more { set(&mut j, k, x) } let who = j.s("people", "harbour-city-now"); let a = format!("{}/peoples/{who}.json", home()); let b = format!("{}/../../space-builders/records/peoples/{who}.json", home()); let p = J::read(&text(if std::path::Path::new(&a).exists() { &a } else { &b })).unwrap(); let r = Rec::join(j.clone(), p); (j, r) }
pub fn set(j: &mut J, path: &str, x: &str) { let mut at = j; let ks: Vec<&str> = path.split('.').collect(); for (i, k) in ks.iter().enumerate() { let J::O(m) = at else { return }; if i + 1 == ks.len() { m.insert(k.to_string(), x.parse::<f64>().map(J::N).unwrap_or(J::S(x.into()))); return } at = m.entry(k.to_string()).or_insert_with(|| J::O(BTreeMap::new())) } }
pub fn make(id: &str, more: &[(String, String)]) -> Craft { let (j, r) = load(id, more); grown(&j, &r) }
pub fn grown(j: &J, r: &Rec) -> Craft { match r.kind.as_str() { "lander" => lander(j, r), "ship" => crate::ship::ship(j, r), _ => { let d = design(j); rocket(j, r, &d) } } }
/// Keys of the form set.need.load=... change the record before it is grown.
pub fn changes(o: &O) -> Vec<(String, String)> { o.iter().filter_map(|(k, x)| k.strip_prefix("set.").map(|k| (k.to_string(), x.clone()))).collect() }
/// Even light from all round, paler above: a room for looking at things.
pub struct Studio(pub f64);
impl Far for Studio { fn look(&self, b: &Band, _: &[Sun], _: V, d: V, far: f64, _: f64, rough: bool, _: f64) -> Option<Seen> { if far < 1e29 { return None } let k = self.0 * if rough { 0.55 + 0.45 * d.2 } else { 0.62 + 0.10 * d.2 }; Some(Seen { light: b.body(5772.0) * (k / b.body(5772.0).lum()), through: V::default(), near: 1e30 }) } fn shade(&self, _: &Band, _: V, _: V) -> V { V::all(1.0) } }
/// One craft in hard sun over black, or over a grey floor of soft light: for looking it over.
pub fn look(o: &O) -> (Scene, Cam) { let c = make(&o["id"], &changes(o)); let mut s = Scene::new(); c.put(&mut s, &T::ONE, &|_| true); for l in &c.lamps { s.lamp(l.0, l.1, l.2, l.3) } let (lo, hi) = c.bounds(); let mid = (lo + hi) * 0.5; let size = (hi - lo).len() * 0.5; let (az, el) = (g(o, "az", 30.0).to_radians(), g(o, "el", 8.0).to_radians()); let lens = g(o, "lens", 60.0); let (sa, se) = (g(o, "sunaz", -30.0).to_radians(), g(o, "sunup", 25.0).to_radians()); s.suns.push(sun(v(se.cos() * (az + sa).sin(), -se.cos() * (az + sa).cos(), se.sin()), 1.0)); s.stars = 0.0; let mut w = Globe::new(v(0., 0., -(6.36e6 + 4e5)), 6.36e6, Kind::Living, 4); w.cloud = 0.6; if g(o, "studio", 0.0) > 0.0 { s.far.push(Box::new(Studio(g(o, "studio", 0.0)))) } else if g(o, "world", 1.0) > 0.0 { s.far.push(Box::new(w)) } let look = v(mid.0 + g(o, "lx", 0.0), mid.1 + g(o, "ly", 0.0), mix(lo.2, hi.2, g(o, "at", 0.5))); let dist = size * g(o, "far", 1.0) * lens / 18.0 * 1.0; let e = look + v(el.cos() * az.sin(), -el.cos() * az.cos(), el.sin()) * dist; (s, cam(e, look, v(0., 0., 1.), lens)) }
pub fn scene(name: &str, o: &O) -> (Scene, Cam) { let r = match name { "look" => look(o), _ => panic!("no such place: {name}") }; r }
