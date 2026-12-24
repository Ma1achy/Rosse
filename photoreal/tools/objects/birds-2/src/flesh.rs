//! A bird handed to the shared body builder (`tools/objects/body`): this file writes its record, in the posture asked for, and
//! gives back the builder's flesh as a distance. Bones have their measured lengths; the trunk's girths are read off our outline
//! drawing; breast, thigh and shank muscles are the builder's own, tied to those bones. Head and tail blade stay ours: the builder
//! has one kind of horn and lid for all animals, and a bird's face needs its own.
use std::fmt::Write;
use crate::{bird::*, body::{Body, Frame, Shape, Tag}, m::*};
use body as shared;

#[derive(Clone)]
pub struct Flesh { pub field: std::sync::Arc<shared::flesh::Field>, pub text: String, pub bones: Vec<(String, V, V)> }
impl std::fmt::Debug for Flesh { fn fmt(&self, f: &mut std::fmt::Formatter) -> std::fmt::Result { write!(f, "flesh of {} tubes", self.field.tubes.len()) } }
impl Flesh { #[inline] pub fn at(&self, p: V) -> f32 { self.field.at(shared::m::V(p.0, p.1, p.2)) } }

fn way(d: V) -> (f32, f32) { let l = d.len().max(1e-9); (d.2.atan2(d.0).to_degrees(), (d.1 / l).clamp(-1.0, 1.0).asin().to_degrees()) }
/// The record of this bird, in this posture.
pub fn record(r: &Record, q: &Posture, b: &Body) -> String {
    let t: Frame = b.trunk; let L = r.L; let mut s = String::new(); let cell = L * 0.012;
    let w = &mut s;
    writeln!(w, "# {}, written by birds-2/src/flesh.rs", r.name).unwrap(); writeln!(w, "body {} cell={:.5}", r.name.replace(' ', "-"), cell).unwrap();
    let (a, e) = (t.out(V(0.0, 0.0, 0.0)), t.out(V(1.0, 0.0, 0.0) * L)); let (dir, _) = way(e - a);
    writeln!(w, "bone trunk - from={:.5},{:.5},{:.5} len={:.5} dir={:.2}", a.0, a.1, a.2, L, dir).unwrap();
    // the neck's own number of bones, each a step along its curve
    let n = r.necks; let m = b.neck.len() - 1; let at = |i: usize| { let x = i as f32 / n as f32 * m as f32; let k = (x as usize).min(m - 1); mix(b.neck[k].0, b.neck[k + 1].0, x - k as f32) };
    let first = t.local(at(0)); for i in 0..n { let d = at(i + 1) - at(i); let (p, sp) = way(d); let up = if i == 0 { format!("trunk from={:.5},{:.5},{:.5}", first.0 / L, first.2, first.1) } else { format!("neck{}", i) }; writeln!(w, "bone neck{} {} len={:.6} dir={:.2} splay={:.2} range=-45,45,-35,35,-30,30", i + 1, up, d.len(), p, sp).unwrap(); }
    // legs: hip, knee, ankle, foot, each side as it stands
    if q.feet { for (i, sd) in [1.0f32, -1.0].iter().enumerate() { let c = if i == 0 { "L" } else { "R" }; let hip = r.thigh.0; let g = |p: V| t.out(V(p.0, p.1 * sd, p.2) * L); let (h, k, an, ft) = (g(r.thigh.0), g(r.thigh.1), q.legs[i].0, q.legs[i].1); let z = r.thigh.2;
        for (name, up, d, rr) in [("femur", format!("trunk from={:.5},{:.5},{:.5}", hip.0, hip.2 * L, hip.1 * sd * L), k - h, format!("{:.5},{:.5},{:.5}", z[0] * 0.30, z[0] * 0.22, z[1] * 0.45)), ("tibia", format!("femur{c}"), an - k, format!("{:.5},{:.5},{:.5}", z[1] * 0.45, z[1] * 0.28, z[2] * 0.9)), ("shank", format!("tibia{c}"), ft - an, String::new())] { let (p, sp) = way(d); let bulk = if rr.is_empty() { String::new() } else { format!(" r={rr}") }; writeln!(w, "bone {name}{c} {up} len={:.6} dir={:.2} splay={:.2}{bulk} range=-90,90,-40,40,-40,40", d.len(), p, sp).unwrap(); } } }
    // the arm: bones only, its feathers and girth belong to the wing
    for (i, sd) in [1.0f32, -1.0].iter().enumerate() { let c = if i == 0 { "L" } else { "R" }; let g = |p: V| t.out(V(p.0, p.1 * sd, p.2) * L); let v = q.wing[i].bone; let p = [g(v[0]), g(v[1]), g(v[2]), g(v[3])]; for (k, name) in ["humerus", "ulna", "hand"].iter().enumerate() { let (dg, sp) = way(p[k + 1] - p[k]); let up = if k == 0 { format!("trunk from={:.5},{:.5},{:.5}", v[0].0, v[0].2 * L, v[0].1 * sd * L) } else { format!("{}{c}", ["humerus", "ulna"][k - 1]) }; writeln!(w, "bone {name}{c} {up} len={:.6} dir={:.2} splay={:.2}", (p[k + 1] - p[k]).len(), dg, sp).unwrap(); } }
    // girths of the trunk, read off the outline drawing
    let k = 0.6 * r.melt[0]; let inside = |x: f32, y: f32, z: f32| { let p = t.out(V(x, y, z) * L); let mut e = 0.0; for v in &b.vols { if v.tag == Tag::Trunk && matches!(v.shape, Shape::Egg { .. }) { e += (-v.dist(p) / k).min(40.0).exp(); } } e > 1.0 };
    let mut rows = vec![]; for i in 0..=13 { let x = 0.03 + if r.necks > 16 { 0.83 } else { 0.945 } * i as f32 / 13.0; if !inside(x, 0.0, 0.0) { continue; } let run = |s: f32| { let mut z = 0.0; while z < 0.6 && inside(x, 0.0, s * (z + 0.004)) { z += 0.004; } z * s }; let (lo, hi) = (run(-1.0), run(1.0)); let c = 0.5 * (lo + hi); let mut y = 0.0; while y < 0.6 && inside(x, y + 0.004, c) { y += 0.004; } rows.push((x, c, 0.5 * (hi - lo), y)); }
    let deep = rows.iter().find(|r| r.0 > 0.82).map(|r| r.1 - r.2).unwrap_or(-0.2); writeln!(w, "bone keel trunk from=.80,{:.5},0 len={:.5} dir={:.2}", 0.50 * deep * L, 0.50 * L, dir + 180.0).unwrap(); writeln!(w, "loft bulk k={:.5}", r.melt[0]).unwrap();
    for (x, c, h, y) in &rows { writeln!(w, "  trunk {:.3} {:.5} {:.5} {:.5} f={:.5}", x, h * L, h * L, y * L, c * L).unwrap(); }
    writeln!(w, "loft neckflesh k={:.5}", r.melt[1] * 1.6).unwrap(); let k = r.neck.len() - 1; for i in 0..n { let x = (i as f32 + 0.5) / n as f32 * k as f32; let j = (x as usize).min(k - 1); let g = r.neck[j] + (r.neck[j + 1] - r.neck[j]) * (x - j as f32); writeln!(w, "  neck{} .5 {:.5} {:.5} {:.5}", i + 1, g * 1.02, g * 1.10, g * 1.05).unwrap(); }
    for sd in [1.0f32, -1.0] { let c = if sd > 0.0 { "L" } else { "R" }; let y = |v: f32| v * sd * L;
        writeln!(w, "muscle breast{c} keel .05 0 {:.5} : keel .40 {:.5} {:.5} : trunk .80 {:.5} {:.5} : humerus{c} .20 0 0 w={:.5},{:.5},{:.5} t={:.5} tend=0,.2 belly=.4 k={:.5}", y(0.02), 0.03 * L, y(0.09), -0.02 * L, y(0.14), 0.09 * L, 0.13 * L, 0.05 * L, 0.014 * L, r.melt[0] * 2.2).unwrap();
        if q.feet { let z = r.thigh.2; writeln!(w, "muscle thigh{c} trunk .20 {:.5} {:.5} : femur{c} .55 0 0 : tibia{c} .12 0 0 w={:.5},{:.5},{:.5} t={:.5} k={:.5}", 0.0, y(0.08), z[0] * 1.1, z[0] * 1.2, z[1] * 0.9, z[0] * 0.9, r.melt[0] * 0.8).unwrap(); writeln!(w, "muscle drum{c} femur{c} .92 0 0 : tibia{c} .32 0 0 : tibia{c} .88 0 0 w={:.5},{:.5},{:.5} t={:.5} tend=0,.3 k={:.5}", z[1] * 1.0, z[1] * 1.15, z[2] * 0.8, z[1] * 1.05, r.melt[0] * 0.5).unwrap(); } }
    s }
pub fn grow(r: &Record, q: &Posture, b: &Body) -> Flesh { let text = record(r, q, b); let s = shared::Body::grow(&text, &|n| panic!("no other record is used: {n}"), shared::Who::default()); let fr = s.bones.rest(); let bones = s.bones.b.iter().zip(&fr).map(|(b, f)| { let e = f.at(b.len, 0.0, 0.0); (b.name.clone(), V(f.p.0, f.p.1, f.p.2), V(e.0, e.1, e.2)) }).collect(); Flesh { field: std::sync::Arc::new(s.field(&fr, &[])), text, bones } }
