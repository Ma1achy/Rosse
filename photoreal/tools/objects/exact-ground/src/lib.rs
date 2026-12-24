//! The ground that decides: heights and slopes with the same bits as `photoreal/src/photometric/body/land/footing.ts`, on every machine.
//! Only + - * / and square roots on doubles, and whole numbers. No `mul_add`, no `sin`, `exp`, `powf` or other call to the platform's own library:
//! `clippy.toml` forbids them. What compilers must be told: `photoreal/docs/objects/exact-ground.md`.
//! Files follow the TypeScript of the same name, expression by expression: an expression may not be put in another order in one of them alone.
pub mod bind;
pub mod craters;
pub mod det;
pub mod footing;
pub mod maker;
pub mod noise;
pub mod probe;
pub mod relief;
pub use footing::{Bound, Cell, Footing};
pub use maker::Maker;
pub use relief::{firm, Firm, Land};
