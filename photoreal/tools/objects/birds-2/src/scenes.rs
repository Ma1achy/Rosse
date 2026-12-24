//! Pictures with a place, an hour and one subject. Light, lens and exposure are chosen, never painted.
use crate::{bird, kinds, m::*, mesh::*, place::*, sky::Sky, trace::*};
pub fn sun(az: f32, el: f32) -> V { let (a, e) = (az.to_radians(), el.to_radians()); V(a.cos() * e.cos(), a.sin() * e.cos(), e.sin()) }
/// One drop, drawn out along the way it moves.
fn drop_(m: &mut Mesh, p: V, r: f32, v: V) { let l = v.len(); let z = if l < 1e-3 { V(0.0, 0.0, 1.0) } else { v * (1.0 / l) }; let (x, y) = basis(z); let long = r * (1.0 + 0.8 * l.min(2.5)); let (nu, nv) = if r > 0.0007 { (11, 14) } else { (6, 7) }; m.grid(nu, nv, true, Kind::Drop, &|u, w| { let (t, a) = (u * 3.14159, w * 6.2831853); p + (x * a.cos() + y * a.sin()) * (r * t.sin()) + z * (long * t.cos()) }); }
pub struct Say { pub w: usize, pub h: usize, pub spp: usize, pub seed: u64, pub coarse: f32, pub plain: bool }
/// A heron hunting at the edge of a reed bed, a few minutes after sunrise; mist on the water; the sun behind the reeds.
pub fn heron<'a>(k: &'a dyn bird::Species, s: &Say, off: &'a str) -> (World<'a>, Lens) {
    let r = k.record(); let mut q = k.posture("hunt"); q.mood.coarse = s.coarse; let deep = 0.11; q.at.2 -= deep; for l in &mut q.legs { l.0 .2 -= deep; l.1 .2 -= deep; }
    let b = bird::build(k, &r, &q, 0); let mut w = World::new(Sky::new(sun(4.0, 7.0), V(1.0, 0.98, 0.93) * 10.0, 1.0, 0.16, 0.0)); w.off = off; w.add(b, k);
    let mut rng = Rng::new(s.seed, 0xBED); let mut m = Mesh::default();
    // camera looks along -y from +y side: the bird faces +x, the picture's left
    let bed = |x: f32, y: f32| { // reeds stand behind and to the right, thinning into the open water at the left
        let edge = 1.9 + 1.1 * noise(V(x * 0.55, 3.0, 1.0)) + 1.6 * smooth(0.2, 2.2, x); smooth(0.0, 0.8, -y - edge) };
    if !s.plain { for _ in 0..4600 { let (x, y) = (-6.5 + 13.0 * rng.u(), -1.2 - 9.5 * rng.u()); if rng.u() > bed(x, y) * (0.35 + 0.65 * smooth(-0.2, 0.3, noise(V(x * 1.6, y * 1.6, 4.0)))) { continue; } reed(&mut m, V(x, y, -0.35), 1.7 + 0.8 * rng.u(), &mut rng, y > -4.0); }
        // a few stems of last year, broken and near, out of focus: the dark near frame
        for i in 0..34 { let x = -1.35 - 0.5 * rng.u() + 0.02 * i as f32 * 0.3; let y = 2.6 + 1.3 * rng.u(); reed(&mut m, V(x, y, -0.3), 1.1 + 0.9 * rng.u(), &mut rng, true); }
        for _ in 0..26 { let (x, y) = (0.9 + 1.6 * rng.u(), -1.4 - 0.8 * rng.u()); blade(&mut m, V(x, y, -0.2), V(rng.u() - 0.5, rng.u() - 0.5, 0.0) * 1.2, 0.35 + 0.3 * rng.u(), 0.012, 1.6, Kind::Dry, 1500 + (x * 999.0) as u16, 9); }
        // the far bank: willows as one ragged line, 90 m off
        let from = m.who.len(); m.grid(400, 14, false, Kind::Leaf, &|u, v| { let x = (u - 0.5) * 260.0; let top = 6.0 + 5.0 * fbm(V(x * 0.05, 7.0, 1.0), 4) + 2.6 * noise(V(x * 0.35, 2.0, 3.0)) + 0.9 * noise(V(x * 1.7, 2.0, 9.0)); V(x, -90.0 - 3.0 * noise(V(x * 0.3, v * 5.0, 0.0)), -0.5 + v * top.max(1.0)) }); m.mark(from, 1200); }
    w.mesh.join(m);
    w.water = Some(Water { z: 0.0, murk: 3.5, rough: 0.05, seed: 2.0, rings: vec![(V(0.02, 0.04, 0.0), 0.34, 0.0010, 0.075), (V(-0.09, -0.04, 0.0), 0.22, 0.0008, 0.060)] });
    if !off.contains("mist") { w.mist = Some(Mist { thick: 0.016, high: 0.6, g: 0.72, base: 0.0 }); }
    w.back = None; w.done();
    let eye = V(0.75, 7.6, 0.62); let look = V(0.12, 0.0, 0.40); let fov = 11.0; let head = w.eyes[0][0].c;
    let l = Lens { eye, look, fov, open: 0.030, focus: (head - eye).dot((look - eye).unit()), w: s.w, h: s.h, spp: s.spp, seed: s.seed }; (w, l) }
