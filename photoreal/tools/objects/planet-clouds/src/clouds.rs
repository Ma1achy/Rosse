//! Clouds by cause. `column` turns the weather at a place into three layers (low, deep or frontal, ice), with the patterns
//! each kind of air makes; pages store columns at several sizes; `ext` adds the solid detail at a point of space.
use crate::m::{mix, smooth, par, P}; use crate::noise::*; use crate::weather::*;
/// low base, top, extinction; deep base, top, extinction; ice base, top, extinction (km, 1/km); heaped share deep, heaped share low, rain.
pub const K: usize = 12;
pub type Col = [f32; K];
pub struct Sky { pub fine: Fine, pub model: Model, pub r: f64, pub land: Land, pub pages: Vec<Page>, pub kind: u32 }
pub struct Land { pub w: usize, pub d: Vec<f32> }
impl Land {
    pub fn read(&self, d: V) -> [f32; 6] { let (w, h) = (self.w, self.w / 2); let x = (d[1].atan2(d[0]).to_degrees() + 180.0) / 360.0 * w as f64 - 0.5; let y = (90.0 - d[2].clamp(-1.0, 1.0).asin().to_degrees()) / 180.0 * h as f64 - 0.5; let (i, j) = (x.floor(), y.floor()); let (fx, fy) = ((x - i) as f32, (y - j) as f32);
        let (i0, i1) = ((i as i64).rem_euclid(w as i64) as usize, (i as i64 + 1).rem_euclid(w as i64) as usize); let (j0, j1) = ((j as i64).clamp(0, h as i64 - 1) as usize, (j as i64 + 1).clamp(0, h as i64 - 1) as usize); let mut o = [0f32; 6];
        for k in 0..6 { let g = |x: usize, y: usize| self.d[(y * w + x) * 6 + k]; o[k] = (g(i0, j0) * (1.0 - fx) + g(i1, j0) * fx) * (1.0 - fy) + (g(i0, j1) * (1.0 - fx) + g(i1, j1) * fx) * fy; } o }
}
/// A square of columns about a centre, equal distances outward (azimuthal equidistant), texel in km.
pub struct Page { pub c: V, e: V, n: V, pub texel: f64, pub size: usize, r: f64, d: Vec<f32> }
impl Page {
    #[inline] pub fn at(&self, d: V) -> Option<(f64, f64)> {
        let (x, y, z) = (dot(d, self.e), dot(d, self.n), dot(d, self.c)); let s = (x * x + y * y).sqrt(); if z < -0.2 { return None } let k = if s < 1e-9 { 1.0 } else { s.atan2(z) / s } * self.r / self.texel; let h = self.size as f64 * 0.5; let (u, v) = (x * k + h - 0.5, y * k + h - 0.5);
        if u < 1.0 || v < 1.0 || u >= h * 2.0 - 2.0 || v >= h * 2.0 - 2.0 { None } else { Some((u, v)) }
    }
    #[inline] pub fn read(&self, u: f64, v: f64) -> Col {
        let (i, j) = (u as usize, v as usize); let (fx, fy) = ((u - i as f64) as f32, (v - j as f64) as f32); let o = (j * self.size + i) * K; let (a, b) = (&self.d[o..o + 2 * K], &self.d[o + self.size * K..o + self.size * K + 2 * K]); let (w0, w1, w2, w3) = ((1.0 - fx) * (1.0 - fy), fx * (1.0 - fy), (1.0 - fx) * fy, fx * fy); let mut c = [0f32; K];
        for k in 0..K { c[k] = a[k] * w0 + a[k + K] * w1 + b[k] * w2 + b[k + K] * w3; } c
    }
}
/// Mean optical depth that sends back as much light as cloud of depth t over a share f of the ground: keeps the albedo between levels.
#[inline] fn blend(t: f32, f: f32) -> f32 { let a = f.clamp(0.0, 1.0) * t / (t + 9.0); 9.0 * a / (1.0 - a) }
/// Streaks along a direction: the mean of the same noise at several places along the wind.
fn streak(p: V, along: V, len: f64, long: f64, cut: f64, h: f64, s: u32) -> f32 { let n = 7; let mut a = 0.0; for i in 0..n { let q = add(p, along, (i as f64 / (n - 1) as f64 - 0.5) * len); a += fbm(q, long, 0.4, cut, h, s).0; } a / (n as f32).sqrt() * 1.25 }

