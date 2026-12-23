//! Clouds by cause. `column` turns the weather at a place into three layers (low, deep or frontal, ice), with the patterns
//! each kind of air makes; pages store columns at several sizes; `ext` adds the solid detail at a point of space.
use crate::m::{mix, smooth, par, P}; use crate::noise::*; use crate::weather::*;
/// low base, top, extinction; deep base, top, extinction; ice base, top, extinction (km, 1/km); heaped share deep, heaped share low, rain; middle base, top, extinction; how deep inside its own heap of cumulus.
pub const K: usize = 16;
/// Where each layer's base, top and extinction stand: low, deep, middle, ice.
pub const LAY: [usize; 4] = [0, 3, 12, 6];
pub type Col = [f32; K];
pub struct Sky { pub fine: Fine, pub model: Model, pub r: f64, pub land: Land, pub pages: Vec<Page>, pub kind: u32, pub top: f64, /** Hours into the stored history. */ pub hours: f64, /** What the land says to the clouds; None: a smooth ball. */ pub ground: Option<Box<dyn Says>> }
/// The land's word to the clouds, given by whoever joins the two (one-world). `lift` changes the weather a column starts from: air pushed up a
/// slope is damper. `seat` moves the finished column: bases keep off high ground.
pub trait Says: Sync + Send { fn lift(&self, d: V, tx: f64, f: &mut [f32; C]); fn seat(&self, d: V, tx: f64, c: &mut Col); }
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
    fn bound(&mut self) { let m = self.size / BL + 1; let mut a = vec![[1e9f32, -1e9f32]; m * m]; for j in 0..self.size { for i in 0..self.size { let c = &self.d[(j * self.size + i) * K..]; let q = &mut a[j / BL * m + i / BL]; for l in LAY { if c[l + 2] > 0.0 { q[0] = q[0].min(c[l]); q[1] = q[1].max(c[l + 1]); } } } }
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
    pub fn add_page(&mut self, c: V, half: f64, size: usize, cache: &str) { let key = if cache.is_empty() { String::new() } else { format!("{cache}/page_{:.5}_{:.5}_{:.5}_{half}_{size}_{}.f32", c[0], c[1], c[2], self.hours) }; let (e, n) = frame(c); let mut p = Page { c, e, n, texel: 2.0 * half / size as f64, size, r: self.r, d: vec![0f32; size * size * K], span: vec![] }; let out = P(p.d.as_mut_ptr()); let h = size as f64 * 0.5; let me = &*self; let tx = p.texel;
        let old = if key.is_empty() { None } else { std::fs::read(&key).ok() }; if let Some(b) = old { for (x, y) in p.d.iter_mut().zip(b.chunks_exact(4)) { *x = f32::from_le_bytes(y.try_into().unwrap()) } } else {
        par(size, |j| { let row = out.slice(j * size * K, size * K); let mut f = [0f32; C]; for i in 0..size { let (x, y) = ((i as f64 + 0.5 - h) * tx / me.r, (j as f64 + 0.5 - h) * tx / me.r); let t = (x * x + y * y).sqrt(); if t > 1.75 { continue } let k = if t < 1e-12 { 1.0 } else { t.sin() / t }; let d = add(add([c[0] * t.cos(), c[1] * t.cos(), c[2] * t.cos()], e, x * k), n, y * k); me.fine.read(d, &mut f); if let Some(g) = &me.ground { g.lift(d, tx, &mut f) } let mut c = me.column(d, tx, &f); if let Some(g) = &me.ground { g.seat(d, tx, &mut c) } row[i * K..(i + 1) * K].copy_from_slice(&c); } }); if !key.is_empty() { crate::writef(&key, &p.d) } }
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
            1 => { // water ice: a belt north of the equator, caps on the great volcanoes, polar hoods; and a storm of dust below
                let wh = al(f[ch::UH], f[ch::UH + 1]); let h = self.land.read(d)[0] * 1e-3; let up = self.land.read(unit(add(d, wh, -110.0 / r)))[0] * 1e-3; let deg = (la as f32).to_degrees(); let th = f[ch::TH]; let g = 0.75 * th + 0.75 * fbm(p, 420.0, 6.0, cut, 0.5, 12).0; let st = 1.49 * streak(p, wh, 6.0, 170.0, cut, 0.45, 71);
                let belt = (-((deg - 9.0) / 13.0).powi(2)).exp(); let hood = smooth(50.0, 70.0, deg) + 0.55 * smooth(-52.0, -72.0, deg); let oro = smooth(5.0, 18.0, 0.55 * up + 0.45 * h.max(up) + 2.2 * g + 1.2 * st); let a = 0.62 * belt + 0.95 * hood + 1.45 * oro + 0.30 * g + 0.17 * st - 0.52; let t = 0.80 * soft(a, 0.06).powf(1.5).min(1.8); let z = (12.0 + 12.0 * oro + 4.0 * th).max(h + 2.0); c[6] = z; c[7] = z + 6.0; c[8] = t / 6.0;
                // dust lifted along the edge of the southern cold air: sharp fronts, heaped behind them
                let s = -((deg + 34.0) / 9.0).powi(2) - ((d[1].atan2(d[0]).to_degrees() as f32 + 118.0) / 24.0).powi(2); let q = warp_(p, 90.0, 500.0, 61); let cell = { let (x, y, _) = worley(sc(q, 1.0 / 95.0), 62); (smooth(0.0, 0.5, y - x) - 0.5) * (1.0 - smooth(0.1, 0.3, (tx / 95.0) as f32)) }; let a = 1.25 * s.exp() + 0.42 * f[ch::TL] * smooth(-3.0, 0.0, s) + 0.35 * fbm(q, 260.0, 4.0, cut, 0.45, 63).0 + 0.30 * cell - 0.62 - 0.5 * smooth(-1.0, -4.0, s); let t = 4.5 * soft(a, 0.05).powf(1.3).min(1.8); if t > 0.0 { c[0] = h.max(-6.0) + 0.1; c[1] = c[0] + 3.0 + 9.0 * soft(a, 0.01).min(1.4); c[2] = t / (c[1] - c[0]); } }
            2 => { // a deck without a gap, its top waved by a kilometre or two. What shows is an unknown dark substance in it (c[9]), seen only in violet
                // light, drawn by four-day winds that carry the middle latitudes round faster and slowly poleward: a sideways Y
                let lon = d[1].atan2(d[0]); let lo = lon + 1.5 * la.abs().powf(1.25); let q = [r * la.cos() * lo.cos(), r * la.cos() * lo.sin(), r * la.sin() * 1.6]; let sg = la.signum(); let wind = unit(add(sc(e, -1.0), n, 0.10 * sg + 0.45 * la)); let big = 1.49 * fbm(q, 6500.0, 700.0, cut, 0.7, 21).0; let q2 = warp_(q, 160.0, 1500.0, 26);
                let s = 1.49 * streak(q2, wind, 9.0, 2400.0, cut, 0.55, 22); let low = smooth(0.75, 0.25, la.abs() as f32); let (x, y, _) = worley(sc(warp_(p, 90.0, 700.0, 27), 1.0 / 330.0), 28); let cell = (0.42 - (y - x)) * 1.4 * low * smooth(0.0, 0.5, (lon - 0.35).cos() as f32) * (1.0 - smooth(0.1, 0.3, (tx / 330.0) as f32)); let fine = fbm(q2, 240.0, 10.0, cut, 0.4, 23).0;
                let y_ = (0.5 + 0.5 * (lo - 0.6).cos() as f32) * (0.35 + 0.65 * smooth(1.0, 0.1, la.abs() as f32)); let collar = smooth(0.80, 1.02, la.abs() as f32); let hole = smooth(1.12, 1.35, la.abs() as f32); let m = 0.55 + 0.75 * (y_ - 0.45) + 0.24 * big + 0.27 * s + 0.40 * cell + 0.08 * fine - 0.62 * collar + 0.35 * hole;
                c[9] = m.clamp(0.02, 1.6); let hgt = 0.35 * s + 0.5 * cell + 0.3 * big; c[3] = 48.5; c[4] = 62.0 + 0.3 * hgt; c[5] = 24.0 / 13.5; c[6] = c[4]; c[7] = 71.0 - 5.0 * smooth(0.9, 1.3, la.abs() as f32) + 0.9 * hgt; c[8] = 6.5 / (c[7] - c[6]); }
            3 => { // methane: heaped storms round the summer pole, streaks at 40 S, an arrow of cloud at the equator; all far below the haze
                let g = 1.49 * fbm(warp_(p, 60.0, 500.0, 36), 900.0, 5.0, cut, 0.5, 31).0; let s = 1.49 * streak(p, e, 7.0, 420.0, cut, 0.45, 32); let lf = la as f32; let zone = (-((lf + 1.28) / 0.24).powi(2)).exp() + 0.55 * (-((lf + 0.70) / 0.08).powi(2)).exp(); let lo = lf.sin().abs().max(0.02); let x = (d[1].atan2(d[0]) as f32 - 0.95) * 2575.0; let arrow = (-((lf.abs() * 2575.0 - 0.45 * (x + 700.0).max(0.0)) / 90.0).powi(2)).exp() * smooth(-700.0, -600.0, x) * smooth(900.0, 300.0, x); let _ = lo;
                let a = 0.42 * g + 0.40 * s * smooth(1.1, 0.8, lf.abs()) + 1.9 * zone + 1.5 * arrow - 1.75; let t = 11.0 * soft(a, 0.02).min(2.0); c[3] = 12.0; c[4] = 13.0 + 17.0 * soft(a, 0.02).min(1.0); c[5] = t / (c[4] - c[3]); }
            _ => { // silicate where the simulated air is colder than its condensation point: night side and the western edge; combed by the jet
                let wl = al(f[ch::UH], f[ch::UH + 1]); let th = f[ch::TH]; let lat = d[2] as f32; let g = 0.65 * th + 0.55 * 1.49 * streak(warp_(p, 1500.0, 16000.0, 46), wl, 7.0, 15000.0, cut, 0.55, 42) + 0.30 * 1.49 * fbm(warp_(p, 700.0, 6000.0, 47), 5200.0, 100.0, cut, 0.45, 43).0; let (x, y, _) = worley(sc(warp_(p, 1500.0, 9000.0, 48), 1.0 / 7000.0), 49); let cell = (smooth(0.0, 0.5, y - x) - 0.5) * smooth(0.25, 0.7, lat.abs());
                let a = (1560.0 - f[ch::T]) / 190.0 + 0.55 * g + 0.45 * cell; let t = 7.5 * soft(a, 0.03).min(2.0).powf(1.3); let z = 1050.0 + 130.0 * g + 90.0 * cell; c[6] = z - 260.0; c[7] = z + 260.0; c[8] = t / 520.0; }
        } c
    }
    /// Extinction at a point, 1/km: droplets and crystals. `foot` is the size being resolved there, km.
    #[inline] pub fn ext(&self, p: V, foot: f64) -> (f32, f32, Col, f64) {
        let rr = dot(p, p).sqrt(); let z = (rr - self.r) as f32; let d = sc(p, 1.0 / rr); let (mut c, mut tx) = self.read(d); if tx > 1e8 { return (0.0, 0.0, c, tx) }
        if z > c[1].max(c[4]).max(c[7]).max(c[13]) + 1.0 { return (0.0, 0.0, c, tx) } let blk = Block::get(); let near = self.kind == 0 && foot < 2.7 && (z < c[1].max(c[4]) + 0.9 && (c[2] > 0.0 || c[5] > 0.0)); let mut zz = z;
        let mut u = 0f32; let mut wd = 1f32; let depth = if z < c[1] + 0.3 { c[1] - c[0] } else { c[4] - c[3] }; let big = smooth(2.5, 7.0, c[4] - c[3]) * smooth(0.5, 6.0, c[5] * (c[4] - c[3]));
        if near { // solid billows, sizes halving from 3.4 km; a cloud carries only those that fit it. The place of reading moves, so walls bulge and overhang; then see `fill`
            let (mut am, mut tot, mut lost) = (0f32, 1e-6f32, 0f32); let mut l = 3.4f64; let mut v = [0f64; 3]; let mut lump = 0f64; let ff = foot as f32; let hs = ((c[10] * if c[15] > 0.02 { 1.0 } else { 1.0 - smooth(0.04, 0.22, ff) }).max(big) * (1.0 - smooth(0.35, 1.05, ff))) as f64;
            for o in 0..8 { let fit = (1.0 - smooth(0.45, 1.1, l as f32 / depth.max(0.25))) as f64; let fade = ((l / foot - 2.2) / 2.6).clamp(0.0, 1.0); let a = fit * (l / 3.4).powf(0.55); tot += (a * a) as f32; lost += (a * a * (1.0 - fade * fade)) as f32; if fade * fit > 0.0 { let g = 1.0 / l; let q = [(0.8 * p[0] + 0.6 * p[1]) * g + 5.1 * o as f64, (0.8 * p[1] - 0.6 * p[0]) * g, p[2] * g - 3.3 * o as f64]; let b = blk.read(q); am += b[0] * (fade * a) as f32; lump += b[0] as f64 * fade * fit * l * 0.95; if o < 7 { for i in 0..3 { v[i] += b[1 + i] as f64 * fade * fit * l * if o < 3 { 0.22 } else { 0.30 }; } } } l /= 2.05; }
            u = 1.0 - cdf(am / (0.165 * tot.sqrt())); wd = 0.07 + 0.6 * (lost / tot).sqrt(); if hs > 0.05 { // the flat base stays flat: moves grow with height in the cloud
                let lift = smooth(0.0, 0.35, (z - c[0].min(if c[5] > 0.0 { c[3] } else { 1e9 })) / depth.max(0.2)) as f64; let s = hs * (0.35 + 0.65 * lift); let q = [p[0] + v[0] * s, p[1] + v[1] * s, p[2] + v[2] * s]; let rq = dot(q, q).sqrt(); let (c2, t2) = self.read(sc(q, 1.0 / rq)); if t2 < 1e8 { c = c2; tx = t2; zz = z + (((rq - rr) * 0.8 - 0.35 * lump * hs) * lift) as f32; } } }
        // Mean extinction k times a profile becomes cloud of a natural density in a matching share of the space: the mean stays, the edge turns hard
        let nw = 1.0 - smooth(0.30, 0.90, foot as f32); // one size of lump at the edge of sight would look like cobbles
        let fill = |k: f32, prof: f32, heap: f32, solid: f32| -> f32 { let m = k * prof; let heap = heap.min(1.0) * nw; if !near || heap < 0.02 || m <= 0.0 { return m } let ks = solid.max(1.25 * k); let f = ((m / ks - 0.13) * 3.4 + 0.10).clamp(0.0, 1.15); let e = ks * smooth(-wd, wd, f - u) * smooth(0.0, 0.12, f); mix(m, e, heap) };
        let prof = |b: f32, t: f32, rb: f32, rt: f32| -> f32 { if zz <= b || zz >= t { return 0.0 } ((zz - b) / rb).min(1.0) * ((t - zz) / rt).min(1.0) }; let (h1, h2) = (c[1] - c[0], c[4] - c[3]);
        let lo = if c[2] > 0.0 && h1 > 0.01 { let (rb, rt) = (0.12 * h1, mix(0.22, 0.42, c[10]) * h1); let rb = if near { rb.min(0.06) } else { rb }; fill(c[2], prof(c[0], c[1], rb, rt) * h1 / (h1 - 0.5 * (rb + rt)), c[10] * 1.3 * (1.0 - smooth(0.04, 0.22, foot as f32)), 30.0) /* a sheet hardens only close by: from orbit its thin rims must stay thin */ } else { 0.0 };
        // a heap is carved from all sides: F is 0 on the smooth hull and 1 in the heart, and the billows eat inward from the hull
        let lo = if near && c[15] > 0.01 && nw > 0.0 { let hz = zz - c[0]; let e = if hz <= 0.0 || hz >= h1 { 0.0 } else { let g = c[15] * (1.0 - (hz / h1).powf(2.4)); 34.0 * smooth(-wd * 0.55, wd * 0.55, g / 0.62 - u * u.sqrt()) * smooth(0.0, 0.05, hz) * smooth(0.0, 0.05, g) }; mix(lo, e, nw * smooth(0.0, 0.08, c[15])) } else { lo };
        let de = if c[5] > 0.0 && h2 > 0.0 { let (rb, rt) = ((0.10 * h2).min(0.25), (0.14 * h2).min(1.1)); fill(c[5], prof(c[3], c[4], rb, rt) * h2 / (h2 - 0.5 * (rb + rt)), smooth(0.36, 0.6, c[9]), 17.0) } else { 0.0 };
        let mi = if c[14] > 0.0 && z > c[12] && z < c[13] { let x = (z - c[12]) / (c[13] - c[12]); c[14] * 6.0 * x * (1.0 - x) } else { 0.0 };
        let hi = if c[8] > 0.0 && z > c[6] && z < c[7] { let x = (z - c[6]) / (c[7] - c[6]); c[8] * 6.0 * x * (1.0 - x) } else { 0.0 };
        let ice = if self.kind > 0 { 0.0 } else { smooth(6.0, 10.0, z) }; (lo + mi + de * (1.0 - ice), hi + de * ice, c, tx)
    }
}
/// Columns for an Earth-like world: five causes, four layers.
///
/// | layer | kinds |
/// |---|---|
/// | low | closed cells, open cells, streets, trade cumulus, polar and frontal scud |
/// | deep | fronts drawn out by the wind, towers |
/// | middle | altocumulus and altostratus, rippled by waves |
/// | ice | cirrus drawn out by the high wind, anvils |
impl Sky {
    pub fn column(&self, d: V, tx: f64, f: &[f32; C]) -> Col {
        if self.kind > 0 { return self.other(d, tx, f) }
        let r = self.r; let p = sc(d, r); let land = self.land.read(d); let hgt = (land[0] * 1e-3).max(0.0); let sea = mix(f[ch::SEA].clamp(0.0, 1.0), if land[0] < 0.0 { 1.0f32 } else { 0.0 }, 0.25); let mut c = [0f32; K];
        let v3 = |k: usize| sc([f[k] as f64, f[k + 1] as f64, f[k + 2] as f64], r); let (e, n) = frame(d); let dir = |u: f32, v: f32| { let s = ((u * u + v * v) as f64).sqrt().max(0.5); add(sc(e, u as f64 / s), n, v as f64 / s) };
        let (ul, vl, uh, vh) = (f[ch::UL], f[ch::UL + 1], f[ch::UH], f[ch::UH + 1]); let (wl, wh) = (dir(ul, vl), dir(uh, vh)); let spl = (ul * ul + vl * vl).sqrt();
        let (rh0, rh1, rh2, rh3) = (f[ch::RH], f[ch::RH + 1], f[ch::RH + 2], f[ch::RH + 3]); let w = [f[ch::W], f[ch::W + 1], f[ch::W + 2], f[ch::W + 3]]; let ts = f[ch::TS];
        // Patterns are born, drift with the wind and fade: day-long ones carried by the simulated flow, six-hour ones by the local wind
        let (ga, gb) = (generations(self.hours, 24.0), generations(self.hours, 6.0)); let drift = |u: f32, v: f32, h: f64| -> V { let q = add(add(p, e, -(u as f64) * 3.6 * h), n, -(v as f64) * 3.6 * h); let l = dot(q, q).sqrt(); sc(q, r / l) };
        let day = |k: &dyn Fn(V, u32) -> f32, a: usize, b: usize| -> f32 { let mut s = 0.0; for (g, x) in [(ga[0], a), (ga[1], b)] { if g.w > 0.01 { s += g.w * k(v3(x), ((g.id - 3) * 1009) as u32) } } s };
        let hour = |k: &dyn Fn(V, u32) -> f32, u: f32, v: f32| -> f32 { let mut s = 0.0; for g in &gb { if g.w > 0.01 { s += g.w * k(drift(u, v, g.age - 3.0), ((g.id - 15) * 1013) as u32) } } s };
        let (cl, ch_) = (tx * f[ch::SL].max(1.0) as f64, tx * f[ch::SH].max(1.0) as f64);
        // carried by the flow: drawn into threads wherever the wind has sheared it. Spread 1 (the noise has 0.67)
        let gl = 1.49 * day(&|q, s| fbm(q, 900.0, 9.0, cl, 0.36, 11u32.wrapping_add(s)).0, ch::XL, ch::XL2); let gh = 1.49 * day(&|q, s| fbm(q, 900.0, 9.0, ch_, 0.36, 12u32.wrapping_add(s)).0, ch::XH, ch::XH2);
        let warp = |p: V, a: f64, l: f64, s: u32| -> V { [p[0] + a * noise(sc(p, 1.0 / l), s) as f64, p[1] + a * noise(sc(p, 1.0 / l), s + 1) as f64, p[2] + a * noise(sc(p, 1.0 / l), s + 2) as f64] };
        // small threads go on where the page's own end, along the local wind
        let fl = if spl < 6.0 { 0.0 } else { 1.49 * hour(&|q, s| streak(warp(q, 6.0, 70.0, 24), wl, 5.0, 34.0, tx, 0.36, 21u32.wrapping_add(s)), ul, vl) * 1.5 }; let fh = if uh * uh + vh * vh < 144.0 { 0.0 } else { 1.49 * hour(&|q, s| streak(warp(q, 6.0, 70.0, 27), wh, 6.0, 34.0, tx, 0.36, 22u32.wrapping_add(s)), uh, vh) * 1.5 };
        let (kl, kh) = (smooth(6.0, 16.0, spl) * 0.22, smooth(12.0, 35.0, (uh * uh + vh * vh).sqrt()) * 0.26); let (gl, gh) = (0.52 * gl + 0.78 * f[ch::TL] + kl * fl, 0.46 * gh + 0.80 * f[ch::TH] + kh * fh);
        let gx = 0.50 * f[ch::TH] + 0.8 * kh * fh + 1.1 * 0.55 * 1.49 * day(&|q, s| fbm(q, 420.0, 9.0, ch_.min(cl), 0.32, 14u32.wrapping_add(s)).0, ch::XH, ch::XH2);
        // young texture, standing in the local wind
        let gm = 1.49 * hour(&|q, s| fbm(q, 60.0, 0.35, tx, 0.40, 13u32.wrapping_add(s)).0, ul, vl); let vm = 2.2 * fbm_rest(60.0, 0.35, tx, 0.40);
        // ---- hurricanes, in their own polar frame
        let mut hur = 0f32; let (mut ht, mut hi_, mut htop, mut core_) = (0f32, 0f32, 0f32, 0f32);
        for s in &self.model.storms { let q = dot(d, s.c); if q < 0.985 { continue } let rr = q.acos() * r; let x = (rr / (s.rm * 1e-3 * s.size)) as f32; if x > 26.0 { continue } let (ce, cn) = frame(s.c); let th = dot(d, cn).atan2(dot(d, ce)) as f32 * s.sign as f32 - ((self.hours - 48.0) * std::f64::consts::TAU / 11.0) as f32; let g = 0.6 * gm; let gl = 0.5 * gl;
            // bands wind inward as logarithmic spirals of 10 to 20 degrees; rough at every scale; more to the front right
            let ph = th + (x + 0.35).ln() / 0.27 + 0.35 * gl; let b1 = (0.5 + 0.5 * ph.cos()).powf(1.4); let b2 = 0.5 + 0.5 * (ph * 3.0 + 1.3 * gl + 0.5 * g).cos(); let band = 0.50 * b1 + 0.50 * b2;
            let eye = smooth(0.40, 0.95, x + 0.13 * g * smooth(0.0, 0.8, x) + 0.05 * (th * 3.0 + 1.0).sin()); let wall = (-((x - 1.35) / 0.75).powi(2)).exp(); let cdo = 1.0 - smooth(3.6, 7.8, x + (band - 0.5) + 0.75 * g + 0.8 * gl);
            let around = unit(cross(s.c, d));
            let fib = streak(p, unit(add(around, add(d, s.c, -q), 0.35 / rr.max(1.0) * r)), 5.0, 70.0, tx, 0.45, 91);
            let out = smooth(1.5, 4.0, x) * (1.0 - smooth(9.0, 21.0, x)); let a = (band - 0.50) * 2.6 + 0.75 * g + 0.25 * fib - 0.060 * (x - 5.0); let rb = soft(a, vm * 0.35) * out; 
            ht += eye * (70.0 * wall + 30.0 * cdo * (0.45 * g).exp()) + 45.0 * rb; hi_ += eye * (9.0 * cdo + 3.2 * smooth(0.15, 0.95, 0.5 * band + 0.45 + 0.24 * fib) * (1.0 - smooth(5.0, 15.0, x + 3.0 * gl + 6.5 * (band - 0.5) + 1.2 * fib)) * (1.0 - smooth(18.0, 25.5, x)));
            htop = htop.max(16.2 * cdo.max(wall) - 1.6 * smooth(0.0, 1.6, 1.8 - x) * (1.0 - wall) + 0.5 * g * (1.0 - cdo * 0.5)).max(rb.min(1.0) * 12.5); hur = hur.max(1.0 - smooth(9.0, 22.0, x)); core_ = core_.max((1.0 - eye) * smooth(-0.5, 0.6, gm + 0.4)); }
        let calm = 1.0 - hur;
        // ---- low cloud
        let warm = smooth(283.0, 296.0, ts); let sink = smooth(-0.05, 0.05, f[ch::OM]) * (1.0 - smooth(0.50, 0.85, rh1)); let cold = smooth(5.0, 9.5, f[ch::DT]) * smooth(5.0, 11.0, spl) * sea * (1.0 - smooth(0.7, 0.95, rh1));
        let sheet = (smooth(16.5, 23.0, f[ch::LTS]) * sink * (0.25 + 0.75 * sea) * smooth(0.55, 0.85, rh0)).max(0.75 * smooth(0.82, 1.0, rh0) * (1.0 - smooth(270.0, 285.0, ts)) * smooth(0.25, 0.7, rh1)).max(0.42 * smooth(0.60, 0.92, rh0) * (1.0 - smooth(276.0, 290.0, ts)) * (0.45 + 0.55 * sea)) * (1.0 - cold);
        let front = smooth(0.02, 0.25, w[0] + w[1]) * (1.0 - warm);
        // how full the sheet is: thick in its heart, thinning over hundreds of km to scattered cells
        let full = (2.1 * sheet + 0.55 * front + 0.62 * gl * (0.35 + 0.65 * smooth(0.02, 0.35, sheet + front)) - 0.66) * calm; let mut tl = 0f32; let mut hl = 0f32; let mut heap = 0f32; let base0 = 0.45 + 1.4 * (1.0 - rh0).clamp(0.0, 0.7);
        let cells = |q: V, size: f64, s: u32| -> f32 { let q = warp(warp(q, size * 0.17, size * 1.6, 31), size * 0.08, size * 0.28, 34); let (a, b, _) = worley(sc(q, 1.0 / size), 5u32.wrapping_add(s)); b - a };
        // unresolved cells keep their mean and lose their contrast
        let seen = |size: f64| 1.0 - smooth(0.10, 0.30, (tx / size) as f32);
        if full > -0.9 { let coarse = smooth(-0.4, 0.4, gx + 0.4 * gl); let mut e = 0f32; let mut sn = 0f32; for (sz, k) in [(17.0f64, 1.0 - coarse), (34.0, coarse)] { if k < 0.01 { continue } let v = seen(sz); sn += k * v; if v > 0.0 { e += k * v * hour(&|q, s| cells(q, sz, s) * 1.0, ul, vl).max(0.0) } }
            let dome = smooth(0.0, 0.42, e); let x = dome - 0.62; let fine = 0.24 * gm * (0.35 + 0.65 * sn); let m = full + 1.05 * x * sn + fine; let t = soft(m, 0.03 + 0.05 * vm + 0.34 * (1.0 - sn)); tl += 15.0 * t.min(2.0).powf(1.9) * (0.22 * gm).exp() * (1.0 - 0.36 * (1.0 - sn) - 0.10 * vm); // uneven cloud sends back less than its mean would: see the tests
            hl = hl.max(0.10 + 0.62 * t.min(1.4) * (0.30 + 0.70 * mix(0.6, dome, sn)) * (1.0 + 0.12 * gm)); heap = heap.max(0.30 * smooth(0.0, 0.1, t)); }
        if cold > 0.02 { // cold air over warm water: streets first, then open cells that grow downwind
            let old = smooth(-0.6, 0.5, gl + 1.2 * (cold - 0.5)); let v = seen(32.0); let e = if v > 0.0 { hour(&|q, s| cells(q, 32.0, s), ul, vl).max(0.0) } else { 0.2 }; let wall = (1.0 - smooth(0.03, 0.24, e)) - 0.36; let vs = seen(7.0); let st = if vs > 0.0 { 1.49 * hour(&|q, s| streak(warp(q, 1.2, 14.0, 44), wl, 9.0, 9.0, tx, 0.35, 41u32.wrapping_add(s)), ul, vl) } else { 0.0 };
            let m = cold * 1.0 - 0.55 + 0.30 * gl + mix(0.55 * st * vs, 1.25 * wall * v, old) + 0.32 * gm; let t = soft(m, 0.02 + 0.06 * vm + 0.12 * (1.0 - mix(vs, v, old))); tl += 26.0 * t.min(1.5).powf(1.2) * (1.0 - 0.22 * (1.0 - mix(vs, v, old)) - 0.12 * vm); hl = hl.max(0.4 + 2.0 * t.min(1.2) * mix(0.6, 1.2, old)); heap = heap.max(smooth(0.0, 0.1, t)); }
        // cumulus gathers along the rims of old showers, rings some 40 km wide, in some places and not in others
        let va = seen(42.0); let arcs = if va > 0.0 { let e = hour(&|q, s| cells(q, 42.0, s), ul, vl).max(0.0); va * smooth(-0.5, 0.9, gx + 0.3 * gh) * 1.9 * ((1.0 - smooth(0.03, 0.30, e)) - 0.42) } else { 0.0 } + (1.0 - va) * 0.24 * smooth(-0.5, 0.9, gx + 0.3 * gh);
        // cumulus one by one: families of sizes, each a heap of domes on one flat base; too small for the texel, they enter as an even veil of the same light
        let damp = smooth(0.42, 0.80, rh0); let cu = ((0.30 * sea * (0.35 + 0.65 * warm) + 0.24 * (1.0 - sea) * warm) * damp * (1.0 - 0.8 * smooth(0.05, 0.5, sheet)) * (1.0 - 0.7 * cold) * calm + 0.04 * damp).clamp(0.0, 0.5) * (1.20 * gl + 0.75 * gx + 0.42 * gm.clamp(-1.8, 1.8) + 0.09 * vm + arcs - 1.40).exp().min(2.6); let mut cu_top = 0f32; let mut core = 0f32; let mut cu_t = 0f32; let mut veil = 0f32;
        if cu > 0.004 { let deepn = mix(0.75, 1.25, smooth(0.35, 0.75, rh1)); for (o, (sz, share)) in [(11.0f64, 0.16f32), (5.2, 0.30), (2.5, 0.32), (1.2, 0.16)].into_iter().enumerate() { let v = 1.0 - smooth(0.10, 0.22, (tx / sz) as f32); let pr = (cu * share / 0.13).min(0.95); let depth = [2.3f32, 1.35, 0.75, 0.36][o] * deepn; let tn = 34.0 * depth * 0.6;
                if v < 1.0 { let cov = 0.13 * pr * (1.0 + 0.3 * gm).max(0.1); veil += (1.0 - v) * blend(tn, cov) }
                if v > 0.0 { for g in &gb { if g.w < 0.05 { continue } let q0 = drift(ul, vl, g.age - 3.0); let q = warp(q0, sz * 0.05, sz * 0.22, 47); spots(q, r, sz, 700 + 13 * o as u32 + ((g.id - 15) * 1013) as u32, 0.62, |dv, h| { let a = (h & 255) as f32 / 255.0; let k = smooth(0.0, 0.25, pr - a) * g.w; if k <= 0.0 { return } let b = (h >> 8 & 255) as f32 / 255.0; let rad = sz as f32 * (0.17 + 0.11 * b) * k.sqrt();
                    // a main heap and four lesser ones round it
                    let (mut hh, mut mm) = (0f32, 0f32); for i in 0..5u32 { let u = h.wrapping_mul(2654435761).rotate_left(5 * i); let (an, l, s) = if i == 0 { (0.0, 0.0, 1.0) } else { ((u & 255) as f32 * 0.02454, rad * (0.55 + 0.35 * (u >> 8 & 255) as f32 / 255.0), 0.42 + 0.30 * (u >> 16 & 255) as f32 / 255.0) }; let x = dot(dv, e) as f32 - l * an.cos(); let y = dot(dv, n) as f32 - l * an.sin(); let z = 1.0 - (x * x + y * y) / (rad * s).powi(2); if z > 0.0 { hh = hh.max(z.powf(0.42) * s.powf(0.8)); mm = 1.0 - (1.0 - mm) * (1.0 - z); } }
                    cu_top = cu_top.max(v * k * hh * depth * (0.65 + 0.7 * b)); core = core.max(v * mm); }); } } }
            if cu_top > 0.0 { cu_t = 34.0 * cu_top; } }
        // the two low families share a layer: the sheet where there is one, otherwise the heaps
        let solid = smooth(0.0, 0.25, cu_top); if tl > 0.0 || cu_top > 0.0 || veil > 0.0 { let base = (base0 * mix(1.0, 0.85, smooth(0.1, 0.6, sheet))).max(0.25) + hgt; let deep_ = hl.max(cu_top).max(if veil > 0.0 { 0.35 } else { 0.0 }).max(0.05); c[0] = base; c[1] = base + deep_; c[2] = (tl + cu_t + veil) / deep_; c[10] = heap.max(solid); c[15] = core * smooth(0.0, 0.5, cu_t / (cu_t + tl + veil + 0.01)); }
        else { c[0] = base0.max(0.25) + hgt; c[1] = c[0]; c[2] = 0.0; }
        if core_ > 0.0 { let t = 9.0 * core_ * core_; c[0] = 0.4; c[1] = 1.3; c[2] = (t / 0.9).max(c[2] * 0.2); c[10] = 0.8; }
        // ---- fronts and lifted air: water the simulation condensed along each parcel's path, drawn out by the flow
        let trop = 8.6 + 6.8 * smooth(278.0, 300.0, ts); let lw = (w[0] * 0.4 + w[1] + w[2]) * calm * (1.0 - 0.94 * smooth(288.0, 296.5, ts)); let rh = 0.55 * smooth(0.72, 1.0, rh1) + 0.45 * smooth(0.70, 1.0, rh2);
        let af = 0.40 * (lw.max(1e-5) * 9.0).ln().clamp(-5.0, 2.4) + 0.85 * (rh - 0.45) + 0.42 * gx + 0.36 * gl + 0.27 * gm * (1.0 - 0.45 * smooth(2.0, 7.0, tx as f32)) + 0.12; let fr = soft(af, 0.012 + vm * 0.073 + 0.05 * smooth(2.0, 7.0, tx as f32)); let mut tf = (5.5 * fr.powf(1.25) * (0.95 * fr.min(2.4)).exp()).min(130.0);
        let sq = if tf > 1.0 && w[1] + w[2] > 0.12 { let v = seen(13.0); if v > 0.0 { v * (smooth(0.0, 0.4, hour(&|q, s| cells(q, 13.0, s), ul, vl)) - 0.55) } else { 0.0 } } else { 0.0 }; let burst = smooth(0.12, 0.6, w[1] + w[2]) * smooth(0.8, 1.6, fr); tf *= (0.9 * sq * burst).exp();
        let topf = (3.0 * w[1] + 6.0 * w[2] + 9.4 * w[3] + 0.08) / (w[1] + w[2] + w[3] + 0.02) + 1.1 * (fr - 0.7).clamp(-1.0, 1.4) + 0.45 * gm + 1.8 * sq * burst + 0.5 * gx;
        // ---- storms one by one: towers under ice that spreads downwind. They crowd where the simulation rains and leave gaps between
        let cr = 1.15 * f[ch::CR] + (20.0 * w[2] + 12.0 * w[1] + 9.0 * w[3]) * smooth(291.0, 298.0, ts); let conv = (1.0 - (-(cr / 12.0).powf(1.15)).exp()) * smooth(0.42, 0.88, rh1) * calm * smooth(286.0, 294.0, ts); let (mut td, mut dtop, mut an, mut atop, mut acl) = (0f32, 0f32, 0f32, 0f32, 0f32);
        if conv > 0.006 { let crowd = (1.05 * gl + 0.45 * gx - 0.55).exp().min(2.6); let sh = [uh - ul, vh - vl]; let ss = (sh[0] * sh[0] + sh[1] * sh[1]).sqrt().max(1.0); let (sx, sy) = (sh[0] / ss, sh[1] / ss); let fib = 1.49 * hour(&|q, s| streak(q, wh, 5.0, 34.0, tx, 0.42, 61u32.wrapping_add(s)), uh, vh);
            for (o, (sz, act)) in [(170.0f64, 0.50f32), (72.0, 0.75), (30.0, 0.9)].into_iter().enumerate() { let pr = (conv * crowd * act).min(0.97); let v = 1.0 - smooth(0.10, 0.25, (tx / sz) as f32); if v < 1.0 { an += (1.0 - v) * blend(9.0, [0.235f32, 0.20, 0.04][o] * pr) } if v <= 0.0 { continue }
                for g in &gb { if g.w < 0.05 { continue } let q0 = drift(0.6 * ul + 0.4 * uh, 0.6 * vl + 0.4 * vh, g.age - 3.0); let q = warp(q0, sz * 0.055, sz * 0.24, 57); spots(q, r, sz, 800 + 17 * o as u32 + ((g.id - 15) * 1013) as u32, 1.35, |dv, h| { let a = (h & 255) as f32 / 255.0; let k = smooth(0.0, 0.30, pr - a) * g.w; if k <= 0.0 { return } let b = (h >> 8 & 255) as f32 / 255.0; let (x, y) = (dot(dv, e) as f32, dot(dv, n) as f32); let rad = sz as f32 * (0.26 + 0.18 * b) * (0.3 + 0.7 * k); let (al, ac) = (x * sx + y * sy, x * sy - y * sx); let lean = (ss / 20.0).min(1.4);
                    let al2 = if al > 0.0 { al / (1.0 + lean) } else { al * (1.0 + 0.3 * lean) }; let far = (al2 * al2 + ac * ac).sqrt() / rad * (1.0 + 0.10 * gm + 0.13 * gx); let (hot, tall) = ((x * x + y * y).sqrt(), [1.0f32, 0.96, 0.62][o] * (0.90 + 0.12 * b)); let zt = trop * tall * (0.55 + 0.45 * k);
                    if o < 2 && far < 1.6 { // the ice: thick over the updraught, thin and combed at the rim
                        let rim = 1.0 - smooth(0.50, 1.30, far + 0.09 * fib * smooth(0.45, 1.1, far)); let t = v * k * rim * (1.4 + 34.0 * (-(far * 2.3).powf(1.6)).exp()); an += t; let ring = 0.045 * (hot * 0.9 - 2.0).sin() * (-(hot / 26.0)).exp() * seen(7.0); atop = atop.max(zt + ring - 0.9 * far * far * smooth(0.3, 1.0, far)); acl = acl.max(rim * k); }
                    // the towers under it: a cluster, the strongest pushing through the ice
                    let nt = [5u32, 3, 2][o]; for i in 0..nt { let u = h.wrapping_mul(2654435761 + 2 * i).rotate_left(7 * i + 3); let l = rad * [0.42, 0.34, 0.5][o] * if i == 0 { 0.25 } else { 1.0 }; let ang = (u & 255) as f32 * 0.02454; let rt = [8.5f32, 6.5, 4.0][o] * (0.6 + 0.6 * (u >> 8 & 255) as f32 / 255.0) * k.sqrt(); let (tx_, ty_) = (x - l * ang.cos(), y - l * ang.sin()); let m = 1.0 - (tx_ * tx_ + ty_ * ty_).sqrt() / rt * (1.0 + 0.16 * gm); if m > 0.0 { let m = m.min(1.0); let prof = m.powf(0.45); let peak = zt * if i == 0 { 1.03 } else { 0.70 + 0.34 * (u >> 16 & 255) as f32 / 255.0 }; let z = 1.0 + (peak - 1.0) * prof * (0.8 + 0.2 * k); if z > dtop { dtop = z } td = td.max(v * k * 210.0 * smooth(0.0, 0.35, m)); } } }); } }
            // mid-size heaps between the storms come from the cumulus above
        }
        let tm = tf + td + ht; if tm > 0.02 { let wa = [tf / tm, td / tm, ht / tm]; let ns = smooth(0.0, 0.7, (w[2] + w[3]) / (w[0] + w[1] + w[2] + w[3] + 1e-4) - 0.5); let b = mix(mix(1.4, 0.9, warm), 2.8, ns); c[3] = wa[0] * b + wa[1] * base0.max(0.5) + wa[2] * 0.7 + hgt; let t = wa[0] * topf.clamp(b + 0.7, trop) + wa[1] * dtop + wa[2] * htop.max(3.0); c[4] = t.max(c[3] + 0.4); c[5] = tm / (c[4] - c[3]); c[9] = (wa[0] * (0.30 + 0.5 * burst) + smooth(0.0, 0.15, wa[1]) + wa[2] * 0.6).min(1.0); }
        // ---- middle cloud: moist sheets near fronts and storms, broken into rows by waves in the sheared air, and lee waves behind ranges
        let up = |k: f64| self.land.read(unit(add(d, wl, -k / r))); let lee = if tx < 6.0 && spl > 4.0 { let q = up(45.0); smooth(0.7, 2.2, (q[0] * 1e-3).max(0.0) - hgt + 0.5 * q[1].min(1.0)) * smooth(0.35, 0.7, rh1) } else { 0.0 };
        let vs = seen(8.0); let shear = unit(add(add([0.0; 3], wh, ((uh * uh + vh * vh) as f64).sqrt()), wl, -spl as f64)); let across = unit(cross(d, if lee > 0.3 { wl } else { shear })); let rip = if vs > 0.0 { 1.49 * hour(&|q, s| streak(warp(q, 2.0, 40.0, 84), across, 2.4, 6.0, tx, 0.45, 81u32.wrapping_add(s)), 0.6 * ul, 0.6 * vl) } else { 0.0 };
        let am = 1.9 * (0.5 * rh1 + 0.5 * rh2 - 0.70) + 0.20 * (w[1].max(w[2]).max(1e-5) * 14.0).ln().clamp(-3.0, 1.0) + 0.50 * gx + 0.22 * gl + 0.95 * lee - 0.50 - 0.22 * warm; let patch = smooth(0.5, 1.4, gh - 0.5 * gl + 0.4 * gm + 1.5 * lee); let ta = soft(am + (0.55 * rip * vs * patch) + 0.22 * patch + 0.20 * gm * (1.0 - 0.4 * patch), 0.02 + 0.03 * vm + 0.08 * (1.0 - vs)) * calm;
        if ta > 0.004 { let z = 3.4 + 2.4 * warm + 0.5 * gl + 0.12 * rip * patch * vs + hgt * 0.6; let th = 0.25 + 0.35 * ta.min(1.6); c[12] = z; c[13] = z + th; c[14] = (6.5 * ta.powf(1.3)).min(22.0) / th; }
        // ---- ice: moist upper air, ahead of fronts, off the storms, combed by the jet
        let st = 1.49 * day(&|q, s| streak(q, wh, 6.0, 60.0, ch_, 0.38, 71u32.wrapping_add(s)), ch::XH, ch::XH2) * 0.6 + 0.8 * 1.49 * hour(&|q, s| streak(warp(q, 5.0, 60.0, 74), wh, 7.0, 26.0, tx, 0.36, 72u32.wrapping_add(s)), uh, vh) * smooth(-1.2, 0.8, gh);
        let ic = 3.6 * (rh3 - 0.84) + 0.40 * (w[3].max(1e-5) * 22.0).ln().clamp(-3.0, 1.8) + 0.50 * gh + 0.30 * gx + 0.36 * st + 0.17 * gm - 0.14 - 0.24 * warm; let ti = (1.25 * soft(ic, 0.03 + vm * 0.02).powf(1.35)).min(5.0) * calm;
        let hi = ti + an + hi_; if hi > 0.004 { let ta_ = trop - 1.6 + 0.35 * gh; let s = smooth(0.0, 0.95, acl); let mut top = mix(ta_, atop.max(ta_), s); if hi_ > 0.02 { top = mix(top, htop.max(13.0), hi_ / hi) } let th = 0.45 + 2.6 * (an / (an + 7.0)) + 1.2 * (hi_ + ti) / (hi_ + ti + 3.0); c[6] = top - th; c[7] = top; c[8] = hi / th; }
        c[11] = td + 0.6 * ht; c
    }
}
fn warp_(p: V, a: f64, l: f64, s: u32) -> V { [p[0] + a * noise(sc(p, 1.0 / l), s) as f64, p[1] + a * noise(sc(p, 1.0 / l), s + 1) as f64, p[2] + a * noise(sc(p, 1.0 / l), s + 2) as f64] }
/// Scattered points on the sphere near p (km), about one in every square of `size`, with their hash; those within `reach` cells are visited.
#[inline] pub fn spots(p: V, r: f64, size: f64, s: u32, reach: f64, mut f: impl FnMut(V, u32)) {
    let g = sc(p, 1.0 / size); let rg = r / size; let u = sc(p, 1.0 / r); let n = |k: usize| ((g[k] - reach - 0.5).floor() as i32, (g[k] + reach + 0.5).floor() as i32); let (a, b, c) = (n(0), n(1), n(2)); let r2 = reach * reach;
    for z in c.0..=c.1 { for y in b.0..=b.1 { for x in a.0..=a.1 { let m = [x as f64 + 0.5 - g[0], y as f64 + 0.5 - g[1], z as f64 + 0.5 - g[2]]; let up = dot(m, u); if up.abs() > 1.40 || dot(m, m) - up * up > (reach + 0.87) * (reach + 0.87) { continue } // no point of this cell can count
        let h = hash(x, y, z, s); let q = [x as f64 + (h & 1023) as f64 / 1023.0, y as f64 + ((h >> 10) & 1023) as f64 / 1023.0, z as f64 + ((h >> 20) & 1023) as f64 / 1023.0]; let l2 = dot(q, q); if l2 < (rg - 0.5) * (rg - 0.5) || l2 > (rg + 0.5) * (rg + 0.5) { continue } let v = add(p, q, -r / l2.sqrt()); if dot(v, v) > r2 * size * size { continue } f(v, hash(x, y, z, s ^ 0x5bd1e995)); } } }
}
