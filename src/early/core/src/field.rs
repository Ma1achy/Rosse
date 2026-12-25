//! cloud/cmb field.py, by line: the primordial field and anything linear made from it, at any place and time.
//! The random numbers are those of the engine's universe (src/universe/noise.ts): one hash, one set of lattices, one set of windows.
use crate::fft::{fast_len, Volume};
use crate::table::{interp, interp_down, Tables};
use std::f64::consts::PI;

pub const TOP: f64 = 512.0;
pub fn spacing(band: usize) -> f64 { TOP / (1u64 << band) as f64 }
/// Reach of a kernel, cells: far enough to hold the sound horizon.
pub fn reach(band: usize) -> usize { 28.max((230.0 / spacing(band)).ceil() as usize) }

#[inline(always)]
fn mix(mut h: u64) -> u64 {
    h = (h ^ (h >> 30)).wrapping_mul(0xBF58476D1CE4E5B9);
    h = (h ^ (h >> 27)).wrapping_mul(0x94D049BB133111EB);
    h ^ (h >> 31)
}
/// Unit normal of one cell.
pub fn cell(x: i64, y: i64, z: i64, band: usize, seed: u64) -> f32 {
    let mut h = seed.wrapping_mul(0x9E3779B97F4A7C15).wrapping_add(band as u64);
    for c in [x, y, z] { h = mix((h ^ c as u64).wrapping_add(0x9E3779B97F4A7C15)); }
    let g = mix(h);
    let u = ((h >> 11) as f64 + 0.5) / 9007199254740992.0;
    let v = (g >> 11) as f64 / 9007199254740992.0;
    ((-2.0 * u.ln()).sqrt() * (2.0 * PI * v).cos()) as f32
}

/// Squared band window; the bands sum to one.
pub fn window2(k: f64, band: usize) -> f64 {
    let u = (k.max(1e-30) * 4.0 * spacing(band) / PI).log2();
    if band == 0 && u < 0.0 { return 1.0; }
    let a = u.abs().min(1.0);
    let c = (PI / 2.0 * a * a * a * (a * (6.0 * a - 15.0) + 10.0)).cos();
    c * c
}
/// Turns unit noise into curvature on this band. `amp`: power at `pivot` and its slope.
fn curvature_amp(k: f64, band: usize, p: &[f64]) -> f64 {
    let k = k.max(1e-12);
    let power = p[0] * (k / p[1]).powf(p[2] - 1.0);
    (2.0 * PI * PI / (k * k * k) * power * window2(k, band) / spacing(band).powi(3)).sqrt()
}
fn wave(i: usize, n: usize, h: f64) -> f64 { let j = if 2 * i < n { i as f64 } else { i as f64 - n as f64 }; 2.0 * PI * j / (n as f64 * h) }

