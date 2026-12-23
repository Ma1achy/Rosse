//! Clouds by cause. `column` turns the weather at a place into three layers (low, deep or frontal, ice), with the patterns
//! each kind of air makes; pages store columns at several sizes; `ext` adds the solid detail at a point of space.
use crate::m::{mix, smooth, par, P}; use crate::noise::*; use crate::weather::*;
/// low base, top, extinction; deep base, top, extinction; ice base, top, extinction (km, 1/km); heaped share deep, heaped share low, rain.
pub const K: usize = 12;
pub type Col = [f32; K];
pub struct Sky { pub fine: Fine, pub model: Model, pub r: f64, pub land: Land, pub pages: Vec<Page>, pub kind: u32, pub top: f64, /** Hours into the stored history. */ pub hours: f64 }
pub struct Land { pub w: usize, pub d: Vec<f32> }
impl Land {
    /// The rain map of planet-surfaces has 100 km texels: smoothed here, so that plants do not end along its squares.
    pub fn new(w: usize, mut d: Vec<f32>) -> Land { let h = w / 2; let r = w / 110; for _ in 0..2 { for y in 0..h { let v: Vec<f32> = (0..w).map(|x| d[(y * w + x) * 6 + 3]).collect(); let mut s: f32 = (0..2 * r + 1).map(|k| v[(k + w - r) % w]).sum(); for x in 0..w { d[(y * w + x) * 6 + 3] = s / (2 * r + 1) as f32; s += v[(x + r + 1) % w] - v[(x + w - r) % w]; } } for x in 0..w { let v: Vec<f32> = (0..h).map(|y| d[(y * w + x) * 6 + 3]).collect(); let at = |k: i64| v[k.clamp(0, h as i64 - 1) as usize]; let r = r as i64; let mut s: f32 = (-r..=r).map(at).sum(); for y in 0..h { d[(y * w + x) * 6 + 3] = s / (2 * r + 1) as f32; s += at(y as i64 + r + 1) - at(y as i64 - r); } } } Land { w, d } }
    pub fn read(&self, d: V) -> [f32; 6] { let (w, h) = (self.w, self.w / 2); let x = (d[1].atan2(d[0]).to_degrees() + 180.0) / 360.0 * w as f64 - 0.5; let y = (90.0 - d[2].clamp(-1.0, 1.0).asin().to_degrees()) / 180.0 * h as f64 - 0.5; let (i, j) = (x.floor(), y.floor()); let (fx, fy) = ((x - i) as f32, (y - j) as f32);
        let (i0, i1) = ((i as i64).rem_euclid(w as i64) as usize, (i as i64 + 1).rem_euclid(w as i64) as usize); let (j0, j1) = ((j as i64).clamp(0, h as i64 - 1) as usize, (j as i64 + 1).clamp(0, h as i64 - 1) as usize); let mut o = [0f32; 6];
        for k in 0..6 { let g = |x: usize, y: usize| self.d[(y * w + x) * 6 + k]; o[k] = (g(i0, j0) * (1.0 - fx) + g(i1, j0) * fx) * (1.0 - fy) + (g(i0, j1) * (1.0 - fx) + g(i1, j1) * fx) * fy; } o }
}
/// A square of columns about a centre, equal distances outward (azimuthal equidistant), texel in km.
pub struct Page { pub c: V, e: V, n: V, pub texel: f64, pub size: usize, r: f64, d: Vec<f32>, /** Lowest base and highest top in and around each block of BL texels: rays leap over clear air. */ span: Vec<[f32; 2]> }
const BL: usize = 16;
impl Page {
    fn bound(&mut self) { let m = self.size / BL + 1; let mut a = vec![[1e9f32, -1e9f32]; m * m]; for j in 0..self.size { for i in 0..self.size { let c = &self.d[(j * self.size + i) * K..]; let q = &mut a[j / BL * m + i / BL]; for l in 0..3 { if c[l * 3 + 2] > 0.0 { q[0] = q[0].min(c[l * 3]); q[1] = q[1].max(c[l * 3 + 1]); } } } }
        self.span = (0..m * m).map(|q| { let (x, y) = (q % m, q / m); let mut o = [1e9f32, -1e9f32]; for v in y.saturating_sub(1)..(y + 2).min(m) { for u in x.saturating_sub(1)..(x + 2).min(m) { let b = a[v * m + u]; o[0] = o[0].min(b[0]); o[1] = o[1].max(b[1]); } } o }).collect(); }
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
/// Streaks along a direction: every octave is the mean of its own noise at places along the wind, four or so wavelengths long,
/// with uneven spacing so that no echo of the pattern shows.
fn streak(p: V, along: V, aspect: f64, long: f64, cut: f64, h: f64, s: u32) -> f32 {
    const T: [f64; 7] = [-0.50, -0.31, -0.17, 0.0, 0.13, 0.33, 0.50]; const W: [f64; 7] = [0.4, 0.8, 1.0, 1.1, 1.0, 0.8, 0.4]; let (mut l, mut a, mut sum, mut tot, mut o) = (long, 1.0f64, 0.0, 0.0, 0u32);
    while l > 0.3 { tot += a * a; let w = ((l / cut - 1.6) / 1.6).clamp(0.0, 1.0); if w > 0.0 { let mut m = 0.0; for i in 0..7 { m += W[i] * noise(sc(add(p, along, T[i] * aspect * l), 1.0 / l), s + 31 * o) as f64; } sum += a * w * m / 2.35; } a *= (0.5f64).powf(h); l *= 0.49; o += 1; }
    (sum / tot.sqrt()) as f32
}

impl Sky {
    pub fn add_page(&mut self, c: V, half: f64, size: usize) { let (e, n) = frame(c); let mut p = Page { c, e, n, texel: 2.0 * half / size as f64, size, r: self.r, d: vec![0f32; size * size * K], span: vec![] }; let out = P(p.d.as_mut_ptr()); let h = size as f64 * 0.5; let me = &*self; let tx = p.texel;
        par(size, |j| { let row = out.slice(j * size * K, size * K); let mut f = [0f32; C]; for i in 0..size { let (x, y) = ((i as f64 + 0.5 - h) * tx / me.r, (j as f64 + 0.5 - h) * tx / me.r); let t = (x * x + y * y).sqrt(); if t > 1.75 { continue } let k = if t < 1e-12 { 1.0 } else { t.sin() / t }; let d = add(add([c[0] * t.cos(), c[1] * t.cos(), c[2] * t.cos()], e, x * k), n, y * k); me.fine.read(d, &mut f); row[i * K..(i + 1) * K].copy_from_slice(&me.column(d, tx, &f)); } });
        p.bound(); self.pages.push(p); self.pages.sort_by(|a, b| a.texel.partial_cmp(&b.texel).unwrap()); }
    /// How far a ray may go from height z over d without meeting cloud: sideways distance and heights that are clear, km.
    pub fn clear(&self, d: V, z: f32) -> Option<(f64, f64)> { for p in &self.pages { if let Some((u, v)) = p.at(d) { let h = p.size as f64 * 0.5; if ((u - h).abs().max((v - h).abs())) / h > 0.85 { continue } let m = p.size / BL + 1; let q = p.span[v as usize / BL * m + u as usize / BL]; let g = if z > q[1] + 1.0 { z - q[1] - 1.0 } else if z < q[0] - 0.4 { q[0] - 0.4 - z } else { return None }; return Some((p.texel * BL as f64, g as f64)) } } None }
    #[inline] pub fn read(&self, d: V) -> (Col, f64) { let mut got: Option<(Col, f64, f32)> = None;
        for p in &self.pages { if let Some((u, v)) = p.at(d) { let c = p.read(u, v); if let Some((a, t, w)) = got { let mut o = a; for k in 0..K { o[k] = mix(c[k], a[k], w); } return (o, mix(p.texel as f32, t as f32, w) as f64) } // the outer tenth of a page fades into the next one, so that no edge shows
            let h = p.size as f64 * 0.5; let e = (1.0 - ((u - h).abs().max((v - h).abs())) / h) as f32; if e > 0.12 { return (c, p.texel) } got = Some((c, p.texel, smooth(0.0, 0.12, e))); } }
        match got { Some((c, t, _)) => (c, t), None => ([0.0; K], 1e9) } }

