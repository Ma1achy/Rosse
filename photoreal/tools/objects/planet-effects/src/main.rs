//! planet-effects: light between things, optics of air, ice and water, and things that move on one wind. See README.md.
#![allow(non_snake_case, dead_code, clippy::all, unused)]
#[path = "../../ground-close/src/bvh.rs"] mod bvh; #[path = "../../ground-close/src/m.rs"] mod m; #[path = "../../ground-close/src/pat.rs"] mod pat; #[path = "../../ground-close/src/kinds.rs"] mod kinds; #[path = "../../ground-close/src/stone.rs"] mod stone; #[path = "../../ground-close/src/sky.rs"] mod sky; #[path = "../../ground-close/src/land.rs"] mod land; #[path = "../../ground-close/src/paint.rs"] mod paint; #[path = "../../ground-close/src/place.rs"] mod place; #[path = "../../ground-close/src/soil.rs"] mod soil; #[path = "../../ground-close/src/scene.rs"] mod scene; #[path = "../../ground-close/src/scenes.rs"] mod scenes;
#[path = "../../planet-rivers/src/course.rs"] mod course; #[path = "../../planet-rivers/src/fft.rs"] mod fft; #[path = "../../planet-rivers/src/flow.rs"] mod flow; #[path = "../../planet-rivers/src/hydro.rs"] mod hydro; #[path = "../../planet-rivers/src/planet.rs"] mod planet; #[path = "../../planet-rivers/src/ripple.rs"] mod ripple; #[path = "../../planet-rivers/src/scenes2.rs"] mod scenes2; #[path = "../../planet-rivers/src/stretch.rs"] mod stretch; #[path = "../../planet-rivers/src/waters.rs"] mod waters;
mod draw { include!(concat!(env!("OUT_DIR"), "/draw.rs")); pub mod light; pub mod screen; pub mod frame; }
mod band; mod heaven; mod optics; mod blow; mod state; mod places; mod bench; mod shots; mod clips;
#[cfg(test)] mod tests;
use scenes2::Args;
fn main() { let v: Vec<String> = std::env::args().collect(); let a = Args(v[2.min(v.len())..].iter().filter_map(|x| x.split_once('=').map(|(a, b)| (a.to_string(), b.to_string()))).collect());
    match v.get(1).map(|s| s.as_str()) { Some("bench") => bench::run(&v[2], &a), Some("clip") => clips::run(&v[2], &v[3], &a), Some("shot") => shots::shot(&v[2], &v[3], &a), _ => println!("see README.md") } }
