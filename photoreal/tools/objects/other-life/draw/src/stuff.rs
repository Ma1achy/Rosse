// What a body is made of, as physical numbers at the three wavelengths of the picture. Written by ../matter.ts beside the scene file, one line a substance.
use crate::m::*;

/// How light meets the skin of a thing.
#[derive(Clone, Copy, PartialEq, Debug)]
pub enum Skin {
    /// Light turns round inside the first grains: soil, dull rock, dry crust, thin sheets that let light through.
    Dull,
    /// A smooth border with a body behind it: glass, silicone, wax, ice, melt.
    Clear,
    /// Free electrons, under an oxide film.
    Metal,
    /// No border at all: dust or glowing gas.
    Cloud,
    /// A film thinner than a hair: two borders whose waves add.
    Film,
}

#[derive(Clone, Copy, Debug)]
pub struct Stuff {
    pub skin: Skin,
    pub refl: V,
    pub refl2: V,
    pub tran: V,
    /// Size of the patches of the second colour, m, and how sharp they are.
    pub patch: f32,
    pub sharp: f32,
    pub rough: f32,
    pub ior: f32,
    /// Loss and scatter inside, per metre, and how far forward scatter goes.
    pub lose: V,
    pub scat: V,
    pub g: f32,
    /// Flow lines: strength and lines per metre.
    pub flow: f32,
    pub lines: f32,
    /// Relief finer than the mesh: height over width, and width in m.
    pub bump: f32,
    pub grain: f32,
    /// Metal: index and loss. Film: index and loss of the oxide.
    pub n: V,
    pub k: V,
    pub fn_: f32,
    pub fk: V,
    /// Light made inside that is not heat, per metre.
    pub line: V,
    /// Cracks that show the hotter inside: width of a plate in m, temperature within.
    pub plate: f32,
    pub inside: f32,
    /// Share of old crust (rust, dust) that grows over the metal or glass.
    pub crust: f32,
    /// The part of heat radiation a dull skin gives: 1 - refl unless told (emissivity at this band).
    pub emis: V,
}

impl Stuff {
    pub fn read(path: &str) -> Vec<Option<Stuff>> {
        let mut out: Vec<Option<Stuff>> = vec![];
        let text = std::fs::read_to_string(path).unwrap_or_default();
        for l in text.lines() {
            let x: Vec<f32> = l.split_whitespace().map(|x| x.parse().unwrap_or(0.0)).collect();
            if x.len() < 47 { continue; }
            let id = x[0] as usize;
            while out.len() <= id { out.push(None); }
            let v = |i: usize| V(x[i], x[i + 1], x[i + 2]);
            let skin = match x[1] as u32 { 1 => Skin::Clear, 2 => Skin::Metal, 3 => Skin::Cloud, 4 => Skin::Film, _ => Skin::Dull };
            out[id] = Some(Stuff { skin, refl: v(2), refl2: v(5), tran: v(8), patch: x[11], sharp: x[12], rough: x[13], ior: x[14], lose: v(15), scat: v(18), g: x[21], flow: x[22], lines: x[23], bump: x[24], grain: x[25], n: v(26), k: v(29), fn_: x[32], fk: v(33), line: v(36), plate: x[39], inside: x[40], crust: x[41], emis: v(42) });
        }
        out
    }
}

/// Planck's law, W per m2, steradian and micrometre.
pub fn planck(um: f32, t: f32) -> f32 {
    if t < 20.0 { return 0.0; }
    let x = 14387.77 / (um as f64 * t as f64);
    (1.191043e8 / (um as f64).powi(5) / (x.exp() - 1.0)) as f32
}

/// Share of light sent back at a clear border. c: cosine on the near side; eta: near index over far index.
pub fn border(c: f32, eta: f32) -> (f32, f32) {
    let q = 1.0 - eta * eta * (1.0 - c * c);
    if q <= 0.0 { return (1.0, 0.0); }
    let t = q.sqrt();
    let a = (eta * c - t) / (eta * c + t);
    let b = (c - eta * t) / (c + eta * t);
    (0.5 * (a * a + b * b), t)
}

