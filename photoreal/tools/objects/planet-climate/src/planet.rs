//! One world ready to be asked: height, water and cover at any place and any footprint. Reads the finished maps; holds no colours.
use crate::{climate::*, grid::*, life::*, m::*, noise::*, record::*, rivers::*};
use std::sync::Arc;
/// A square of finer land round a site, in metres east and north of it (gnomonic), written by site.ts from planet-land's nested maps.
pub struct Patch { pub n: usize, /** m from the middle to the edge */ pub half: f64, pub h: Vec<f32>, /** log2 of the land draining through, m2 */ pub a: Vec<f32>, pub water: Vec<f32>, pub ice: Vec<f32> }
pub struct Site { pub d: [f64; 3], pub e: [f64; 3], pub n: [f64; 3], pub p: Vec<Patch> }
pub struct Planet { pub r: Rec, pub cg: Grid, pub t: Vec<Vec<f32>>, pub p: Vec<Vec<f32>>, pub e: Vec<Vec<f32>>, pub hum: Vec<f32>, pub gust: Vec<f32>, pub ch: Vec<f32>, pub ice: Vec<f32>, pub cl: Climate, /** land grid */ pub n: usize, pub h: Vec<f32>, pub rough: Vec<f32>, pub riv: Rivers, pub site: Option<Arc<Site>>, /** highest ground, m */ pub top: f64 }
#[derive(Clone, Copy, Default, Debug)] pub struct Ground { pub h: f64, /** slope to the east and north */ pub ge: f32, pub gn: f32, /** water level above which this place stands, or NAN; share of water */ pub water: f32, pub level: f32, /** log2 m2 */ pub area: f32, pub rough: f32, pub ice: f32 }
type D3 = [f64; 3];
#[inline(always)] pub fn f3(d: D3) -> V { [d[0] as f32, d[1] as f32, d[2] as f32] }
#[inline(always)] pub fn ddot(a: D3, b: D3) -> f64 { a[0] * b[0] + a[1] * b[1] + a[2] * b[2] }
pub fn dunit(a: D3) -> D3 { let l = ddot(a, a).sqrt(); [a[0] / l, a[1] / l, a[2] / l] }
pub fn dcross(a: D3, b: D3) -> D3 { [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]] }
/// Cubic reading of a cube map: weights of a smooth spline, neighbours taken across sector edges.
pub fn cubic(a: &[f32], n: usize, d: V) -> f32 {
    let (f, u, v) = place(d); let (x, y) = (u * n as f32 - 0.5, v * n as f32 - 0.5); let (i, j) = (x.floor() as i32, y.floor() as i32); let w = |t: f32| [(1.0 - t) * (1.0 - t) * (1.0 - t) / 6.0, (3.0 * t * t * t - 6.0 * t * t + 4.0) / 6.0, (-3.0 * t * t * t + 3.0 * t * t + 3.0 * t + 1.0) / 6.0, t * t * t / 6.0]; let (wx, wy) = (w(x - i as f32), w(y - j as f32)); let m = n as i32; let mut s = 0.0;
    for b in 0..4 { for c in 0..4 { let (p, q) = (i + c - 1, j + b - 1); let k = if p >= 0 && q >= 0 && p < m && q < m { f * n * n + (q * m + p) as usize } else { let (g, u, v) = place(chart(f, p as f64 + 0.5, q as f64 + 0.5, n)); let z = |t: f32| ((t * n as f32) as usize).min(n - 1); g * n * n + z(v) * n + z(u) }; s += wx[c as usize] * wy[b as usize] * a[k]; } } s
}
fn grid4(a: &[f32], n: usize, x: f64, y: f64) -> f32 { let x = x.clamp(0.0, n as f64 - 1.001); let y = y.clamp(0.0, n as f64 - 1.001); let (i, j) = (x as usize, y as usize); let (p, q) = ((x - i as f64) as f32, (y - j as f64) as f32); let o = j * n + i; (a[o] * (1.0 - p) + a[o + 1] * p) * (1.0 - q) + (a[o + n] * (1.0 - p) + a[o + n + 1] * p) * q }
fn spline(a: &[f32], n: usize, x: f64, y: f64) -> f32 { let x = x.clamp(1.0, n as f64 - 3.001); let y = y.clamp(1.0, n as f64 - 3.001); let (i, j) = (x as usize, y as usize); let w = |t: f32| [(1.0 - t) * (1.0 - t) * (1.0 - t) / 6.0, (3.0 * t * t * t - 6.0 * t * t + 4.0) / 6.0, (-3.0 * t * t * t + 3.0 * t * t + 3.0 * t + 1.0) / 6.0, t * t * t / 6.0]; let (wx, wy) = (w((x - i as f64) as f32), w((y - j as f64) as f32)); let mut s = 0.0; for b in 0..4 { let o = (j + b - 1) * n + i - 1; s += wy[b] * (wx[0] * a[o] + wx[1] * a[o + 1] + wx[2] * a[o + 2] + wx[3] * a[o + 3]); } s }
impl Planet {
    pub fn new(cl: Climate, n: usize, h: Vec<f32>) -> Planet {
        let riv = Rivers::new(&cl, n, &h); let year = 365.25 * 86400.0 / 12.0; let mul = |v: &Vec<Vec<f32>>| -> Vec<Vec<f32>> { v.iter().map(|a| a.iter().map(|x| x * year).collect()).collect() }; let mean = |v: &Vec<Vec<f32>>| -> Vec<f32> { (0..cl.g.c).map(|i| v.iter().map(|a| a[i]).sum::<f32>() / 12.0).collect() };
        // climate over land read beside the sea must not mix with the sea's: spread the land values one cell outward
        let g = Grid::new(cl.g.n); let land = |v: &Vec<f32>| -> Vec<f32> { let mut o = v.clone(); let mut ok: Vec<bool> = cl.sea.iter().map(|s| *s < 0.5).collect(); for _ in 0..3 { let (p, k) = (o.clone(), ok.clone()); for i in 0..g.c { if k[i] { continue } let (mut s, mut w) = (0.0, 0.0); for &j in &g.nb[i] { if k[j as usize] { s += p[j as usize]; w += 1.0 } } if w > 0.0 { o[i] = s / w; ok[i] = true } } } o };
        let lv = |v: &Vec<Vec<f32>>| -> Vec<Vec<f32>> { v.iter().map(land).collect() };
        // steepness between cells: standard spread of height within a neighbourhood
        let c = 6 * n * n; let mut rough = vec![0f32; c]; let rp = P(rough.as_mut_ptr()); let hr = &h; par(24, |t| for i in t * c / 24..(t + 1) * c / 24 { let (y, x) = (i / n % n, i % n); let (mut s, mut s2, mut w) = (0.0, 0.0, 0.0); for b in -1i32..=1 { for a in -1i32..=1 { let (p, q) = (x as i32 + a, y as i32 + b); if p < 0 || q < 0 || p >= n as i32 || q >= n as i32 { continue } let v = hr[i / (n * n) * n * n + q as usize * n + p as usize].max(0.0); s += v; s2 += v * v; w += 1.0 } } rp.slice(i, 1)[0] = (s2 / w - (s / w) * (s / w)).max(0.0).sqrt() });
        Planet { t: lv(&cl.t), p: mul(&lv(&cl.rain)), e: mul(&lv(&cl.pet)), hum: land(&mean(&cl.hum)), gust: mean(&cl.gust), ch: land(&cl.h), ice: land(&cl.ice), r: cl.r.clone(), cg: g, cl, n, top: h.iter().fold(0.0f32, |a, b| a.max(*b)) as f64 + 300.0, h, rough, riv, site: None }
    }
    pub fn clim(&self, d: V) -> Clim { let (k, w) = self.cg.four(d); let g = |a: &Vec<f32>| a[k[0]] * w[0] + a[k[1]] * w[1] + a[k[2]] * w[2] + a[k[3]] * w[3]; let mut c = Clim { t: [0.0; 12], p: [0.0; 12], e: [0.0; 12], hum: g(&self.hum), gust: g(&self.gust), h0: g(&self.ch), lapse: self.r.lapse(), ice: g(&self.ice) }; for m in 0..12 { c.t[m] = g(&self.t[m]); c.p[m] = g(&self.p[m]); c.e[m] = g(&self.e[m]); } c }
    /// Height alone. fp: size of the asking pixel on the ground, m. Broad shape from maps; below their cells, seeded relief whose strength follows the maps' own steepness.
    pub fn height(&self, d: D3, fp: f64) -> f64 { self.shape(d, fp).0 }
    fn shape(&self, d: D3, fp: f64) -> (f64, f32, f32) {
        let rad = self.r.radius as f64; let cell = 1.5708 * rad / self.n as f64; let v = f3(d); let base = cubic(&self.h, self.n, v) as f64; let mut h = base; let mut from = cell; let mut inside = 0.0; let ru = self.cgread(&self.rough, v);
        if let Some(s) = &self.site { let w = ddot(d, s.d); if w > 0.5 { let (x, y) = (ddot(d, s.e) / w * rad, ddot(d, s.n) / w * rad); let m = x.abs().max(y.abs());
            for (k, p) in s.p.iter().enumerate() { let q = 1.0 - smooth(0.80, 0.97, (m / p.half) as f32) as f64; if q <= 0.0 { break } let dx = 2.0 * p.half / p.n as f64; if k > 0 && dx * 3.0 < fp { break } let z = spline(&p.h, p.n, (x + p.half) / dx - 0.5, (y + p.half) / dx - 0.5) as f64; h = h * (1.0 - q) + z * q; from = from * (1.0 - q) + dx * q; inside = q; } } }
        let _ = inside; (h, from as f32, ru)
    }
    fn cgread(&self, a: &[f32], d: V) -> f32 { let n = self.n; let (f, u, v) = place(d); let q = |t: f32| (t * n as f32 - 0.5).clamp(0.0, n as f32 - 1.001); let (x, y) = (q(u), q(v)); let (i, j) = (x as usize, y as usize); let (p, r) = (x - i as f32, y - j as f32); let o = f * n * n + j * n + i; (a[o] * (1.0 - p) + a[o + 1] * p) * (1.0 - r) + (a[o + n] * (1.0 - p) + a[o + n + 1] * p) * r }
    /// Seeded relief finer than the maps, m; `sl` broad slope or steepness of the country. Ridged where steep, soft where flat. Returns height and spread left out.
    fn fine(&self, p: D3, from: f64, fp: f64, sl: f32, soft: f32) -> f64 {
        if fp > from * 0.7 { return 0.0 } let s = self.r.seed + 900; let mut l = from * 0.9; let mut o = 0; let mut z = 0f64; let g = (sl as f64).min(1.1); while l > fp * 1.6 && l > 0.03 { let w = (((l / fp) - 1.6) / 1.6).clamp(0.0, 1.0); let q = [p[0] / l + 7.1 * o as f64, p[1] / l - 3.3 * o as f64, p[2] / l + 1.7 * o as f64]; let v = noise(q, s + o * 17) as f64; let rid = 0.55 - (v * 1.3).abs(); let k = smooth(0.12, 0.55, sl) as f64; let small = if l < 40.0 { 0.55 + 0.45 * (1.0 - soft as f64) } else { 1.0 }; z += w * l * 0.085 * small * (g + 0.012) * (v * (1.0 - k) + rid * k); l /= 2.07; o += 1; if o > 30 { break } } z
    }
    /// Everything the rules need to know of the ground at a place.
    pub fn ground(&self, d: D3, fp: f64) -> Ground {
        let rad = self.r.radius as f64; let e = { let r = (d[0] * d[0] + d[1] * d[1]).sqrt(); if r < 1e-9 { [0.0, 1.0, 0.0] } else { [-d[1] / r, d[0] / r, 0.0] } }; let n = dcross(d, e); let mut o = Ground::default(); let (h0, from, ru) = self.shape(d, fp); let step = (fp * 0.6).max(0.02); let at = |a: f64, b: f64| dunit([d[0] + (e[0] * a + n[0] * b) / rad, d[1] + (e[1] * a + n[1] * b) / rad, d[2] + (e[2] * a + n[2] * b) / rad]);
        // broad slope over a few map cells decides how rough the finer ground is
        let w = (from as f64 * 1.0).max(step); let (he, hw, hn, hs) = (self.shape(at(w, 0.0), fp).0, self.shape(at(-w, 0.0), fp).0, self.shape(at(0.0, w), fp).0, self.shape(at(0.0, -w), fp).0); let br = (((he - hw).powi(2) + (hn - hs).powi(2)).sqrt() / (2.0 * w)) as f32; let steep = br.max(ru / (0.35 * 1.5708 * rad as f32 / self.n as f32) * smooth(4000.0, 9000.0, from)); let p = [d[0] * rad, d[1] * rad, d[2] * rad]; let flat = smooth(2.0, 14.0, h0 as f32); let sl = steep * flat.max(0.12);
        let f = |a: f64, b: f64| { let q = at(a, b); self.shape(q, fp).0 + if h0 > 0.0 { self.fine([q[0] * rad, q[1] * rad, q[2] * rad], from as f64, fp, sl, 0.5) } else { 0.0 } }; let _ = p; o.h = f(0.0, 0.0); let (a, b) = (f(step, 0.0), f(0.0, step)); let (a2, b2) = (f(-step, 0.0), f(0.0, -step)); o.ge = ((a - a2) / (2.0 * step)) as f32; o.gn = ((b - b2) / (2.0 * step)) as f32; o.rough = ru.min(900.0) * smooth(from * 0.02, from * 0.8, fp as f32).max(0.0) * 0.6; o.level = f32::NAN;
        let v = f3(d); o.area = 0.0; let lk = self.cgread(&self.riv.lake, v); if lk > 0.5 && h0 > 0.0 { o.water = 1.0; o.level = h0 as f32 }
        if let Some(s) = &self.site { let w = ddot(d, s.d); if w > 0.5 { let (x, y) = (ddot(d, s.e) / w * rad, ddot(d, s.n) / w * rad); let m = x.abs().max(y.abs()); for p in s.p.iter().rev() { if m < p.half * 0.9 { let dx = 2.0 * p.half / p.n as f64; let (gx, gy) = ((x + p.half) / dx - 0.5, (y + p.half) / dx - 0.5); o.area = grid4(&p.a, p.n, gx, gy); o.water = grid4(&p.water, p.n, gx, gy); o.ice = grid4(&p.ice, p.n, gx, gy); break } } } }
        if o.h <= 0.0 && h0 <= 0.0 { o.water = 1.0; o.level = 0.0; } o
    }
    pub fn month_len(&self) -> f32 { self.r.year / 12.0 }
    /// The four seeded fields and what of them is lost at this footprint. Wavelengths, m: stands 3000 to 60; fire country 60000 to 900; soils 20000 to 150; patches 400 to 4.
    pub fn fields(&self, d: D3, fp: f64) -> ([f32; 4], [f32; 4]) { let r = self.r.radius as f64; let p = [d[0] * r, d[1] * r, d[2] * r]; let s = self.r.seed * 7 + 40; let mut n = [0f32; 4]; let mut l = [0f32; 4]; for (k, (a, b, h)) in [(3500.0, 55.0, 0.45), (70000.0, 700.0, 0.5), (22000.0, 140.0, 0.4), (420.0, 3.0, 0.3)].into_iter().enumerate() { let (v, lost) = fbm(p, a, b, fp, h, s + 1000 * k as u32); n[k] = v / 0.67; l[k] = (lost / 0.45).max(0.0).sqrt(); } (n, l) }
    /// Years since the last burn: the country is cut into patches with ragged edges, each burnt at its own time; `rate` burns a year. Patches some 4 to 25 km across.
    pub fn since(&self, d: D3, fp: f64, rate: f32, month: f32) -> f32 {
        if rate < 0.01 { return 99.0 } let r = self.r.radius as f64; let p = [d[0] * r, d[1] * r, d[2] * r]; let s = self.r.seed * 11 + 3; let (wx, _) = fbm(p, 9000.0, 120.0, fp, 0.8, s); let (wy, _) = fbm([p[1], p[2], p[0]], 9000.0, 120.0, fp, 0.8, s + 9); let mut best = 99f32; for (k, l) in [(0u32, 26000.0f64), (1, 9500.0)] { let q = [p[0] / l + 0.32 * wx as f64, p[1] / l + 0.32 * wy as f64, p[2] / l + 0.2 * (wx - wy) as f64]; let (a, b, id) = worley(q, s + 77 * k); let u = (id >> 7 & 1023) as f32 / 1023.0; let on = (id >> 19 & 255) as f32 / 255.0; if on > 0.55 { continue } let _ = (a, b); let age = -ln(1.0 - 0.999 * u) / rate.max(0.02) * 1.6; let _ = month; best = best.min(age); } best
    }
}
