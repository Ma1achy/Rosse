//! Single plants close to the eye. (filled in below)
use crate::{air::*, view::*};
pub struct Near {}
impl Near { pub fn trace(&self, _s: &Scene, _o: [f64; 3], _d: [f64; 3], _t: f64, _r: &mut u32) -> Option<(f64, C, f32)> { None } }
