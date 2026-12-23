//! planet-weather alone: tables and tests. The pictures come from one-world, which uses these modules where they stand.
#![allow(dead_code)]
mod drops; mod wet; #[cfg(test)] mod tests;
fn main() {
    use drops::*; println!("{:28} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8}", "liquid", "max mm", "its m/s", "1 mm m/s", "bow", "second", "ext/km");
    for f in FLUIDS { let s = f.sum(10., 0.); println!("{:28} {:8.1} {:8.2} {:8.2} {:8.1} {:8.1} {:8.2}", f.name, f.largest() * 1e3, f.fall(f.largest()), f.fall(1e-3), f.bow(1, f.n[1]), f.bow(2, f.n[1]), s.ext * 1e3) }
}
