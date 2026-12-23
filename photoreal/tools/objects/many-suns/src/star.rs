//! What a star of given temperature and size sends out, by wavelength: a black body's light and the darkening of its edge.
use crate::air::{NL, V}; use crate::share::Limb;
/// Planck's law per metre of wavelength; lam in micrometres.
pub fn planck(lam: f64, t: f64) -> f64 { 1.191_043e-16 / (lam * 1e-6).powi(5) / ((14_387.77 / (lam * t)).exp() - 1.) }
/// Light through a square metre one astronomical unit away, W/m2 per metre of wavelength. APPROXIMATE: no lines.
pub fn flux(t: f64, radius: f64, lam: &V) -> [f64; NL] { let k = std::f64::consts::PI * (radius / crate::orbit::AU).powi(2); std::array::from_fn(|l| k * planck(lam[l] as f64, t)) }
/// Edge darkening from the cause: a grey outer layer in balance, T^4 = 3/4 Te^4 (depth + 2/3), seen at a slant; fitted by the two-term law with the disc's mean kept.
/// Known fault: real stars are not grey; against the Sun see `tests.rs`.
pub fn grey(lam: f64, t: f64) -> (f64, f64) {
    let i = |mu: f64| -> f64 { let n = 200; let mut s = 0.; for k in 0..n { let x = (k as f64 + 0.5) / n as f64; let d = -mu * (1. - x).ln(); s += planck(lam, t * (0.75 * (d + 2. / 3.)).powf(0.25)) } s / n as f64 }; let c = i(1.);
    let (mut m, mut v) = ([[0f64; 2]; 2], [0f64; 2]); for k in 0..24 { let mu = (k as f64 + 0.5) / 24.; let w = mu; let y = 1. - i(mu) / c; let b = [1. - mu, (1. - mu).powi(2)]; for p in 0..2 { v[p] += w * b[p] * y; for q in 0..2 { m[p][q] += w * b[p] * b[q] } } } let d = m[0][0] * m[1][1] - m[0][1] * m[1][0]; ((v[0] * m[1][1] - v[1] * m[0][1]) / d, (m[0][0] * v[1] - m[1][0] * v[0]) / d) }
/// The Sun's own edge darkening, 0.40 to 1.70 um: two-term fits to Neckel's 2005 law (SECONDHAND, through two transcriptions; past 1.1 um from Allen's points, RECALLED).
const SUN: [(f64, f64, f64); 13] = [(0.40, 0.764, 0.103), (0.45, 0.632, 0.171), (0.50, 0.547, 0.188), (0.55, 0.485, 0.197), (0.60, 0.436, 0.203), (0.65, 0.397, 0.206), (0.70, 0.365, 0.208), (0.80, 0.314, 0.210), (0.90, 0.276, 0.211), (1.00, 0.246, 0.212), (1.099, 0.221, 0.212), (1.50, 0.150, 0.210), (1.70, 0.138, 0.198)];
fn sun(lam: f64) -> (f64, f64) { let l = lam.clamp(0.40, 1.70); let i = SUN.partition_point(|p| p.0 <= l).clamp(1, SUN.len() - 1); let (p, q) = (SUN[i - 1], SUN[i]); let f = (l - p.0) / (q.0 - p.0); (p.1 + (q.1 - p.1) * f, p.2 + (q.2 - p.2) * f) }
/// Any star: the grey law, moved by what the Sun differs from its own grey law at the same place on the black body's curve (wavelength times temperature). OURS.
pub fn limb(t: f64, lam: &V) -> Limb { let mut o = Limb::NONE; for l in 0..NL { let x = lam[l] as f64; let same = (x * t / 5772.).clamp(0.40, 1.70); let (g, h, s) = (grey(x, t), grey(same, 5772.), sun(same)); let (a, b) = (g.0 + s.0 - h.0, g.1 + s.1 - h.1); let k = (0.98 / (a + b)).min(1.); o.a[l] = (a * k) as f32; o.b[l] = (b * k) as f32 } o }
