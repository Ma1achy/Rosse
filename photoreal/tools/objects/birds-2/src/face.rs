//! Bill, eye and lids. The bill is two horn sheaths that start inside the head and come out through skin and bristles.
use crate::{body::*, m::*, mesh::*};

/// Outlines along the bill, u 0 at the feathers .. 1 at the tip, in skull lengths; drawn from the side.
#[derive(Clone, Debug)]
pub struct Bill {
    pub len: f32,
    /// Base of the bill in the head's measure (eye at 0): forward and up.
    pub base: (f32, f32),
    /// Ridge of the upper bill, its cutting edge, and the keel of the lower: heights at even steps of u.
    pub ridge: Vec<f32>, pub edge: Vec<f32>, pub keel: Vec<f32>,
    /// Half width at the cutting edge.
    pub wide: Vec<f32>,
    /// 2 round section, larger boxier, smaller sharp-ridged.
    pub section: f32,
    /// Nostril: place along, height share, length, height.
    pub nostril: (f32, f32, f32, f32),
    pub gap: f32,
}
pub fn curve(v: &[f32], u: f32) -> f32 { let m = v.len() - 1; let x = sat(u) * m as f32; let i = (x as usize).min(m - 1); let t = x - i as f32; let g = |i: i32| if i < 0 { 2.0 * v[0] - v[1] } else if i as usize > m { 2.0 * v[m] - v[m - 1] } else { v[i as usize] }; let i = i as i32; let (a, b, c, d) = (g(i - 1), g(i), g(i + 1), g(i + 2)); b + 0.5 * t * (c - a + t * (2.0 * a - 5.0 * b + 4.0 * c - d + t * (3.0 * (b - c) + d - a))) }
/// `gape` opens the mouth, rad.
pub fn bill(b: &Bill, f: &Frame, H: f32, gape: f32, out: &mut Mesh) {
    let from = -0.16; // hidden root inside the head
    let e = 2.0 / b.section;
    let pw = |x: f32| x.abs().powf(e) * x.signum();
    let put = |x: f32, y: f32, z: f32| f.out(V((b.base.0 + x * b.len) * H, y * H, (b.base.1 + z) * H));
    let wide = |u: f32| curve(&b.wide, u).max(0.0) * if u < 0.0 { 1.0 + 0.5 * u } else { 1.0 };
    let end = |u: f32| if u > 0.985 { ((1.0 - u) / 0.015).max(0.0).sqrt() } else { 1.0 }; // closes the tip round
    let us = |x: f32| from + (1.0 - from) * (1.0 - (1.0 - x).powf(1.25));
    out.grid(110, 41, false, Kind::Bill, &|x, v| {
        let u = us(x); let a = std::f32::consts::PI * v; let (r, c) = (curve(&b.ridge, u), curve(&b.edge, u)); let k = end(u); let w = wide(u);
        // the nostril is a real hollow
        let (y, mut z) = (pw(a.cos()) * w, pw(a.sin()));
        let hole = { let n = b.nostril; let (p, q) = ((u - n.0) / n.2, (z - n.1) / n.3); (1.0 - p * p - q * q).max(0.0).sqrt() };
        z = c + (r - c) * z * k;
        put(u, y * k * (1.0 - 0.34 * hole), z - 0.02 * hole * (r - c))
    });
    let (sg, cg) = gape.sin_cos();
    out.grid(90, 33, false, Kind::Bill, &|x, v| {
        let u = us(x); let a = std::f32::consts::PI * v; let (c, l) = (curve(&b.edge, u) - b.gap, curve(&b.keel, u)); let k = end(u * 1.004); let w = wide(u) * 0.93;
        let (y, z) = (-pw(a.cos()) * w * k, c + (l - c) * pw(a.sin()) * k);
        let X = u * b.len * 0.985; let zz = z - c; let (X, Z) = (X * cg + zz * sg, zz * cg - X * sg); put(X / b.len, y, Z + c)
    });
    // floor and roof of the mouth, dark, so that no light comes through between the sheaths
    out.grid(40, 9, false, Kind::Mouth, &|x, v| { let u = from + (0.93 - from) * x; let w = wide(u) * 0.84; put(u, (v * 2.0 - 1.0) * w, curve(&b.edge, u) - 0.5 * b.gap) });
}
#[derive(Clone, Copy, Debug)]
pub struct Eye { pub c: V, pub r: f32, pub axis: V, pub up: V, /** Radius of iris and pupil against the ball. */ pub iris: f32, pub pupil: f32 }
/// Ball and lids. `open` 1 wide .. 0 shut; `thick` is the lid's edge against the ball.
pub fn eye(e: &Eye, index: usize, open: f32, thick: f32, who: usize, out: &mut Mesh) {
    let (x, z) = (e.axis, (e.up - e.axis * e.up.dot(e.axis)).unit()); let y = z.cross(x); let from = out.p.len();
    out.grid(40, 48, true, Kind::Eye, &|u, v| { let (t, a) = (u * 1.9, v * std::f32::consts::TAU); /* cornea stands out a little */ let r = e.r * (1.0 + 0.045 * smooth(0.80, 0.0, t)); e.c + (x * t.cos() + (y * a.cos() + z * a.sin()) * t.sin()) * r });
    for q in &mut out.uv[from..] { q[1] = index as f32; }
    let _ = who;
    out.grid(26, 72, true, Kind::Lid, &|u, v| {
        let a = v * std::f32::consts::TAU; let (s, c) = a.sin_cos();
        // opening: nearly round, a little drawn out fore and aft, the lower lid flatter
        let hole = 0.98 * (1.0 + 0.09 * (2.0 * a).cos() + 0.035 * c.powi(5)) * if s > 0.0 { open.min(1.0) } else { 0.97 };
        let t = hole + (1.30 - hole) * u;
        let fold = 0.010 * (u * 34.0 + 1.6 * noise(V(c * 3.0, s * 3.0, u * 4.0))).sin() * smooth(0.10, 0.25, u);
        let grain = 0.008 * noise(V(c * 22.0, s * 22.0, u * 14.0));
        let edge = thick * (1.0 - (1.0 - (u / 0.10).min(1.0)).powi(2)).max(0.0).sqrt() * (1.0 - 0.75 * smooth(0.12, 0.9, u) * 1.25);
        e.c + (x * t.cos() + (y * c + z * s) * t.sin()) * (e.r * (1.004 + edge + fold + grain))
    });
}
