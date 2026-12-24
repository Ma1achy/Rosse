//! probe.ts: millions of heights and slopes, and one sum of all their bits.
use crate::footing::Footing;
use crate::maker::on_face;
use crate::noise::*;

/// Kinds of places, and how many reads of each.
pub const KINDS: [(&str, usize); 6] = [("scattered", 150_000), ("poles", 100_000), ("edges", 100_000), ("steep", 100_000), ("crowd", 400_000), ("climb", 9_600)];
fn chance(n: i32, k: i32, kind: i32) -> f64 { hash4(n, k, kind, 0x5eed) as f64 / 4294967296.0 }
const WALKS: usize = 24;

fn place(across: f64, kind: usize, steep: &[[i32; 3]], n: i32) -> V3 {
    let half = across / 2.0;
    let k = kind as i32;
    let c = |i: i32| chance(n, i, k);
    let spot = |s: i32, i: i32| chance(s, i, k + 100);
    let on = |face: i32, x: f64, y: f64| on_face(face, x / half - 1.0, y / half - 1.0);
    match kind {
        0 | 5 => { let s = n % 250; let edge = |i: i32| (spot(s, i) * across / 8.0).floor() * 8.0; on((spot(s, 0) * 6.0).floor() as i32, edge(1) + 8.0 * c(1), edge(2) + 8.0 * c(2)) }
        1 => { let s = n % 26; let t = if s < 13 { s } else { s + 1 }; let j = |i: i32| if n < 26 { 0.0 } else { (c(i) - 0.5) * 12.0 / half }; [(t % 3 - 1) as f64 + j(1), (t / 3 % 3 - 1) as f64 + j(2), (t / 9 - 1) as f64 + j(3)] }
        2 => {
            let s = n % 60;
            let edge = |i: i32| (spot(s, i) * across / 64.0).floor() * 64.0;
            let x = if s % 3 == 0 { 0.0 } else { edge(1) };
            let y = if s % 3 == 1 { across } else { edge(2) };
            let near = match n / 60 % 4 { 0 => 0.0, _ => (c(1) - 0.5) * 0.02 };
            let along = (c(2) - 0.5) * 4.0;
            let (p, q) = if n / 240 % 2 == 0 { (near, along) } else { (along, near) };
            on((spot(s, 0) * 6.0).floor() as i32, x + p, y + q)
        }
        3 => { let [face, a, b] = steep[n as usize % steep.len()]; on(face, a as f64 * 8.0 + 8.0 * c(1), b as f64 * 8.0 + 8.0 * c(2)) }
        _ => { let edge = |i: i32| (spot(0, i) * across / 8.0 * 0.9).floor() * 8.0; on((spot(0, 0) * 6.0).floor() as i32, edge(1) + 112.0 * c(1), edge(2) + 112.0 * c(2)) }
    }
}
/// The sum for one kind. The places are read in steps of `stride` through their list, and summed in the list's order: any stride gives the same.
pub fn probe(f: &mut Footing, kind: usize, steep: &[[i32; 3]], stride: usize) -> u64 {
    let (count, across, r) = (KINDS[kind].1, f.across as f64, f.maker.w.radius);
    let mut out = vec![[0.0; 4]; count];
    if kind == 5 {
        let steps = count / WALKS;
        for m in 0..WALKS {
            let w = (m as u64 * stride as u64 % WALKS as u64) as usize;
            let mut d = unit(place(across, 5, steep, w as i32));
            for s in 0..steps {
                let (h, e) = f.at(d);
                out[w * steps + s] = [h, e[0], e[1], e[2]];
                let l = len(e);
                if l > 0.0 { d = unit(add(d, scale(e, 1.0 / (l * r)))); }
            }
        }
    } else {
        for m in 0..count { let n = (m as u64 * stride as u64 % count as u64) as usize; let (h, e) = f.at(place(across, kind, steep, n as i32)); out[n] = [h, e[0], e[1], e[2]]; }
    }
    let (mut a, mut b) = (0x811c9dc5u32, 0x2545f491u32);
    for x in out.iter().flatten() {
        let v = x.to_bits();
        a = (a ^ v as u32).wrapping_mul(0x01000193).wrapping_add((v >> 32) as u32);
        b = (b ^ a).wrapping_mul(0x85ebca6b); b ^= b >> 15;
    }
    (a as u64) << 32 | b as u64
}

/// One world of cases.txt with its steepest blocks and the sums it must give.
pub struct Case { pub name: String, pub land: crate::Land, pub radius: f64, pub steep: Vec<[i32; 3]>, pub sums: Vec<String> }
pub fn cases() -> Vec<Case> {
    let mut out: Vec<Case> = vec![];
    for line in include_str!("../cases.txt").lines() {
        let t: Vec<&str> = line.split_whitespace().collect();
        match t.first() {
            Some(&"world") => out.push(Case { name: t[1].into(), land: crate::Land { seed: t[2].parse().unwrap(), gravity: t[3].parse().unwrap(), oldest_gyr: t[4].parse().unwrap() }, radius: t[5].parse().unwrap(), steep: vec![], sums: vec![] }),
            Some(&"steep") => for k in t[1..].chunks(3) { out.last_mut().unwrap().steep.push([k[0].parse().unwrap(), k[1].parse().unwrap(), k[2].parse().unwrap()]); },
            Some(&"sums") => out.last_mut().unwrap().sums = t[1..].iter().map(|s| s.to_string()).collect(),
            _ => {}
        }
    }
    out
}
