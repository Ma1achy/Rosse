use super::{m::*, scene::*};
pub struct Lit { pub n: V, pub refl: V, pub tran: V, pub rough: f32, pub f0: f32 }
/// Colours and small relief at a hit.
pub fn dress(sc: &Scene, s: &Surf, p: V, time: f32) -> Lit {
    let m = &s.mat; let mut n = s.n; let (mut refl, mut tran, mut rough) = (m.refl * s.col, m.tran * s.col, m.rough);
    match m.kind {
        0 => if m.vein > 0 { // veins: paler above, darker against the light, a slight quilting between
            let (u, v) = (s.uv[0], s.uv[1]); let mid = (1.0 - (u.abs() / 0.05).min(1.0)).powi(2); let side = match m.vein { 1 => { let q = (v - 0.32 * u.abs()) * m.nv; let f = (q - q.floor() - 0.5).abs() * 2.0; smooth(0.86, 1.0, f) * smooth(1.0, 0.6, u.abs()) } 2 => { let q = u * m.nv; smooth(0.6, 1.0, (q - q.floor() - 0.5).abs() * 2.0) * 0.6 } _ => { let a = u.abs().atan2(v + 0.02) * m.nv; smooth(0.9, 1.0, (a - a.floor() - 0.5).abs() * 2.0) } }; let w = sat(mid + 0.45 * side); refl = mix(refl, V(0.20, 0.24, 0.10).max(refl * 1.3), 0.55 * w); tran = tran * (1.0 - 0.5 * w); let b = noise(V(u * 9.0, v * 30.0, 0.5)); refl = refl * (1.0 + 0.10 * b); tran = tran * (1.0 + 0.10 * b); let (a, c) = basis(n); n = (n + a * (0.10 * noise(V(u * 5.0, v * 16.0, 3.0))) + c * (0.10 * noise(V(u * 5.0, v * 16.0, 9.0)))).unit(); },
        1 => { let t = &sc.tex[m.tex]; let w = smooth(-0.18, 0.18, noise(p * 1.3) + 0.4 * noise(p * 5.1)); let at = |u: f32, v: f32| { let a = t.at(u, v); if w <= 0.0 { return a; } let b = t.at(u + 0.37, v * 0.86 + 0.29); let mut o = [0.0; 4]; for i in 0..4 { o[i] = a[i] * (1.0 - w) + b[i] * w; } o }; // two places of the skin, mixed in patches, hide its repeat
            let c = at(s.uv[0], s.uv[1]); refl = V(c[0] * c[0], c[1] * c[1], c[2] * c[2]) * s.col; if m.bump > 0.0 && s.du.len() > 0.0 { let e = 1.0 / t.w as f32; let (hu, hv) = ((at(s.uv[0] + e, s.uv[1])[3] - at(s.uv[0] - e, s.uv[1])[3]) / (2.0 * e) * m.bump, (at(s.uv[0], s.uv[1] + e)[3] - at(s.uv[0], s.uv[1] - e)[3]) / (2.0 * e) * m.bump); let (lu, lv) = (s.du.dot(s.du), s.dv.dot(s.dv)); let g = s.du * (hu / lu.max(1e-9)) + s.dv * (hv / lv.max(1e-9)); let gl = g.len(); n = (n - g * (1.0f32.min(1.6 / gl.max(1e-6)))).unit(); }
            if m.moss > 0.0 { let k = fbm(p * 2.3, 4) + 0.35 * fbm(p * 21.0, 3) + 0.55 * n.2 - 0.30 * (s.local.2 - 0.6).max(0.0).min(6.0) + 0.22 * n.1; let w = smooth(0.0, 0.25, k - 0.75 + m.moss) * 0.9; refl = mix(refl, V(0.055, 0.085, 0.018) * (1.0 + 0.6 * noise(p * 90.0)), w); } }
        2 if s.open < 0.97 => { // crowns from afar: a surface as rough as they are, dark between them
            let w = 1.0 - s.open; let q = V(p.0 / 8.5, p.1 / 8.5, p.2 / 14.0); let g = |d: V| noise(q + d) + 0.45 * noise((q + d) * 2.7); let (h, e) = (g(V::all(0.0)), 0.12); let t = V(g(V(e, 0.0, 0.0)) - h, g(V(0.0, e, 0.0)) - h, 0.0) * (0.55 / e); refl = refl * (1.0 - w * 0.42 + w * 0.42 * (h * 1.1).max(-1.0)); n = (n - t * w).unit(); }
        2 => { let k = 1.0 + 0.30 * fbm(p * 1.1, 3) + 0.45 * fbm(p * 17.0, 5); refl = refl * k; if m.bump > 0.0 { let e = 0.004; let f = |q: V| fbm(q * 14.0, 6) + 0.5 * fbm(q * 1.7, 3); let h = f(p); n = (n - V(f(p + V(e, 0.0, 0.0)) - h, f(p + V(0.0, e, 0.0)) - h, f(p + V(0.0, 0.0, e)) - h) * (m.bump / e)).unit(); }
            if m.moss > 0.0 { let l = fbm(p * 9.0, 5) + 0.5 * n.2; let w = smooth(0.35, 0.5, l - 0.5 + m.moss); refl = mix(refl, if noise(p * 5.0) > 0.1 { V(0.24, 0.26, 0.19) } else { V(0.07, 0.10, 0.025) }, w * 0.85); } }
        3 => { let q = |f: f32, a: f32, s: f32| { let x = V(p.0 * f + time * s, p.1 * f * 0.7, time * 0.7 + f); V(noise(x), noise(x + V(31.0, 7.0, 3.0)), 0.0) * a }; n = (n + q(1.6, m.bump, 0.9) + q(5.3, m.bump * 0.7, 1.6) + q(17.0, m.bump * 0.4, 3.0)).unit(); }
        _ => { rough = m.rough; }
    }
    if n.dot(s.ng) < 0.05 { n = (n + s.ng * (0.05 - n.dot(s.ng))).unit(); }
    let c = refl.max(tran); let top = c.0.max(c.1).max(c.2); if top > 0.62 { refl = refl * (0.62 / top); tran = tran * (0.62 / top); } Lit { n, refl, tran, rough, f0: m.f0 }
}
