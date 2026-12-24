//! Twelve small places, each a function of its seed and the clock.
use crate::{base::*, scene::*};

pub const NAMES: [&str; 12] = ["galaxy", "three", "nebula", "echo", "lightning", "dusk", "wood", "cave", "town", "harbour", "rings", "deep"];
/// The clock's time each is scored at.
pub fn still(name: &str) -> f32 { match name { "echo" => 9., "lightning" => 0., _ => 2. } }

fn ell(p: V, c: V, r: V) -> f32 { let q = (p - c) * V(1. / r.0, 1. / r.1, 1. / r.2); (q.len() - 1.) * r.0.min(r.1).min(r.2) }
fn cube(p: V, c: V, r: V) -> f32 { let q = (p - c).map(f32::abs) - r; q.map(|x| x.max(0.)).len() + q.max().min(0.) }
fn rod(p: V, a: V, b: V, r: f32) -> f32 { let (q, s) = (p - a, b - a); let t = (q.dot(s) / s.dot(s)).clamp(0., 1.); (q - s * t).len() - r }
fn grey(x: f32) -> C { V(x, x, x) }
fn matt(alb: C) -> Mat { Mat { alb, glow: V::O, mirror: 0. } }
const WARM: C = V(1., 0.55, 0.22);

/// Dust, old stars, young stars of a galaxy in its own frame; length 1 is its scale length's third.
fn disc(q: V, pitch: f32, seed: u64) -> [f32; 3] {
    let r = (q.0 * q.0 + q.1 * q.1).sqrt().max(0.05);
    let a = q.1.atan2(q.0);
    let ph = 2. * (a - r.ln() / pitch.tan()); // two arms
    let wob = 1.2 * (fbm(q * 0.6, 3, seed) - 0.5);
    let arm = |shift: f32, sharp: f32| (((ph + shift + wob).cos() - 1.) * sharp).exp();
    let n = fbm(V(q.0 * 1.5, q.1 * 1.5, q.2 * 3.), 4, seed + 7);
    let edge = 1. - smooth(9.5, 12., r);
    let hole = 1. - (-(r / 1.4).powi(2)).exp();
    // Thin lanes on the inner side of the arms, feathers across.
    let lane = arm(0.55, 14.) + 0.35 * arm(0.0, 3.) * smooth(0.55, 0.75, n) * 2.;
    let dust = edge * hole * (-r / 6.).exp() * (0.45 + 11. * lane) * (0.25 + 2.6 * n * n) * (-(q.2 / 0.13).abs()).exp();
    let old = (-r / 3.4).exp() * (-(q.2 / 0.45).abs()).exp() * 0.28 * edge + 2.2 * (-((q.0 * q.0 + q.1 * q.1 + q.2 * q.2 * 1.6).sqrt() / 0.55)).exp();
    let knot = smooth(0.52, 0.8, fbm(q * 2.2, 3, seed + 21));
    let young = edge * hole * (-r / 4.5).exp() * arm(0.0, 5.) * (0.15 + 3.5 * knot) * (-(q.2 / 0.12).abs()).exp();
    [if dust > 2e-3 { dust } else { 0. }, if old > 1e-3 { old } else { 0. }, if young > 1e-3 { young } else { 0. }]
}
const OLD: C = V(1.0, 0.72, 0.42);
const YOUNG: C = V(0.45, 0.68, 1.1);

fn night(_: V) -> C { V::O }
fn still_lights(_: &mut Vec<Light>, _: f32) {}

