//! Birds built from the inside out. See README.md and photoreal/docs/objects/birds-2.md.
#![allow(non_snake_case, clippy::all)]
pub use rosse_feathers::m;
#[path = "../../living-ground/draw/src/sky.rs"] #[allow(dead_code)] pub mod sky;
pub mod body;
pub mod flesh;
pub mod mesh;
pub mod face;
pub mod leg;
pub mod coat;
pub mod bird;
pub mod kinds;
pub mod trace;
pub mod place;
pub mod scenes;
pub mod flight;