/// One band's kernels of one torus, two to a volume: they are round, so their transforms are plain numbers and two go as the parts of one.
pub struct Kernels { pub band: usize, m: [usize; 3], pairs: Vec<(Vec<f32>, Vec<f32>)>, count: usize }
/// `u`: rows of S(k), one for each kernel, on the wave numbers ln `lk`.
pub fn kernels(band: usize, lk: &[f64], u: &[&[f64]], amp: &[f64], m: [usize; 3]) -> Kernels {
    let (h, reach) = (spacing(band), reach(band));
    let mut n = if reach > 40 { 2 * reach + 2 } else { 4 * reach };
    n = fast_len(n.max(2 * reach + 2));
    n += n % 2;
    // the inverse of the cubic spline's own blur, so that spline taps return the field
    let b: Vec<f64> = (0..n).map(|i| 3.0 / (2.0 + (wave(i, n, h) * h).cos())).collect();
    let mut pairs = vec![];
    for two in u.chunks(2) {
        let mut v = Volume::new([n; 3]);
        for i in 0..n { for j in 0..n { for l in 0..n {
            if i + j + l == 0 { continue; }
            let k = (wave(i, n, h).powi(2) + wave(j, n, h).powi(2) + wave(l, n, h).powi(2)).sqrt();
            let a = curvature_amp(k, band, amp);
            if a == 0.0 { continue; }
            let (a, q, o) = (a * b[i] * b[j] * b[l], k.max(1e-12).ln(), (i * n + j) * n + l);
            v.re[o] = (a * interp(q, lk, two[0])) as f32;
            if two.len() > 1 { v.im[o] = (a * interp(q, lk, two[1])) as f32; }
        } } }
        v.back();
        // cut at its reach, and onto the torus of the box
        let mut w = Volume::new(m);
        let r_ = reach as i64;
        for x in -r_..=r_ { for y in -r_..=r_ { for z in -r_..=r_ {
            let r = ((x * x + y * y + z * z) as f64).sqrt();
            let t = ((reach as f64 - r) / (0.3 * reach as f64)).clamp(0.0, 1.0);
            if t == 0.0 { continue; }
            let c = (t * t * (3.0 - 2.0 * t)) as f32;
            let at = |x: i64, y: i64, z: i64, n: [usize; 3]| (x.rem_euclid(n[0] as i64) as usize * n[1] + y.rem_euclid(n[1] as i64) as usize) * n[2] + z.rem_euclid(n[2] as i64) as usize;
            let (from, to) = (at(x, y, z, [n; 3]), at(x, y, z, m));
            w.re[to] = v.re[from] * c; w.im[to] = v.im[from] * c;
        } } }
        drop(v);
        // even and real, both: the transform of re + i im has the one's in its real part and the other's in its imaginary part
        w.forward();
        pairs.push((w.re, w.im));
    }
    Kernels { band, m, pairs, count: u.len() }
}
pub fn torus(n: [usize; 3], band: usize) -> [usize; 3] { n.map(|a| fast_len(a + 2 * reach(band))) }

/// Spline coefficients on cells [lo, lo+n), one volume after another for each kernel; the kernels change fastest in what comes back.
pub fn volumes(lo: [i64; 3], n: [usize; 3], seed: u64, k: &Kernels) -> Vec<f32> {
    let (r, m, c) = (reach(k.band), k.m, k.count);
    let mut w = Volume::new(m);
    for i in 0..n[0] + 2 * r { for j in 0..n[1] + 2 * r { for l in 0..n[2] + 2 * r {
        w.re[(i * m[1] + j) * m[2] + l] = cell(lo[0] - r as i64 + i as i64, lo[1] - r as i64 + j as i64, lo[2] - r as i64 + l as i64, k.band, seed);
    } } }
    w.forward();
    let mut out = vec![0f32; c * n[0] * n[1] * n[2]];
    let pairs = k.pairs.len();
    for (p, (a, b)) in k.pairs.iter().enumerate() {
        let mut v = if p + 1 == pairs { std::mem::replace(&mut w, Volume::new([1; 3])) } else { w.clone() };
        for i in 0..a.len() { let (x, y) = (v.re[i], v.im[i]); v.re[i] = x * a[i] - y * b[i]; v.im[i] = x * b[i] + y * a[i]; }
        v.back();
        for i in 0..n[0] { for j in 0..n[1] { for l in 0..n[2] {
            let (from, to) = (((i + r) * m[1] + j + r) * m[2] + l + r, ((i * n[1] + j) * n[2] + l) * c + 2 * p);
            out[to] = v.re[from];
            if 2 * p + 1 < c { out[to + 1] = v.im[from]; }
        } } }
    }
    out
}

#[inline(always)]
pub fn bspline(f: f64) -> [f32; 4] {
    let a = 1.0 - f;
    [(a * a * a / 6.0) as f32, ((4.0 - 6.0 * f * f + 3.0 * f * f * f) / 6.0) as f32, ((4.0 - 6.0 * a * a + 3.0 * a * a * a) / 6.0) as f32, (f * f * f / 6.0) as f32]
}
/// sum_c w[c] v[c] at a point in cells of the volume; it needs two cells of margin.
#[inline(always)]
pub fn tap(v: &[f32], n: [usize; 3], w: &[f32], px: f64, py: f64, pz: f64) -> f32 {
    let (i, j, k) = (px.floor(), py.floor(), pz.floor());
    let (x, y, z) = (bspline(px - i), bspline(py - j), bspline(pz - k));
    let (i, j, k, c) = (i as usize - 1, j as usize - 1, k as usize - 1, w.len());
    let mut t = 0.0;
    for a in 0..4 { for b in 0..4 {
        let row = &v[((((i + a) * n[1] + j + b) * n[2]) + k) * c..][..4 * c];
        let g = x[a] * y[b];
        for d in 0..4 {
            let mut q = 0.0;
            for e in 0..c { q += w[e] * row[d * c + e]; }
            t += g * z[d] * q;
        }
    } }
    t
}

