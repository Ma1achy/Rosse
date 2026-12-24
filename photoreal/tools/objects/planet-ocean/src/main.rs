//! The sea of any world: CPU reference of the design in `photoreal/docs/objects/planet-ocean.md`.
#![allow(dead_code)]
mod air; mod alien; mod dive; mod camera; mod core; mod flow; mod foam; mod ice; mod isle; mod porter; mod render; mod shore; mod sky; mod spectrum; mod tiles; mod under; mod views; mod wind;
fn main() { let a: Vec<String> = std::env::args().collect(); if a.get(1).map_or(false, |x| x == "dive") { dive::scenes::main(&a) } else if a.get(1).map_or(false, |x| x == "alien") { alien::seas::main(&a) } else if a.get(1).map_or(false, |x| x == "porter") { porter::main(&a) } else if a.get(1).map_or(false, |x| x == "isle") { isle::main(&a) } else { views::main() } }
