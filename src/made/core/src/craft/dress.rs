//! What dresses the outside of a craft in layers: plates and their seams, blankets, foil, doors, ports, rails, ribs, runs of pipe, flags, and the marks that use leaves. Any ship may use it; every part goes by its measures and a seed.
use super::{kit::{loft, round, tt}, math::*, mats::*, mesh::*, parts::{self, Hand}};
const UP: V = v(0., 0., 1.);
fn high(z: f64) -> V { v(0., 0., z) }
/// The frame of a place on a round body `r` thick about t's axis: z outward, x round it, y along it.
pub fn upon(t: &T, a: f64, r: f64, z: f64) -> T { let e = round(a); t.then(&T::new(M::look(e, UP).mul(&M::rot(UP, -PI * 0.5)), e * r + high(z))) }
/// A door in a round side: a sunk seam all round it, the leaf a little proud and bowed like the body, hinges at one edge, latches at the other, a grip. `w` round the body, `l` along it.
pub fn door(m: &mut Mesh, t: &T, a: f64, r: f64, z: f64, w: f64, l: f64, k: K, seed: u64) {
    let mut q = R::new(seed, 51); let d = w * 0.5 / r; let (z0, z1) = (z - l * 0.5, z + l * 0.5); let n = ((w / 0.12).ceil() as usize).max(3);
    m.turned(t, &[(r - 0.01, z0 - 0.035), (r + 0.006, z0 - 0.03), (r + 0.006, z1 + 0.03), (r - 0.01, z1 + 0.035)], n, a - d - 0.035 / r, a + d + 0.035 / r, 0.4, K::DARK);
    m.turned(t, &[(r, z0), (r + 0.016, z0 + 0.008), (r + 0.024, z0 + 0.03), (r + 0.024, z1 - 0.03), (r + 0.016, z1 - 0.008), (r, z1)], n, a - d, a + d, 0.4, k);
    let c = (l / 0.45).ceil().max(2.0); for i in 0..c as usize { let y = mix(z0, z1, (i as f64 + 0.5) / c); let p = upon(t, a - d, r + 0.03, y); m.rod(p.ap(v(0., -0.05, 0.)), p.ap(v(0., 0.05, 0.)), 0.016, 8, K::STEEL); m.block(&upon(t, a + d * 0.94, r + 0.028, y), v(0.05, 0.08, 0.022), 0.005, if q.u() < 0.3 { K::BRASS } else { K::ALU }) }
    let p = upon(t, a + d * 0.55, r + 0.024, z); m.rod(p.ap(v(0., -0.08, 0.045)), p.ap(v(0., 0.08, 0.045)), 0.011, 8, K::STEEL); for s in [-0.08, 0.08] { m.rod(p.ap(v(0., s, 0.)), p.ap(v(0., s, 0.045)), 0.011, 6, K::STEEL) }
}
/// Rivets in a row round the body at `z`.
pub fn rivets(m: &mut Mesh, t: &T, r: f64, z: f64, step: f64, size: f64, k: K) { let n = (TAU * r / step) as usize; for i in 0..n { m.turned(&upon(t, TAU * i as f64 / n as f64, r, z), &[(size, 0.0), (size * 0.7, size * 0.55), (0.0, size * 0.7)], 6, 0.0, TAU, 0.9, k) } }
/// Ribs along the body, `n` of them between two angles.
pub fn ribs(m: &mut Mesh, t: &T, r: f64, z0: f64, z1: f64, from: f64, to: f64, n: usize, size: f64, k: K) { for i in 0..n { let a = mix(from, to, (i as f64 + 0.5) / n as f64); let e = t.m.ap(round(a)); m.beam(upon(t, a, r + size * 0.4, z0).p, upon(t, a, r + size * 0.4, z1).p, size, size * 0.8, e, k) } }
/// Pipes laid beside each other along the body, with clips; at a kink they step round it together.
pub fn runs(m: &mut Mesh, t: &T, r: f64, a: f64, z0: f64, z1: f64, n: usize, seed: u64) {
    let mut q = R::new(seed, 53); let kink = q.r(0.3, 0.7); let side = if q.u() < 0.5 { 1.0 } else { -1.0 }; let step = q.r(0.12, 0.35) * side / r; let p = |a: f64, z: f64| upon(t, a, r + 0.045, z).p;
    for i in 0..n { let f = q.r(0.012, 0.026); let o = a + 0.065 * i as f64 / r; let zk = mix(z0, z1, kink) - 0.065 * i as f64 * side; let k = [K::FOIL, K::ALU, K::DARK, K::BRASS][q.i(4)]; let mut way = vec![p(o, z0), p(o, zk - 0.10)]; for j in 1..=6 { let u = j as f64 / 7.0; way.push(p(o + step * u, zk - 0.10 + 0.20 * u)) } way.push(p(o + step, zk + 0.10)); way.push(p(o + step, z1)); m.sweep(&way, f, 7, k) }
    let c = ((z1 - z0) / 0.9).ceil() as usize; for i in 0..c { let z = z0 + (z1 - z0) * (i as f64 + 0.5) / c as f64; let b = a + if z > mix(z0, z1, kink) { step } else { 0.0 }; m.block(&upon(t, b + 0.0325 * (n as f64 - 1.0) / r, r + 0.045, z), v(0.065 * n as f64 + 0.05, 0.04, 0.075), 0.008, K::ALU) }
}
/// What use leaves: narrow streaks that begin at a fitting and thin out along the body, forward or, with a `long` below nothing, aft. A coat of its own just over the skin.
pub fn streaks(m: &mut Mesh, t: &T, a: f64, r: f64, z: f64, long: f64, wide: f64, seed: u64, k: K) {
    let mut q = R::new(seed, 57); for _ in 0..(5.0 + wide * 26.0) as usize {
        let o = a + q.r(-0.5, 0.5) * wide / r; let l = long * (0.15 + 0.85 * q.u().powi(2)); let w = q.r(0.006, 0.022); let lean = q.r(-0.02, 0.02); let g = |u: f64, s: f64| upon(t, o + (s * w * (1.0 - u * u) + lean * l * u) / r, r + 0.0025, z + l * u).p; let n = 5;
        for i in 0..n { let (u0, u1) = (i as f64 / n as f64, (i + 1) as f64 / n as f64); if long > 0.0 { m.quad(g(u0, -0.5), g(u0, 0.5), g(u1, 0.5), g(u1, -0.5), k) } else { m.quad(g(u0, 0.5), g(u0, -0.5), g(u1, -0.5), g(u1, 0.5), k) } }
    }
}
/// A length of round body dressed whole: doors, runs of pipe, rows of rivets, patches of ribs, grips in a line to climb by, streaks behind what vents. `much`: how thick it lies, 1 crowded.
pub fn dressed(m: &mut Mesh, t: &T, r: f64, z0: f64, z1: f64, much: f64, h: &Hand, seed: u64) {
    let mut q = R::new(seed, 59); let l = z1 - z0; if l < 0.4 { return } let face = TAU * r * l; let some = |k: f64| (face * k * much).round().max(1.0) as usize; let any = |q: &mut R, e: f64| { let e = e.min(l * 0.45); q.r(z0 + e, z1 - e) };
    for i in 0..some(0.045) { let (w, d) = (q.r(0.35, 0.85).min(r * 0.8), q.r(0.35, 1.1).min(l * 0.8)); let (a, z) = (q.r(0.0, TAU), any(&mut q, d * 0.6)); let k = [K::PAINT, K::GREYP, K::CLOTH, K::PAINT, K::TITAN][q.i(5)]; door(m, t, a, r, z, w, d, k, seed * 97 + i as u64); if q.u() < 0.5 { let from = z - d * 0.5 - 0.04; streaks(m, t, a, r, from, -q.r(0.5, 1.6).min((from - z0).max(0.05)), w * 0.8, seed * 89 + i as u64, K::GREYP) } }
    for i in 0..some(0.012) { let (a, d) = (q.r(0.0, TAU), q.r(1.0, 5.0).min(l * 0.9)); let z = any(&mut q, d * 0.5); let n = 2 + q.i(4); runs(m, t, r, a, z - d * 0.5, z + d * 0.5, n, seed * 83 + i as u64) }
    for _ in 0..some(0.014) { let (a, d, w) = (q.r(0.0, TAU), q.r(0.5, 1.6).min(l * 0.8), q.r(0.2, 0.6)); let z = any(&mut q, d * 0.5); let k = if q.u() < 0.6 { K::ALU } else { K::PAINT }; ribs(m, t, r, z - d * 0.5, z + d * 0.5, a, a + w, ((w * r / 0.075) as usize).max(3), 0.028, k) }
    for _ in 0..some(0.006) { let a = q.r(0.0, TAU); let mut z = z0 + 0.2; while z < z1 - 0.2 { parts::rail(m, &upon(t, a, r, z), v(-0.17, 0., 0.), v(0.17, 0., 0.), UP, h); z += 0.42 } }
    for i in 0..some(0.02) { let a = q.r(0.0, TAU); let z = any(&mut q, 0.2); m.turned(&upon(t, a, r, z), &[(0.07, 0.0), (0.07, 0.05), (0.05, 0.065), (0.045, 0.02), (0.0, 0.02)], 14, 0.0, TAU, 0.4, K::DARK); let l = q.r(0.4, 1.8).min((z - z0 - 0.1).max(0.05)); let k = if q.u() < 0.5 { K::DARK } else { K::GREYP }; streaks(m, t, a, r, z - 0.06, -l, 0.16, seed * 79 + i as u64, k) }
    for z in [z0 + 0.06, z1 - 0.06] { rivets(m, t, r + 0.004, z, 0.16, 0.011, K::ALU) }
}
/// A band standing a little off a round body.
pub fn band(m: &mut Mesh, t: &T, r: f64, a: f64, b: f64, up: f64, k: K) { let e = up.min((b - a) * 0.3); m.turned(t, &[(r, a), (r + up, a + e), (r + up, b - e), (r, b)], 72, 0.0, TAU, 0.3, k) }
/// A barrel of shield plates in rings: a seam between all, some of another batch, some taken off.
pub fn plates(m: &mut Mesh, t: &T, r: f64, a: f64, b: f64, long: f64, around: usize, k: K, seed: u64) {
    let mut q = R::new(seed, 31); m.turned(t, &[(r * 0.975, a), (r * 0.975, b)], 72, 0.0, TAU, 0.3, K::GREYP); let n = ((b - a) / long).round().max(1.0) as usize; let w = (b - a) / n as f64; let da = TAU / around as f64; let e = 0.007 / r;
    for i in 0..n { let z = a + w * i as f64; for j in 0..around { let u = q.u(); let rr = r + 0.006 * q.u(); m.turned(t, &[(r * 0.975, z + 0.010), (rr - 0.008, z + 0.010), (rr, z + 0.022), (rr, z + w - 0.022), (rr - 0.008, z + w - 0.010), (r * 0.975, z + w - 0.010)], 5, j as f64 * da + e, (j + 1) as f64 * da - e, 0.5, if u < 0.012 { K::DARK } else if u < 0.06 { K::CLOTH } else if u < 0.10 { K::WHITE } else { k }) } }
}
/// Crinkled foil tied round a body.
pub fn foil(m: &mut Mesh, t: &T, r: f64, a: f64, b: f64, seed: u64, k: K) {
    let (n, l) = (110, ((b - a) / 0.09).ceil() as usize + 1);
    let g: Vec<Vec<V>> = (0..=l).map(|i| { let u = i as f64 / l as f64; let end = (PI * u).sin().max(0.0).powf(0.4); (0..=n).map(|j| { let e = round(TAU * (j % n) as f64 / n as f64); let z = u * (b - a); let d = noise(v(e.0 * 9.0, e.1 * 9.0, z * 8.0), seed as u32) * 0.055 + noise(v(e.0 * 24.0, e.1 * 24.0, z * 20.0), seed as u32 + 1) * 0.022; e * (r + 0.03 + d * end) + high(mix(a, b, u)) }).collect() }).collect();
    loft(m, t, &g, false, 0.7, &|_, _| Some(k)); for z in [a, b] { m.torus(&T::new(t.m, t.ap(high(z))), r + 0.03, 0.022, 72, 6, K::STEEL) }
}
/// Little working things on a round body: boxes, grips, horns, valves, hoses.
pub fn small(m: &mut Mesh, t: &T, r: f64, a: f64, b: f64, n: usize, h: &Hand, seed: u64) {
    let mut q = R::new(seed, 41);
    for _ in 0..n {
        let e = round(q.r(0.0, TAU)); let s = t.then(&T::new(M::look(e, UP), e * r + high(q.r(a, b))));
        match q.i(6) {
            0 => { let d = v(q.r(0.15, 0.42), q.r(0.15, 0.34), q.r(0.08, 0.2)); m.block(&T::new(s.m, s.ap(high(d.2 * 0.5))), d, 0.02, if q.u() < 0.4 { K::CLOTH } else { K::ALU }); m.block(&T::new(s.m, s.ap(v(0.02, 0., d.2 + 0.02))), v(d.0 * 0.5, d.1 * 0.5, 0.05), 0.01, K::DARK) }
            1 | 2 => parts::rail(m, &s, v(0., -0.26, 0.0), v(0., 0.26, 0.0), UP, h),
            3 => { m.rod(s.p, s.ap(high(0.16)), 0.05, 10, K::STEEL); m.rod(s.ap(v(-0.09, 0., 0.16)), s.ap(v(0.09, 0., 0.16)), 0.035, 8, K::ALU) }
            4 => m.turned(&s, &[(0.10, 0.0), (0.10, 0.06), (0.06, 0.09), (0.0, 0.09)], 14, 0.0, TAU, 0.4, K::DARK),
            _ => { let e = s.ap(v(q.r(-0.3, 0.3), q.r(-0.4, 0.4), 0.02)); m.sweep(&[s.ap(high(0.03)), s.ap(v(0.1, 0.2, 0.05)), e], 0.018, 6, K::FOIL) }
        }
    }
}
/// A round hatch on the side with dark blue glass in rings.
pub fn eye(m: &mut Mesh, t: &T, r: f64, h: &Hand) {
    m.turned(t, &[(r * 1.30, -0.30), (r * 1.30, 0.10), (r * 1.22, 0.16), (r * 1.02, 0.17), (r * 0.98, 0.08), (r * 0.80, 0.07), (r * 0.78, -0.02)], 48, 0.0, TAU, 0.4, K::PAINT); for i in 0..18 { let q = round(TAU * i as f64 / 18.0) * (r * 1.13); m.rod(t.ap(q + high(0.14)), t.ap(q + high(0.21)), 0.022, 6, K::STEEL) }
    m.turned(t, &[(r * 0.78, 0.0), (r * 0.55, 0.05), (r * 0.52, 0.0), (r * 0.30, 0.03), (0.0, 0.05)], 40, 0.0, TAU, 0.3, K::CELL); for k in [0.54, 0.79] { m.torus(&T::new(t.m, t.ap(high(0.05))), r * k, 0.022, 40, 6, K::STEEL) } parts::rail(m, t, v(-r * 1.1, -0.28, 0.10), v(-r * 1.1, 0.28, 0.10), UP, h)
}
/// A quilted blanket round a body from `a` to `b`: it bulges between its stitch lines, a little otherwise in every field, and is worn thin and patched here and there.
pub fn quilt(m: &mut Mesh, t: &T, r: f64, a: f64, b: f64, field: f64, seed: u64) {
    let (nz, na) = (((b - a) / field).round().max(1.0) as usize, (TAU * r / field).round() as usize); let k = 8usize; let sd = seed as u32;
    let g: Vec<Vec<V>> = (0..=nz * k).map(|i| { let u = i as f64 / k as f64; let z = a + (b - a) * u / nz as f64; let end = step(0.0, 0.25, u) * step(0.0, 0.25, nz as f64 - u); (0..=na * k).map(|j| { let j = j % (na * k); let w = j as f64 / k as f64; let e = round(TAU * w / na as f64); let (x, y) = ((PI * u.fract()).sin(), (PI * w.fract()).sin()); let own = unit(hash2(seed, (u.floor() as u64) << 20 | w.floor() as u64)); let puff = (x * y).max(0.0).powf(0.38) * field * (0.045 + 0.055 * own); let crease = 0.085 * field * noise(v(e.0 * r / field * 2.6, e.1 * r / field * 2.6, z / field * 2.6), sd) * (x * y); e * (r + (puff + crease) * end) + high(z) }).collect() }).collect();
    loft(m, t, &g, false, 0.9, &|i, j| Some(if unit(hash2(seed + 5, ((i / k) as u64) << 20 | (j / k) as u64)) < 0.035 { K::GREYP } else { K::CLOTH }));
    for z in [a, b] { m.torus(&T::new(t.m, t.ap(high(z))), r + 0.01, 0.03, 60, 6, K::GREYP) }
}
/// A docking port that stands off a side: neck, ring with its latches, and in it dark blue-black rings one inside the other. `len`: how far it stands off.
pub fn dock(m: &mut Mesh, t: &T, r: f64, len: f64, open: bool, h: &Hand) {
    m.turned(t, &[(r * 0.86, -0.25), (r * 0.86, len * 0.55), (r * 1.02, len * 0.72), (r * 1.10, len * 0.76), (r * 1.10, len), (r * 1.02, len + 0.05), (r * 0.90, len + 0.05), (r * 0.88, len - 0.02)], 56, 0.0, TAU, 0.35, K::PAINT); m.turned(t, &[(r * 1.105, len * 0.80), (r * 1.13, len * 0.83), (r * 1.13, len * 0.93), (r * 1.105, len * 0.96)], 56, 0.0, TAU, 0.3, K::STEEL);
    m.turned(t, &[(r * 0.88, len - 0.02), (r * 0.80, len - 0.05), (r * 0.79, len - 0.14), (r * 0.70, len - 0.15), (r * 0.69, len - 0.24), (r * 0.56, len - 0.25), (r * 0.55, len - 0.34), (0.0, len - 0.35)], 56, 0.0, TAU, 0.3, K::PORT); for (k, d) in [(0.795, 0.045), (0.695, 0.145), (0.555, 0.245)] { m.torus(&T::new(t.m, t.ap(high(len - d))), r * k, 0.016, 56, 6, if k > 0.75 { K::STEEL } else { K::PORT }) }
    for i in 0..16 { let q = round(TAU * i as f64 / 16.0); let b = T::new(t.m.mul(&M::look(q, UP)), t.ap(q * (r * 1.12) + high(len * 0.88))); m.block(&b, v(0.10, 0.07, 0.06), 0.01, if i % 4 == 0 { K::DARK } else { K::ALU }); m.rod(t.ap(q * (r * 0.97) + high(len + 0.03)), t.ap(q * (r * 0.97) + high(len + 0.075)), 0.016, 6, K::STEEL) }
    if !open { m.turned(t, &[(r * 0.50, len - 0.34), (r * 0.50, len - 0.24), (r * 0.42, len - 0.20), (0.0, len - 0.18)], 40, 0.0, TAU, 0.4, K::PAINT); m.turned(&T::new(t.m, t.ap(high(len - 0.185))), &[(0.09, 0.0), (0.09, 0.02), (0.0, 0.03)], 16, 0.0, TAU, 0.4, K::DARK) } for k in 0..3 { let a = TAU * k as f64 / 3.0 + 0.5; let q = round(a); let s = v(-q.1, q.0, 0.0); parts::rail(m, t, q * (r * 0.9) - s * 0.16 + high(len * 0.35), q * (r * 0.9) + s * 0.16 + high(len * 0.35), q, h) }
}
/// A small flag sewn on a round side: `t` with z outward and x along it.
pub fn flag(m: &mut Mesh, t: &T, w: f64, which: usize) {
    let hh = w * 0.62; let mut f = |x0: f64, x1: f64, y0: f64, y1: f64, z: f64, k: K| { let g = |x: f64, y: f64| t.ap(v((x - 0.5) * w, (y - 0.5) * hh, 0.012 + 0.003 * z)); m.quad(g(x0, y0), g(x1, y0), g(x1, y1), g(x0, y1), k) };
    match which % 7 {
        0 => { f(0., 1., 0., 1., 0., K::FLAGR); f(0.10, 0.24, 0.58, 0.82, 1., K::GOLD); for i in 0..4 { let y = 0.46 + 0.13 * i as f64; f(0.30, 0.335, y, y + 0.06, 1., K::GOLD) } }
        1 => { f(0., 1. / 3., 0., 1., 0., K::FLAGB); f(1. / 3., 2. / 3., 0., 1., 0., K::WHITE); f(2. / 3., 1., 0., 1., 0., K::FLAGR) }
        2 => { f(0., 1., 0., 1., 0., K::FLAGB); f(0., 1., 0.38, 0.62, 1., K::WHITE); f(0.42, 0.58, 0., 1., 1., K::WHITE); f(0., 1., 0.43, 0.57, 2., K::FLAGR); f(0.455, 0.545, 0., 1., 2., K::FLAGR) }
        3 => { f(0., 1., 2. / 3., 1., 0., K::DARK); f(0., 1., 1. / 3., 2. / 3., 0., K::FLAGR); f(0., 1., 0., 1. / 3., 0., K::GOLD) }
        4 => { f(0., 1., 0., 1., 0., K::WHITE); m.turned(&T::new(t.m, t.ap(high(0.016))), &[(hh * 0.3, 0.0), (0.0, 0.001)], 28, 0.0, TAU, 0.3, K::FLAGR) }
        5 => { f(0., 1., 2. / 3., 1., 0., K::WHITE); f(0., 1., 1. / 3., 2. / 3., 0., K::FLAGB); f(0., 1., 0., 1. / 3., 0., K::FLAGR) }
        _ => { for i in 0..9 { f(0., 1., i as f64 / 9., (i + 1) as f64 / 9., 0., if i % 2 == 0 { K::FLAGR } else { K::WHITE }) } f(0., 0.42, 4. / 9., 1., 1., K::FLAGB) }
    }
}
/// A module that stands off the line at a right angle: struts, plated drum, the port at its end.
pub fn beside(m: &mut Mesh, z: f64, a: f64, r0: f64, r: f64, len: f64, h: &Hand, seed: u64) {
    let e = round(a); let b = T::new(M::look(e, UP), e * r0 + high(z)); m.turned(&b, &[(r * 0.55, -0.1), (r * 0.55, 0.45)], 36, 0.0, TAU, 0.3, K::DARK); m.turned(&b, &[(r * 0.55, 0.36), (r, 0.44), (r, 0.5)], 48, 0.0, TAU, 0.35, K::GREYP); plates(m, &b, r, 0.48, 0.48 + len, 0.52, 11, K::CLOTH, seed);
    for i in 0..6 { let q = round(TAU * i as f64 / 6.0); let s = round(TAU * (i as f64 + 0.5) / 6.0); m.rod(b.ap(q * (r * 0.94) + high(0.5)), b.ap(s * (r * 0.98) + high(-0.22)), 0.035, 8, K::PAINT); m.rod(b.ap(q * (r * 0.94) + high(0.5)), b.ap(round(TAU * (i as f64 - 0.5) / 6.0) * (r * 0.98) + high(-0.22)), 0.035, 8, K::PAINT) }
    dock(m, &b.then(&tt(high(0.45 + len))), r * 0.92, 0.28, true, h); small(m, &b, r + 0.012, 0.7, 0.3 + len, 9, h, seed + 1); let q = round(1.1); flag(m, &b.then(&T::new(M::look(q, UP).mul(&M::rot(UP, PI * 0.5)), q * (r + 0.004) + high(0.5 + len * 0.55))), 0.62, seed as usize);
}