impl Sky {
    pub fn add_page(&mut self, c: V, half: f64, size: usize) { let (e, n) = frame(c); let mut p = Page { c, e, n, texel: 2.0 * half / size as f64, size, r: self.r, d: vec![0f32; size * size * K] }; let out = P(p.d.as_mut_ptr()); let h = size as f64 * 0.5; let me = &*self; let tx = p.texel;
        par(size, |j| { let row = out.slice(j * size * K, size * K); let mut f = [0f32; C]; for i in 0..size { let (x, y) = ((i as f64 + 0.5 - h) * tx / me.r, (j as f64 + 0.5 - h) * tx / me.r); let t = (x * x + y * y).sqrt(); if t > 1.75 { continue } let k = if t < 1e-12 { 1.0 } else { t.sin() / t }; let d = add(add([c[0] * t.cos(), c[1] * t.cos(), c[2] * t.cos()], e, x * k), n, y * k); me.fine.read(d, &mut f); row[i * K..(i + 1) * K].copy_from_slice(&me.column(d, tx, &f)); } });
        self.pages.push(p); self.pages.sort_by(|a, b| a.texel.partial_cmp(&b.texel).unwrap()); }
    #[inline] pub fn read(&self, d: V) -> (Col, f64) { for p in &self.pages { if let Some((u, v)) = p.at(d) { return (p.read(u, v), p.texel) } } ([0.0; K], 1e9) }

