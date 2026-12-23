//! What is in the air, as properties, and what each band makes of it. Nothing here is a colour until `Band::of` is asked.
use ground_close::m::*;
/// Contents of a cubic metre of air. Water and ice of clouds g/m3 with their mean radius um; rain, snow and hail as rates, mm of water an hour; dust g/m3 with radius um; temperature K.
#[derive(Clone, Copy, Debug, Default)] pub struct Stuff { pub water: f32, pub re: f32, pub ice: f32, pub ri: f32, pub rain: f32, pub snow: f32, pub hail: f32, pub dust: f32, pub rd: f32, pub mist: f32 }
impl Stuff { pub fn add(&mut self, o: &Stuff) { let w = |a: f32, x: f32, b: f32, y: f32| if a + b > 0.0 { (a * x + b * y) / (a + b) } else { x.max(y) }; self.re = w(self.water, self.re, o.water, o.re); self.ri = w(self.ice, self.ri, o.ice, o.ri); self.rd = w(self.dust, self.rd, o.dust, o.rd); self.water += o.water; self.ice += o.ice; self.rain += o.rain; self.snow += o.snow; self.hail += o.hail; self.dust += o.dust; self.mist += o.mist; } }
/// Extinction 1/m and the share scattered, by kind, for three channels. Kinds differ in how they throw light: small drops, rain, ice and snow, dust.
#[derive(Clone, Copy, Debug, Default)] pub struct Opt { pub cloud: V, pub rain: V, pub ice: V, pub dust: V, /** single-scattering albedo of each */ pub wc: V, pub wr: V, pub wi: V, pub wd: V }
impl Opt { pub fn ext(&self) -> V { self.cloud + self.rain + self.ice + self.dust } pub fn all(&self) -> f32 { self.ext().1 } }
/// A band: three wavelengths, um. Above 3 um things also glow. Radar and radio have their own laws below.
#[derive(Clone, Copy, Debug)] pub struct Band { pub name: &'static str, pub um: [f32; 3] }
pub const EYE: Band = Band { name: "visible", um: [0.610, 0.550, 0.465] };
pub const NIR: Band = Band { name: "near infrared", um: [1.60, 1.25, 0.86] };
pub const HEAT: Band = Band { name: "thermal infrared", um: [12.0, 10.8, 8.7] };
/// Imaginary index of water and ice (Hale and Querry 1973; Warren and Brandt 2008: PRIOR, rounded), at um.
const K_WATER: [(f32, f32); 11] = [(0.4, 1.9e-9), (0.55, 2.0e-9), (0.65, 1.6e-8), (0.86, 3.4e-7), (1.25, 1.1e-5), (1.6, 8.5e-5), (2.2, 2.9e-4), (3.7, 3.6e-3), (8.7, 3.8e-2), (10.8, 7.1e-2), (12.0, 0.199)];
const K_ICE: [(f32, f32); 11] = [(0.4, 2.0e-11), (0.55, 2.3e-9), (0.65, 1.4e-8), (0.86, 2.2e-7), (1.25, 1.3e-5), (1.6, 2.7e-4), (2.2, 3.0e-4), (3.7, 7.0e-3), (8.7, 3.7e-2), (10.8, 0.17), (12.0, 0.41)];
/// Mineral dust, Earth's (hematite takes the blue) and Mars's (finer oxides, redder); PRIOR, after Wolff and others 2009 for Mars.
const K_DUST: [(f32, f32); 8] = [(0.4, 6.0e-3), (0.465, 4.2e-3), (0.55, 2.4e-3), (0.61, 1.6e-3), (0.86, 1.1e-3), (1.6, 1.2e-3), (8.7, 0.35), (12.0, 0.18)];
fn look(t: &[(f32, f32)], x: f32) -> f32 { let mut a = t[0]; for &b in t { if b.0 >= x { let f = if b.0 > a.0 { (x - a.0) / (b.0 - a.0) } else { 0.0 }; return (a.1.ln() * (1.0 - f) + b.1.ln() * f).exp(); } a = b; } a.1 }
/// Share of light a particle of radius r (um) scatters, from the path through it (geometric limit, Bohren and Huffman 1983: 1 - w = (1 - exp(-1.7 k r)) / 2).
pub fn albedo(k: f32, r: f32, um: f32) -> f32 { let a = 4.0 * 3.14159 * k / um; 1.0 - 0.5 * (1.0 - (-1.7 * a * r).exp()) }
/// Extinction efficiency by size over wavelength (van de Hulst's form for soft spheres: rises as x^2 when small, settles at 2).
pub fn qext(r: f32, um: f32, n: f32) -> f32 { let rho = 12.566 * r * (n - 1.0) / um; if rho < 0.05 { return 0.5 * rho * rho; } 2.0 - 4.0 / rho * rho.sin() + 4.0 / (rho * rho) * (1.0 - rho.cos()) }
/// Rain: 0.365 R^0.63 per km (Marshall and Palmer 1948 sizes summed; drops.rs agrees within 12 %).
pub fn rain_ext(r: f32) -> f32 { 3.65e-4 * r.max(0.0).powf(0.63) }
pub fn snow_ext(r: f32) -> f32 { 3.3e-3 * r.max(0.0).powf(0.85) }
/// Hail: far fewer, larger bodies; same mass falls eight times wider and five times faster than 1.5 mm drops, so a fortieth the area (DERIVED).
pub fn hail_ext(r: f32) -> f32 { 0.03 * rain_ext(r) * r.max(0.0).powf(0.37) }
impl Band {
    pub fn of(&self, s: &Stuff) -> Opt { let mut o = Opt::default(); let mut x = [[0f32; 3]; 8]; for i in 0..3 { let um = self.um[i];
            if s.water + s.mist > 0.0 { let r = s.re.max(3.0); x[0][i] = 0.75 * qext(r, um, 1.33).min(2.4) * (s.water + s.mist) / r; x[4][i] = albedo(look(&K_WATER, um), r, um); }
            if s.rain > 0.0 { x[1][i] = rain_ext(s.rain); x[5][i] = albedo(look(&K_WATER, um), 700.0, um); }
            let ice = if s.ice > 0.0 { 0.75 * 2.0 * s.ice / (0.917 * s.ri.max(10.0)) } else { 0.0 }; let sn = if s.snow > 0.0 { snow_ext(s.snow) } else { 0.0 } + if s.hail > 0.0 { hail_ext(s.hail) } else { 0.0 }; if ice + sn > 0.0 { x[2][i] = ice + sn; let k = look(&K_ICE, um); x[6][i] = (ice * albedo(k, s.ri.max(10.0), um) + sn * albedo(k, 200.0, um)) / (ice + sn); }
            if s.dust > 0.0 { let r = s.rd.max(0.5); x[3][i] = 0.75 * qext(r, um, 1.5) * s.dust / (2.6 * r); /* the finest dust here is Mars's, with more oxide: some eight times the loss, .97 in red to .8 in blue (after Wolff and others 2009, PRIOR) */ x[7][i] = albedo(look(&K_DUST, um) * if r < 2.5 { 8.0 } else { 1.0 }, r, um); } }
        let v = |a: [f32; 3]| V(a[0], a[1], a[2]); o.cloud = v(x[0]); o.rain = v(x[1]); o.ice = v(x[2]); o.dust = v(x[3]); o.wc = v(x[4]); o.wr = v(x[5]); o.wi = v(x[6]); o.wd = v(x[7]); o }
}
/// Radar: reflectivity, mm6/m3. Rain 200 R^1.6 (Marshall, Langille and Palmer 1955), snow 0.2 of it at 2000 R^2 (Gunn and Marshall 1958, dielectric 0.21), hail 5e5 (R/50)^1.2 (OURS, to give 55 to 65 dBZ), cloud 0.03 w^1.3 (Fox and Illingworth 1997, order). PRIOR.
pub fn radar(s: &Stuff) -> f32 { let mut z = 0.0; if s.rain > 0.0 { z += 200.0 * s.rain.powf(1.6); } if s.snow > 0.0 { z += 420.0 * s.snow.powi(2).min(200.0); } if s.hail > 0.0 { z += 5e5 * (s.hail / 50.0).powf(1.2); } z + 0.03 * s.water.powf(1.3) + 0.01 * s.ice }
/// Loss at 10 GHz, dB per km: 0.0101 R^1.276 (ITU-R P.838, order) and 0.1 dB per g/m3 of cloud.
pub fn radio_loss(s: &Stuff) -> f32 { 0.0101 * s.rain.max(0.0).powf(1.276) + 0.1 * s.water }

