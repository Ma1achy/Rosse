//! Floating land with a past, what hangs from it, and the water and air about it. Commands: see README.md.
#[path = "../../living-ground/draw/src/main.rs"] #[allow(dead_code, unused_imports)] mod living;
pub use living::{bvh, calm, m, more, scene, sky};
pub mod noise; pub mod rock; pub mod skin;
pub mod grow; pub mod air; pub mod water; pub mod land; pub mod light; pub mod place; mod shapes; #[cfg(test)] mod tests; mod views;
fn main() { let a: Vec<String> = std::env::args().collect(); match a.get(1).map(|s| s.as_str()) { Some("shapes") => shapes::run(&a[2..]), Some("view") => views::run(&a[2..]), _ => eprintln!("see README.md") } }
