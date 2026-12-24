//! Coverings of imagined creatures, one material (kind 13) asked at the skin's place at rest, in metres. What it is made of comes with every point: how strong its pebbles and creases are, horn, wet,
//! dust, gloss, silver. uv holds the size of a pebble and of a crease, m. Relief at three sizes, each left out once finer than a pixel; colour lies in the pieces, dirt in the seams.
use crate::{beast::{crowd, Hide}, m::*, scene::Surf, Lit};
struct Rel { z: f32, seam: f32, tone: f32, id: f32 }
fn relief(h: &Hide, q: V, s1: f32, s2: f32, fp: f32) -> Rel {
    let keep = |s: f32| sat(1.7 - 1.6 * fp / s); let w = V(noise(q * (0.35 / s1)), noise(q * (0.35 / s1) + V(5.0, 1.0, 3.0)), noise(q * (0.35 / s1) + V(2.0, 9.0, 4.0))) * (0.9 * s1); let x = q + w; let mut r = Rel { z: 0.0, seam: 0.0, tone: 0.0, id: 0.0 }; let soft = 1.0 - 0.85 * h.plate;
    // creases lie across the way the skin is pulled; where the pose presses it they deepen
    let c = h.crease * soft; if c > 0.02 { for (k, (s, dep)) in [(s2, 0.10f32), (s2 * 0.37, 0.085)].iter().enumerate() { let kp = keep(*s * 0.5) * c; if kp <= 0.0 { continue; } let (e, _, _) = crowd(x * (1.0 / s) + V::all(3.7 * k as f32), 0.95, h.dir, 2.7); let g = 1.0 - smooth(0.0, 0.16 + 0.08 * noise(q * (2.0 / s)), e); let deep = 1.0 + 1.8 * h.fold; r.z -= kp * dep * s * g * deep; r.z += kp * dep * 0.35 * s * smooth(0.05, 0.45, e) * deep; r.seam = r.seam.max(kp * g * 0.8); } }
    // pebbles crowd each other and lean the way the skin grows
    let p = h.scaly * soft; if p > 0.02 { let k = keep(s1) * p; if k > 0.0 { let (e, c, id) = crowd(x * (1.0 / s1), 0.85, h.dir, 0.80); let dome = smooth(0.0, 0.32, e); r.z += k * s1 * (0.20 * dome - 0.10 * c.dot(h.dir) * dome + 0.07 * (id - 0.5)); r.seam = r.seam.max(k * (1.0 - smooth(0.0, 0.13, e))); r.tone += k * (id - 0.5) * 0.42; r.id = id; } let s = s1 * 0.27; let k = keep(s) * (0.35 + 0.65 * p); if k > 0.0 { let (e, _, id) = crowd(q * (1.0 / s), 0.9, h.dir, 0.95); r.z += k * s * 0.11 * smooth(0.0, 0.35, e); r.tone += k * (id - 0.5) * 0.14; } }
    // pores and the finest net, on every bare skin
    let s = 0.22 * s1.min(0.006); let k = keep(s) * soft * (1.0 - 0.6 * h.wet); if k > 0.0 { r.z += k * s * 0.16 * noise(q * (1.0 / s)); }
    // horn: laid down in layers across its growth, split along it
    if h.plate > 0.02 { let u = h.dir.dot(q); let across = q - h.dir * u; let k1 = keep(s1 * 0.5) * h.plate; r.z += k1 * s1 * 0.05 * (u * (6.283 / (s1 * 0.55)) + 2.5 * noise(q * (0.6 / s1))).sin(); let f = noise(across * (5.0 / s1) + h.dir * (u * 0.35 / s1)); r.z += k1 * s1 * 0.035 * f; r.tone += h.plate * (0.16 * f * k1 + 0.22 * noise(q * (0.5 / s1))); }
    r
}
pub fn dress(s: &Surf, foot: f32, band: u32) -> Lit { let m = &s.mat; let Some(h) = &s.hide else { return Lit { n: s.n, refl: m.refl * s.col, tran: V::all(0.0), rough: m.rough, f0: m.f0, soft: None } };
    let (s1, s2) = (s.uv[0].max(1e-4), s.uv[1].max(1e-4)); let e = (foot * 0.6).max(s1.min(s2) * 0.03); let r = relief(h, h.q, s1, s2, foot); let (a, b) = basis(h.r0()); let (za, zb) = (relief(h, h.q + a * e, s1, s2, foot).z, relief(h, h.q + b * e, s1, s2, foot).z); let g = h.slope(a * ((za - r.z) / e) + b * ((zb - r.z) / e)) * m.bump; let n = (s.n - g * (1.5 / g.len().max(1.5))).unit();
    let (gloss, silver) = (h.scar, h.more[1]); let big = noise(h.q * (0.11 / s2)); let mut c = h.col * (1.0 + r.tone + 0.10 * big); c = mix(c, c * V(0.40, 0.35, 0.31), 0.70 * r.seam * (1.0 - 0.5 * h.wet)); let dust = sat(h.worn * (0.45 + 0.75 * r.seam + 0.6 * noise(h.q * (0.9 / s2)))); c = mix(c, m.refl, 0.75 * dust); c = c * (1.0 - 0.30 * h.wet);
    // a wet coat lies unevenly and fills the seams
    let film = sat(h.wet * (1.05 + 0.6 * noise(h.q * (0.35 / s2)) - 0.3 * r.seam)); let mut rough = 0.80 - 0.42 * gloss + 0.10 * r.seam + 0.06 * noise(h.q * (1.3 / s1)) + 0.12 * dust; rough = rough * (1.0 - film) + 0.17 * film; rough = (rough + 0.10 * (0.5 * foot / s1).min(1.0) * h.scaly).max(0.12).min(0.97);
    let far = m.lichen / (foot + 0.35 * s1); let k = |x: f32| { let t = (x * far).min(0.80) * (1.0 - 0.7 * h.plate); (n * (1.0 - t) + s.n * t).unit() }; let soft = Some([k(1.0), k(0.55), k(0.30)]); let c = super::beast::near(c, band);
    Lit { n, refl: c.min(V::all(0.85)), tran: if h.thin > 0.02 { c * (h.thin * (1.0 - 0.4 * r.seam)) } else { V::all(0.0) }, rough: rough * (1.0 - 0.55 * silver), f0: 0.030 + 0.016 * h.plate + 0.50 * silver * (0.7 + 0.6 * r.id), soft } }