/// One stretch of the line of sight, one band: samples at even distances, with the weights of each kernel.
struct Ray<'a> { band: usize, r: Vec<f64>, w: Vec<f32>, u: Vec<&'a [f64]> }

/// Which source: temperature, the potential of polarisation, the potential of the bending.
#[derive(Clone, Copy, PartialEq)]
pub enum Source { T, E, L }
/// First and last redshift, longest step (cMpc), last band.
pub const RANGES_T: [(f64, f64, f64, usize); 3] = [(600.0, 1700.0, 5.0, 9), (150.0, 600.0, 20.0, 3), (0.0, 150.0, 40.0, 2)];
pub const RANGES_E: [(f64, f64, f64, usize); 2] = [(600.0, 1700.0, 5.0, 9), (0.5, 20.0, 40.0, 2)];
pub const RANGES_L: [(f64, f64, f64, usize); 1] = [(0.02, 1080.0, 60.0, 3)];

fn stretch<'a>(t: &'a Tables, s: Source, range: usize, band: usize) -> Option<Ray<'a>> {
    let (name, dr, step) = match s { Source::T => ("T", RANGES_T[range].2, 0.5), Source::E => ("E", RANGES_E[range].2, 0.5), Source::L => ("L", RANGES_L[range].2, 1.0) };
    let key = format!("{name}{range}{band}");
    if !t.has(&format!("{key}U")) { return None; }
    let (u, v, at) = (t.get(&format!("{key}U")), t.get(&format!("{key}V")), t.get(&format!("{name}{range}x")));
    let (from, count) = (at.v[0] as usize, at.v[1] as usize);
    let (xs, cs) = (&t.get("x").v[from..from + count], &t.get("chi").v[from..from + count]);
    let h = spacing(band);
    let n = (((cs[0] - cs[count - 1]) / (step * h).min(dr)).ceil() as usize + 2).max(24);
    let (a, b) = (cs[count - 1].max(1.0), cs[0]);
    let r: Vec<f64> = (0..n).map(|i| a + (b - a) * i as f64 / (n - 1) as f64).collect();
    let (c, dr) = (u.dims[0], r[1] - r[0]);
    let mut w = vec![0f32; n * c];
    for i in 0..n {
        let x = interp_down(r[i], cs, xs);
        let mut g = dr * hub(t, x);
        if i == 0 || i == n - 1 { g *= 0.5; }
        if s == Source::E { g /= r[i] * r[i]; }
        for e in 0..c { w[i * c + e] = (interp(x, xs, &v.v[e * count..(e + 1) * count]) * g) as f32; }
    }
    Some(Ray { band, r, w, u: u.v.chunks(u.dims[1]).collect() })
}
/// Conformal Hubble rate at x = ln a, 1/Mpc.
pub fn hub(t: &Tables, x: f64) -> f64 { let (c, a) = (&t.get("cosmos").v, x.exp()); c[0] * (c[1] / a + c[2] / (a * a) + c[3] * a * a).sqrt() }

