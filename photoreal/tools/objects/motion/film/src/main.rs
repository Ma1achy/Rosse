//! Films and measures. `cargo run --release -- NAME [out dir]`; NAME `list` shows all.
#![allow(clippy::all)]
mod ras; mod dolls; mod tests_film;
fn main() { let a: Vec<String> = std::env::args().collect(); let name = a.get(1).map_or("list", |s| s); let out = a.get(2).map_or("out", |s| s); tests_film::run(name, out); }
