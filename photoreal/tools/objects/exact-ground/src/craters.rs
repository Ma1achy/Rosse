//! land/craters.ts, as far as heights ask for it. No rays and no broken rock.
use crate::det::{self, max, min, sq, two};
use crate::noise::*;

/// N(>=1 km) per km^2 on a lunar surface t Gyr old.
pub fn exposure(t: f64) -> f64 { 5.44e-14 * (det::exp(6.93 * t) - 1.0) + 8.38e-4 * t }
const MOON: [f64; 12] = [-3.0876, -3.557528, 0.781027, 1.021521, -0.156012, -0.444058, 0.019977, 0.086850, -0.005874, -0.006809, 8.25e-4, 5.54e-5];
const MARS: [f64; 12] = [-3.384, -3.197, 1.257, 0.7915, -0.4861, -0.3630, 0.1016, 6.756e-2, -1.181e-2, -4.753e-3, 6.233e-4, 5.805e-5];
/// Cumulative number per km^2 of craters wider than D (km), for unit N1 of the Moon.
fn production(d: f64, mars: bool) -> f64 {
    let c = if mars { &MARS } else { &MOON };
    let x = det::log10(min(max(d, 0.015), 300.0));
    let mut s = 0.0;
    for v in c.iter().rev() { s = s * x + v; }
    let mut n = det::pow(10.0, s - MOON[0]);
    if d < 0.015 { n *= det::pow(d / 0.015, -3.0); }
    if d > 300.0 { n *= det::pow(d / 300.0, -2.2); }
    n
}
#[derive(Clone, Copy, Debug)]
pub struct CraterLaw { pub g: f64, pub mars: bool, pub wear: f64, pub dmin: f64, pub wet: Option<(f64, f64)> }
fn transition(l: &CraterLaw) -> f64 { 18000.0 * 1.62 / l.g }
fn shape(dm: f64, l: &CraterLaw) -> (f64, f64, f64) {
    let s = 18.0 / (transition(l) / 1000.0);
    let d = dm / 1000.0 * s;
    let (depth_s, depth_c, rim_s, rim_c) = (0.196 * det::pow(d, 1.01), 1.044 * det::pow(d, 0.301), 0.036 * det::pow(d, 1.014), 0.236 * det::pow(d, 0.399));
    let c = smooth(10.0, 25.0, d);
    (1000.0 / s * (depth_s + (min(depth_s, depth_c) - depth_s) * c), 1000.0 / s * (rim_s + (min(rim_s, rim_c) - rim_s) * c), c)
}
fn wear_left(x: f64) -> f64 { 1.0 / (1.0 + 18.7 * det::pow(max(x, 0.0), 1.108)) }
fn wear(n1: f64, d: f64, l: &CraterLaw) -> f64 { 5.5e3 * det::pow(d / 1000.0, 0.9) * l.wear * (n1 / 8.38e-4) / (d * d / 4.0) }
fn lifetime(d: f64, l: &CraterLaw) -> f64 { det::pow((1.0 / 0.05 - 1.0) / 18.7, 1.0 / 1.108) / wear(1.0, d, l) }
fn density(d: f64, n1: f64, l: &CraterLaw) -> f64 {
    if 2.0 * d <= l.dmin { return 0.0; }
    let n = (production(d / 1000.0, l.mars) - production(2.0 * d / 1000.0, l.mars)) * 1e-6;
    n * min(n1, lifetime(d * 1.35, l))
}
fn bite(n: f64) -> f64 { let q = (n * n + 0.03).sqrt(); 0.45 - 0.9 * q / (0.45 + 0.5 * q) * 0.95 }

#[derive(Clone, Copy, Debug)]
pub struct Crater { pub size: f64, pub c: V3, pub r: f64, pub n1: f64, pub depth: f64, pub rim: f64, pub complex: f64, pub left: f64, pub fill: f64, pub id: u32, pub ph: f64 }
pub const REACH: f64 = 3.0;
pub fn make(c: V3, d: f64, n1: f64, l: &CraterLaw, id: u32) -> Crater {
    let (depth, rim, complex) = shape(d, l);
    Crater { size: d / 1000.0 * 18.0 / (transition(l) / 1000.0), c, r: d / 2.0, n1, depth, rim, complex, left: wear_left(wear(n1, d, l)),
        fill: match l.wet { Some((a, b)) => smooth(a, b, n1) * (0.35 + 0.5 * ((id >> 10) & 1023) as f64 / 1023.0), None => 0.0 }, id, ph: (id & 1023) as f64 / 163.0 }
}
/// What `draw` of the TypeScript works out once for an octave: share and power.
fn law_of(d: f64, l: &CraterLaw) -> (f64, f64) { let k = det::log2(production(d / 1000.0, l.mars) / production(2.0 * d / 1000.0, l.mars)); (1.0 - det::pow(2.0, -k), -1.0 / k) }

