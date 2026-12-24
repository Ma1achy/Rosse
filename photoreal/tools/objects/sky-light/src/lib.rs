#![allow(warnings)]
//! sky-light as a library: the one light for air, haze, fog, cloud and rain, for other tools to draw with.
#[path = "../../planet-air/src/air.rs"] pub mod air;
#[path = "../../planet-air/edge/src/glow.rs"] pub mod glow;
#[path = "../../planet-clouds/src/m.rs"] pub mod m;
#[path = "../../planet-clouds/src/noise.rs"] pub mod noise;
#[path = "../../planet-clouds/src/gcm.rs"] pub mod gcm;
#[path = "../../planet-clouds/src/weather.rs"] pub mod weather;
#[path = "../../planet-clouds/src/clouds.rs"] pub mod clouds;
#[path = "../../planet-clouds/src/cyclone.rs"] pub mod cyclone;
#[path = "../../planet-clouds/src/grow.rs"] pub mod grow;
#[path = "../../planet-clouds/src/anvil.rs"] pub mod anvil;
#[path = "../../planet-clouds/src/relief.rs"] pub mod relief;
#[path = "../../planet-clouds/src/fog.rs"] pub mod fog;
#[path = "../../planet-clouds/src/state.rs"] pub mod state;
#[path = "../../planet-clouds/src/kinds.rs"] pub mod kinds;
#[path = "../../planet-clouds/src/shapes.rs"] pub mod shapes;
#[path = "../../planet-clouds/src/ground.rs"] pub mod ground;
pub mod base; pub mod ice; pub mod phase; pub mod field; pub mod truth; pub mod grid; pub mod diffuse; pub mod look; pub mod scenes;
#[cfg(test)] pub mod tests;
/// Raw floats; planet-clouds' relief keeps its work with it.
pub fn writef(p: &str, v: &[f32]) { let mut b = Vec::with_capacity(v.len() * 4); for x in v { b.extend(x.to_le_bytes()) } let _ = std::fs::write(p, b); }
