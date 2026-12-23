// A crag as it stands: rock, with the rubble and the snow that lie on it as bodies of their own, and the colour each spot has from its past.
use crate::{m::*, mass::*, net::*, noise::*, relief::*};
/// Reflectances, linear sRGB: old skin, newly broken, iron stain, wash of black algae. Sources and ranges in the document.
#[derive(Clone, Copy)] pub struct Tones { pub skin: V, pub soft: V, pub fresh: V, pub iron: V, pub black: V, /** how far beds differ */ pub vary: f32, /** share of lichen, and how pale it is */ pub lichen: f32, pub pale: V }
pub const TONES: [Tones; 5] = [
    Tones { skin: V(0.205, 0.200, 0.190), soft: V(0.190, 0.165, 0.130), fresh: V(0.40, 0.355, 0.285), iron: V(0.36, 0.235, 0.120), black: V(0.055, 0.055, 0.053), vary: 0.10, lichen: 0.55, pale: V(0.30, 0.30, 0.28) },
    Tones { skin: V(0.235, 0.220, 0.200), soft: V(0.20, 0.18, 0.155), fresh: V(0.43, 0.39, 0.345), iron: V(0.33, 0.215, 0.125), black: V(0.050, 0.050, 0.048), vary: 0.04, lichen: 0.60, pale: V(0.27, 0.28, 0.24) },
    Tones { skin: V(0.270, 0.145, 0.082), soft: V(0.185, 0.085, 0.050), fresh: V(0.40, 0.235, 0.135), iron: V(0.30, 0.115, 0.050), black: V(0.040, 0.034, 0.032), vary: 0.24, lichen: 0.12, pale: V(0.28, 0.27, 0.20) },
    Tones { skin: V(0.130, 0.125, 0.112), soft: V(0.095, 0.092, 0.084), fresh: V(0.24, 0.225, 0.195), iron: V(0.21, 0.125, 0.060), black: V(0.040, 0.041, 0.038), vary: 0.16, lichen: 0.70, pale: V(0.21, 0.23, 0.13) },
    Tones { skin: V(0.082, 0.076, 0.070), soft: V(0.11, 0.075, 0.055), fresh: V(0.125, 0.12, 0.118), iron: V(0.16, 0.085, 0.045), black: V(0.028, 0.028, 0.027), vary: 0.08, lichen: 0.55, pale: V(0.24, 0.25, 0.20) }];