/// The large craters and basins of a body, from 262 km up.
pub fn basins(r: f64, n1: f64, l: &CraterLaw, seed: i32) -> Vec<Crater> {
    let (dmax, area) = (0.8 * r, 4.0 * det::PI * r * r);
    let mut out = vec![];
    let (mut d, mut o) = (two(18), 0);
    while d < dmax {
        let mut a = Rand::new(hash4(o, 77, 5, seed));
        let (share, power) = law_of(d, l);
        let mut k = a.poisson(density(d, n1, l) * area);
        while k > 0 {
            let w = d * det::pow(1.0 - a.u() * share, power);
            if w <= dmax { let c = scale(a.dir(), r); let n = a.u() * min(n1, lifetime(d * 1.35, l)); out.push(make(c, w, n, l, hash4(k, o, 9, seed))); }
            k -= 1;
        }
        d *= 2.0; o += 1;
    }
    out
}

/// One octave of the lattice that craters are strewn on.
#[derive(Clone, Copy, Debug)]
pub struct Octave { pub d: f64, pub o: i32, pub s: f64, pub h: f64, pub mean: f64, pub oldest: f64, pub share: f64, pub power: f64 }
pub fn octaves(r: f64, n1: f64, l: &CraterLaw, dmin: f64) -> Vec<Octave> {
    let mut out = vec![];
    let (mut d, mut o) = (two(18) / 2.0, 18);
    while d >= max(dmin, l.dmin) && d > 0.01 {
        if d <= r {
            let s = min(2.0 * (REACH * d), r / 2.0);
            let h = s / 2.0;
            let mean = density(d, n1, l) * s * s * s / (2.0 * h);
            if mean > 0.0 { let (share, power) = law_of(d, l); out.push(Octave { d, o, s, h, mean, oldest: min(n1, lifetime(d * 1.35, l)), share, power }); }
        }
        d /= 2.0; o -= 1;
    }
    out
}
/// A crater by place, width, exposure and name, before its shape is worked out.
#[derive(Clone, Copy, Debug)]
pub struct Strewn { pub v: V3, pub d: f64, pub n1: f64, pub id: u32, pub made: Option<Crater> }
/// The craters of one cell.
pub fn cell(q: &Octave, x: i32, y: i32, z: i32, r: f64, l: &CraterLaw, seed: i32) -> Vec<Strewn> {
    let mut out = vec![];
    let (s, h) = (q.s, q.h);
    let (fx, fy, fz) = (x as f64, y as f64, z as f64);
    let mr = det::hypot((fx + 0.5) * s, (fy + 0.5) * s, (fz + 0.5) * s);
    if (mr - r).abs() > h + 0.87 * s { return out; }
    let id = hash4(x, y, z, seed.wrapping_add(q.o * 7919));
    let mut a = Rand::new(id);
    let mut k = a.poisson(q.mean);
    while k > 0 {
        let p = [(fx + a.u()) * s, (fy + a.u()) * s, (fz + a.u()) * s];
        let (u, e) = (a.u(), a.u());
        let pr = len(p);
        if (pr - r).abs() <= h {
            let d = q.d * det::pow(1.0 - u * q.share, q.power);
            if d >= l.dmin { out.push(Strewn { v: scale(p, r / pr), d, n1: e * q.oldest, id: hash4(id as i32, k, q.o, 3), made: None }); }
        }
        k -= 1;
    }
    out
}