pub fn build(name: &str) -> Scene {
    match name {
        "galaxy" => {
            let f = Frame { c: V::O, ax: [V(1., 0., 0.), V(0., 1., 0.), V(0., 0., 1.)], half: V(12., 12., 1.5), pitch: 0.28, thin: 0.13 };
            let d = move |p: V| disc(p, 0.28, 5);
            let mut s = Scene::assemble("galaxy", V(-12., -12., -1.5), V(24., 24., 3.), [289, 289, 49], V(1.7, 2.3, 3.0), V(0.62, 0.6, 0.55), 0.42, move |p| d(p)[0])
                .glowing([OLD, YOUNG], move |p| { let q = d(p); [q[1], q[2]] });
            s.discs = vec![f];
            s.cam = Cam { eye: V(3., -21., 11.5), at: V(0.2, -0.3, -0.3), fov: 46. };
            s.exposure = 1.3;
            s
        }
        "three" => {
            let ax = |n: V, spin: f32| { let n = n.unit(); let (u, v) = n.frame(); [u * spin.cos() + v * spin.sin(), v * spin.cos() - u * spin.sin(), n] };
            let fr = vec![
                Frame { c: V(-3.5, -1., 0.5), ax: ax(V(0.35, -0.55, 0.75), 0.3), half: V(12., 12., 1.5) * 0.62, pitch: 0.28, thin: 0.13 * 0.62 },
                Frame { c: V(6.4, 3.2, 1.8), ax: ax(V(-0.8, -0.35, 0.35), 1.1), half: V(12., 12., 1.5) * 0.42, pitch: 0.33, thin: 0.13 * 0.42 },
                Frame { c: V(3.6, -4.6, -3.4), ax: ax(V(0.1, 0.25, 0.95), 2.), half: V(12., 12., 1.5) * 0.33, pitch: 0.24, thin: 0.13 * 0.33 }];
            let g = fr.clone();
            let d = move |p: V| { let mut t = [0f32; 3]; for (i, f) in g.iter().enumerate() { let s = f.half.0 / 12.; let q = f.into(p) / s; if q.2.abs() < 1.6 && q.0.abs() < 12. && q.1.abs() < 12. { let e = disc(q, f.pitch, 40 + i as u64); t[0] += e[0] / s; t[1] += e[1] / s * 0.8; t[2] += e[2] / s * 0.8; } } t };
            let e = d.clone();
            let mut s = Scene::assemble("three", V(-12., -9., -7.), V(24., 18., 14.), [257, 193, 151], V(1.7, 2.3, 3.0), V(0.62, 0.6, 0.55), 0.42, move |p| d(p)[0])
                .glowing([OLD, YOUNG], move |p| { let q = e(p); [q[1], q[2]] });
            s.discs = fr;
            s.cam = Cam { eye: V(1., -27., 6.), at: V(0.6, 0., -0.4), fov: 42. };
            s.exposure = 1.3;
            s
        }
        "nebula" => {
            let mut s = Scene::assemble("nebula", V(-6., -6., -4.), V(12., 12., 8.), [193, 193, 129], V(0.85, 1.05, 1.35), V(0.62, 0.62, 0.6), 0.5, |p| {
                let c = V(0.6, 0.2, 0.5);
                let r = (p - c).len();
                let n = fbm(p * 0.55 + V(3., 1., 0.), 6, 11);
                let wall = smooth(1.3, 2.6, r + 2.6 * (n - 0.5)); // blown hollow
                let env = 1. - smooth(2.6, 4.6, p.len() + 2. * (fbm(p * 0.4, 3, 77) - 0.5));
                // A pillar that stands in the light.
                let axis = V(-2.6, 1.0, -2.8);
                let pil = 1. - smooth(0.28, 0.62, rod(p, axis, V(-0.5, 0.1, -0.35), 0.) + 0.5 * (fbm(p * 1.7, 4, 5) - 0.5));
                let open = smooth(0.2, 2.4, rod(p, c, V(-1., -9., 1.), 0.) - 0.55 * (c.1 - p.1).max(0.) + 2.4 * (n - 0.5)); // blown out toward us
                let v = env * wall * (0.04 + 0.96 * open) * smooth(0.40, 0.64, n) * 2.2 + 5. * pil * env;
                if v > 1e-3 { v } else { 0. }
            });
            s.lights = vec![Light::new(1, V(0.6, 0.2, 0.5), 0.06, V(0.75, 0.9, 1.25) * 9., true), Light::new(2, V(-0.9, -1.9, 1.2), 0.05, V(1.2, 0.75, 0.4) * 1.6, true)];
            for i in 0..60u64 { let u = |k| h3(i as i32, k, 1, 9) * 2. - 1.; s.lights.push(Light::new(10 + i as u32, V(u(0) * 4.5, u(1) * 4.5, u(2) * 3.), 0.03, V(1., 0.8, 0.6) * (0.02 + 0.08 * h3(i as i32, 4, 0, 9).powi(4)), false)) }
            s.sky = |_| V(0.004, 0.0045, 0.006);
            s.cam = Cam { eye: V(-1.5, -14.5, 1.6), at: V(-0.2, 0., 0.05), fov: 42. };
            s.exposure = 5.;
            s
        }
        "echo" => {
            let mut s = Scene::assemble("echo", V(-10., -10., -8.), V(20., 20., 16.), [193, 193, 161], V(0.35, 0.45, 0.6), V(0.62, 0.62, 0.6), 0.55, |p| {
                // Sheets and threads of dust at many depths.
                let w = V(fbm(p * 0.25, 3, 3), fbm(p * 0.25, 3, 4), fbm(p * 0.25, 3, 6)) * 5.;
                let a = fbm((p + w) * 0.5, 5, 21);
                let ridge = (1. - (a - 0.5).abs() * 14.).max(0.);
                let v = 2.2 * ridge * ridge * smooth(0.40, 0.62, fbm(p * 0.22 + V(9., 0., 2.), 3, 8)) * (1. - smooth(8.5, 10., p.len()));
                if v > 2e-3 { v } else { 0. }
            });
            s.lights = vec![Light { curve: Curve::Pulse { at: 0., width: 0.9 }, ..Light::new(1, V(0.5, 1.5, 0.2), 0.12, V(1.05, 1., 0.95) * 2500., true) }];
            s.anim = |l, t| l[0].curve = Curve::Pulse { at: t + 26., width: 0.9 };
            s.c = 1.;
            s.sky = |_| V(0.0008, 0.0009, 0.0012);
            s.cam = Cam { eye: V(0., -26., 3.), at: V(0., 0., 0.), fov: 42. };
            s.exposure = 3.;
            s
        }
        "lightning" => {
            let mut s = Scene::assemble("lightning", V(-4., -4., 0.), V(8., 8., 7.), [161, 161, 141], grey(5.5), V(0.9995, 0.9993, 0.999), 0.8, |p| {
                let n = fbm(p * 0.75, 5, 31) - 0.5;
                let b = |c: V, r: V| ell(p, c, r);
                let d = b(V(0., 0., 2.4), V(2.0, 1.9, 1.7)).min(b(V(0.3, 0.2, 4.2), V(1.5, 1.4, 1.5))).min(b(V(0.5, 0.1, 5.6), V(2.6, 2.4, 0.5))).min(b(V(-1.6, -0.8, 1.9), V(1.1, 1., 1.))).min(b(V(1.9, -0.3, 1.8), V(1., 1.1, 0.9)));
                let v = smooth(0.12, -0.25, d + 1.9 * n);
                if p.2 < 0.95 { 0. } else { v * smooth(0.95, 1.2, p.2) * (0.6 + 0.8 * (n + 0.5)) }
            }).solid([129, 129, 113], |p| p.2 - 0.12 - 0.5 * fbm(V(p.0 * 0.5, p.1 * 0.5, 0.), 4, 2), |_, _| matt(V(0.10, 0.11, 0.09)));
            let pts = [V(-0.5, -0.5, 3.6), V(-0.2, -0.7, 3.15), V(-0.45, -0.9, 2.7), V(-0.1, -0.85, 2.25), V(-0.35, -1.05, 1.8), V(-0.2, -1.2, 1.3)];
            s.lights = pts.iter().enumerate().map(|(i, &p)| Light { grp: 1, ..Light::new(i as u32, p, 0.15, V(0.85, 0.92, 1.25) * 2., true) }).collect();
            // Return strokes: bright at once, gone within some hundredths.
            s.anim = |l, t| for (i, e) in l.iter_mut().enumerate() { let mut b = 0.; for &(t0, a) in &[(0.0f32, 1.0f32), (0.09, 0.55), (0.21, 0.8)] { let x = t - t0; if x >= 0. { b += a * (-x / 0.035).exp() } } e.on = if b > 1e-3 { b * (1. - 0.06 * i as f32) } else { 0. } };
            s.sky = |d| { let z = d.2.max(0.); V(0.010, 0.013, 0.021) * (1. - 0.6 * z) + V(0.012, 0.009, 0.007) * (-z * 9.).exp() };
            s.cam = Cam { eye: V(-1.5, -12.5, 1.1), at: V(0.1, 0., 3.05), fov: 40. };
            s.exposure = 1.6;
            s
        }
        "dusk" => {
            let mut s = Scene::assemble("dusk", V(-10., -10., 0.), V(20., 20., 7.), [161, 161, 57], grey(3.2), V(0.9995, 0.999, 0.998), 0.78, |p| {
                let n = fbm(p * 0.6, 5, 61) - 0.5;
                let mut d = ell(p, V(0.8, 2.5, 3.4), V(2.6, 2.4, 2.2)).min(ell(p, V(1.6, 3.2, 5.5), V(4.4, 3.8, 0.55)));
                d = d.min(ell(p, V(-1.6, 1.6, 2.2), V(1.6, 1.5, 1.1))).min(ell(p, V(3.6, 1.7, 2.1), V(1.5, 1.4, 0.9)));
                for i in 0..14 { let u = |k| h3(i, k, 3, 88); let c = V(u(0) * 18. - 9., u(1) * 16. - 8., 1.7 + 0.3 * u(2)); if (c - V(0.8, 2.5, 1.7)).len() < 3.6 { continue } d = d.min(ell(p, c, V(0.9 + u(3), 0.9 + u(4), 0.45 + 0.5 * u(5)))) }
                // Rain below the tower, thin haze over the land.
                let rain = 0.055 * smooth(1.8, 0.4, ((p.0 - 0.9).powi(2) + (p.1 - 2.3).powi(2)).sqrt()) * smooth(1.7, 1.2, p.2);
                smooth(0.1, -0.2, d + 1.7 * n) * smooth(1.25, 1.5, p.2) * 1.0 + rain + 0.004 * (-p.2 / 0.6).exp()
            }).solid([161, 161, 57], |p| (p.2 - 0.08 - 0.75 * smooth(0.35, 0.8, fbm(V(p.0 * 0.28, p.1 * 0.28, 0.), 5, 12))) * 0.85, |p, n| matt(V(0.10, 0.13, 0.07) * (0.7 + 0.6 * noise(p * 3., 4)) * n.2.max(0.3)));
            let to = V(-0.88, 0.45, 0.115).unit();
            s.lights = vec![Light { far: true, ..Light::new(1, to, 0.0047, V(3.2, 1.55, 0.55), true) }];
            s.sky = |d| { let z = d.2.max(0.); let m = d.dot(V(-0.88, 0.45, 0.115)).max(0.); V(0.10, 0.155, 0.27) * (1.25 - 0.75 * z) + V(0.55, 0.26, 0.09) * ((-z * 6.).exp() * (0.25 + 0.75 * m * m)) + V(1.3, 0.75, 0.3) * m.powi(60) * 0.8 };
            s.cam = Cam { eye: V(1.2, -9.3, 0.95), at: V(0.4, 2., 2.5), fov: 62. };
            s.exposure = 1.0;
            s
        }
        "wood" => {
            let trees: Vec<(V, f32, f32)> = (0..64).filter_map(|i| { let u = |k| h3(i, k, 5, 17); let p = V((i % 8) as f32 * 3.6 - 13. + 2.6 * u(0), (i / 8) as f32 * 3.6 - 11. + 2.6 * u(1), 0.); if p.0.abs() < 1.7 + 0.8 * (p.1 * 0.3).sin() && p.1 < 6. { None } else { Some((p, 0.16 + 0.2 * u(2), 4.8 + 2.5 * u(3))) } }).collect();
            let t2 = trees.clone();
            let mut s = Scene::assemble("wood", V(-15., -13., -1.), V(30., 32., 13.), [121, 129, 53], V(0.045, 0.047, 0.05), V(0.97, 0.97, 0.97), 0.55, |p| 1.1 * (-(p.2.max(0.)) / 2.6).exp() * (0.55 + 0.9 * fbm(p * 0.35, 3, 3)))
                .solid([301, 321, 131], move |p| {
                    let g = p.2 - 0.5 * fbm(V(p.0 * 0.22, p.1 * 0.22, 0.), 4, 2) + 0.35;
                    let mut d = g * 0.9;
                    for (c, r, h) in t2.iter().filter(|t| (p.0 - t.0 .0).abs() < 4.6 && (p.1 - t.0 .1).abs() < 4.6) {
                        let dx = ((p.0 - c.0).powi(2) + (p.1 - c.1).powi(2)).sqrt();
                        if dx - 3.2 > d { continue }
                        let lean = V(0.03 * c.0.sin(), 0.03 * c.1.cos(), 0.) * p.2;
                        let q = p - *c - lean;
                        d = d.min((q.0 * q.0 + q.1 * q.1).sqrt() - r * (1. - 0.05 * p.2).max(0.3) * (1. + 1.2 * (-(p.2 + 0.1).max(0.) * 2.).exp()));
                        // A few branches and leafy lumps with gaps.
                        for b in 0..5 { let a = b as f32 * 2.4 + c.0 * 7.; let z = h * (0.55 + 0.1 * b as f32); let e = *c + V(a.cos() * 1.7, a.sin() * 1.7, z + 1.1); if (p - e).len() - 2.6 > d { continue } let o = *c + V(0., 0., z); d = d.min(rod(p, o, e, 0.05)); let l = (ell(p, e, V(1.15, 1.15, 0.6)) + 1.5 * (fbm(p * 1.9, 2, 23) - 0.45)) * 0.45; d = d.min(l) }
                    }
                    d.min(1.3)
                }, |p, n| if p.2 > 4.0 { matt(V(0.07, 0.15, 0.035)) } else if n.2 < 0.55 { matt(V(0.16, 0.12, 0.085)) } else { matt(V(0.13, 0.115, 0.055) * (0.6 + 0.8 * noise(p * 2.5, 9))) });
            let to = V(0.55, 0.80, 0.24).unit();
            s.lights = vec![Light { far: true, ..Light::new(1, to, 0.0047, V(2.3, 1.25, 0.55), true) }, Light::new(2, V(0., -3., 1.), 0.09, WARM * 1.5, true)];
            s.anim = |l, t| { let y = -7.5 + 1.1 * t; l[1].p = V(0.75 * (y * 0.3).sin() + 0.35, y, 1.05 + 0.05 * (t * 6.).sin()) };
            s.sky = |d| { let z = d.2.max(0.); V(0.06, 0.09, 0.15) + V(0.32, 0.17, 0.07) * (-z * 5.).exp() * (0.4 + 0.6 * d.1.max(0.)) };
            s.cam = Cam { eye: V(-0.9, -11.3, 1.55), at: V(0.35, 0., 1.75), fov: 60. };
            s.exposure = 6.;
            s
        }
        "cave" => {
            let mut s = Scene::assemble("cave", V(-9., -9., 0.), V(18., 18., 8.), [109, 109, 49], V(0.035, 0.037, 0.04), V(0.9, 0.9, 0.9), 0.4, |p| 0.6 + 0.9 * fbm(p * 0.5, 3, 2))
                .solid([289, 289, 129], |p| {
                    let n = 1.5 * (fbm(p * 0.55, 5, 41) - 0.5);
                    // Two halls with a thin wall and a crooked gap between them.
                    let a = ell(p, V(-1.6, 0., 2.6), V(5.6, 7.4, 3.0));
                    let b = ell(p, V(6.0, 1.0, 2.6), V(2.3, 5.2, 2.5));
                    let gap = rod(p, V(2.6, 4.2, 1.6), V(6.2, 3.6, 1.7), 0.75);
                    let mut open = a.min(b).min(gap) + n;
                    for i in 0..9 { let u = |k| h3(i, k, 7, 3); let c = V(u(0) * 8. - 5.5, u(1) * 11. - 5.5, 0.); if (c - V(0.3, -3.5, 0.)).len() < 3.4 { continue } let r = 0.16 + 0.3 * u(2); open = open.max(-(((p.0 - c.0).powi(2) + (p.1 - c.1).powi(2)).sqrt() - r * (1. + 0.12 * (p.2 - 2.6).powi(2)) + 0.3 * n)) }
                    -(open.max(0.62 + 0.22 * n - p.2)) * 0.75
                }, |p, _| {
                    let lake = ell(V(p.0, p.1, 0.), V(-2.4, 2.4, 0.), V(2.7, 2.2, 1.)) + 0.9 * (fbm(V(p.0, p.1, 0.) * 0.9, 3, 6) - 0.5);
                    let crust = fbm(V(p.0 * 1.6, p.1 * 1.6, 1.), 4, 15);
                    if p.2 < 0.95 && lake < 0. { let h = smooth(0.62, 0.40, crust); Mat { alb: V(0.05, 0.045, 0.04), glow: V(1.0, 0.24, 0.035) * (0.15 + 3.2 * h), mirror: 0. } } else { matt(V(0.24, 0.2, 0.17) * (0.7 + 0.6 * noise(p * 3., 8))) }
                });
            for i in 0..70 { let u = |k| h3(i, k, 11, 5); let a = u(0) * 6.283; let p = V(6. + 1.7 * a.cos() * u(3).sqrt(), 1. + 4. * a.sin() * u(3).sqrt(), 0.95 + 1.0 * u(1)); s.lights.push(Light::new(10 + i as u32, p, 0.05, V(0.12, 0.75, 0.62) * (0.03 + 0.05 * u(2)), false)) }
            s.sky = night;
            s.cam = Cam { eye: V(0.9, -5.2, 2.7), at: V(-0.2, 2.4, 1.6), fov: 78. };
            s.exposure = 2.2;
            s
        }
        "town" => {
            let house = |p: V| -> f32 {
                // Blocks of 22 m with streets of 10 m, roofs pitched, a square left open.
                let mut d = p.2;
                let (i, j) = ((p.0 / 32.).floor() as i32, (p.1 / 32.).floor() as i32);
                for a in -1..=1 { for b in -1..=1 {
                    let (i, j) = (i + a, j + b);
                    let u = |k| h3(i, j, k, 71);
                    if (i == 0 && j == -1) || u(0) < 0.08 { continue }
                    let c = V(i as f32 * 32. + 16., j as f32 * 32. + 16., 0.);
                    for q in 0..4 { let (sx, sy) = ((q & 1) as f32 * 2. - 1., (q >> 1) as f32 * 2. - 1.); let h = 6. + 10. * h3(i * 2 + q, j, 5, 72); let e = c + V(sx * 5.6, sy * 5.6, h / 2.); let b = cube(p, e, V(4.9, 4.9, h / 2.)); let roof = ((p.2 - h) + ((p.0 - e.0).abs() - 4.9).max(-4.9)) * 0.707; d = d.min(b.min(cube(p, e + V(0., 0., h / 2. + 2.3), V(4.9, 4.9, 2.3)).max(roof - 3.2))) }
                } }
                // A tower at the square.
                d.min(cube(p, V(34., -34., 20.), V(4., 4., 20.))).min(((p - V(34., -34., 40.)) * V(1., 1., 0.45)).len() - 4.6)
            };
            let mut s = Scene::assemble("town", V(-200., -200., 0.), V(400., 400., 56.), [201, 201, 29], V(0.0016, 0.0018, 0.0021), V(0.95, 0.95, 0.95), 0.7, |p| (0.5 + fbm(p * 0.02, 3, 3)) * (-p.2 / 30.).exp())
                .solid([513, 513, 73], house, |p, n| if n.2 > 0.75 && p.2 < 0.8 { matt(V(0.13, 0.12, 0.115)) } else if n.2 > 0.3 { matt(V(0.2, 0.09, 0.06)) } else { matt(V(0.42, 0.36, 0.28) * (0.75 + 0.4 * h3((p.0 / 11.) as i32, (p.1 / 11.) as i32, 0, 4))) });
            // Lamps on brackets at the walls and along the streets.
            let mut k = 0;
            for i in 0..12000 { if k >= 5000 { break } let u = |k| h3(i, k, 13, 5); let along = u(0) * 392. - 196.; let line = ((u(1) * 12.) as i32 - 6) as f32 * 32. + if u(2) < 0.5 { -4. } else { 4. }; let p = if u(3) < 0.5 { V(along, line, 3.6 + 1.6 * u(4)) } else { V(line, along, 3.6 + 1.6 * u(4)) }; if p.0.abs() > 196. || p.1.abs() > 196. || house(p) < 0.4 { continue } k += 1; let cold = u(5) < 0.12; s.lights.push(Light::new(10 + k, p, 0.16, if cold { V(0.75, 0.9, 1.1) } else { V(1., 0.6, 0.28) } * (6. + 10. * u(6)), false)) }
            s.lights.push(Light::new(1, V(34., -39.5, 30.), 0.5, V(1., 0.85, 0.6) * 900., true));
            s.anim = |l, t| { let n = l.len(); l[n - 1].on = if (0. ..4.).contains(&t) { 1. } else { 0. } };
            s.sky = |d| V(0.0010, 0.0016, 0.0032) * (1. + 2. * (-d.2.max(0.) * 4.).exp());
            s.cam = Cam { eye: V(4., -128., 41.), at: V(16., 0., 4.), fov: 54. };
            s.exposure = 5.;
            s
        }
        "harbour" => {
            fn shed(p: V) -> f32 { let mut d = cube(p, V(0., 62., 0.), V(140., 30., 2.2)); for i in 0..9 { let u = |k| h3(i, k, 21, 6); let c = V(-88. + 22. * i as f32, 48. + 6. * u(0), 0.); let h = 8. + 9. * u(1); d = d.min(cube(p, c + V(0., 0., h / 2. + 2.), V(8.4, 6., h / 2.))).min(((p.2 - h - 2.) + (p.1 - c.1).abs() - 6.).max((p.0 - c.0).abs() - 8.4).max(2. - p.2) * 0.7) } d.min(rod(p, V(38., 20., -2.), V(38., 38., 3.), 0.7)).min(cube(p, V(-30., 27., 1.), V(2.2, 8., 0.9))) }
            fn ship(p: V) -> f32 { let q = p - V(8., -2., 0.); let l = 21.; let w = 4.4 * (1. - (q.0 / l).abs().powf(2.6)).max(0.05).sqrt(); let deck = 3.2 + 1.4 * (q.0 / l).powi(2); let hull = (q.1.abs() - w * (0.55 + 0.45 * smooth(-1., 3., q.2))).max(q.2 - deck).max(q.0.abs() - l) * 0.8; hull.min(cube(q, V(-9., 0., 5.4), V(5.4, 2.7, 2.6))).min(cube(q, V(-8., 0., 9.2), V(2.6, 2.2, 1.4))).min(rod(q, V(-9.5, 0., 9.), V(-9.8, 0., 14.), 0.8)).min(rod(q, V(8., 0., 3.), V(8., 0., 15.), 0.22)) }
            let mut s = Scene::assemble("harbour", V(-110., -80., -0.5), V(220., 170., 34.), [185, 143, 29], V(0.0055, 0.006, 0.0068), V(0.97, 0.97, 0.97), 0.65, |p| (0.3 + 1.2 * fbm(p * 0.03, 3, 3)) * (-p.2.max(0.) / 9.).exp())
                .solid([441, 341, 69], |p| p.2.min(shed(p)).min(ship(p)), |p, n| if p.2 < 0.18 && n.2 > 0.8 { Mat { alb: V(0.012, 0.022, 0.026), glow: V::O, mirror: 1. } } else if (p - V(8., -2., 3.)).len() < 24. { matt(if p.2 < 1.6 { V(0.28, 0.05, 0.04) } else if p.2 > 4.6 { V(0.6, 0.58, 0.52) } else { V(0.06, 0.08, 0.11) }) } else if n.2 > 0.8 { matt(grey(0.16)) } else { matt(V(0.34, 0.27, 0.2)) });
            // Quay lamps, windows, ship's lamps; a searchlight boat goes past.
            for i in 0..420 { let u = |k| h3(i, k, 14, 5); let p = if i < 40 { V(-104. + 5.3 * i as f32, 33.2, 6.2) } else { V(u(0) * 200. - 100., 34. + 6. * u(1), 3.2 + 7. * u(2)) }; if shed(p) < 0.35 { continue } s.lights.push(Light::new(10 + i as u32, p, 0.15, V(1., 0.62, 0.3) * if i < 40 { 22. } else { 2. + 5. * u(3) }, false)) }
            for i in 0..22 { let x = -18. + 1.7 * i as f32; s.lights.push(Light::new(900 + i as u32, V(8. + x, -2. - if i % 2 == 0 { 3.9 } else { -3.9 }, 5.6), 0.12, V(1., 0.75, 0.45) * 7., false)) }
            s.lights.push(Light::new(1, V(16., -2.9, 13.), 0.35, V(1., 0.9, 0.72) * 260., true));
            s.lights.push(Light::new(2, V(-40., -30., 2.6), 0.3, V(0.35, 1., 0.5) * 120., true));
            s.anim = |l, t| { let n = l.len(); l[n - 1].p = V(-48. + 5. * t, -26. + 1.2 * t, 2.8 + 0.25 * (1.3 * t).sin()) };
            s.sky = |d| V(0.0016, 0.0026, 0.0048) * (1. + 1.5 * (-d.2.max(0.) * 5.).exp());
            s.cam = Cam { eye: V(-46., -66., 9.5), at: V(2., 6., 4.2), fov: 50. };
            s.exposure = 3.2;
            s
        }
        "rings" => {
            let tilt = 0.42f32;
            let up = V(0., -tilt.sin(), tilt.cos());
            let (e1, e2) = (V(1., 0., 0.), V(0., tilt.cos(), tilt.sin()));
            let mut s = Scene::assemble("rings", V(-5.2, -5.2, -2.6), V(10.4, 10.4, 5.2), [321, 321, 161], V(9., 9.6, 10.5), V(0.88, 0.8, 0.7), -0.25, move |p| {
                let z = p.dot(up);
                let r = (p - up * z).len();
                if !(2.45..4.75).contains(&r) { return 0. }
                let band = (0.35 + 0.9 * noise(V(r * 9., 0.5, 0.5), 3) + 0.5 * noise(V(r * 26., 1.5, 0.5), 4)) * (1. - 0.93 * smooth(0.10, 0.05, (r - 3.95).abs())) * smooth(2.45, 2.75, r) * smooth(4.75, 4.62, r) * if r < 3.0 { 0.45 } else { 1. };
                band * (1. - z.abs() / 0.045).max(0.)
            }).solid([209, 209, 105], |p| (p.len() - 1.9).min((p - V(2.5, -4.0, 0.7)).len() - 0.36 - 0.05 * (fbm(p * 4., 4, 5) - 0.5)), |p, _| {
                if p.len() < 2.05 { let z = V(0., -(0.42f32).sin(), (0.42f32).cos()).dot(p) / 1.9; let b = noise(V(z * 9. + 0.25 * fbm(p * 2., 3, 9), 0.5, 0.5), 5) + 0.5 * noise(V(z * 23., 0.5, 0.5), 6); matt(V(0.72, 0.56, 0.38) * (0.62 + 0.38 * b)) } else { matt(V(0.42, 0.41, 0.4) * (0.7 + 0.6 * fbm(p * 6., 4, 3))) }
            });
            s.discs = vec![Frame { c: V::O, ax: [e1, e2, up], half: V(4.8, 4.8, 0.075), pitch: 0., thin: 0.03 }];
            s.rest = true;
            s.lights = vec![Light { far: true, ..Light::new(1, V(-0.80, 0.35, 0.42).unit(), 0.002, grey(3.2), true) }];
            s.sky = |_| V::O;
            s.cam = Cam { eye: V(5.8, -11.5, 3.1), at: V(0.75, -0.8, 0.0), fov: 40. };
            s.exposure = 1.2;
            s
        }
        "deep" => {
            let mut s = Scene::assemble("deep", V(-20., -20., 0.), V(40., 40., 20.), [161, 161, 81], V(0.42, 0.115, 0.085), V(0.12, 0.5, 0.62), 0.8, |p| 0.75 + 0.5 * fbm(p * 0.25, 3, 3))
                .solid([241, 241, 121], |p| {
                    let g = p.2 - 1.2 - 4.5 * smooth(0.45, 0.8, fbm(V(p.0 * 0.1 + 2.3, p.1 * 0.1, 0.), 5, 52)) * smooth(-13., -4., p.1) - 0.5 * fbm(p * 0.7, 3, 9);
                    let mut d = g * 0.62;
                    // Chimneys and a thin-ribbed fan.
                    for i in 0..7 { let u = |k| h3(i, k, 31, 8); let c = V(-7. + 13. * u(0), -6. + 12. * u(1), 0.); d = d.min(rod(p, c, c + V(u(2) - 0.5, u(3) - 0.5, 3.5 + 3.5 * u(4)), 0.42 + 0.25 * u(5) + 0.25 * (noise(p * 1.7, 5) - 0.5)) * 0.8) }
                    d
                }, |p, _| matt(V(0.24, 0.2, 0.16) * (0.6 + 0.8 * fbm(p * 1.3, 3, 77))));
            let col = [V(0.05, 0.55, 1.), V(0.08, 1., 0.62), V(0.35, 0.45, 1.), V(0.9, 0.35, 0.5)];
            for i in 0..240 { let u = |k| h3(i, k, 15, 5); let p = V(u(0) * 26. - 13., u(1) * 26. - 13., 2.5 + 11. * u(2) * u(2)); s.lights.push(Light::new(10 + i as u32, p, 0.07, col[(u(3) * 3.4) as usize] * (0.12 + 0.5 * u(4).powi(3)), false)) }
            s.lights.push(Light::new(1, V(-1.5, -4., 5.), 0.35, V(0.1, 0.8, 1.) * 9., true));
            s.lights.push(Light::new(2, V(5., 1., 3.6), 0.22, V(0.35, 1., 0.7) * 6., true));
            // Beasts drift and pulse.
            s.anim = |l, t| { let n = l.len(); for (i, e) in l.iter_mut().enumerate() { let a = i as f32 * 1.7; e.on = 0.55 + 0.45 * (t * (0.8 + 0.4 * a.sin()) + a).sin(); } l[n - 2].p = V(-3.2 + 1.1 * t, -1.3 + 0.3 * t, 5.6 + 0.6 * (0.9 * t).sin()); l[n - 2].on = 0.8 + 0.2 * (3. * t).sin(); l[n - 1].on = 1. };
            s.sky = |d| if d.2 > 0.5 { V(0.0002, 0.004, 0.011) * (d.2 - 0.5) } else { V::O };
            s.cam = Cam { eye: V(3.5, -15., 7.6), at: V(0.2, 0., 4.2), fov: 60. };
            s.exposure = 5.;
            s
        }
        _ => panic!("no scene {name}: {NAMES:?}"),
    }
}
pub fn at(name: &str, t: f32) -> Scene { let mut s = build(name); if s.lights.is_empty() { s.anim = still_lights } s.set_clock(t); s }
