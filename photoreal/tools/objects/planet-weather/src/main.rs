//! planet-weather alone: tables and tests. The pictures come from one-world, which uses these modules where they stand.
#![allow(dead_code)]
mod drops; mod wet; #[cfg(test)] mod tests;
fn main() {
    use drops::*; println!("{:28} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8}", "liquid", "max mm", "its m/s", "1 mm m/s", "bow", "second", "ext/km");
    for f in FLUIDS { let s = f.sum(10., 0.); println!("{:28} {:8.1} {:8.2} {:8.2} {:8.1} {:8.1} {:8.2}", f.name, f.largest() * 1e3, f.fall(f.largest()), f.fall(1e-3), f.bow(1, f.n[1]), f.bow(2, f.n[1]), s.ext * 1e3) }
    // how many drops cross a 3024 x 1890 frame (66 degrees wide) strongly enough to be drawn, and how many pixels they touch
    let focal = 1512. / 33f64.to_radians().tan(); let side = 33f64.to_radians().tan(); let tall = side * 1890. / 3024.;
    for (r, shutter, least) in [(10., 0.008, 0.02), (10., 0.008, 0.04), (20., 0.008, 0.04), (50., 0.008, 0.04), (50., 0.008, 0.06), (50., 0.002, 0.06)] { let (n0, l) = EARTH.sizes(r); let (mut n, mut px) = (0., 0.); for i in 0..120 { let d = (i as f64 + 0.5) * 5e-5; let c = n0 * (-l * d).exp() * 5e-5; let v = EARTH.fall(d); for j in 0..200 { let z = 0.3 + (j as f64 + 0.5) * 0.1; let own = d / z * focal; let wide = (own * own + (0.0045 * (z - 7f64).abs() / (z * 7.) * focal).powi(2) + 0.9).sqrt(); let len = v * shutter / z * focal; let mark = wide * len + 0.785 * wide * wide; if 0.785 * own * own / mark < least { continue } let q = c * 4. * side * tall * z * z * 0.1; n += q; px += q * (wide + 2.) * (len + wide) } } println!("{r:3.0} mm/h, 1/{:.0} s, stronger than {least}: {n:.0} drops, {:.2} M pixels", 1. / shutter, px * 1e-6) }
}
