//! Skin from what lies under it. `flesh skin JOB OUT` grows one surface over many tapering strands (bones, muscles, fat, organs) and tells for every point
//! which strands it lies on, where along and round them, which bones carry it and which way the skin runs. `flesh look JOB OUT` draws triangles from the front, side or above,
//! as a black shape or as a grey body, for judging. Both read little-endian f32 files written by `anatomy.ts`. No packages.
mod look; mod skin;
pub fn read(p: &str) -> Vec<f32> { std::fs::read(p).unwrap().chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect() }
pub fn write(p: &str, v: &[f32]) { let mut b = Vec::with_capacity(v.len() * 4); for x in v { b.extend_from_slice(&x.to_le_bytes()); } std::fs::write(p, b).unwrap(); }
fn main() { let a: Vec<String> = std::env::args().collect(); match a[1].as_str() { "skin" => skin::run(&a[2], &a[3]), "look" => look::run(&a[2], &a[3]), _ => panic!("skin or look") } }
