//! Clips and sheets for exact-minds. The painter and the plain bodies are those of `motion/film`. `cargo run --release -- NAME [out dir]`.
#![allow(clippy::all)]
#[path = "../../../motion/film/src/ras.rs"] #[allow(dead_code)] mod ras;
#[path = "../../../motion/film/src/dolls.rs"] #[allow(dead_code, unused_imports)] mod dolls;
mod chase; mod back; mod fall;
fn main() { let a: Vec<String> = std::env::args().collect(); let out = a.get(2).map_or("out", |s| s); std::fs::create_dir_all(out).unwrap(); match a.get(1).map_or("", |s| s) { "ends" => chase::ends(out), "hunt" => chase::hunt(out), "back" => back::back(out), "table" => back::table(), "leaves" => fall::near(out), "wood" => fall::wood(out), _ => println!("ends hunt back table leaves wood") } }