/// How rain throws light: once and twice reflected rays through round drops, with Fresnel's shares, for `n` by channel; `soft`: blur in degrees from the star's width and the drops' own waves. Cosine to the
/// light's way -> 1/sr. The forward share (nine tenths, bent by a few degrees or passing at the rim) is a narrow lobe. Geometric optics (Descartes, Airy); exact in place, waves only as blur.
pub struct Bow { t: Vec<V> }
const NB: usize = 3600;
impl Bow { pub fn new(n: [f32; 3], spread: f32, soft: f32) -> Bow { let mut h = vec![[0f64; 3]; NB]; let nb = 40000; for c in 0..3 { for q in 0..5 { let n = (n[c] + spread * (q as f32 - 2.0) * 0.25) as f64; for i in 0..nb { let b2 = (i as f64 + 0.5) / nb as f64; let a = b2.sqrt().asin(); let r = (b2.sqrt() / n).asin(); let (ca, cr) = (a.cos(), r.cos()); let rs = ((ca - n * cr) / (ca + n * cr)).powi(2); let rp = ((n * ca - cr) / (n * ca + cr)).powi(2); for (k, dev) in [(0, std::f64::consts::PI - 2.0 * a), (1, 2.0 * (a - r)), (2, std::f64::consts::PI + 2.0 * a - 4.0 * r), (3, 2.0 * std::f64::consts::PI + 2.0 * a - 6.0 * r)] { let w = |f: f64| match k { 0 => f, 1 => (1.0 - f).powi(2), 2 => (1.0 - f).powi(2) * f, _ => (1.0 - f).powi(2) * f * f }; let p = 0.5 * (w(rs) + w(rp)); let mut t = dev.rem_euclid(std::f64::consts::TAU); if t > std::f64::consts::PI { t = std::f64::consts::TAU - t; } let j = ((t / std::f64::consts::PI * NB as f64) as usize).min(NB - 1); h[j][c] += p / nb as f64 / 5.0; } } } }
        // blur, then over the ring's solid angle; half of what a drop takes is the narrow forward beam (diffraction), kept as extinction's other half and never seen as loss
        let s = soft as f64 / 180.0 * NB as f64; let m = (3.0 * s) as i64; let mut t = vec![V::default(); NB]; for i in 0..NB { let mut o = [0f64; 3]; let mut w = 0.0; for d in -m..=m { let j = i as i64 + d; if j < 0 || j >= NB as i64 { continue; } let g = (-0.5 * (d as f64 / s).powi(2)).exp(); w += g; for c in 0..3 { o[c] += g * h[j as usize][c]; } } let a = |x: f64| (x / NB as f64 * std::f64::consts::PI).cos(); let sr = std::f64::consts::TAU * (a(i as f64) - a(i as f64 + 1.0)); t[i] = V((o[0] / w / sr) as f32, (o[1] / w / sr) as f32, (o[2] / w / sr) as f32); } Bow { t } }
    /// c: cosine between the way the light goes and the way to the eye (1: straight on).
    #[inline] pub fn at(&self, c: f32) -> V { let x = c.max(-1.0).min(1.0).acos() / 3.14159265 * NB as f32 - 0.5; let i = x.max(0.0) as usize; let f = x - i as f32; let j = (i + 1).min(NB - 1); mix(self.t[i.min(NB - 1)], self.t[j], sat(f)) } }
#[inline] pub fn hg(c: f32, g: f32) -> f32 { (1.0 - g * g) / (12.56637 * (1.0 + g * g - 2.0 * g * c).max(1e-6).powf(1.5)) }
/// Cloud drops: forward lobe, a weak back one, and the ring of a thin cloud (fit to Mie averages for 10 um, PRIOR); `soften` 1: as is, less: after several turns.
#[inline] pub fn cloud_phase(c: f32, k: f32) -> f32 { 0.90 * hg(c, 0.86 * k) + 0.10 * hg(c, -0.25 * k) }
