#![allow(clippy::all)]
#[path = "../../planet-air/src/air.rs"] #[allow(dead_code)] mod air;
#[path = "../../planet-clouds/src/m.rs"] #[allow(dead_code)] mod m;
#[path = "../../planet-clouds/src/noise.rs"] #[allow(dead_code)] mod noise;
#[path = "../../planet-clouds/src/grow.rs"] #[allow(dead_code)] mod grow;
#[path = "../../planet-clouds/src/relief.rs"] #[allow(dead_code)] mod relief;
#[path = "../../planet-clouds/src/fog.rs"] #[allow(dead_code)] mod fog;
mod base; mod ice; mod phase; mod field; mod weather; mod truth;
#[cfg(test)] mod tests;
/// Raw floats; planet-clouds' relief keeps its work with it.
pub fn writef(p: &str, v: &[f32]) { let mut b = Vec::with_capacity(v.len() * 4); for x in v { b.extend(x.to_le_bytes()) } let _ = std::fs::write(p, b); }
fn main() { let a: Vec<String> = std::env::args().skip(1).collect(); match a.first().map(|s| s.as_str()) { Some("ice") => ice::make("out/ice.ph", 12_000_000), _ => println!("see README.md") } }
