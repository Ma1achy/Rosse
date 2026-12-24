//! Small green: moss, lichen, algae, plankton, and what fills their places elsewhere. See photoreal/docs/objects/small-green.md. Tracer, sky and mesh are those of ../fungi; lengths are mm.
#![allow(dead_code)]
#[path = "../../fungi/src/g.rs"] mod g; #[path = "../../fungi/src/bvh.rs"] mod bvh; #[path = "../../fungi/src/mesh.rs"] mod mesh; #[path = "../../fungi/src/trace.rs"] mod trace; #[path = "../../fungi/src/light.rs"] mod light; #[path = "../../fungi/src/calm.rs"] mod calm; #[path = "../../fungi/src/body.rs"] mod body; #[path = "../../fungi/src/ground.rs"] mod ground;
mod law;
#[cfg(test)] mod tests;
fn main() {}
