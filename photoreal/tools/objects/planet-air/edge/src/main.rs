//! Planets' air seen from orbit, at the edge, from 10 km and from the ground, with haze that changes from place to place.
//! edge draw SHOT [key=value ...]     edge field SHOT OUT      edge profile SHOT      edge strip SHOT
//! `ext` is a folder or link holding photoreal/tools/objects of cloud/one-world-2 (see README.md): clouds, weather and land are used from there, not copied.
#![allow(dead_code)]
#[path = "../ext/planet-clouds/src/m.rs"] mod m; #[path = "../ext/planet-clouds/src/gcm.rs"] mod gcm; #[path = "../ext/planet-clouds/src/noise.rs"] mod noise; #[path = "../ext/planet-clouds/src/weather.rs"] mod weather; #[path = "../ext/planet-clouds/src/cyclone.rs"] mod cyclone; #[path = "../ext/planet-clouds/src/clouds.rs"] mod clouds;
#[path = "../ext/one-world/world/src/ground.rs"] mod ground; #[path = "../ext/one-world/world/src/record.rs"] mod record;
#[path = "../../src/air.rs"] mod air; mod haze; mod worlds; mod march; mod paint; mod load; mod glow; #[cfg(test)] mod tests;
pub fn writef(p: &str, d: &[f32]) { let b: Vec<u8> = d.iter().flat_map(|x| x.to_le_bytes()).collect(); let t = format!("{p}.tmp"); std::fs::write(&t, b).unwrap(); std::fs::rename(t, p).unwrap() }
fn main() {
    let a: Vec<String> = std::env::args().collect(); if a.len() < 3 { panic!("edge draw|field|profile|strip SHOT ...") } let mut r = record::Rec::read(&a[2]); for x in &a[3..] { if let Some((k, v)) = x.split_once('=') { r.set(k, v) } }
    match a[1].as_str() { "draw" => paint::draw(&r), "field" => load::field(&r), "profile" => paint::profile(&r), "patch" => paint::patch(&r), "strip" => paint::strip(&r), _ => panic!("draw | field | profile | strip") }
}
