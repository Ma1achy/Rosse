// Skins of built things, asked in three dimensions at the point itself, so nothing stretches round a corner. Pieces, joints and large stains are shape and vertex colour from
// ../../buildings; here only what is finer than a piece. The number in `vein`: 0 stone, 1 brick, 2 plaster or lime wash, 3 wood (grain runs along uv.1, metres), 4 straw and reed,
// 5 painted or rusting metal, 6 cast concrete, 7 cloth.
use crate::m::*;
fn grad<F: Fn(V) -> f32>(f: &F, p: V, e: f32) -> V { let h = f(p); V(f(p + V(e, 0.0, 0.0)) - h, f(p + V(0.0, e, 0.0)) - h, f(p + V(0.0, 0.0, e)) - h) * (1.0 / e) }
pub struct Skin { pub kind: u32, pub bump: f32, pub scale: f32, pub grain: f32, pub moss: f32, pub lichen: f32 }
/// p: metres in the building's frame; ng: the face; t: distance to the eye; up: height over ground is in the vertex colour, not here.
pub fn dress(s: &Skin, p: V, uv: [f32; 2], ng: V, t: f32, n: &mut V, refl: &mut V, rough: &mut f32) {
    let px = t * 0.0009; let seen = |l: f32| smooth(0.7, 0.25, px / l); // how much of a feature l metres wide the pixel can show
    let k = 1.0 / s.scale.max(1e-3);
    match s.kind {
        0 | 1 | 6 => { let l = s.scale; let f = |q: V| { let mut h = 0.0; if seen(l) > 0.0 { h += seen(l) * noise(q * k); } if seen(l * 0.3) > 0.0 { h += 0.42 * seen(l * 0.3) * noise(q * (k * 3.3) + V::all(7.0)); } if seen(l * 0.09) > 0.0 { h += 0.2 * seen(l * 0.09) * noise(q * (k * 11.0) + V::all(3.0)); } h };
            let h = f(p); let g = grad(&f, p, (px * 0.7).max(l * 0.03)); let g = g - ng * g.dot(ng); let gl = (g * s.bump).len(); *n = (*n - g * (s.bump * (1.0f32).min(0.9 / gl.max(1e-6)))).unit();
            let spk = if seen(0.006) > 0.0 { seen(0.006) * noise(p * 260.0) } else { 0.0 }; let hue = noise(p * 2.3 + V::all(5.0)) * 0.5 + noise(p * 9.0) * 0.5 * seen(0.1);
            *refl = *refl * (1.0 + s.grain * (0.55 * h + 0.45 * spk)).max(0.25); *refl = *refl * V(1.0 + 0.10 * hue * s.grain, 1.0, 1.0 - 0.14 * hue * s.grain);
            if s.kind == 1 && seen(0.03) > 0.0 { let b = smooth(0.35, 0.7, noise(p * 31.0) + 0.4 * noise(p * 77.0)) * seen(0.03); *refl = *refl * (1.0 - 0.35 * b * s.grain); } // burnt specks
            if s.kind == 6 { let b = smooth(0.62, 0.74, noise(p * 60.0)) * seen(0.015); *refl = *refl * (1.0 - 0.5 * b); let run = noise(V(p.0 * 5.0, p.1 * 5.0, p.2 * 0.35)); *refl = *refl * (1.0 + 0.10 * run); } }
        2 => { let f = |q: V| seen(0.35) * noise(q * 2.9) + 0.35 * seen(0.09) * noise(q * 11.0) + 0.12 * seen(0.02) * noise(q * 48.0); let h = f(p); let g = grad(&f, p, (px * 0.7).max(0.004)); let g = g - ng * g.dot(ng); *n = (*n - g * s.bump).unit();
            // wash wears off the proud places and stays in the hollows; it comes off in flakes with an edge
            let w = fbm(p * 1.1 + V(3.0, 8.0, 1.0), 5); let run = noise(V(p.0 * 7.0, p.1 * 7.0, p.2 * 0.5)); let bare = smooth(0.42, 0.50, w + 0.12 * run) * s.grain; *refl = *refl * (1.0 + 0.10 * h + 0.07 * run * s.grain); *refl = mix(*refl, *refl * V(0.66, 0.60, 0.52), bare); }
        3 => { let q = V(p.0 * 0.0 + uv[0] * 1.0, uv[1], 0.0); let kn = { let c = V((q.0 * 3.1).floor(), (q.1 * 0.9).floor(), 0.0); 0.5 + 0.5 * noise(V(c.0 * 1.37 + 0.31, c.1 * 1.71 + 0.17, 2.0)) }; let warp = 0.6 * noise(V(q.0 * 9.0, q.1 * 0.7, 1.0)) + 0.3 * kn;
            let ring = noise(V(q.0 * 55.0 + warp * 5.0, q.1 * 1.1, 4.0)); let fine = noise(V(q.0 * 310.0 + warp * 9.0, q.1 * 4.0, 9.0)); let crack = smooth(0.60, 0.78, noise(V(q.0 * 26.0 + warp, q.1 * 0.8, 6.0)) + 0.25 * noise(V(q.0 * 90.0, q.1 * 2.2, 8.0)));
            let (a, b, c) = (seen(0.02), seen(0.0035), seen(0.012)); *refl = *refl * ((1.0 + s.grain * (0.28 * ring * a + 0.20 * fine * b)).max(0.3) * (1.0 - 0.72 * crack * c * s.grain)); *refl = *refl * (1.0 + 0.16 * noise(V(q.0 * 2.0, q.1 * 0.35, 3.0)));
            let (x, y) = basis(ng); let j = x * noise(p * 40.0) + y * noise(p * 40.0 + V::all(9.0)); *n = (*n + j * (0.12 * s.bump * 60.0 * c * (0.3 + ring.abs()))).unit(); }
        4 => { let f = noise(V(uv[0] * 160.0, uv[1] * 3.0, 1.0)) + 0.7 * noise(V(uv[0] * 420.0, uv[1] * 7.0, 5.0)) * seen(0.004); let a = seen(0.012); *refl = *refl * (1.0 + 0.38 * a * f * s.grain).max(0.25); let (x, _) = basis(ng); *n = (*n + x * (0.30 * a * f)).unit(); }
        5 => { let r = fbm(p * 1.7, 5) + 0.35 * noise(V(p.0 * 9.0, p.1 * 9.0, p.2 * 0.6)); let w = smooth(0.62 - 1.1 * s.grain, 0.74 - 1.1 * s.grain, r); let pit = noise(p * 120.0) * seen(0.01); let rust = V(0.165, 0.062, 0.026) * (1.0 + 0.5 * noise(p * 13.0) + 0.3 * pit); *refl = mix(*refl * (1.0 + 0.05 * r), rust, w); *rough = *rough * (1.0 - w) + 0.85 * w; let (x, y) = basis(ng); *n = (*n + (x * noise(p * 1.3) + y * noise(p * 1.3 + V::all(4.0))) * s.bump + (x * pit) * (0.2 * w)).unit(); }
        _ => { let (x, y) = basis(ng); let f = noise(p * 1.9) * 0.6 + 0.4 * noise(p * 6.0); *n = (*n + (x * f + y * noise(p * 2.3 + V::all(4.0))) * s.bump).unit(); let w = (noise(V(uv[0] * 900.0, uv[1] * 900.0, 1.0))) * seen(0.002); *refl = *refl * (1.0 + 0.10 * f * s.grain + 0.2 * w); }
    }
    if s.lichen > 0.0 && s.kind != 5 { let li = 0.6 * noise(p * 1.1 + V::all(2.0)) + 0.5 * noise(p * 6.1) + 0.4 * noise(p * 17.0) * seen(0.05) + 0.3 * noise(p * 55.0) * seen(0.015); let w = smooth(0.72, 0.84, li + 0.75 * s.lichen + 0.12 * n.2) * 0.8; if w > 0.0 { let hue = noise(p * 3.7); let c = if hue > 0.5 { V(0.36, 0.23, 0.045) } else if hue > -0.15 { V(0.33, 0.33, 0.285) } else { V(0.20, 0.215, 0.165) }; *refl = mix(*refl, c * (1.0 + 0.25 * noise(p * 90.0) * seen(0.01)), w); *rough = 0.95; } }
    if s.moss > 0.0 && s.kind != 5 { let k = 0.55 * fbm(p * 2.1, 4) + 0.35 * noise(p * 23.0) * seen(0.04) + 0.75 * n.2 + 0.12 * n.1; let w = smooth(0.0, 0.25, k - 1.05 + s.moss) * 0.95; if w > 0.0 { let q = p * 300.0; *refl = mix(*refl, mix(V(0.040, 0.060, 0.012), V(0.110, 0.125, 0.030), sat(0.5 + 0.6 * noise(p * 8.0))) * (0.85 + 0.3 * noise(q) * seen(0.004)), w); *n = (*n + V(noise(q), noise(q + V(9.0, 3.0, 1.0)), noise(q + V(2.0, 8.0, 5.0))) * (0.5 * w * seen(0.004))).unit(); *rough = 1.0; } }
}
/// A pane: old glass bends what it mirrors, plate glass hardly. `wave` 0..1.
pub fn pane(p: V, ng: V, wave: f32) -> V { let (x, y) = basis(ng); let f = |q: V| noise(q * 5.0) + 0.35 * noise(q * 17.0); (ng + (x * f(p) + y * f(p + V::all(3.7))) * (0.02 * wave)).unit() }
