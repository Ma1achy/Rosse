//! What falls, on any world: drop sizes, fall speed, extinction, drying on the way down, bow angles.
//! SI units throughout except rain rate `r`, mm of liquid an hour. Numbers marked PRIOR are typed from memory.
use std::f64::consts::PI;

/// A liquid falling through a gas. `sigma` N/m, `mu` Pa s, `rho` kg/m3, `n` refractive index at 0.45, 0.55 and 0.65 um,
/// `dry` how fast the square of a drop's diameter shrinks in air of zero humidity, m2/s.
#[derive(Clone, Copy, Debug)]
pub struct Fluid { pub name: &'static str, pub g: f64, pub air: f64, pub mu: f64, pub rho: f64, pub sigma: f64, pub n: [f64; 3], pub dry: f64 }
pub const EARTH: Fluid = Fluid { name: "water, Earth", g: 9.81, air: 1.20, mu: 1.81e-5, rho: 998., sigma: 0.0728, n: [1.3390, 1.3345, 1.3312], dry: 1.0e-9 };
/// Methane with dissolved nitrogen near 94 K, 1.47 bar (PRIOR).
pub const TITAN: Fluid = Fluid { name: "methane, Titan", g: 1.352, air: 5.43, mu: 6.2e-6, rho: 500., sigma: 0.0175, n: [1.284, 1.279, 1.276], dry: 1.2e-10 };
/// 75 to 85 % sulphuric acid near 48 km, 1.4 bar, 370 K (PRIOR).
pub const VENUS: Fluid = Fluid { name: "sulphuric acid, Venus", g: 8.87, air: 2.0, mu: 1.9e-5, rho: 1700., sigma: 0.060, n: [1.438, 1.430, 1.427], dry: 6.0e-9 };
/// Ammonia-water slush at about 1.5 bar, 190 K, in hydrogen and helium (PRIOR).
pub const JUPITER: Fluid = Fluid { name: "ammonia mush, Jupiter", g: 24.8, air: 0.24, mu: 7.0e-6, rho: 850., sigma: 0.050, n: [1.345, 1.340, 1.337], dry: 2.0e-9 };
/// Liquid iron near 1 mbar to 1 bar, 2000 K, hydrogen (THEORETICAL). A metal: it mirrors, it has no bow.
pub const IRON: Fluid = Fluid { name: "iron, hot giant", g: 9.0, air: 0.03, mu: 3.6e-5, rho: 7000., sigma: 1.8, n: [0., 0., 0.], dry: 0. };
/// Magnesium silicate glass on a cooler hot giant (THEORETICAL).
pub const GLASS: Fluid = Fluid { name: "silicate glass, hot giant", g: 21.0, air: 0.10, mu: 2.8e-5, rho: 2700., sigma: 0.35, n: [1.580, 1.570, 1.565], dry: 0. };
pub const FLUIDS: [Fluid; 6] = [EARTH, TITAN, VENUS, JUPITER, IRON, GLASS];

impl Fluid {
    /// Size at which weight and surface tension balance, m: drops much larger than a few of these break.
    pub fn capillary(&self) -> f64 { (self.sigma / ((self.rho - self.air) * self.g)).sqrt() }
    /// Largest stable drop, m: Bond number of about 5.6 on the diameter, which gives 6.5 mm on Earth.
    pub fn largest(&self) -> f64 { 2.38 * self.capillary() }
    /// Height over width of a falling drop (Beard and Chuang's trend against Bond number, PRIOR; 1 for small drops).
    pub fn flat(&self, d: f64) -> f64 { let bo = (d / self.capillary()).powi(2); 1. / (1. + 0.158 * bo.powf(0.93)) }
    /// Steady fall speed, m/s: weight against drag, the drag that of a sphere (Clift and Gauvin) times the growth of a flattened drop.
    pub fn fall(&self, d: f64) -> f64 {
        let w = PI / 6. * d.powi(3) * (self.rho - self.air) * self.g; let a = self.flat(d); let area = PI / 4. * d * d * a.powf(-2. / 3.); let mut v = 1f64;
        for _ in 0..60 { let re = (self.air * v * d / self.mu).max(1e-9); let cd = 24. / re * (1. + 0.15 * re.powf(0.687)) + 0.42 / (1. + 42500. * re.powf(-1.16)); let cd = cd * (1. + 0.55 * (1. - a) + 0.9 * (1. - a).powi(2)); v = (v * (2. * w / (self.air * area * cd)).sqrt()).sqrt() } v
    }
    /// Marshall and Palmer's sizes, N = N0 exp(-L D) in m^-4 and 1/m. On other worlds sizes scale with the largest stable drop
    /// and N0 is set so that the asked rate falls (OURS).
    pub fn sizes(&self, r: f64) -> (f64, f64) {
        let l0 = 4100. * r.max(1e-3).powf(-0.21); let k = EARTH.largest() / self.largest(); if (k - 1.).abs() < 1e-9 { return (8.0e6, l0) }
        let l = l0 * k; let want = r * 1e-3 / 3600.; let mut s = 0.; let n = 400; let dm = self.largest(); let h = dm / n as f64; for i in 0..n { let d = (i as f64 + 0.5) * h; s += (-l * d).exp() * PI / 6. * d.powi(3) * self.fall(d) * h } (want / s, l)
    }
    /// Sums over all drops: rate mm/h, liquid kg/m3, extinction 1/m (twice the shadow area), drops a m3 over `over` m, their arrivals a m2 s.
    pub fn sum(&self, r: f64, over: f64) -> Rain { let (n0, l) = self.sizes(r); let n = 600; let h = self.largest() * 1.05 / n as f64; let mut o = Rain::default(); for i in 0..n { let d = (i as f64 + 0.5) * h; let c = n0 * (-l * d).exp() * h; let v = self.fall(d); let m = PI / 6. * d.powi(3); o.rate += c * m * v * 3.6e6; o.liquid += c * m * self.rho; o.ext += 2. * c * PI / 4. * d * d; if d > over { o.count += c; o.hits += c * v } } o }
    /// The liquid lost on a fall of `h` m through air of relative humidity `rh`: share of the rate that still arrives. Drops shrink as D^2 (exact for still drops;
    /// `vent` stands for the wind of their own fall).
    pub fn left(&self, r: f64, h: f64, rh: f64) -> f64 { if self.dry * (1. - rh) <= 0. { return 1. } let (n0, l) = self.sizes(r); let n = 160; let dd = self.largest() / n as f64; let (mut a, mut b) = (0., 0.); for i in 0..n { let d0 = (i as f64 + 0.5) * dd; let v = self.fall(d0); let c = n0 * (-l * d0).exp() * d0.powi(3) * v; a += c; let re = self.air * v * d0 / self.mu; let vent = 0.78 + 0.31 * 0.86 * re.sqrt(); let d2 = d0 * d0 - 1.35 * self.dry * (1. - rh) * vent * h / v; if d2 > 0. { b += c * (d2 / (d0 * d0)).powf(1.5) } } b / a }
    /// Angle of the first (k = 1) or second bow from the point opposite the star, degrees.
    pub fn bow(&self, k: usize, n: f64) -> f64 { if n <= 1. || n * n >= ((k + 1) * (k + 1)) as f64 { return f64::NAN } let kk = k as f64; let ci = ((n * n - 1.) / (kk * (kk + 2.))).sqrt(); let i = ci.acos(); let rr = (i.sin() / n).asin(); let dev = kk * PI + 2. * i - 2. * (kk + 1.) * rr; (dev.to_degrees() - 180.).abs() }
}
#[derive(Default, Debug, Clone, Copy)] pub struct Rain { pub rate: f64, pub liquid: f64, pub ext: f64, pub count: f64, pub hits: f64 }
/// Extinction of rain, 1/km, and back (0.365 R^0.63, the law planet-clouds uses; `sum` agrees with it on Earth).
pub fn ext_of(r: f32) -> f32 { 0.365 * r.max(0.).powf(0.63) }
pub fn rate_of(e: f32) -> f32 { (e.max(0.) / 0.365).powf(1. / 0.63) }
/// Extinction of falling snow, 1/km, for a rate in mm of water an hour: about 3.9 km of sight over 1 mm/h dry flakes; measured spread is a factor of 3 to 10.
pub fn snow_ext(r: f32) -> f32 { 3.3 * r.max(0.).powf(0.85) }
/// Snow the wind lifts from the ground: extinction 1/m at height z, 10 m wind u. Starts near 7 m/s, thins upward as a power of height (PRIOR for exponent and size).
pub fn drift_ext(u: f32, z: f32) -> f32 { if u < 6.5 { return 0. } let c = 0.8e-3 * ((u - 6.5) / 8.).powf(2.2); /* kg/m3 at 1 m */ let k = 1.5 / (917. * 70e-6); /* 1.5 / (rho r) */ c * k * z.max(0.05).powf(-0.9) * (-z / 90.).exp() }