/// A kingfisher a tenth of a second after it broke the surface, against a bank in shade.
pub fn kingfisher<'a>(k: &'a dyn bird::Species, s: &Say, off: &'a str) -> (World<'a>, Lens) {
    let r = k.record(); let mut q = k.posture("rise"); q.mood.coarse = s.coarse; q.at.2 += 0.030;
    let b = bird::build(k, &r, &q, 0); let root = b.body.trunk.o; let head = b.eyes[0].c; let mut w = World::new(Sky::new(sun(98.0, 27.0), V(1.0, 0.98, 0.93) * 10.0, 1.0, 0.10, 0.0)); w.off = off;
    let tips: Vec<V> = [1.0f32, -1.0].iter().map(|sd| b.body.trunk.out(V(q.wing[0].bone[3].0, q.wing[0].bone[3].1 * sd, q.wing[0].bone[3].2) * r.L)).collect(); w.add(b, k);
    let mut rng = Rng::new(s.seed, 0x5943); let mut m = Mesh::default(); let hole = V(root.0 - 0.035, 0.0, 0.0);
    if !s.plain { // drops leave the hole in a crown, stream from the tail, and are flung from the wing tips; each flies by its own speed and time
        let g = 9.81; let mut put = |p0: V, v0: V, t: f32, r0: f32| { let p = p0 + v0 * t - V(0.0, 0.0, 0.5 * g * t * t); if p.2 > r0 * 0.5 { drop_(&mut m, p, r0, v0 - V(0.0, 0.0, g * t)); } };
        let size = |r: &mut Rng, big: f32| 0.00010 + 0.00026 * r.u() + big * r.u().powi(16);
        // the crown: threads thrown out of the hole, each breaking into a row of drops
        for _ in 0..110 { let a = rng.u() * 6.2831853; let (up, out) = (0.55 + 1.05 * rng.u().powf(1.5), 0.18 + 0.42 * rng.u()); let n = 6 + (rng.u() * 26.0) as usize; for i in 0..n { let u = i as f32 / n as f32; let k = 0.55 + 0.5 * u; let j = |r: &mut Rng| (r.u() - 0.5) * 0.10; let v = V(a.cos() * out + 0.22, a.sin() * out, up) * k + V(j(&mut rng), j(&mut rng), j(&mut rng)); let r0 = size(&mut rng, 0.0016); put(hole + V(a.cos(), a.sin(), 0.0) * 0.013, v, 0.105, r0); } }
        // the column pulled up behind the tail, thinning upward
        for _ in 0..1500 { let u = rng.u().powf(0.7); let c = mix(root - V(0.035, 0.0, 0.015), hole, u) + V(0.006 * (9.0 * u).sin(), 0.005 * (7.0 * u + 1.0).sin(), 0.0); if noise(V(u * 14.0, 1.0, 2.0)) < -0.15 * u - 0.05 && u < 0.75 { continue; } let w = 0.0035 + 0.016 * u * u; let p = c + V(rng.u() + rng.u() - 1.0, rng.u() + rng.u() - 1.0, rng.u() - 0.5) * w; let r0 = size(&mut rng, 0.0013); put(p, V(0.2, 0.0, 1.0 * (1.0 - u)), 0.0, r0); }
        // flung from the wing tips along the arc they came by
        for t in &tips { for _ in 0..700 { let u = rng.u(); let s = t.1.signum(); let p = *t + V(-0.030 * u, s * (0.045 * (2.4 * u).sin()), -0.105 * u) + V(rng.u() - 0.5, rng.u() - 0.5, rng.u() - 0.5) * (0.006 + 0.022 * u); let r0 = size(&mut rng, 0.0008); put(p, V(0.1, s * 0.6, -0.5), 0.0, r0); } }
    }
    w.mesh.join(m);
    w.water = Some(Water { z: 0.0, murk: 3.0, rough: 0.10, seed: 5.0, rings: vec![(hole, 0.085, 0.0075, 0.045), (hole, 0.05, 0.0050, 0.026)] });
    // the far bank stands in its own shade: dark, green-brown, with a paler gap
    w.back = Some(|d: V| { let k = fbm(V(d.0 * 9.0, d.1 * 9.0, d.2 * 13.0), 4); let leaf = smooth(0.30, 0.48, noise(V(d.0 * 60.0, d.1 * 60.0, d.2 * 60.0))) * smooth(0.05, 0.40, fbm(V(d.0 * 6.0 + 3.0, d.1 * 6.0, d.2 * 9.0), 3)); V(0.006, 0.0085, 0.0050) * (1.0 + 1.5 * k) + V(0.16, 0.19, 0.045) * leaf });
    w.done(); let look = mix(root, head, 0.55) + V(-0.012, 0.0, -0.014); let eye = look + V(0.62, 1.32, 0.10); let l = Lens { eye, look, fov: 15.0, open: 0.010, focus: (head - eye).dot((look - eye).unit()), w: s.w, h: s.h, spp: s.spp, seed: s.seed }; (w, l) }
pub fn find<'a>(n: &str, k: &'a dyn bird::Species, s: &Say, off: &'a str) -> (World<'a>, Lens) { match n { "heron" => heron(k, s, off), "kingfisher" => kingfisher(k, s, off), x => panic!("no scene {x}") } }
pub fn kind(n: &str) -> Box<dyn bird::Species> { kinds::find(n) }
