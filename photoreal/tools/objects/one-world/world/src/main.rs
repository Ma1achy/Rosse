//! One world: planet-air's light, planet-clouds' weather, the pages of the land and the samples of the sea, joined in one march.
//! world draw SHOT [key=value ...]   world film SHOT FRAMES OUTDIR [only=a-b]   world wind SHOT OUT   world probe SHOT
#![allow(dead_code)]
#[path = "../../../planet-clouds/src/m.rs"] mod m; #[path = "../../../planet-clouds/src/gcm.rs"] mod gcm; #[path = "../../../planet-clouds/src/noise.rs"] mod noise; #[path = "../../../planet-clouds/src/weather.rs"] mod weather; #[path = "../../../planet-clouds/src/cyclone.rs"] mod cyclone; #[path = "../../../planet-clouds/src/clouds.rs"] mod clouds;
#[path = "../../../planet-air/src/air.rs"] mod air; mod ground; mod march; mod paint; mod join; mod record; #[path = "../../../planet-weather/src/drops.rs"] mod drops; #[path = "../../../planet-weather/src/wet.rs"] mod wet; #[path = "../../../planet-weather/src/falling.rs"] mod falling; #[path = "../../../planet-weather/src/lying.rs"] mod lying; #[cfg(test)] mod tests;
pub fn writef(p: &str, d: &[f32]) { let b: Vec<u8> = d.iter().flat_map(|x| x.to_le_bytes()).collect(); let t = format!("{p}.tmp"); std::fs::write(&t, b).unwrap(); std::fs::rename(t, p).unwrap() }
fn main() {
    let a: Vec<String> = std::env::args().collect(); if a.len() < 3 { panic!("world draw|film|wind|probe SHOT ...") } let mut r = record::Rec::read(&a[2]); for x in &a[3..] { if let Some((k, v)) = x.split_once('=') { r.set(k, v) } }
    match a[1].as_str() { "draw" => paint::draw(&r), "film" => paint::film(&r), "wind" => join::wind(&r), "probe" => join::probe(&r), "rain" => join::rain_map(&r), "bows" => join::bow_spots(&r), _ => panic!("draw | film | wind | probe") }
}