pub fn throws(k: &Crater, dmin: f64) -> bool { !(k.left < 0.35 || k.size < 25.0 || 0.04 * (2.0 * k.r) < dmin) }
pub fn make_thrown(t: &Strewn, l: &CraterLaw) -> Crater { let mut s = make(t.v, t.d, t.n1, l, t.id); s.depth *= 0.6; s.rim *= 0.7; s }
/// Craters dug by blocks thrown out of a larger one, whose ground may touch the ball (c, rad), and some more.
pub fn thrown(k: &Crater, r: f64, dmin: f64, c: V3, rad: f64) -> Vec<Strewn> {
    let d2 = 2.0 * k.r;
    let mut out = vec![];
    let mut a = Rand::new(hash4(k.id as i32, 5, 5, 77));
    let n = scale(k.c, 1.0 / len(k.c));
    let e = { let e = det::hypot(n[0], n[1], 0.0); if e == 0.0 { 1.0 } else { e } };
    let (east, north) = ([-n[1] / e, n[0] / e, 0.0], [-n[2] * n[0] / e, -n[2] * n[1] / e, e]);
    let on = |x: f64, y: f64| [n[0] + east[0] * x + north[0] * y, n[1] + east[1] * x + north[1] * y, n[2] + east[2] * x + north[2] * y];
    for q in 0..90 {
        let way = 6.2832 * a.u();
        let r0 = 2.0 + 3.8 * det::pow(a.u(), 1.3);
        let m = 4 + (14.0 * a.u()).floor() as i32;
        let run = 0.05 + 0.5 * sq(a.u());
        let turn = 0.25 * a.n();
        let big = 0.014 + 0.026 * sq(a.u());
        let tm = r0 + run / 2.0;
        let mid = on(k.r * tm * det::cos(way) / r, k.r * tm * det::sin(way) / r);
        let most = k.r * (run / 2.0 + 0.134 + (r0 + run + 0.134) * (0.2 * turn.abs() + 0.081 / r0)) + 1.5 * d2 * big * (3.0 / r0).sqrt() + rad + 1.0;
        if off(scale(mid, r / len(mid)), c) > most { a.skip(5 * m as u32); continue; }
        for i in 0..m {
            let (fi, fm) = (i as f64, m as f64);
            let d = d2 * big * det::pow(1.0 - a.u() * 0.75, 1.2) * (3.0 / r0).sqrt();
            let t = r0 + run * fi / fm + 0.02 * a.n();
            let b = way + turn * 0.2 * fi / fm + 0.012 * a.n() / r0;
            if d < dmin { continue; }
            let p = on(k.r * t * det::cos(b) / r, k.r * t * det::sin(b) / r);
            out.push(Strewn { v: scale(p, r / len(p)), d, n1: k.n1 * 0.999, id: hash4(q, i, 6, k.id as i32), made: None });
        }
    }
    out
}

