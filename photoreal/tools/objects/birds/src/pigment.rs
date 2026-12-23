//! What a feather is made of, and the light it sends back at any wavelength. No stored colours: amounts of pigment and layer thickness only.
//! Labels as in birds.md: SEARCH (search summary), PRIOR (memory), OURS (chosen).
use crate::m::*;
/// Amounts against the scattering of clean white barbs (absorption over scattering at 550 nm): dark and rusty melanin, yellow and red carotenoid;
/// `blue`: ordered pores in the barbs that scatter one band back, centred on `peak` nm; `film`: optical thickness in nm of the layer over the barbules (0 = none).
#[derive(Clone, Copy, Debug, PartialEq)] pub struct Pig { pub eu: f32, pub ph: f32, pub ye: f32, pub re: f32, pub blue: f32, pub peak: f32, pub film: f32 }
pub const fn p(eu: f32, ph: f32) -> Pig { Pig { eu, ph, ye: 0.0, re: 0.0, blue: 0.0, peak: 470.0, film: 0.0 } }
pub const fn c(eu: f32, ph: f32, ye: f32, re: f32) -> Pig { Pig { ye, re, ..p(eu, ph) } }
pub const fn sky(eu: f32, blue: f32, peak: f32, ye: f32) -> Pig { Pig { blue, peak, ye, ..p(eu, 0.0) } }
pub const fn film(eu: f32, nm: f32) -> Pig { Pig { film: nm, ..p(eu, 0.0) } }
pub const WHITE: Pig = p(0.0, 0.0); pub const BLACK: Pig = p(26.0, 1.0);
impl Pig {
    pub fn mix(a: &Pig, b: &Pig, t: f32) -> Pig { if t <= 0.0 { return *a; } if t >= 1.0 { return *b; } let l = |x: f32, y: f32| x + (y - x) * t; Pig { eu: l(a.eu, b.eu), ph: l(a.ph, b.ph), ye: l(a.ye, b.ye), re: l(a.re, b.re), blue: l(a.blue, b.blue), peak: if t < 0.5 { a.peak } else { b.peak }, film: if t < 0.5 { a.film } else { b.film } } }
    pub fn dose(&self, k: f32) -> Pig { Pig { eu: self.eu * k, ph: self.ph * k, ye: self.ye * k, re: self.re * k, ..*self } }
    /// Share of light sent back by a thick coat at a wavelength in nm: Kubelka and Munk's closed form. Melanin falls off as an exponential (SEARCH: measured shape; slopes PRIOR), carotenoids stop at an edge (PRIOR).
    pub fn refl(&self, nm: f32) -> f32 {
        let step = |e: f32, w: f32| 1.0 / (1.0 + ((nm - e) / w).exp()); let x = nm - 550.0;
        let k = 0.022 + 0.05 * step(395.0, 14.0) + self.eu * (-x * 0.0036).exp() + self.ph * (-x * 0.0145).exp().min(12.0) + self.ye * step(512.0, 11.0) + self.re * step(584.0, 9.0) + 0.10 * (-((nm - 1450.0) / 60.0).powi(2)).exp() + 0.25 * (-((nm - 1940.0) / 60.0).powi(2)).exp();
        let s = 1.0 + if self.film > 0.0 { 0.0 } else { self.blue } * 6.0 * (-((nm - self.peak) / 52.0).powi(2)).exp(); let a = k / s; 1.0 + a - (a * a + 2.0 * a).sqrt() }
    /// Mirror share of the layer over the barbules at cosine c to its normal: a film of keratin (1.56) on melanin (2.0), two beams plus their crossing. 0 where there is no film.
    pub fn gloss(&self, nm: f32, c: f32) -> f32 { if self.film <= 0.0 { return 0.0; } let n = 1.56f32; let s2 = (1.0 - c * c) / (n * n); let ph = 12.5664 * self.film * (1.0 - s2).sqrt() / nm; let (a, b) = (0.22f32, 0.28f32); // a stack, not one film: stronger and narrower than two beams alone (OURS, after the multilayer account of mallard feathers, SEARCH)
        let two = (a * a + b * b + 2.0 * a * b * ph.cos()) / ((a + b) * (a + b)); two.powi(5) * 0.42 * if self.blue > 0.0 { self.blue } else { 1.0 } }
}
/// Black feathers with a faint gloss: `k` is the share of barbules that hold the layer (1 in `film`).
pub const fn gloss(eu: f32, nm: f32, k: f32) -> Pig { Pig { film: nm, blue: k, ..p(eu, 0.0) } }
/// Three screen channels as short lists of wavelengths. The same feathers are asked again when the band changes; nothing is grown again.
#[derive(Clone, Copy, Debug)] pub struct Bands { pub nm: [[f32; 3]; 3], /** Channels in the heat band show the thing's own glow. */ pub heat: bool, pub name: &'static str }
pub const VISIBLE: Bands = Bands { nm: [[592.0, 612.0, 640.0], [522.0, 545.0, 568.0], [440.0, 458.0, 478.0]], heat: false, name: "visible" };
pub const NEAR_IR: Bands = Bands { nm: [[820.0, 860.0, 900.0], [640.0, 660.0, 680.0], [530.0, 550.0, 570.0]], heat: false, name: "near infrared, red, green" };
pub const ULTRAVIOLET: Bands = Bands { nm: [[522.0, 545.0, 568.0], [440.0, 458.0, 478.0], [340.0, 360.0, 380.0]], heat: false, name: "green, blue, near ultraviolet" };
pub const HEAT: Bands = Bands { nm: [[10500.0; 3], [10500.0; 3], [10500.0; 3]], heat: true, name: "10.5 um" };
impl Bands { pub fn refl(&self, q: &Pig) -> V { let f = |i: usize| self.nm[i].iter().map(|w| q.refl(*w)).sum::<f32>() / 3.0; if self.nm[0][0] > 3000.0 { V::all(0.04) } else { V(f(0), f(1), f(2)) } }
    pub fn gloss(&self, q: &Pig, c: f32) -> V { if self.heat { return V::all(0.0); } let f = |i: usize| self.nm[i].iter().map(|w| q.gloss(*w, c)).sum::<f32>() / 3.0; V(f(0), f(1), f(2)) } }
/// Planck's law, W m^-2 sr^-1 um^-1.
pub fn planck(um: f32, t: f32) -> f32 { let l = um as f64; (1.19104e8 / l.powi(5) / ((14387.77 / (l * t as f64)).exp() - 1.0)) as f32 }
/// Outer temperature of the coat, C: body heat passing out through feathers of thickness `d` m against what wind and radiation carry off. Conductivity 0.035 W/mK (PRIOR), exchange 12 W/m2K (OURS for light wind).
pub fn coat_temp(body: f32, air: f32, d: f32) -> f32 { let (a, b) = (0.035 / d.max(1e-4), 12.0); (body * a + air * b) / (a + b) }
