//! The parts of planet-clouds that other jobs read: noise, grown clouds.
#![allow(dead_code)]
pub mod m; pub mod gcm; pub mod noise; pub mod weather; pub mod clouds; pub mod cyclone; pub mod sunvol; pub mod relief; pub mod fog; pub mod grow; pub mod anvil; pub mod render; pub mod state; pub mod kinds; pub mod shapes; pub mod ground;
pub fn writef(p: &str, d: &[f32]) { let b: Vec<u8> = d.iter().flat_map(|x| x.to_le_bytes()).collect(); std::fs::write(p, b).unwrap() }
