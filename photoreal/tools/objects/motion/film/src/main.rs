//! Films and measures. `cargo run --release -- NAME [out dir]`; NAME `list` shows all.
#![allow(clippy::all)]
mod ras; mod dolls; mod tests_film; mod odd;
#[cfg(feature = "others")] #[path = "../others/planet-ocean/src/core.rs"] #[allow(warnings)] mod core;
#[cfg(feature = "others")] mod pairs;
fn main() { let a: Vec<String> = std::env::args().collect(); let name = a.get(1).map_or("list", |s| s); let out = a.get(2).map_or("out", |s| s); #[cfg(feature = "others")] if pairs::run(name, out) { return; } if odd::run(name, out) { return; } tests_film::run(name, out); }