pub struct Crag { pub mass: Mass, pub tone: Tones, /** how much snow is left: 0 none .. 1 much */ pub snow: f32, /** height above which nothing green grows, m */ pub green: f32, pub sun: V, pub under: f32 }
#[derive(Clone, Copy, PartialEq, Debug)] pub enum What { Rock, Rubble, Snow }
impl Crag {
    fn sun_lost(&self, x: f32, y: f32) -> (f32, f32, f32) { let r = &self.mass.rel; let e = 24.0; let (a, b, c, d) = (r.height(x + e, y), r.height(x - e, y), r.height(x, y + e), r.height(x, y - e)); let (gx, gy) = ((a - b) / (2.0 * e), (c - d) / (2.0 * e)); let hollow = (a + b + c + d) * 0.25 - r.height(x, y); let n = V(-gx, -gy, 1.0).unit(); (gx.hypot(gy), hollow, n.dot(self.sun)) }
    /// Thickness, square to the slope, of old snow and of loose stone at a place in plan, m.
    pub fn cover(&self, x: f32, y: f32) -> (f32, f32) {
        let (s, hollow, lit) = self.sun_lost(x, y); let sd = self.mass.seed; let r = &self.mass.rel; let high = sat((r.height(x, y) - r.lo) / (r.hi - r.lo).max(1.0)); let wob = fbm(V(x / 60.0, y / 60.0, 0.5), 0.6, 0.05, sd + 400);
        // snow: fed by avalanches in hollows, lost to the sun, slides off above about 55 degrees
        let sn = if self.snow > 0.0 { (0.16 * hollow - 1.9 + 3.4 * self.snow + 1.3 * high - 2.0 * lit.max(0.0) + 1.5 * wob) * smooth(1.75, 1.15, s) } else { -1.0 };
        let ru = 2.6 * smooth(0.98, 0.72, s) * (0.75 + 0.5 * wob) + 0.05 * hollow.min(20.0) * smooth(1.25, 0.9, s) - 0.5; (sn.min(4.0), ru) }
    fn bodies(&self, p: V, fp: f32) -> (Ask, What) {
        let a = self.mass.at(p, fp); let r = &self.mass.rel; let m = r.depth(p); if m > 1.0 || m < -8.0 || r.away(p) > 0.0 { return (Ask { v: a.v, safe: if m < -8.0 { a.safe.min((-m - 7.0) * 0.6) } else { a.safe } }, What::Rock) } let (sn, ru) = self.cover(p.0, p.1); let mut o = (a, What::Rock);
        if ru > -0.4 { let sd = self.mass.seed; let mut v = m + ru; for (i, l) in [2.6f32, 1.1, 0.46, 0.19, 0.08, 0.034].iter().enumerate() { let k = smooth(1.5, 3.5, l / fp); if k <= 0.0 { break; } v += 0.42 * l * k * facet(p * (1.0 / l), 1.3, sd + 410 + i as u32); } let safe = v.abs() * 0.3; if v > o.0.v.min(0.0) || (v > 0.0) { if v > 0.0 && a.v <= 0.0 { o = (Ask { v, safe }, What::Rubble); } } o.0.safe = o.0.safe.min(safe); }
        if sn > 0.0 { let v = m + sn + 0.04 * gn(p * 0.8, 5); let safe = v.abs() * 0.4; if v > 0.0 && a.v <= 0.0 { o = (Ask { v, safe }, What::Snow); } o.0.safe = o.0.safe.min(safe); } o }
    /// What a face at p with outward normal n is made of.
    pub fn what(&self, p: V, n: V, fp: f32) -> What { self.bodies(p - n * (0.7 * fp), fp).1 }
    pub fn paint(&self, p: V, n: V, fp: f32) -> (V, f32) {
        let t = &self.tone; let m = &self.mass; let sd = m.seed; let what = self.what(p, n, fp); if what == What::Snow { return (crate::valley::snow_col(p, 0.45, sd + 5), 1.0); }
        let b = m.bed(p); let level = |c: V, k: f32| c * k.max(0.15); let speck = grain(p, 1.3, fp, sd + 420); let drift = fbm(p * (1.0 / 26.0), 0.62, fp / 26.0, sd + 421);
        let old = mix(t.soft, t.skin, smooth(0.25, 0.7, b.hard)); let bed = level(old, 1.0 + t.vary * bell(b.id, 9) * smooth(0.4, 1.5, b.thick / fp));
        if what == What::Rubble { let g = grain(p, 2.4, fp, sd + 422); let c = mix(t.skin, t.fresh, 0.32) * (1.0 + 0.75 * g + 0.25 * drift); let h = p.2; let green = smooth(self.green + 40.0, self.green - 80.0, h + 60.0 * drift) * smooth(0.05, 0.35, drift + 0.25 * gn(p * 0.2, sd + 423)); return (mix(c, V(0.085, 0.092, 0.036) * (1.0 + 0.6 * g), 0.8 * green), 0.0); }
        // scars: a spot is young when the block that stood before it fell lately. Asked for blocks of three sizes; falls come in groups.
        let grp = gn(p * (1.0 / 85.0), sd + 424) + 0.5 * gn(p * (1.0 / 30.0), sd + 425); let mut fresh = 0.0f32; for (l, share) in [(20.0f32, 0.05f32), (8.0, 0.07), (3.4, 0.10), (1.4, 0.10)] { if l < 3.0 * fp { break; } let (h, _) = m.name(p + n * (0.30 * l), l, fp); let u = bit(h, 21); let s = share * (0.25 + 2.6 * smooth(-0.1, 0.7, grp)); if u < s { fresh = fresh.max(1.0 - 0.75 * u / s); } }
        // shelter from rain: is there rock above, close and further up?
        let q = p + n * (1.5 * fp).max(0.25); let mut dry = 0.0f32; for (up, k) in [(1.6f32, 0.45f32), (5.0, 0.35), (13.0, 0.3)] { if up > 1.5 * fp { let o = V(q.0, q.1, q.2 + up); if m.at(o, (up * 0.25).max(fp)).v > 0.0 { dry += k; } } } let dry = sat(dry + smooth(0.0, -0.5, n.2) * 0.4);
        let mut c = bed * (1.0 + 0.34 * drift + 0.30 * speck); let warm = gn(p * (1.0 / 40.0), sd + 426); c = V(c.0 * (1.0 + 0.05 * warm), c.1, c.2 * (1.0 - 0.07 * warm));
        // where no rain washes it, limestone and granite keep the ochre of their iron
        c = mix(c, mix(t.fresh, t.iron, sat(0.45 + 0.8 * drift + 0.3 * warm)), 0.55 * dry * smooth(-0.35, 0.25, drift + 0.5 * warm));
        let inner = mix(t.fresh, t.iron, 0.75 * smooth(0.0, 0.5, gn(p * (1.0 / 7.0), sd + 427) + 0.4 * gn(p * (1.0 / 2.2), sd + 428))) * (1.0 + 0.22 * speck); c = mix(c, inner, 0.85 * fresh);
        // lichen: grey-black crust on rained-on faces, pale and coloured patches near
        let wet = (1.0 - dry) * (1.0 - fresh); let li = smooth(-0.05, 0.45, fbm(p * 0.35, 0.72, fp * 0.35, sd + 429) + 0.25 * drift + 0.35 * (t.lichen - 0.5)); c = mix(c, t.black * 1.9, 0.52 * t.lichen * li * wet); let pa = smooth(0.18, 0.34, fbm(p * 5.0, 0.62, fp * 5.0, sd + 430)) * smooth(0.12, 0.03, fp); c = mix(c, t.pale, 0.55 * pa * t.lichen * wet);
        // water runs from ledges and gullies: narrow, long, broken
        let d = m.rel.drains(p.0, p.1); let seep = smooth(0.12, 0.55, gn(V(p.0 / 9.0, p.1 / 9.0, p.2 / 90.0), sd + 431) + 0.18 * (d.max(1.0) / 900.0).log10().max(-0.5)); let line = smooth(0.0, 0.55, gn(V(p.0 / 1.3, p.1 / 1.3, p.2 / 45.0), sd + 432) + 0.55 * gn(V(p.0 / 3.6, p.1 / 3.6, p.2 / 70.0), sd + 433) + 0.4 * gn(V(p.0 / 0.35, p.1 / 0.35, p.2 / 20.0), sd + 434) * smooth(0.25, 0.08, fp)); let run = seep * line * smooth(0.75, 0.45, n.2) * wet; c = mix(c, t.black, 0.78 * run);
        // ledges: grit, then turf where it is warm enough
        let lie = smooth(0.62, 0.82, n.2); c = mix(c, mix(t.skin, t.fresh, 0.25) * (1.0 + 0.6 * speck), 0.6 * lie); let gr = smooth(self.green + 60.0, self.green - 60.0, p.2 + 70.0 * drift) * smooth(0.50, 0.72, n.2 + 0.25 * speck) * smooth(-0.15, 0.15, drift + 0.3 * gn(p * 0.15, sd + 435)); c = mix(c, V(0.075, 0.085, 0.032) * (1.0 + 0.5 * speck), 0.85 * gr);
        (V(c.0.max(0.012), c.1.max(0.012), c.2.max(0.012)), 0.0)
    }
}
impl Solid for Crag { fn at(&self, p: V, fp: f32) -> Ask { let mut a = self.bodies(p, fp).0; if p.2 < self.under { a.safe = a.safe.max((self.under - p.2) * 0.5); a.v = a.v.min(-1.0); } a } }
pub struct All(pub Vec<Crag>);
impl Solid for All { fn at(&self, p: V, fp: f32) -> Ask { let mut o = Ask { v: -1e9, safe: 1e9 }; for m in &self.0 { let a = m.at(p, fp); o.v = o.v.max(a.v); o.safe = o.safe.min(a.safe); } o } }
impl All { pub fn paint(&self, p: V, n: V, fp: f32) -> (V, f32) { let i = if self.0.len() == 1 { 0 } else { (0..self.0.len()).max_by(|a, b| { let f = |k: usize| { let m = &self.0[k].mass.rel; if m.away(p) > 0.0 { -1e6 - m.away(p) } else { m.depth(p) } }; f(*a).total_cmp(&f(*b)) }).unwrap() }; self.0[i].paint(p, n, fp) } }
/// Layers for a kind of rock: how steep each can stand, how it resists. `big` scales their thickness.
pub fn layers(kind: usize, seed: u32, lo: f32, hi: f32, big: f32) -> Vec<Unit> { let mut o = vec![]; let mut z = lo; let mut i = 0; let mut last = 9u8; while z < hi { let h = hash(i, 71, 9, seed); let r = bit(h, 1); let k = match kind { 0 => if last == 0 { if r < 0.62 { 1 } else if r < 0.80 { 2 } else { 0 } } else if r < 0.8 { 0 } else { 1 }, 2 => if last == 2 { if r < 0.7 { 0 } else { 1 } } else if last == 0 { if r < 0.6 { 2 } else { 1 } } else if r < 0.5 { 0 } else { 2 }, 3 => if r < 0.6 { 1 } else { 0 }, _ => 0u8 }; let q = (0.55 * bell(h, 2)).exp() * big; let (t, deg, hold) = match (kind, k) { (0, 0) => (95.0, 77.0, 1.5), (0, 1) => (38.0, 58.0, 1.0), (0, _) => (13.0, 41.0, 0.8), (2, 0) => (34.0, 83.0, 2.2), (2, 1) => (16.0, 60.0, 1.2), (2, _) => (20.0, 38.0, 0.75), (3, 0) => (40.0, 66.0, 1.2), (3, _) => (40.0, 56.0, 1.0), (1, _) => (200.0, 74.0, 1.45), _ => (24.0, 80.0, 1.7) };
        let stand = (deg + 3.0 * bell(h, 3) as f32).min(84.0f32).to_radians().tan(); o.push(Unit { z, thick: t * q, stand, hold, kind: k }); z += t * q; if kind == 4 { let t = 5.0 * (0.4 * bell(h, 4)).exp() * big; o.push(Unit { z, thick: t, stand: 50f32.to_radians().tan(), hold: 0.9, kind: 2 }); z += t; } last = k; i += 1; } o }