type C = (f32, f32);
fn cm(a: C, b: C) -> C { (a.0 * b.0 - a.1 * b.1, a.0 * b.1 + a.1 * b.0) }
fn ca(a: C, b: C) -> C { (a.0 + b.0, a.1 + b.1) }
fn cs(a: C, b: C) -> C { (a.0 - b.0, a.1 - b.1) }
fn cd(a: C, b: C) -> C { let d = (b.0 * b.0 + b.1 * b.1).max(1e-30); ((a.0 * b.0 + a.1 * b.1) / d, (a.1 * b.0 - a.0 * b.1) / d) }
fn cq(a: C) -> C { let r = (a.0 * a.0 + a.1 * a.1).sqrt(); let x = ((r + a.0) * 0.5).max(0.0).sqrt(); let y = ((r - a.0) * 0.5).max(0.0).sqrt(); (x, if a.1 < 0.0 { -y } else { y }) }

/// Reflection from a film of index f and thickness d (nm) on a body of index b, met from air at cosine c: Airy's sum of all the waves inside, both polarisations.
pub fn airy(c: f32, um: f32, f: C, d: f32, b: C) -> f32 {
    let s2 = 1.0 - c * c;
    let a: C = (1.0, 0.0);
    let cf = cq(cs((1.0, 0.0), cd((s2, 0.0), cm(f, f))));
    let cb = cq(cs((1.0, 0.0), cd((s2, 0.0), cm(b, b))));
    let ph = cm(f, cf);
    let w = 4.0 * std::f32::consts::PI * d * 1e-3 / um;
    let e = (-w * ph.1.max(0.0)).exp();
    let turn = (e * (w * ph.0).cos(), e * (w * ph.0).sin());
    let one = |r1: C, r2: C| { let x = cm(r2, turn); let r = cd(ca(r1, x), ca((1.0, 0.0), cm(r1, x))); r.0 * r.0 + r.1 * r.1 };
    let rs = |n1: C, c1: C, n2: C, c2: C| cd(cs(cm(n1, c1), cm(n2, c2)), ca(cm(n1, c1), cm(n2, c2)));
    let rp = |n1: C, c1: C, n2: C, c2: C| cd(cs(cm(n2, c1), cm(n1, c2)), ca(cm(n2, c1), cm(n1, c2)));
    let c0 = (c, 0.0);
    (0.5 * (one(rs(a, c0, f, cf), rs(f, cf, b, cb)) + one(rp(a, c0, f, cf), rp(f, cf, b, cb)))).clamp(0.0, 1.0)
}
/// The same, averaged over the width of each of the three colours, as a camera's filters do.
pub fn airy3(c: f32, um: V, wide: f32, n: f32, k: V, d: f32, bn: V, bk: V) -> V {
    let one = |i: usize| { let mut s = 0.0; for j in 0..5 { let l = um[i] * (1.0 + wide * (j as f32 - 2.0) / 2.0); s += airy(c, l, (n, k[i]), d, (bn[i], bk[i])); } s / 5.0 };
    V(one(0), one(1), one(2))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test] fn heat_adds_up_to_stefan_and_boltzmann() {
        let t = 900.0; let (mut s, n) = (0.0f64, 20000);
        for i in 0..n { let u = 0.3 + 120.0 * (i as f64 + 0.5) / n as f64; s += planck(u as f32, t) as f64 * 120.0 / n as f64; }
        let want = 5.670374e-8 * (t as f64).powi(4) / std::f64::consts::PI;
        assert!((s / want - 1.0).abs() < 0.01, "{} {}", s, want);
    }
    #[test] fn no_film_is_a_bare_border() {
        let c = 0.6; let bare = border(c, 1.0 / 1.5).0; let film = airy(c, 0.55, (1.5, 0.0), 0.0, (1.5, 0.0));
        assert!((bare - film).abs() < 1e-4);
    }
    #[test] fn a_half_wave_film_vanishes_and_a_quarter_wave_film_does_most() {
        let g = (1.5, 0.0); let f = (2.4, 0.0); let bare = airy(1.0, 0.55, f, 0.0, g);
        let half = airy(1.0, 0.55, f, 550.0 / 2.0 / 2.4, g); let quarter = airy(1.0, 0.55, f, 550.0 / 4.0 / 2.4, g);
        assert!((bare - half).abs() < 1e-3); assert!(quarter > 3.0 * bare);
    }
    #[test] fn iron_goes_from_straw_to_blue_as_its_film_grows() {
        let (um, n, k) = (V(0.61, 0.55, 0.465), V(2.88, 2.95, 2.6), V(3.05, 2.93, 2.8)); let r = |d| airy3(1.0, um, 0.08, 2.4, V(0.02, 0.05, 0.2), d, n, k);
        let (straw, blue) = (r(28.0), r(62.0)); assert!(straw.0 > straw.2, "{:?}", straw); assert!(blue.2 > blue.0, "{:?}", blue);
    }
}
