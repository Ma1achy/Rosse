//! Small green: moss, lichen, algae, plankton, and what fills their places elsewhere. See photoreal/docs/objects/small-green.md. Tracer, sky and mesh are those of ../fungi; lengths are mm.
#![allow(dead_code)]
#[path = "../../fungi/src/g.rs"] mod g; #[path = "../../fungi/src/bvh.rs"] mod bvh; #[path = "../../fungi/src/mesh.rs"] mod mesh; #[path = "../../fungi/src/trace.rs"] mod trace; #[path = "../../fungi/src/light.rs"] mod light; #[path = "../../fungi/src/calm.rs"] mod calm; #[path = "../../fungi/src/body.rs"] mod body; #[path = "../../fungi/src/ground.rs"] mod ground;
mod coat; mod land; mod law; mod scenes; mod shoot; mod shore; mod skin; mod stone; mod weed;
#[cfg(test)] mod tests;
fn main() { let a: Vec<String> = std::env::args().skip(1).collect(); let k = a.iter().filter_map(|x| x.split_once('=').map(|(a, b)| (a.to_string(), b.to_string()))).collect(); let w: Vec<&String> = a.iter().filter(|x| !x.contains('=')).collect(); let o = scenes::Opt(k);
    match w[0].as_str() { "shot" => scenes::shot(w[1], w[2], &o), x => panic!("no such command: {x}") } }
