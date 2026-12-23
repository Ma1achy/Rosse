//! The few vector helpers that planet-clouds' `grow.rs`, `fog.rs` and `relief.rs` expect under this name (its own file also holds the whole climate).
pub type V = [f64; 3];
#[inline] pub fn dot(a: V, b: V) -> f64 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
#[inline] pub fn add(a: V, b: V, k: f64) -> V { [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k] }
#[inline] pub fn unit(a: V) -> V { let n = dot(a, a).sqrt(); [a[0] / n, a[1] / n, a[2] / n] }
pub fn lonlat(lo: f64, la: f64) -> V { let (o, a) = (lo.to_radians(), la.to_radians()); [a.cos() * o.cos(), a.cos() * o.sin(), a.sin()] }
fn cross(a: V, b: V) -> V { [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] }
#[inline] pub fn frame(d: V) -> (V, V) { let r = (d[0] * d[0] + d[1] * d[1]).sqrt().max(1e-9); let e = [-d[1] / r, d[0] / r, 0.0]; (e, cross(d, e)) }
