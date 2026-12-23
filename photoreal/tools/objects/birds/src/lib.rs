//! Birds from one record: genome -> body -> pose -> feathers -> light. See photoreal/docs/objects/birds.md.
//! Shared parts are used where they live: vectors, lofts and the flock rule from `animals`, boxes, sky and plant scenes from `living-ground`.
#![allow(clippy::all, non_snake_case)]
pub use rosse_animals::m;
#[path = "../../living-ground/draw/src/bvh.rs"] #[allow(dead_code)] pub mod bvh;
#[path = "../../living-ground/draw/src/scene.rs"] #[allow(dead_code)] pub mod scene;
#[path = "../../living-ground/draw/src/sky.rs"] #[allow(dead_code)] pub mod sky;
pub mod pigment;
pub mod genome;
pub mod kinds;
pub mod body;
pub mod pose;
pub mod plumage;
pub mod wing;
pub mod parts;
pub mod grow;
pub mod water;
pub mod draw;
pub mod live;
pub mod stage;
pub mod scenes;