    /// Decks of the other worlds, in the same three layers. 1 Mars, 2 Venus, 3 Titan, 4 hot giant.
    fn other(&self, d: V, tx: f64, f: &[f32; C]) -> Col {
        let r = self.r; let p = sc(d, r); let mut c = [0f32; K]; let la = d[2].clamp(-1.0, 1.0).asin(); let (e, n) = frame(d); let al = |u: f32, v: f32| { let s = ((u * u + v * v) as f64).sqrt().max(0.5); add(sc(e, u as f64 / s), n, v as f64 / s) }; let cut = tx;
        match self.kind {
            1 => { // water ice near saturation aloft, lee sides of the great volcanoes, polar hood; low dust cloud in the hood's winds
                let wh = al(f[ch::UH], f[ch::UH + 1]); let xh = sc([f[ch::XH] as f64, f[ch::XH + 1] as f64, f[ch::XH + 2] as f64], r); let h = self.land.read(d)[0] * 1e-3; let up = self.land.read(unit(add(d, wh, -110.0 / r)))[0] * 1e-3; let g = 0.6 * fbm(xh, 700.0, 60.0, cut, 0.4, 12).0 + 0.6 * streak(p, wh, 5.0, 140.0, cut, 0.45, 71) + 0.25 * fbm(p, 60.0, 1.0, cut, 0.4, 13).0;
                let rh = f[ch::RH + 2].max(f[ch::RH + 1]); let hood = smooth(0.80, 0.97, d[2].abs() as f32); let oro = smooth(5.0, 13.0, up.max(h)); let a = 2.2 * (rh - 0.72) + 0.7 * hood + 1.5 * oro + 0.55 * g - 0.55; let t = 0.55 * soft(a, 0.03); let z = 17.0 + 8.0 * oro + 4.0 * g; c[6] = z.max(h + 2.0); c[7] = c[6] + 7.0; c[8] = t / 7.0; }
            2 => { // a deck without a gap: its top waves by a kilometre or two; streaks bent into a sideways V by faster turning of the middle latitudes
                let lo = d[1].atan2(d[0]) + 1.15 * la.abs().powf(1.3); let q = [r * la.cos() * lo.cos(), r * la.cos() * lo.sin(), r * la.sin() * 2.6]; let g = fbm(q, 5200.0, 300.0, cut, 0.62, 21).0; let along = al(-1.0, (0.35 * la.signum()) as f32); let s = streak(p, along, 7.0, 900.0, cut, 0.5, 22); let cell = fbm(p, 260.0, 8.0, cut, 0.4, 23).0 * smooth(0.6, 0.2, la.abs() as f32);
                let m = 0.55 * g + 0.45 * s + 0.22 * cell; c[3] = 48.5; c[4] = 62.0 + 0.4 * m; c[5] = 24.0 / 13.5; c[6] = 62.0 + 0.4 * m; c[7] = 71.0 - 5.0 * smooth(0.9, 1.3, la.abs() as f32) + 1.2 * m; c[8] = 6.5 / (c[7] - c[6]) * (1.0 + 0.25 * m); }
            3 => { // methane towers and streaks near the summer pole and at middle latitudes, far below the haze
                let g = fbm(p, 900.0, 5.0, cut, 0.5, 31).0; let s = streak(p, e, 6.0, 400.0, cut, 0.45, 32); let zone = (-((la as f32 + 1.25) / 0.28).powi(2)).exp() + 0.45 * (-((la as f32 + 0.70) / 0.10).powi(2)).exp(); let a = 0.7 * g + 0.5 * s + 2.6 * zone - 2.3; let t = 9.0 * soft(a, 0.03); c[3] = 12.0; c[4] = 14.0 + 14.0 * soft(a, 0.03).min(1.0); c[5] = t / (c[4] - c[3]); }
            _ => { // silicate where the simulated air is colder than its condensation point: night side and the western edge
                let wl = al(f[ch::UH], f[ch::UH + 1]); let xl = sc([f[ch::XH] as f64, f[ch::XH + 1] as f64, f[ch::XH + 2] as f64], r); let g = 0.5 * fbm(xl, 26000.0, 2500.0, cut, 0.5, 41).0 + 0.5 * streak(p, wl, 5.0, 9000.0, cut, 0.5, 42) + 0.25 * fbm(p, 3500.0, 100.0, cut, 0.4, 43).0; let t = 7.0 * soft((1560.0 - f[ch::T]) / 170.0 + 0.55 * g, 0.03).min(2.2); let z = 1050.0 + 90.0 * g; c[6] = z - 260.0; c[7] = z + 260.0; c[8] = t / 520.0; }
        } c
    }
    pub fn column(&self, d: V, tx: f64, f: &[f32; C]) -> Col {
        if self.kind > 0 { return self.other(d, tx, f) }
        let r = self.r; let p = sc(d, r); let land = self.land.read(d); let hgt = (land[0] * 1e-3).max(0.0); let sea = if land[0] < 0.0 { 1.0f32 } else { 0.0 };
        let xl = sc([f[ch::XL] as f64, f[ch::XL + 1] as f64, f[ch::XL + 2] as f64], r); let xh = sc([f[ch::XH] as f64, f[ch::XH + 1] as f64, f[ch::XH + 2] as f64], r); let cut = tx * 1.0;
        let (e, n) = frame(d); let al = |u: f32, v: f32| { let s = ((u * u + v * v) as f64).sqrt().max(0.5); add(sc(e, u as f64 / s), n, v as f64 / s) }; let (wl, wh) = (al(f[ch::UL], f[ch::UL + 1]), al(f[ch::UH], f[ch::UH + 1])); let spl = (f[ch::UL].powi(2) + f[ch::UL + 1].powi(2)).sqrt();
        // Nearly Gaussian fields, variance 0.45: carried by the low air, by the high air, and standing where the eddies are young.
        // Large patterns live a day, small ones three hours; between births they drift with the wind
        let (ga, gb) = (generations(self.hours, 24.0), generations(self.hours, 3.0)); let xl2 = sc([f[ch::XL2] as f64, f[ch::XL2 + 1] as f64, f[ch::XL2 + 2] as f64], r); let xh2 = sc([f[ch::XH2] as f64, f[ch::XH2 + 1] as f64, f[ch::XH2 + 2] as f64], r);
        let drift = |u: f32, v: f32, h: f64| -> V { add(add(p, e, -(u as f64) * 3.6 * h), n, -(v as f64) * 3.6 * h) }; let sd_ = |g: &Gen| ((g.id - if g.id > 20 { 31 } else { 3 }) * 1009) as u32; let (ul, vl, uh, vh) = (f[ch::UL], f[ch::UL + 1], f[ch::UH], f[ch::UH + 1]);
        let big = |k: &dyn Fn(V, u32) -> f32, u: f32, v: f32| -> f32 { let mut s = 0.0; for g in &ga { if g.w > 0.01 { s += g.w * k(drift(u, v, g.age - 12.0), ((g.id - 3) * 1009) as u32); } } s }; let tiny = |k: &dyn Fn(V, u32) -> f32, u: f32, v: f32| -> f32 { let mut s = 0.0; for g in &gb { if g.w > 0.01 { s += g.w * k(drift(u, v, g.age - 1.5), ((g.id - 31) * 1013) as u32); } } s }; let _ = sd_;
        let trace = |a: V, b: V, l: f64, sh: f64, h: f64, s: u32| -> f32 { let mut o = 0.0; if ga[0].w > 0.01 { o += ga[0].w * fbm(a, l, sh, cut, h, s.wrapping_add(((ga[0].id - 3) * 1009) as u32)).0 } if ga[1].w > 0.01 { o += ga[1].w * fbm(b, l, sh, cut, h, s.wrapping_add(((ga[1].id - 3) * 1009) as u32)).0 } o };
        let gl = trace(xl, xl2, 700.0, 24.0, 0.42, 11); let gh = trace(xh, xh2, 800.0, 50.0, 0.45, 12); let vm = fbm_rest(170.0, 0.35, cut, 0.52); let gm = tiny(&|q, s| fbm(q, 170.0, 0.35, cut, 0.52, 13u32.wrapping_add(s)).0, ul, vl); let (gd, vd) = if tx < 1.6 { (tiny(&|q, s| fbm(q, 170.0, 0.35, 1.7, 0.46, 13u32.wrapping_add(s)).0, ul, vl), fbm_rest(170.0, 0.35, 1.7, 0.46)) } else { (gm, vm) }; let (gc_, vc) = if tx < 0.55 { (tiny(&|q, s| fbm(q, 170.0, 0.35, 0.55, 0.46, 13u32.wrapping_add(s)).0, ul, vl), fbm_rest(170.0, 0.35, 0.55, 0.46)) } else { (gm, vm) };
        let warp = |p: V, a: f64, l: f64, s: u32| -> V { [p[0] + a * noise(sc(p, 1.0 / l), s) as f64, p[1] + a * noise(sc(p, 1.0 / l), s + 1) as f64, p[2] + a * noise(sc(p, 1.0 / l), s + 2) as f64] };
        let (rh0, rh1, rh2, rh3) = (f[ch::RH], f[ch::RH + 1], f[ch::RH + 2], f[ch::RH + 3]); let mut c = [0f32; K];
        // ---- hurricane, in its own polar frame
        let mut hur = 0f32; let (mut ht, mut hi_, mut htop) = (0f32, 0f32, 0f32);
        for s in &self.model.storms { let q = dot(d, s.c); if q < 0.985 { continue } let rr = q.acos() * r; let x = (rr / (s.rm * 1e-3 * s.size)) as f32; if x > 26.0 { continue } let (ce, cn) = frame(s.c); let th = dot(d, cn).atan2(dot(d, ce)) as f32 * s.sign as f32 - ((self.hours - 48.0) * std::f64::consts::TAU / 11.0) as f32; let g = gm;
            // bands wind inward as logarithmic spirals of 10 to 20 degrees; rough at every scale; more to the front right
            let ph = th + (x + 0.35).ln() / 0.27 + 0.35 * gl; let b1 = (0.5 + 0.5 * (ph * 1.0).cos()).powf(1.4); let b2 = 0.5 + 0.5 * (ph * 3.0 + 1.3 * gl + 0.5 * g).cos(); let band = (0.62 * b1 + 0.38 * b2) as f32;
            let eye = smooth(0.40, 0.95, x + 0.10 * g * smooth(0.0, 0.8, x)); let wall = (-((x - 1.35) / 0.75).powi(2)).exp(); let cdo = 1.0 - smooth(3.6, 7.8, x + 1.0 * (band - 0.5) + 0.75 * g + 0.8 * gl);
            let out = smooth(1.5, 4.0, x) * (1.0 - smooth(9.0, 21.0, x)); let a = (band - 0.60) * 2.6 + 0.62 * g - 0.055 * (x - 5.0); let rb = soft(a, vm * 0.89) * out;
            ht += eye * (70.0 * wall + 30.0 * cdo * (0.45 * g).exp()) + 45.0 * rb; hi_ += eye * (9.0 * cdo + 3.2 * smooth(0.15, 0.95, 0.5 * band + 0.45 + 0.22 * streak(p, unit(add(cross(s.c, d), d, 0.0)), 4.5, 70.0, cut, 0.45, 91)) * (1.0 - smooth(6.0, 17.0, x + 2.0 * gl)));
            htop = htop.max(16.2 * cdo.max(wall) - 1.6 * smooth(0.0, 1.6, 1.8 - x) * (1.0 - wall) + 0.5 * g * (1.0 - cdo * 0.5)).max(rb.min(1.0) * 12.5); hur = hur.max(1.0 - smooth(9.0, 22.0, x)); }
        let calm = 1.0 - 0.9 * hur;
        // ---- low cloud. Sheets under a strong inversion in sinking air, closed cells; broken by cold air over warm water into open cells
        let lts = f[ch::LTS]; let sink = smooth(-0.03, 0.05, f[ch::OM]) * (1.0 - smooth(0.55, 0.9, rh1)); let cold = smooth(6.5, 11.0, f[ch::DT]) * smooth(5.0, 10.0, spl) * sea; let sheet = smooth(18.0, 24.0, lts) * sink * (0.35 + 0.65 * sea) * smooth(0.6, 0.9, rh0);
        let polar = smooth(0.80, 1.0, rh0) * (1.0 - smooth(268.0, 283.0, f[ch::TS])) * 0.30 * (0.3 + 0.7 * smooth(0.3, 0.8, rh1)); let warm = smooth(283.0, 296.0, f[ch::TS]);
        let cover = (0.86 * sheet * (1.0 - 0.45 * cold) + 0.52 * cold * (1.0 - sheet) + 0.7 * polar + 0.16 * (1.0 - warm) * smooth(0.6, 0.95, rh0) + (0.30 * sea + 0.20 * (1.0 - sea) * smooth(0.45, 0.8, rh0)) * mix(0.75, 1.0, warm) + 0.40 * smooth(0.6, 0.95, rh1) * (1.0 - warm) + 0.22 * smooth(0.02, 0.3, f[ch::W]) * (1.0 - 0.7 * warm) + 0.05).clamp(0.0, 0.95) * calm;
        let closed = smooth(-0.35, 0.35, sheet * 1.6 - cold * 0.8 - 0.4 + 0.25 * gl) ; let size = mix(26.0, 38.0, cold) as f64; let far = smooth(0.05, 0.17, (tx / size) as f32); let (mut cell_c, mut cell_o) = (0f32, 0f32);
        if far < 1.0 { for g in &ga { if g.w < 0.01 { continue } let p = drift(ul, vl, g.age - 12.0); let q = warp(p, size * 0.33, size * 1.3, 31); let w = fbm(p, size * 0.45, size * 0.05, cut, 0.4, 37).0 as f64 * size * 0.07; let (f1, f2, _) = worley(sc([q[0] + w, q[1] - w, q[2] + w], 1.0 / size), 5u32.wrapping_add(((g.id - 3) * 1009) as u32)); let edge = f2 - f1; let k = g.w * g.w * (1.0 - far); cell_c += k * (smooth(0.0, 0.42, edge) - 0.66) * 1.25; cell_o += k * (1.0 - smooth(0.05, 0.42, edge) - 0.42) * 2.4; } }
        // small cumulus: clusters, and lines along the wind when it blows
        let street = smooth(6.0, 12.0, spl) * (1.0 - closed); let gs = if street > 0.02 && tx < 9.0 { mix(gc_, tiny(&|q, s| streak(q, wl, 6.0, 14.0, cut.max(0.5), 0.4, 41u32.wrapping_add(s)), ul, vl), street * 0.55) } else { gc_ }; let heap = 1.0 - closed;
        let g = mix(0.34 * gs + 0.66 * gl + cell_o * mix(0.13, 1.0, cold), 0.22 * gm + 0.46 * gl + cell_c, closed); let sd = mix(0.85, 0.9, closed); let a = g / sd + quantile(cover); let vlo = mix(vc * 0.78, vm * 0.78, closed); let am = soft(a, vlo); let share = cdf(a / vlo.max(1e-4).sqrt()).max(1e-3); let ai = am / share;
        let base = mix(0.45 + 1.5 * (1.0 - rh0).clamp(0.0, 0.6), 0.55, closed).max(0.25) + hgt; let deep_ = mix(0.35 + 0.95 * ai.min(1.6) * mix(1.0, 1.5, cold), 0.16 + 0.24 * ai.min(1.5), closed); let ti = mix(16.0 * ai.powf(1.1) * mix(1.0, 1.5, cold), 15.0 * ai.powf(0.9), closed) * (0.35 * gm - 0.06).exp();
        let tl = blend(ti, share); c[0] = base; c[1] = base + deep_; c[2] = tl / deep_; c[10] = heap;
        // ---- fronts and lifted air: water the simulation condensed along each parcel's path
        let w = [f[ch::W], f[ch::W + 1], f[ch::W + 2], f[ch::W + 3]]; let lw = (w[0] * 0.5 + w[1] + w[2]) * calm * (1.0 - 0.9 * smooth(289.0, 297.0, f[ch::TS])); let tex = 0.34 * gm + 0.56 * gl + 0.25 * gh; let rh = 0.55 * smooth(0.80, 1.0, rh1) + 0.45 * smooth(0.78, 1.0, rh2);
        let af = 0.12 + 1.05 * (lw.max(1e-5) * 9.0).ln().clamp(-5.0, 2.2) * 0.62 + 0.95 * (rh - 0.36) + tex * 1.05; let fr = soft(af, vm * 0.62); let tf = (13.0 * fr * (0.55 * fr.min(2.4)).exp()).min(140.0);
        let topf = (3.2 * w[1] + 6.2 * w[2] + 9.6 * w[3] + 0.02 * 5.0) / (w[1] + w[2] + w[3] + 0.02) + 0.9 * (fr - 0.6).clamp(-1.0, 1.4) + 0.5 * gm; let trop = 8.6 + 6.6 * smooth(278.0, 300.0, f[ch::TS]);
        // ---- deep convection: clusters of towers under spreading ice
        let cr = 1.2 * f[ch::CR] + (22.0 * w[2] + 14.0 * w[1] + 10.0 * w[3]) * smooth(291.0, 298.0, f[ch::TS]); let conv = 0.46 * (1.0 - (-(cr / 13.0).powf(1.2)).exp()) * smooth(0.45, 0.9, rh1) * calm; let mut td = 0f32; let mut ad = 0f32; let mut dtop = 0f32; let mut lump = 0f32; let mut rim = 0f32;
        if conv > 0.01 { let gc = big(&|q, s| fbm(warp(q, 22.0, 90.0, 51), 330.0, 40.0, cut, 0.55, 52u32.wrapping_add(s)).0, ul, vl); let z = -quantile(conv); let core = gc * 0.86 + 0.50 * gd - z; lump = tiny(&|q, s| (0.62 - worley(sc(warp(q, 3.0, 14.0, 57), 1.0 / 17.0), 58u32.wrapping_add(s)).0).max(-0.3), ul, vl) * (1.0 - smooth(4.0, 9.0, tx as f32)); let co = soft(core + 0.55 * lump, vd * if tx < 1.6 { 0.13 } else { 0.40 }); td = 260.0 * if tx < 1.6 { (2.2 * co).min(1.0).max(co).min(1.4) } else { co.min(1.4) } * (1.0 + 0.5 * lump);
            if tx < 1.6 { rim = smooth(-0.34, -0.04, core + 0.55 * lump); }
            let anv = gc * 0.92 + 0.38 * gh + 0.13 * tiny(&|q, s| streak(q, wh, 4.0, 60.0, cut, 0.45, 61u32.wrapping_add(s)), uh, vh) - z + 0.42; ad = 7.5 * soft(anv, 0.02 + vm * 0.044).powf(1.3); dtop = trop * (0.74 + 0.26 * smooth(0.0, 0.6, co)) + 2.2 * lump * smooth(0.0, 0.5, co); if tx < 1.6 { dtop = dtop.min(trop * (0.30 + 0.70 * smooth(-0.35, 0.50, core)) + 1.6 * lump) } else if co < 0.25 { dtop = dtop.min(2.0 + 48.0 * co) } }
        let tm = tf + td + ht; if tm > 0.02 { let wa = [tf / tm, td / tm, ht / tm]; let b = mix(mix(1.4, 0.8, warm), 2.6, smooth(0.0, 0.7, (w[2] + w[3]) / (w[0] + w[1] + w[2] + w[3] + 1e-4) - 0.5)); c[3] = wa[0] * b + (wa[1] + wa[2]) * 0.7 + hgt; let t = wa[0] * topf.clamp(b + 0.7, trop) + wa[1] * dtop + wa[2] * htop.max(3.0); c[4] = t.max(c[3] + 0.5); c[5] = tm / (c[4] - c[3]); c[9] = (wa[0] * 0.35 + smooth(0.0, 0.15, wa[1]) + wa[2] * 0.6).min(1.0); }
        // air beside a tower is marked too, as cloud of no weight: its walls may bulge outward as well as inward
        if rim > 0.0 { if tm <= 0.02 { c[3] = 0.7 + hgt; c[4] = dtop.max(2.0); c[5] = 1e-5; } c[9] = c[9].max(rim); }
        // ---- ice streaks: moist upper air, ahead of fronts, off the anvils, combed by the jet
        let st = big(&|q, s| streak(q, wh, 5.0, 90.0, cut, 0.45, 71u32.wrapping_add(s)), uh, vh); let ic = 1.25 * (rh3 - 0.86) * 5.0 + 0.8 * (w[3].max(1e-5) * 22.0).ln().clamp(-3.0, 1.6) * 0.8 + 0.55 * gh + 0.62 * st + 0.18 * gm - 0.05; let ti = 1.15 * soft(ic, 0.02 + vm * 0.22) * calm;
        let hi = ti.min(4.0) + ad + hi_; if hi > 0.004 { let top = (ti * (trop - 1.4 + 0.5 * gh) + ad * (trop + 0.1) + hi_ * htop.max(13.0)) / hi.max(1e-4); let top = if ad + hi_ > 0.3 { top.max(c[4] * smooth(4.0, 12.0, c[4]) + 0.15 * smooth(4.0, 12.0, c[4])) } else { top }; let th = 0.5 + 1.6 * (hi / (hi + 2.0)); c[6] = top - th; c[7] = top; c[8] = hi / th; }
        c[11] = td + 0.6 * ht; c
    }
    /// Extinction at a point, 1/km: droplets and crystals. `foot` is the size being resolved there, km.
    #[inline] pub fn ext(&self, p: V, foot: f64) -> (f32, f32, Col, f64) {
        let rr = dot(p, p).sqrt(); let z = (rr - self.r) as f32; let d = sc(p, 1.0 / rr); let (mut c, mut tx) = self.read(d); if tx > 1e8 { return (0.0, 0.0, c, tx) }
        if z > c[1].max(c[4]).max(c[7]) + 1.0 { return (0.0, 0.0, c, tx) } let blk = Block::get(); let near = self.kind == 0 && foot < 1.2 && (z < c[1].max(c[4]) + 0.9 && (c[2] > 0.0 || c[5] > 0.0)); let mut zz = z;
        let mut u = 0f32; let mut wd = 1f32; let big = smooth(2.5, 7.0, c[4] - c[3]) * smooth(0.5, 6.0, c[5] * (c[4] - c[3])).max(smooth(0.1, 0.7, c[9]));
        if near { // solid billows. First the place of reading moves, so walls bulge and overhang; then see `fill`
            let l0 = mix(0.85, 3.4, big) as f64; let mut l = l0; let (mut am, mut tot, mut lost) = (0f32, 0f32, 0f32); let mut a = 1.0f64; let mut v = [0f64; 3];
            for o in 0..6 { let fade = ((l / foot - 2.2) / 2.6).clamp(0.0, 1.0); tot += (a * a) as f32; lost += (a * a * (1.0 - fade * fade)) as f32; if fade > 0.0 { let g = 1.0 / l; let q = [(0.8 * p[0] + 0.6 * p[1]) * g + 5.1 * o as f64, (0.8 * p[1] - 0.6 * p[0]) * g, p[2] * g - 3.3 * o as f64]; let b = blk.read(q); let k = fade * a; am += b[0] * k as f32; if o < 4 { for i in 0..3 { v[i] += b[1 + i] as f64 * k; } } } a *= 0.58; l /= 2.17; }
            if big > 0.05 { let b = blk.read(sc(p, 1.0 / 9.7)); for i in 0..3 { v[i] += b[1 + i] as f64 * 1.15 * big as f64; } }
            u = 1.0 - cdf(am / (0.165 * tot.sqrt())); wd = 0.09 + 0.6 * (lost / tot).sqrt(); let hs = c[10].max(big) as f64; let s = l0 * 0.30 * hs * (1.0 - 0.75 * smooth(0.30, 1.0, foot as f32)) as f64; let q = [p[0] + v[0] * s, p[1] + v[1] * s, p[2] + v[2] * s]; let rq = dot(q, q).sqrt(); if hs > 0.05 { let (c2, t2) = self.read(sc(q, 1.0 / rq)); if t2 < 1e8 { c = c2; tx = t2; zz = z + ((rq - rr) * 0.8) as f32; } } }
        // Mean extinction k times a profile becomes cloud of a natural density in a matching share of the space: the mean stays, the edge turns hard
        let nw = 1.0 - smooth(0.30, 0.95, foot as f32); // one size of lump at the edge of sight would look like cobbles
        let fill = |k: f32, prof: f32, heap: f32, solid: f32| -> f32 { let m = k * prof; let heap = heap.min(1.0) * nw; if !near || heap < 0.02 || m <= 0.0 { return m } let ks = solid.max(1.25 * k); let f = ((m / ks - 0.13) * 3.4 + 0.10).clamp(0.0, 1.15); let e = ks * smooth(-wd, wd, f - u) * smooth(0.0, 0.12, f); mix(m, e, heap.min(1.0)) };
        let prof = |b: f32, t: f32, rb: f32, rt: f32| -> f32 { if zz <= b || zz >= t { return 0.0 } ((zz - b) / rb).min(1.0) * ((t - zz) / rt).min(1.0) }; let (h1, h2) = (c[1] - c[0], c[4] - c[3]);
        let lo = if c[2] > 0.0 && h1 > 0.0 { let (rb, rt) = (0.12 * h1, mix(0.20, 0.34, c[10]) * h1); fill(c[2], prof(c[0], c[1], rb, rt) * h1 / (h1 - 0.5 * (rb + rt)), c[10] * 1.3, 32.0) } else { 0.0 };
        let de = if c[5] > 0.0 && h2 > 0.0 { let (rb, rt) = ((0.10 * h2).min(0.5), (0.14 * h2).min(1.1)); fill(c[5], prof(c[3], c[4], rb, rt) * h2 / (h2 - 0.5 * (rb + rt)), smooth(0.36, 0.6, c[9]), 17.0) } else { 0.0 };
        let hi = if c[8] > 0.0 && z > c[6] && z < c[7] { let x = (z - c[6]) / (c[7] - c[6]); c[8] * 6.0 * x * (1.0 - x) } else { 0.0 };
        let ice = if self.kind > 0 { 0.0 } else { smooth(6.0, 10.0, z) }; (lo + de * (1.0 - ice), hi + de * ice, c, tx)
    }
}