/// Running state at one point: height, and the younger craters covering it.
#[derive(Default)]
pub struct Ground { pub h: f64, pub cover: Vec<(f64, f64)> }
fn angle(k: &Crater, v: V3) -> f64 {
    let n = k.c;
    let rl = len(n);
    let e = { let e = det::hypot(n[0], n[1], 0.0); if e == 0.0 { 1.0 } else { e } };
    let ax = [-n[1] / e, n[0] / e, 0.0];
    let ny = [-n[2] * n[0] / (e * rl), -n[2] * n[1] / (e * rl), e / rl];
    det::atan2(dot(v, ny), dot(v, ax))
}
/// Adds one crater to a point at distance d. Craters come largest first.
pub fn stamp(k: &Crater, d: f64, along: V3, texel: f64, g: &mut Ground, base: f64) {
    let mut r = d / k.r;
    if r >= REACH { return; }
    let mut w = shown(k.r * 2.0, texel) * (1.0 - smooth(0.92, 1.08, k.n1 / base));
    for &(c, n) in &g.cover { if !(w > 0.0) { break; } if n < k.n1 { w *= 1.0 - c; } }
    if w <= 0.0 { return; }
    let (f, dp, hh, cx, id) = (k.left, k.depth, k.rim, k.complex, k.id as i32);
    let det_ = shown(k.r * 0.12, texel) * (1.0 - k.fill);
    let (big, basin) = (smooth(130.0, 230.0, k.size), smooth(300.0, 500.0, k.size));
    let worn = sat((1.0 - f) * 1.25);
    let (mut sa, mut ca) = (0.0, 0.0);
    if r < 1.7 || basin > 0.0 || k.fill > 0.0 || (det_ > 0.0 && r < 2.4) { (sa, ca) = det::turn(angle(k, along) / TAU_); }
    let n = |x: f64, y: f64, z: f64, s: i32| noise(x, y, z, id.wrapping_add(s));
    let (inner, outer) = (1.0 - smooth(1.15, 1.7, r), smooth(0.25, 0.7, r));
    if inner > 0.0 && outer > 0.0 {
        let mut bend = 0.03 * n(ca * 1.1, sa * 1.1, k.ph, 0) + 0.02 * n(ca * 2.6, sa * 2.6, k.ph, 1);
        if cx * det_ > 0.0 { bend += cx * det_ * (1.0 - 0.75 * big) * (0.05 * bite(n(ca * 5.0, sa * 5.0, k.ph, 2)) + 0.022 * bite(n(ca * 12.0, sa * 12.0, k.ph, 3))); }
        r /= 1.0 + bend * inner * outer;
    }
    let mut z;
    if worn == 1.0 { z = 0.0; }
    else if r < 1.0 {
        let floor = 0.6 * cx + 0.12 * big;
        let t = if r <= floor { 0.0 } else { (r - floor) / (1.0 - floor) };
        let mut wall = if cx > 0.0 { mix(t * t, 0.72 * t + 0.28 * t * t * t, cx) } else { t * t };
        if cx > 0.02 && t > 0.0 {
            let u = t + 0.1 * n(ca * 3.2, sa * 3.2, t * 1.6 + k.ph, 5) + 0.045 * n(ca * 9.0, sa * 9.0, t * 3.0 + k.ph, 6);
            let v = max(u, 0.0) * 4.0;
            let i = v.floor();
            let g = v - i;
            let step = (i + if g < 0.6 { -0.1 * g / 0.6 } else { -0.1 + 1.1 * smooth(0.6, 1.0, g) }) / 4.0;
            let there = sat(0.75 + 0.5 * n(ca * 2.5, sa * 2.5, i * 3.7 + k.ph, 7));
            wall = mix(wall, min(step, 1.0), cx * there * 0.85 * (1.0 - big) * det_ * smooth(0.0, 0.12, t) * smooth(1.0, 0.9, t));
        }
        z = hh - dp + dp * wall;
        if big > 0.0 && det_ > 0.0 && t > 0.0 { z += dp * 0.1 * big * det_ * smooth(0.0, 0.2, t) * smooth(1.02, 0.85, t) * (n(r * ca * 7.0, r * sa * 7.0, k.ph, 21) + 0.5 * n(r * ca * 17.0, r * sa * 17.0, k.ph, 22)); }
        if cx > 0.02 {
            let (x, y, on) = (r * ca, r * sa, cx * shown(k.r * 0.3, texel) * (1.0 - k.fill));
            let rough = 0.5 + 0.5 * n(x * 9.0, y * 9.0, k.ph, 8) * det_;
            let ring = det::exp(-sq((r - 0.5 - 0.05 * n(ca * 2.0, sa * 2.0, k.ph, 9)) / 0.075)) * sat(0.6 + 0.7 * n(ca * 6.0, sa * 6.0, k.ph, 10));
            let mut pk = 0.0;
            for q in 0..5 {
                let h = hash4(q, 1, 2, id);
                let b = |s: u32| ((h >> s) & 255) as f64;
                let (px, py, w2) = ((b(0) / 255.0 - 0.5) * 0.26, (b(8) / 255.0 - 0.5) * 0.26, 0.055 + 0.05 * b(16) / 255.0);
                let d = (sq(x - px) + sq(y - py)).sqrt() / w2;
                if d < 2.4 { pk = max(pk, det::pow(max(0.0, 1.0 - d / 2.4), 1.25) * if q != 0 { 0.45 + 0.4 * b(24) / 255.0 } else { 1.0 }); }
            }
            z += dp * on * (0.42 * (1.0 - big) * pk * (0.7 + 0.45 * rough) + 0.26 * big * ring * (0.6 + 0.6 * rough));
            let hum = smooth(0.18, 0.6, r + 0.25 * n(x * 2.2, y * 2.2, k.ph, 11)) * smooth(0.9, 0.7, r);
            if det_ > 0.0 { z += dp * det_ * cx * hum * (0.011 * n(x * 16.0, y * 16.0, k.ph, 12) + 0.007 * n(x * 37.0, y * 37.0, k.ph, 13)); }
        } else if det_ > 0.0 { z += dp * det_ * 0.02 * n(ca * 7.0, sa * 7.0, r * 1.5, 14) * smooth(0.2, 0.7, r) * smooth(1.0, 0.9, r); }
    } else {
        z = hh * (1.0 / (r * r * r) - 1.0 / 27.0) / (1.0 - 1.0 / 27.0);
        if det_ > 0.0 && r < 2.4 { let l = det::log2(r); z += hh * det_ * (1.0 - smooth(1.6, 2.4, r)) * smooth(1.0, 1.12, r) * (0.12 * n(ca * 9.0, sa * 9.0, l * 5.0 + k.ph, 15) + 0.08 * n(ca * 21.0, sa * 21.0, l * 7.0, 16)) / r; }
        if basin > 0.0 { z += basin * hh * 0.55 * det::exp(-sq((r - 1.42 - 0.05 * n(ca * 2.0, sa * 2.0, k.ph, 17)) / 0.07)) * sat(0.6 + 0.5 * n(ca * 5.0, sa * 5.0, k.ph, 18)); }
    }
    if k.fill > 0.0 && worn < 1.0 {
        let (level, q) = (hh - dp * (1.0 - k.fill), 0.06 * dp);
        z = 0.5 * (z + level + (sq(z - level) + q * q).sqrt()) - 0.5 * q;
        if z > 0.0 { z *= 1.0 - k.fill * sat(0.8 + 0.6 * n(ca * 2.2, sa * 2.2, k.ph, 23) + 0.35 * n(ca * 6.0, sa * 6.0, k.ph, 24)); }
    }
    let s = sq(r / 0.8);
    let old = -(1.0 - s) * det::exp(-s) * dp * (1.0 - 0.35 * k.complex);
    g.h += w * f * (z * (1.0 - worn) + old * worn);
    if r < 1.6 { g.cover.push(((1.0 - smooth(1.0, 1.6, r)) * w, k.n1)); }
}
const TAU_: f64 = det::TAU;
