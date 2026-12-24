//! universe/det.ts and land/exact.ts: exp, log, sine, cosine and arcs from + - * / and roots alone.
const LN2_A: f64 = 0.693147180369123816490;
const LN2_B: f64 = 1.90821492927058770002e-10;
const TURN: f64 = 6.283185307179586;
/// 2 pi as the TypeScript writes it, 2 * Math.PI: the same double.
pub const TAU: f64 = TURN;
pub const PI: f64 = 3.141592653589793;

/// Math.max and Math.min for numbers that are not NaN: +0 is over -0. Rust leaves that open for its own.
#[inline(always)] pub fn max(a: f64, b: f64) -> f64 { if a > b { a } else if b > a { b } else if a.is_sign_negative() { b } else { a } }
#[inline(always)] pub fn min(a: f64, b: f64) -> f64 { if a < b { a } else if b < a { b } else if a.is_sign_negative() { a } else { b } }
/// Math.round: halves go up, where Rust's own go away from 0.
#[inline(always)] pub fn round(x: f64) -> f64 { let f = x.floor(); if x - f >= 0.5 { f + 1.0 } else { f } }

/// 2^k for whole k in the normal range.
#[inline] pub fn two(k: i32) -> f64 { f64::from_bits(((k + 1023) as u64) << 52) }
pub fn exp(x: f64) -> f64 {
    if x < -700.0 { return 0.0; }
    if x > 709.0 { return f64::INFINITY; }
    let k = round(x * 1.4426950408889634);
    let r = (x - k * LN2_A) - k * LN2_B;
    let mut s = 1.0;
    for i in (1..=13).rev() { s = 1.0 + s * r / i as f64; }
    let k = k as i32;
    if k > 1000 { s * two(k - 100) * two(100) } else { s * two(k) }
}
pub fn log(x: f64) -> f64 {
    if !(x > 0.0) { return if x == 0.0 { f64::NEG_INFINITY } else { f64::NAN }; }
    if x < 1e-300 { return log(x * 1.8014398509481984e16) - 54.0 * (LN2_A + LN2_B); }
    let b = x.to_bits();
    let mut k = (b >> 52) as i32 - 1023;
    let mut m = f64::from_bits(b & 0xf_ffff_ffff_ffff | 0x3ff0_0000_0000_0000);
    if m > 1.4142135623730951 { m *= 0.5; k += 1; }
    let s = (m - 1.0) / (m + 1.0);
    let z = s * s;
    let mut p = 0.0;
    let mut i = 21; while i > 0 { p = p * z + 1.0 / i as f64; i -= 2; }
    let k = k as f64;
    k * LN2_A + (2.0 * s * p + k * LN2_B)
}
pub fn pow(x: f64, y: f64) -> f64 { if x == 0.0 { 0.0 } else { exp(y * log(x)) } }
/// Sine and cosine of a turn (1 is the full circle).
pub fn turn(t: f64) -> (f64, f64) {
    let t = t - t.floor();
    let q = round(t * 4.0);
    let x = (t - q / 4.0) * TURN;
    let z = x * x;
    let (mut s, mut c) = (0.0, 0.0);
    let mut i = 17;
    while i > 0 { s = 1.0 - s * z / ((i + 1) * (i + 2)) as f64; c = 1.0 - c * z / (i * (i + 1)) as f64; i -= 2; }
    s *= x;
    match q as i32 & 3 { 0 => (s, c), 1 => (c, -s), 2 => (-s, -c), _ => (-c, s) }
}
pub fn sin(x: f64) -> f64 { turn(x / TURN).0 }
pub fn cos(x: f64) -> f64 { turn(x / TURN).1 }
#[inline(always)] pub fn sq(x: f64) -> f64 { x * x }
pub fn log2(x: f64) -> f64 { log(x) / 0.6931471805599453 }
pub fn log10(x: f64) -> f64 { log(x) / 2.302585092994046 }
#[inline(always)] pub fn hypot(a: f64, b: f64, c: f64) -> f64 { (a * a + b * b + c * c).sqrt() }
/// Of 0 to 1. Halved twice, then the series.
fn arc(mut x: f64) -> f64 {
    let mut k = 1.0;
    for _ in 0..2 { x /= 1.0 + (1.0 + x * x).sqrt(); k *= 2.0; }
    let z = x * x;
    let mut s = 0.0;
    let mut n = 23; while n > 0 { s = 1.0 / n as f64 - z * s; n -= 2; }
    k * x * s
}
const HALF: f64 = 1.5707963267948966;
pub fn atan2(y: f64, x: f64) -> f64 {
    let (a, b) = (x.abs(), y.abs());
    if a == 0.0 && b == 0.0 { return 0.0; }
    let mut t = if b <= a { arc(b / a) } else { HALF - arc(a / b) };
    if x < 0.0 { t = 2.0 * HALF - t; }
    if y < 0.0 { -t } else { t }
}
pub fn asin(x: f64) -> f64 { atan2(x, ((1.0 - x) * (1.0 + x)).sqrt()) }
pub fn acos(x: f64) -> f64 { atan2(((1.0 - x) * (1.0 + x)).sqrt(), x) }
