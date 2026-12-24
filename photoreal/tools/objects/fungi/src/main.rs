//! Fungi: one builder, its places, and the tracer that shows them. See photoreal/docs/objects/fungi.md.
mod alien; mod body; mod ground; mod bvh; mod calm; mod earth; mod g; mod light; mod mesh; mod place; mod scenes; mod trace;
#[cfg(test)] mod tests;
use std::collections::HashMap;
fn main() { let a: Vec<String> = std::env::args().skip(1).collect(); let k: HashMap<String, String> = a.iter().filter_map(|x| x.split_once('=').map(|(a, b)| (a.into(), b.into()))).collect(); let w: Vec<&String> = a.iter().filter(|x| !x.contains('=')).collect(); let o = scenes::Opt(k);
    match w[0].as_str() { "shot" => scenes::shot(w[1], w[2], &o), "thirty" => scenes::thirty(w[1]), "cost" => scenes::cost(), x => panic!("no such command: {x}") } }