    pub fn column(&self, d: V, tx: f64, f: &[f32; C]) -> Col {
        let r = self.r; let p = sc(d, r); let land = self.land.read(d); let hgt = (land[0] * 1e-3).max(0.0); let sea = if land[0] < 0.0 { 1.0f32 } else { 0.0 };
        let xl = sc([f[ch::XL] as f64, f[ch::XL + 1] as f64, f[ch::XL + 2] as f64], r); let xh = sc([f[ch::XH] as f64, f[ch::XH + 1] as f64, f[ch::XH + 2] as f64], r); let cut = tx * 1.0;
        let (e, n) = frame(d); let al = |u: f32, v: f32| { let s = ((u * u + v * v) as f64).sqrt().max(0.5); add(sc(e, u as f64 / s), n, v as f64 / s) }; let (wl, wh) = (al(f[ch::UL], f[ch::UL + 1]), al(f[ch::UH], f[ch::UH + 1])); let spl = (f[ch::UL].powi(2) + f[ch::UL + 1].powi(2)).sqrt();
        // Gaussian fields, variance 1: carried by the low air, by the high air, and standing where the eddies are young
        let gl = fbm(xl, 620.0, 110.0, cut, 0.4, 11).0; let gh = fbm(xh, 800.0, 120.0, cut, 0.4, 12).0; let (gm, vm) = fbm(p, 170.0, 0.35, cut, 0.46, 13); let warp = |a: f64, l: f64, s: u32| -> V { [p[0] + a * noise(sc(p, 1.0 / l), s) as f64, p[1] + a * noise(sc(p, 1.0 / l), s + 1) as f64, p[2] + a * noise(sc(p, 1.0 / l), s + 2) as f64] };
        let (rh0, rh1, rh2, rh3) = (f[ch::RH], f[ch::RH + 1], f[ch::RH + 2], f[ch::RH + 3]); let mut c = [0f32; K];
        // ---- hurricane, in its own polar frame
        let mut hur = 0f32; let (mut ht, mut hi_, mut htop) = (0f32, 0f32, 0f32);
        for s in &self.model.storms { let q = dot(d, s.c); if q < 0.985 { continue } let rr = q.acos() * r; let x = (rr / (s.rm * 1e-3 * s.size)) as f32; if x > 26.0 { continue } let (ce, cn) = frame(s.c); let th = dot(d, cn).atan2(dot(d, ce)) as f32 * s.sign as f32; let g = gm;
            // bands wind inward as logarithmic spirals of 10 to 20 degrees; rough at every scale; more to the front right
            let ph = th + (x + 0.35).ln() / 0.27 + 0.35 * gl; let b1 = (0.5 + 0.5 * (ph * 1.0).cos()).powf(1.4); let b2 = 0.5 + 0.5 * (ph * 3.0 + 1.3 * gl + 0.5 * g).cos(); let band = (0.62 * b1 + 0.38 * b2) as f32;
            let eye = smooth(0.40, 0.95, x + 0.10 * g * smooth(0.0, 0.8, x)); let wall = (-((x - 1.35) / 0.75).powi(2)).exp(); let cdo = 1.0 - smooth(3.6, 7.8, x + 1.0 * (band - 0.5) + 0.75 * g + 0.8 * gl);
            let out = smooth(1.5, 4.0, x) * (1.0 - smooth(9.0, 21.0, x)); let a = (band - 0.60) * 2.6 + 0.62 * g - 0.055 * (x - 5.0); let rb = soft(a, vm * 0.4) * out;
            ht += eye * (70.0 * wall + 30.0 * cdo * (0.45 * g).exp()) + 45.0 * rb; hi_ += eye * (9.0 * cdo + 3.2 * smooth(0.15, 0.95, 0.5 * band + 0.45 + 0.22 * streak(p, unit(add(cross(s.c, d), d, 0.0)), 160.0, 60.0, cut, 0.3, 91)) * (1.0 - smooth(6.0, 17.0, x + 2.0 * gl)));
            htop = htop.max(16.2 * cdo.max(wall) - 1.6 * smooth(0.0, 1.6, 1.8 - x) * (1.0 - wall) + 0.5 * g * (1.0 - cdo * 0.5)).max(rb.min(1.0) * 12.5); hur = hur.max(1.0 - smooth(9.0, 22.0, x)); }
        let calm = 1.0 - 0.9 * hur;
        // ---- low cloud. Sheets under a strong inversion in sinking air, closed cells; broken by cold air over warm water into open cells
        let lts = f[ch::LTS]; let sink = smooth(-0.03, 0.05, f[ch::OM]) * (1.0 - smooth(0.55, 0.9, rh1)); let cold = smooth(6.5, 11.0, f[ch::DT]) * smooth(5.0, 10.0, spl) * sea; let sheet = smooth(18.0, 24.0, lts) * sink * (0.35 + 0.65 * sea) * smooth(0.6, 0.9, rh0);
        let polar = smooth(0.80, 1.0, rh0) * (1.0 - smooth(268.0, 283.0, f[ch::TS])) * 0.30 * (0.3 + 0.7 * smooth(0.3, 0.8, rh1)); let warm = smooth(283.0, 296.0, f[ch::TS]);
        let cover = (0.86 * sheet * (1.0 - 0.45 * cold) + 0.52 * cold * (1.0 - sheet) + 0.7 * polar + 0.16 * (1.0 - warm) * smooth(0.6, 0.95, rh0) + (0.24 * sea + 0.17 * (1.0 - sea) * smooth(0.45, 0.8, rh0)) * mix(0.75, 1.0, warm) + 0.40 * smooth(0.6, 0.95, rh1) * (1.0 - warm) + 0.22 * smooth(0.02, 0.3, f[ch::W]) * (1.0 - 0.7 * warm)).clamp(0.0, 0.94) * calm;
        let closed = smooth(-0.35, 0.35, sheet * 1.6 - cold * 0.8 - 0.4 + 0.25 * gl) ; let size = mix(26.0, 38.0, cold) as f64; let q = warp(size * 0.33, size * 1.3, 31); let q = { let w = fbm(p, size * 0.45, size * 0.05, cut, 0.4, 37).0 as f64 * size * 0.07; [q[0] + w, q[1] - w, q[2] + w] };
        let far = smooth(0.18, 0.45, (tx / size) as f32); let (f1, f2, _) = if far < 1.0 { worley(sc(q, 1.0 / size), 5) } else { (0.5, 0.7, 0) }; let edge = f2 - f1; let cell_c = (smooth(0.0, 0.42, edge) - 0.62) * 2.2 * (1.0 - far); let cell_o = (1.0 - smooth(0.05, 0.42, edge) - 0.42) * 2.4 * (1.0 - far);
        // small cumulus: clusters, and lines along the wind when it blows
        let street = smooth(6.0, 12.0, spl) * (1.0 - closed); let gs = if street > 0.02 && tx < 9.0 { mix(gm, streak(p, wl, 26.0, 9.0, cut, 0.25, 41), street * 0.55) } else { gm }; let heap = 1.0 - closed;
        let g = mix(0.52 * gs + 0.45 * gl + cell_o * mix(0.35, 1.0, cold), 0.42 * gm + 0.45 * gl + cell_c, closed); let sd = mix(0.85, 0.9, closed); let a = g / sd + quantile(cover); let vlo = vm * 0.35; let am = soft(a, vlo); let share = cdf(a / vlo.max(1e-4).sqrt()).max(1e-3); let ai = am / share;
        let base = mix(0.45 + 1.5 * (1.0 - rh0).clamp(0.0, 0.6), 0.55, closed).max(0.25) + hgt; let deep_ = mix(0.35 + 0.95 * ai.min(1.6) * mix(1.0, 1.5, cold), 0.16 + 0.24 * ai.min(1.5), closed); let ti = mix(16.0 * ai.powf(1.1) * mix(1.0, 1.5, cold), 13.0 * ai.powf(0.9), closed) * (0.35 * gm - 0.06).exp();
        let tl = blend(ti, share); c[0] = base; c[1] = base + deep_; c[2] = tl / deep_; c[10] = heap;
        // ---- fronts and lifted air: water the simulation condensed along each parcel's path
        let w = [f[ch::W], f[ch::W + 1], f[ch::W + 2], f[ch::W + 3]]; let lw = (w[0] * 0.5 + w[1] + w[2]) * calm * (1.0 - 0.9 * smooth(289.0, 297.0, f[ch::TS])); let tex = 0.50 * gm + 0.42 * gl + 0.2 * gh; let rh = 0.55 * smooth(0.80, 1.0, rh1) + 0.45 * smooth(0.78, 1.0, rh2);
        let af = 1.05 * (lw.max(1e-5) * 9.0).ln().clamp(-5.0, 2.2) * 0.62 + 0.95 * (rh - 0.36) + tex * 1.05; let fr = soft(af, vm * 0.28); let tf = (13.0 * fr * (0.55 * fr.min(2.4)).exp()).min(140.0);
        let topf = (3.2 * w[1] + 6.2 * w[2] + 9.6 * w[3] + 0.02 * 5.0) / (w[1] + w[2] + w[3] + 0.02) + 0.9 * (fr - 0.6).clamp(-1.0, 1.4) + 0.5 * gm; let trop = 8.6 + 6.6 * smooth(278.0, 300.0, f[ch::TS]);
        // ---- deep convection: clusters of towers under spreading ice
        let cr = 1.2 * f[ch::CR] + (22.0 * w[2] + 14.0 * w[1] + 10.0 * w[3]) * smooth(291.0, 298.0, f[ch::TS]); let conv = 0.46 * (1.0 - (-(cr / 13.0).powf(1.2)).exp()) * smooth(0.45, 0.9, rh1) * calm; let mut td = 0f32; let mut ad = 0f32; let mut dtop = 0f32; let mut lump = 0f32;
        if conv > 0.01 { let gc = fbm(warp(22.0, 90.0, 51), 330.0, 40.0, cut, 0.55, 52).0; let z = -quantile(conv); let core = gc * 0.86 + 0.50 * gm - z; let (b1, _, _) = worley(sc(warp(3.0, 14.0, 57), 1.0 / 17.0), 58); lump = (0.62 - b1).max(-0.3) * (1.0 - smooth(4.0, 9.0, tx as f32)); let co = soft(core + 0.55 * lump, vm * 0.25); td = 75.0 * co.min(1.6) * (1.0 + 0.6 * lump);
            let anv = gc * 0.92 + 0.38 * gh + 0.13 * streak(p, wh, 90.0, 36.0, cut, 0.35, 61) - z + 0.42; ad = 7.5 * soft(anv, 0.02 + vm * 0.02).powf(1.3); dtop = trop * (0.80 + 0.20 * smooth(0.0, 0.7, co)) + 1.3 * lump * smooth(0.2, 0.9, co); if co < 0.35 { dtop = dtop.min(3.0 + 26.0 * co) } }
        let tm = tf + td + ht; if tm > 0.02 { let wa = [tf / tm, td / tm, ht / tm]; let b = mix(mix(1.4, 0.8, warm), 2.6, smooth(0.0, 0.7, (w[2] + w[3]) / (w[0] + w[1] + w[2] + w[3] + 1e-4) - 0.5)); c[3] = wa[0] * b + (wa[1] + wa[2]) * 0.7 + hgt; let t = wa[0] * topf.clamp(b + 0.7, trop) + wa[1] * dtop + wa[2] * htop.max(3.0); c[4] = t.max(c[3] + 0.5); c[5] = tm / (c[4] - c[3]); c[9] = (wa[0] * 0.35 + wa[1] + wa[2] * 0.6).min(1.0); }
        // ---- ice streaks: moist upper air, ahead of fronts, off the anvils, combed by the jet
        let st = streak(p, wh, 170.0, 42.0, cut, 0.32, 71); let ic = 1.25 * (rh3 - 0.86) * 5.0 + 0.8 * (w[3].max(1e-5) * 22.0).ln().clamp(-3.0, 1.6) * 0.8 + 0.55 * gh + 0.62 * st + 0.18 * gm - 0.05; let ti = 1.15 * soft(ic, 0.02 + vm * 0.1) * calm;
        let hi = ti.min(4.0) + ad + hi_; if hi > 0.004 { let top = (ti * (trop - 1.4 + 0.5 * gh) + ad * (trop + 0.1) + hi_ * htop.max(13.0)) / hi.max(1e-4); let top = if ad + hi_ > 0.3 { top.max(c[4] * smooth(4.0, 12.0, c[4]) + 0.15 * smooth(4.0, 12.0, c[4])) } else { top }; let th = 0.5 + 1.6 * (hi / (hi + 2.0)); c[6] = top - th; c[7] = top; c[8] = hi / th; }
        c[11] = td + 0.6 * ht; c
    }
    /// Extinction at a point, 1/km: droplets and crystals. `foot` is the size being resolved there, km.
    #[inline] pub fn ext(&self, p: V, foot: f64) -> (f32, f32, Col, f64) {
        let rr = dot(p, p).sqrt(); let z = (rr - self.r) as f32; let d = sc(p, 1.0 / rr); let (mut c, mut tx) = self.read(d); if tx > 1e8 { return (0.0, 0.0, c, tx) }
        let near = foot < 1.2 && (z < c[1].max(c[4]) + 0.9 && (c[2] > 0.0 || c[5] > 0.0)); let mut zz = z;
        if near { // solid billows: round lumps push the surface out, and it is the place of reading that moves, so no water is made or lost
            let big = smooth(3.0, 9.0, c[4] - c[3]) * smooth(0.5, 6.0, c[5] * (c[4] - c[3])); let l0 = mix(0.9, 3.2, big) as f64; let mut l = l0; let mut am = 0.0f64; let mut a = 1.0f64; let mut v = [0f64; 3]; let mut o = 0;
            while l > foot * 1.5 && o < 6 { let fade = ((l / foot - 1.5) / 1.5).clamp(0.0, 1.0); let q = sc(p, 1.0 / l); let (f1, _, id) = worley([q[0] + 5.1 * o as f64, q[1], q[2] - 3.3 * o as f64], 900 + o); let b = (0.55 - f1) as f64 * fade * a; am += b; if o < 3 { let h = id; v[0] += b * ((h & 255) as f64 / 127.0 - 1.0); v[1] += b * ((h >> 8 & 255) as f64 / 127.0 - 1.0); v[2] += b * ((h >> 16 & 255) as f64 / 127.0 - 1.0); } a *= 0.52; l /= 2.1; o += 1; }
            let hs = c[10].max(big) as f64; let amp = l0 * mix(0.22, 0.62, hs as f32) as f64; zz = z - (am * amp) as f32; if hs > 0.1 { let s = amp * 0.8 * hs; let q = [p[0] + v[0] * s, p[1] + v[1] * s, p[2] + v[2] * s]; let (c2, t2) = self.read(sc(q, 1.0 / dot(q, q).sqrt())); if t2 < 1e8 { c = c2; tx = t2; } } }
        let e = |b: f32, t: f32, k: f32, soft_b: f32, soft_t: f32| -> f32 { if k <= 0.0 || zz <= b || zz >= t { return 0.0 } let h = t - b; let x = zz - b; let y = t - zz; k * (x / (soft_b * h)).min(1.0) * (y / (soft_t * h)).min(1.0) * 1.0 / (1.0 - 0.5 * (soft_b + soft_t)) };
        let lo = e(c[0], c[1], c[2], 0.12, mix(0.18, 0.30, c[10])); let de = e(c[3], c[4], c[5], 0.10, 0.12);
        let hi = if c[8] > 0.0 && z > c[6] && z < c[7] { let x = (z - c[6]) / (c[7] - c[6]); c[8] * 6.0 * x * (1.0 - x) } else { 0.0 };
        let ice = smooth(6.0, 10.0, z); (lo + de * (1.0 - ice), hi + de * ice, c, tx)
    }
}
