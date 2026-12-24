// Air of any make-up as one layer: gas and haze given by their depth at the three wavelengths. Light scattered once in closed form, the rest as an even part.
use crate::m::*;
use crate::stuff::planck;

pub struct Air {
    pub sun: V,
    /// Starlight above the air, W per m2 and micrometre, and what is left of it at the ground.
    pub top: V,
    pub e: V,
    pub gas: V,
    pub haze: V,
    pub white: V,
    pub g: f32,
    /// Height in which the air thins by e, m.
    pub h: f32,
    /// Light with no star: air glow, far lights.
    pub night: V,
    /// Kelvin of the air, and the wavelengths: air that absorbs also shines.
    pub warm: f32,
    pub um: V,
    pub cloud: f32,
    pub seed: f32,
    share: f32,
    /// Seen from the edge of the air: low lines of sight meet air whose light came the long way round (reddened), high ones air that is still lit straight. Shape by eye (OURS).
    high: bool,
}
fn hg(g: f32, c: f32) -> f32 { 0.0795775 * (1.0 - g * g) / (1.0 + g * g - 2.0 * g * c).max(1e-5).powf(1.5) }
/// Air passed on a slant over air passed straight up (Kasten and Young 1989, from memory).
fn slant(s: f32) -> f32 { let el = s.clamp(0.0, 1.0).asin().to_degrees(); 1.0 / (s.max(0.0) + 0.50572 * (el + 6.07995).powf(-1.6364)) }
impl Air {
    pub fn new(sun: V, top: V, gas: V, haze: V, white: V, g: f32, h: f32, night: V, warm: f32, um: V, cloud: f32, seed: f32) -> Air {
        let low = sun.2.asin().to_degrees();
        let share = if low >= 0.0 { 1.0 } else { 10f32.powf(low * 0.42) }; // twilight after sunset: a fit by eye to its first ten degrees (OURS)
        let t = gas + haze;
        let e = if low > -0.27 { top * (t * -slant(sun.2)).exp() } else { V::all(0.0) };
        Air { sun, top, e, gas, haze, white, g, h, night, warm, um, cloud, seed, share, high: false }
    }
    /// Seen from above most of the air: things here have the whole star, the air below has its last light.
    pub fn dusk(&mut self, share: f32) { self.share = share; self.e = self.top; self.high = true; }
    pub fn clear(&self, d: V) -> V {
        let (mv, m0) = (slant(d.2), if self.high { 1.2 + 15.0 * (-d.2.max(0.0) / 0.055).exp() } else { slant(self.sun.2) }); let c = d.dot(self.sun); let pr = 0.0596831 * (1.0 + c * c); let ph = 0.85 * hg(self.g, c) + 0.15 * hg(-0.2, c);
        let one = |i: usize| { let (r, h) = (self.gas[i], self.haze[i]); let t = r + h; if t < 1e-6 { return self.night[i]; }
            let p = (r * pr + h * self.white[i] * ph) / t; let dm = mv - m0; let way = if dm.abs() < 1e-2 { t * mv * (-t * m0).exp() } else { mv * ((-t * m0).exp() - (-t * mv).exp()) / dm };
            let lost = self.top[i] * self.sun.2.max(0.04) * (1.0 - (-t * m0).exp()); let w = (r + h * self.white[i]) / t; let rest = 0.42 / 3.14159 * lost * w * w * (1.0 - (-t * mv).exp());
            let own = if self.um[1] > 3.0 { planck(self.um[i], self.warm) * (1.0 - (-t * mv).exp()) } else { 0.0 };
            (self.top[i] * p * way + rest) * self.share + own + self.night[i] };
        V(one(0), one(1), one(2))
    }
    fn thick(&self, x: f32, y: f32, n: i32) -> f32 { let w = V(x, y, self.seed); let b = fbm(V(w.0 / 3100.0, w.1 / 1900.0, self.seed), n) + 0.25 * fbm(V(w.0 / 420.0, w.1 / 420.0, 3.0), (n - 2).max(1)); sat((b - 0.42 + 0.85 * self.cloud) * 1.7) }
    pub fn at(&self, d: V) -> V {
        let d = if d.2 < 0.004 { V(d.0, d.1, 0.004).unit() } else { d }; let base = self.clear(d); if self.cloud <= 0.0 || d.2 < 0.012 { return base; }
        let k = 1700.0 / (d.2 + 0.03); let (x, y) = (d.0 * k, d.1 * k); let c = self.thick(x, y, 7); if c <= 0.0 { return base; }
        let l = 260.0; let to = self.thick(x + self.sun.0 * l, y + self.sun.1 * l, 4); let ce = d.dot(self.sun); let e = self.top * (( self.gas + self.haze) * -(0.4 * slant(self.sun.2.max(0.01)))).exp() * self.share;
        let lit = 0.05 + 0.13 * sat(0.8 + 0.4 * c - to) + 0.5 * hg(0.7, ce) * (1.0 - c); let col = e * lit + base * (0.8 - 0.35 * c); mix(base, col, (1.0 - (-2.0 * c * c.sqrt()).exp()) * smooth(0.012, 0.10, d.2))
    }
    /// What a stretch of air takes and gives.
    pub fn between(&self, d: V, t: f32, z: f32) -> (V, V) {
        let a = d.2 / self.h; let x = a * t; let l = (-z.max(0.0) / self.h).exp() * if x.abs() < 1e-3 { t } else { (1.0 - (-x).exp()) / a }; let l = l.max(0.0) / self.h;
        let keep = ((self.gas + self.haze) * -l).exp(); let far = self.clear(V(d.0, d.1, d.2.abs().max(0.02)).unit()); let q = V::all(1.0) - keep; (keep, far * q)
    }
}