/// Integral over the way of S(k, x) R, seen along the unit vectors `d` from `obs`, for noise bands bottom..=top. Two directions of `d` to a row of 3.
pub fn project(t: &Tables, s: Source, d: &[f64], bottom: usize, top: usize, seed: u64, obs: [f64; 3], tile: usize) -> Vec<f64> {
    let np = d.len() / 3;
    let mut out = vec![0f64; np];
    let ranges = match s { Source::T => 3, Source::E => 2, Source::L => 1 };
    let last = |r: usize| match s { Source::T => RANGES_T[r].3, Source::E => RANGES_E[r].3, Source::L => RANGES_L[r].3 };
    // the cone that the rays fill
    let mut cen = [0f64; 3];
    for p in 0..np { for a in 0..3 { cen[a] += d[3 * p + a]; } }
    let l = (cen[0] * cen[0] + cen[1] * cen[1] + cen[2] * cen[2]).sqrt().max(1e-9 * np as f64);
    for c in cen.iter_mut() { *c /= l; }
    let ang = (0..np).map(|p| (0..3).map(|a| d[3 * p + a] * cen[a]).sum::<f64>()).fold(f64::INFINITY, f64::min).clamp(-1.0, 1.0).acos();
    let (lk, amp) = (&t.get("lk").v, &t.get("primal").v);
    for range in 0..ranges { for band in bottom..=top.min(last(range)) {
        let Some(ray) = stretch(t, s, range, band) else { continue };
        let (h, r) = (spacing(ray.band), &ray.r);
        let (first, end, size) = (r[0], r[r.len() - 1], tile as f64 * spacing(ray.band));
        let mut todo: Vec<([i64; 3], Vec<u32>)> = vec![];
        let (a, b): (Vec<i64>, Vec<i64>) = obs.iter().map(|o| (((o - end) / size).floor() as i64, ((o + end) / size).floor() as i64)).unzip();
        for i in a[0]..=b[0] { for j in a[1]..=b[1] { for k in a[2]..=b[2] {
            let c0 = [i as f64 * size - obs[0], j as f64 * size - obs[1], k as f64 * size - obs[2]];
            let near = c0.iter().map(|&c| 0f64.clamp(c, c + size).powi(2)).sum::<f64>().sqrt();
            let far = c0.iter().map(|&c| c.abs().max((c + size).abs()).powi(2)).sum::<f64>().sqrt();
            if far < first || near > end { continue; }
            let mid = c0.map(|c| c + size / 2.0);
            let (dm, rad) = ((mid[0] * mid[0] + mid[1] * mid[1] + mid[2] * mid[2]).sqrt(), size * 0.8661);
            if dm > rad && ang < PI && ((mid[0] * cen[0] + mid[1] * cen[1] + mid[2] * cen[2]) / dm).clamp(-1.0, 1.0).acos() - (rad / dm).asin() > ang { continue; }
            // a tile that no ray meets between its ends is not made
            let hit: Vec<u32> = (0..np as u32).filter(|&p| meets(&d[3 * p as usize..], c0, size, h, first, end).is_some()).collect();
            if !hit.is_empty() { todo.push(([i, j, k], hit)); }
        } } }
        if todo.is_empty() { continue; }
        let n = [tile + 5; 3];
        let kern = kernels(band, lk, &ray.u, amp, torus(n, band));
        let (c, dr) = (ray.u.len(), r[1] - r[0]);
        for (at, hit) in todo {
            let lo = at.map(|v| v * tile as i64);
            let vol = volumes(lo.map(|v| v - 2), n, seed, &kern);
            for p in hit {
                let q = &d[3 * p as usize..3 * p as usize + 3];
                let c0 = [0, 1, 2].map(|a| lo[a] as f64 * h - obs[a]);
                let (t0, t1) = meets(q, c0, size, h, first, end).unwrap();
                let (i0, i1) = ((((t0 - first) / dr) as i64 - 1).max(0) as usize, (((t1 - first) / dr) as usize + 2).min(r.len()));
                let mut sum = 0f64;
                for i in i0..i1 {
                    let g = [0, 1, 2].map(|a| (obs[a] + q[a] * r[i]) / h - lo[a] as f64);
                    // whole cells decide the owner, so a ray along a tile's face belongs to exactly one tile
                    if g.iter().all(|&g| { let f = g.floor(); f >= 0.0 && f < tile as f64 }) {
                        sum += tap(&vol, n, &ray.w[i * c..(i + 1) * c], g[0] + 2.0, g[1] + 2.0, g[2] + 2.0) as f64;
                    }
                }
                out[p as usize] += sum;
            }
        }
    } }
    out
}
fn meets(d: &[f64], c0: [f64; 3], size: f64, h: f64, first: f64, end: f64) -> Option<(f64, f64)> {
    let (mut t0, mut t1) = (first, end);
    for a in 0..3 {
        let (u, v, q) = (c0[a], c0[a] + size, d[a]);
        if q.abs() < 1e-9 { if u > 1e-3 * h || v < -1e-3 * h { return None; } continue; }
        let (u, v) = (u / q, v / q);
        t0 = t0.max(u.min(v)); t1 = t1.min(u.max(v));
    }
    if t1 < t0 { None } else { Some((t0, t1)) }
}
