//! The sea of any world: CPU reference of the design in `photoreal/docs/objects/planet-ocean.md`.
#![allow(dead_code)]
mod air; mod camera; mod coast; mod core; mod flow; mod foam; mod ice; mod render; mod shore; mod sky; mod spectrum; mod tiles; mod under; mod views; mod wind;
fn main() { let a: Vec<String> = std::env::args().collect(); if a.get(1).map_or(false, |x| x == "coast") { return coast::main(&a[2..]); } views::main(); }
