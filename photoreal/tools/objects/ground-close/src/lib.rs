//! The ground tracer for other jobs: planet-weather puts rain, water, snow and air on these places through the hooks in draw.rs (`Over`, `Pond`, glass bodies).
#![allow(non_snake_case, dead_code, clippy::all)]
pub mod bvh; pub mod draw; pub mod heaven; pub mod kinds; pub mod land; pub mod m; pub mod paint; pub mod pat; pub mod place; pub mod scene; pub mod scenes; pub mod sky; pub mod soil; pub mod stone;
