//! 4546B: a planet that is all sea, and the porters, living floats that make its only land. `law`: what pressure, gas, grip and rock allow; `body`: the record
//! of a porter and its maker; `skin`: tissue, stone, seats. Design, sources, faults: `photoreal/docs/objects/ocean-world.md`.
//! Under `imagined_life` and `imagined_land`, both off by default.
pub mod law; pub mod body; pub mod skin; pub mod study; pub mod film; pub mod system; pub mod aurora; pub mod plants; pub mod rain; pub mod kit; pub mod zones; pub mod colony; pub mod history;
pub fn main(a: &[String]) { match a.get(2).map(|x| x.as_str()) { Some("shapes") => study::shapes(a), Some("sums") => study::sums(), Some("beasts") => study::beasts(a), Some("system") => system::main(a), Some("clip") => film::main(a), Some("count") => study::count(), Some("one") => study::main(a), _ => zones::main(a) } }
