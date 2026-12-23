//! The land as pages: nested squares about one place, each texel half the next, read by footprint. Made by bake.ts from the parts that own the land.
//! Also the top of the mountains' shadow over every texel, for both edges of the star's disc: ground, sea, air, cloud and fog all ask the same map.
use crate::air::{add, cross, dot, norm, par, Out, NL, P3, V, ZERO};
/// Rays sent at the land and the steps they took.
pub static COUNT: [std::sync::atomic::AtomicU64; 2] = [const { std::sync::atomic::AtomicU64::new(0) }; 2];
pub struct Level { pub n: usize, pub t: f64, pub cx: f64, pub cy: f64, pub h: Vec<f32>, a: Vec<u8>, m: Vec<u8>, /** tops of the mountains' shadow for the lower and the upper edge of each source */ dark: Vec<(Vec<f32>, Vec<f32>)> }
pub struct Ground { pub r: f64, pub c: P3, pub e: P3, pub n: P3, pub lv: Vec<Level>, pub top: f32, pub fog: Option<Fog>, sq: [f32; 256], /** false: no sea on this world */ pub sea: bool }
/// Cold air pooled in valleys: height of its flat top over a coarse grid, extinction per metre at its foot.
pub struct Fog { pub n: usize, pub t: f64, pub top: Vec<f32>, pub k: f32 }
#[inline] fn sm(a: f32, b: f32, x: f32) -> f32 { let t = ((x - a) / (b - a)).clamp(0., 1.); t * t * (3. - 2. * t) }
/// What the land is at one place and footprint.
pub struct Here { pub h: f32, pub n: P3, pub alb: V, pub rough: f32, pub water: f32, pub wood: f32, pub wet: f32, pub open: f32 }
impl Level {
    fn load(p: &str) -> Option<Level> { let b = std::fs::read(p).ok()?; let d: Vec<f64> = b[..40].chunks(8).map(|c| f64::from_le_bytes(c.try_into().unwrap())).collect(); let n = d[0] as usize; let q = n * n; Some(Level { n, t: d[1], cx: d[3], cy: d[4], h: b[64..64 + 4 * q].chunks_exact(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect(), a: b[64 + 4 * q..64 + 20 * q].to_vec(), m: b[64 + 20 * q..64 + 24 * q].to_vec(), dark: vec![] }) }
    pub fn half(&self) -> f64 { self.n as f64 * self.t * 0.5 }
    #[inline] pub fn off(&self, x: f64, y: f64) -> f64 { (x - self.cx).abs().max((y - self.cy).abs()) / self.half() }
    #[inline] fn uv(&self, x: f64, y: f64) -> (usize, usize, f32, f32) { let g = |a: f64| { let u = (a / self.t + self.n as f64 * 0.5 - 0.5).clamp(0., self.n as f64 - 1.001); let i = u as usize; (i, (u - i as f64) as f32) }; let ((i, u), (j, v)) = (g(x - self.cx), g(y - self.cy)); (i, j, u, v) }
    #[inline] fn bil(&self, m: &[f32], x: f64, y: f64) -> f32 { let (i, j, u, v) = self.uv(x, y); let k = j * self.n + i; let a = m[k] + (m[k + 1] - m[k]) * u; let b = m[k + self.n] + (m[k + self.n + 1] - m[k + self.n]) * u; a + (b - a) * v }
    #[inline] pub fn height(&self, x: f64, y: f64) -> f32 { self.bil(&self.h, x, y) }
}
impl Ground {
    /// `finest`: texels below this, m, are left on the disk.
    pub fn load(dir: &str, r: f64, lon: f64, lat: f64, sea: bool, finest: f64) -> Ground {
        let (o, a) = (lon.to_radians(), lat.to_radians()); let c = [a.cos() * o.cos(), a.cos() * o.sin(), a.sin()]; let q = (c[0] * c[0] + c[1] * c[1]).sqrt().max(1e-9); let e = [-c[1] / q, c[0] / q, 0.]; let n = cross(c, e);
        let got = std::sync::Mutex::new(vec![]); par(25, |l| { let l = 24 - l; if 2. * r / (2f64.powi(l as i32) * 64.) < finest { return } if let Some(v) = Level::load(&format!("{dir}/L{l}.pg")) { got.lock().unwrap().push(v) } }); let mut lv = got.into_inner().unwrap(); lv.sort_by(|a, b| a.t.total_cmp(&b.t)); assert!(lv.len() > 1, "no pages in {dir}");
        if let Some(i) = lv.windows(2).position(|w| (w[1].t / w[0].t - 2.).abs() > 1e-6) { eprintln!("land pages stop at {:.0} m: the next level is missing", lv[i].t); lv.truncate(i + 1) }
        let top = lv.iter().map(|l| l.h.iter().cloned().fold(0., f32::max)).fold(0., f32::max) + 5.; let mut sq = [0f32; 256]; for (i, s) in sq.iter_mut().enumerate() { *s = (i as f32 / 255.).powi(2) } Ground { r, c, e, n, lv, top, fog: None, sq, sea }
    }
    /// Stand-in for pages baked in another band (bake.ts only knows the visible): 0.76 to 1.06 um worked out from the red end. Green cover is told by its rise past
    /// 0.69 um and taken as bright as leaves are there; bare ground goes on a little brighter; water stays dark. EXTRAPOLATED: true pages need the substances' own spectra.
    pub fn near_infrared(&mut self) { for l in self.lv.iter_mut() { let a = Out::new(&mut l.a); let n = l.n * l.n; let rd = unsafe { a.ptr() } as usize; par(l.n, |j| for i in 0..l.n { let k = 16 * (j * l.n + i); if k / 16 >= n { continue } let g = |x: usize| -> f32 { let v = unsafe { *(rd as *const u8).add(k + x) }; (v as f32 / 255.).powi(2) }; let (r, e) = (g(13), g(15)); let green = sm(0.12, 0.55, (e - r) / (e + r + 1e-3)); for x in 0..16 { let up = x as f32 / 15.; let bare = e * (1.02 + 0.14 * up); let leaf = (e * 2.1).clamp(0.12, 0.46); let v = bare + (leaf - bare) * green; unsafe { a.set(k + x, (v.sqrt() * 255.) as u8) } } }) } }
    /// Local place of a direction: metres east and north, equal distances outward.
    #[inline] pub fn xy(&self, p: P3) -> (f64, f64) { let (x, y, z) = (dot(p, self.e), dot(p, self.n), dot(p, self.c)); let s = (x * x + y * y).sqrt(); if s < 1e-6 * z.abs() { return (x * self.r / z.abs(), y * self.r / z.abs()) } let k = s.atan2(z) / s * self.r; (x * k, y * k) }
    pub fn dir(&self, x: f64, y: f64) -> P3 { let l = x.hypot(y) / self.r; let k = if l < 1e-12 { 1. } else { l.sin() / l }; norm(add(add([self.c[0] * l.cos(), self.c[1] * l.cos(), self.c[2] * l.cos()], self.e, x / self.r * k), self.n, y / self.r * k)) }
    /// Finer of the two levels to read and the share of the coarser one: by footprint, then by which squares reach here.
    #[inline] fn pick(&self, x: f64, y: f64, fp: f64) -> (usize, f32) { let k = self.lv.len(); let l = (fp / self.lv[0].t).log2().clamp(0., k as f64 - 1.001); let (mut i, mut t) = (l as usize, l.fract() as f32); loop { if i > k - 2 { return (k - 2, 1.) } if i == k - 2 { return (i, t.max(sm(0.86, 0.975, self.lv[i].off(x, y) as f32))) } let e = self.lv[i].off(x, y); if e < 0.985 { t = t.max(sm(0.86, 0.975, e as f32)); return (i, t) } i += 1; t = 0.; } }
    #[inline] pub fn height(&self, x: f64, y: f64, fp: f64) -> f32 { let (i, t) = self.pick(x, y, fp); let a = self.lv[i].height(x, y); if t < 0.001 { return a } let b = self.lv[i + 1].height(x, y); a + (b - a) * t.min(1.) }
    /// First meeting of a ray with land or sea: distance, and whether it is the sea.
    pub fn hit(&self, o: P3, d: P3, pix: f64, far: f64) -> Option<(f64, bool)> {
        let (b, oo) = (dot(o, d), dot(o, o)); let ball = |q: f64| -> Option<(f64, f64)> { let k = b * b - oo + q * q; if k <= 0. { None } else { Some((-b - k.sqrt(), -b + k.sqrt())) } }; let shell = ball(self.r + self.top as f64)?; if shell.1 <= 0. { return None } let sea = ball(self.r).and_then(|q| if q.0 > 0. { Some(q.0) } else { None }); let floor = if self.sea { sea } else { ball(self.r - 9000.).and_then(|q| if q.0 > 0. { Some(q.0) } else { None }) };
        let end = floor.unwrap_or(shell.1).min(far); let mut t = shell.0.max(0.05); let mut last = t; let mut graze = None;
        COUNT[0].fetch_add(1, std::sync::atomic::Ordering::Relaxed); let mut left = Tally(0); for _ in 0..900 { if t >= end { break } left.0 += 1; let p = add(o, d, t); let rr = dot(p, p).sqrt(); let (x, y) = self.xy(p); let fp = t * pix; let c = rr - self.r - self.height(x, y, fp) as f64;
            if c <= 0. { let (mut a, mut e) = (last, t); for _ in 0..12 { let m = 0.5 * (a + e); let q = add(o, d, m); let (x, y) = self.xy(q); if dot(q, q).sqrt() - self.r - self.height(x, y, m * pix) as f64 > 0. { a = m } else { e = m } } return Some((e, false)) }
            if graze.is_none() && c < 0.4 * fp && t > 50. { graze = Some(t) } last = t; let fall = -dot(p, d) / rr; t += (c * 0.7 / fall.max(0.5)).max(0.45 * fp).max(0.02) }
        if let (true, Some(t)) = (self.sea, sea) { if t < far { return Some((t, true)) } } graze.map(|t| (t, false))
    }
    pub fn here(&self, x: f64, y: f64, fp: f64, sharp: f64) -> Here {
        let (i, t) = self.pick(x, y, fp); let mut o = Here { h: 0., n: self.c, alb: ZERO, rough: 0., water: 0., wood: 0., wet: 0., open: 1. }; let (mut gx, mut gy) = (0f64, 0f64); let mut mm = [0f32; 4];
        for (l, w) in [(i, 1. - t.min(1.)), (i + 1, t.min(1.))] { if w < 0.001 { continue } let q = &self.lv[l]; let (a, b, u, v) = q.uv(x, y); let k = b * q.n + a; for (k, w) in [(k, (1. - u) * (1. - v)), (k + 1, u * (1. - v)), (k + q.n, (1. - u) * v), (k + q.n + 1, u * v)].map(|(k, z)| (k, z * w)) { let r = &q.a[16 * k..16 * k + 16]; for z in 0..NL { o.alb[z] += w * self.sq[r[z] as usize] } for z in 0..4 { mm[z] += w * q.m[4 * k + z] as f32 / 255. } }
            let e = q.t * sharp; let g = |a: f64, b: f64| q.height(x + a, y + b) as f64; gx += w as f64 * (g(e, 0.) - g(-e, 0.)) / (2. * e); gy += w as f64 * (g(0., e) - g(0., -e)) / (2. * e); o.h += w * q.height(x, y); }
        // sky hidden by the ground around, at three sizes
        let mut hid = 0f32; for s in [4., 16., 64.] { let f = fp.max(self.lv[0].t) * s; let m = 0.25 * (self.height(x + f, y, f) + self.height(x - f, y, f) + self.height(x, y + f, f) + self.height(x, y - f, f)); hid += ((m - o.h) / f as f32).max(0.) * 0.55 } o.open = 1. / (1. + hid * hid * 2. + hid * 0.5);
        o.rough = mm[0] * mm[0]; o.water = mm[1]; o.wood = mm[2]; o.wet = mm[3]; let d = self.dir(x, y); let (e, n) = self.axes(d); o.n = norm(add(add(d, e, -gx), n, -gy)); o
    }
    /// The page's x and y directions as seen at a place (they turn slowly away from the middle).
    pub fn axes(&self, d: P3) -> (P3, P3) { let e = norm(add(self.e, d, -dot(self.e, d))); (e, cross(d, e)) }
    /// Shadow tops, coarse to fine, of source `q`. s: direction to it; rho: its angular radius.
    pub fn shadows(&mut self, q: usize, s: P3, rho: f64) {
        for l in self.lv.iter_mut() { while l.dark.len() <= q { l.dark.push((vec![], vec![])) } }
        let (sx, sy, sz) = (dot(s, self.e), dot(s, self.n), dot(s, self.c)); let el = sz.asin(); let (az, r) = (sy.atan2(sx), self.r); let k = self.lv.len(); for l in self.lv.iter_mut() { l.dark[q] = (vec![], vec![]) } if el < -0.35 { return }
        for i in (0..k).rev() { if self.lv[i].half() > 7e5 { continue } let l = &self.lv[i]; let up = if i + 1 < k && !self.lv[i + 1].dark[q].0.is_empty() { Some(&self.lv[i + 1]) } else { None }; let (n, t) = (l.n, l.t); let (dx, dy) = (az.cos(), az.sin()); let qq = dx.abs().max(dy.abs()); let (ux, uy) = (dx / qq, dy / qq); let row = dy.abs() > dx.abs(); let fwd = if row { uy > 0. } else { ux > 0. };
            let one = |sg: f64| -> Vec<f32> { let mut o = l.h.clone(); if !self.sea { } else { for v in o.iter_mut() { *v = v.max(0.) } } let pt = Out::new(&mut o); let rd = o.as_ptr() as usize; let _ = &pt; let get = |i: usize| unsafe { *(rd as *const f32).add(i) };
                // the edge the light comes in by takes its first shadow from the coarser square
                let first = if fwd { n - 1 } else { 0 }; if let Some(c) = up { let m = if sg < 0. { &c.dark[q].0 } else { &c.dark[q].1 }; for b in 0..n { let (x, y) = if row { (b, first) } else { (first, b) }; let w = |a: usize, c: f64| (a as f64 + 0.5 - n as f64 * 0.5) * t + c; let v = c.bil(m, w(x, l.cx), w(y, l.cy)); let k = y * n + x; if v > get(k) { unsafe { pt.set(k, v) } } } }
                for a in 1..n { let a = if fwd { n - 1 - a } else { a }; let p = if fwd { a + 1 } else { a - 1 }; for b in 0..n { let (x, y) = if row { (b, a) } else { (a, b) }; let (wx, wy) = ((x as f64 - n as f64 * 0.5) * t + l.cx, (y as f64 - n as f64 * 0.5) * t + l.cy); let here = el + sg * rho + (wx * dx + wy * dy) / r; let drop = (here.tan() * t / qq) as f32; let z = b as f64 + if row { ux } else { uy }; let v = if z < 0. || z > (n - 1) as f64 { match up { Some(c) => { let m = if sg < 0. { &c.dark[q].0 } else { &c.dark[q].1 }; let (qx, qy) = if row { (z, p as f64) } else { (p as f64, z) }; c.bil(m, (qx + 0.5 - n as f64 * 0.5) * t + l.cx, (qy + 0.5 - n as f64 * 0.5) * t + l.cy) } None => -9e3 } } else { let j = (z as usize).min(n - 2); let f = (z - j as f64) as f32; let g = |j: usize| get(if row { p * n + j } else { j * n + p }); g(j) + (g(j + 1) - g(j)) * f } - drop; let k = y * n + x; if v > get(k) { unsafe { pt.set(k, v) } } } } o };
            let (mut lo, mut hi) = (vec![], vec![]); std::thread::scope(|s| { let a = s.spawn(|| one(-1.)); hi = one(1.); lo = a.join().unwrap() }); self.lv[i].dark[q] = (lo, hi); }
    }
    /// Part of source `q`'s height hidden from below by the mountains, 0..1, at a height above the sea. The ridge is taken as level across the disc.
    #[inline] pub fn ridge(&self, q: usize, x: f64, y: f64, z: f32, fp: f64) -> f32 {
        let (i, t) = self.pick(x, y, fp); let one = |l: &Level| -> f32 { let d = match l.dark.get(q) { Some(d) if !d.0.is_empty() => d, _ => return 0. }; let (a, b) = (l.bil(&d.1, x, y), l.bil(&d.0, x, y)); let e = (0.35 * l.t) as f32; 1. - ((z - a + e) / ((b - a).max(0.) + e)).clamp(0., 1.) };
        let a = one(&self.lv[i]); if t < 0.001 { return a } a + (one(&self.lv[i + 1]) - a) * t.min(1.)
    }
    /// Share of a plain disc seen past the mountains.
    #[inline] pub fn sunlit(&self, q: usize, x: f64, y: f64, z: f32, fp: f64) -> f32 { sm(0., 1., 1. - self.ridge(q, x, y, z, fp)) }
    /// Pools of cold air. The floor is the lowest ground within `reach`, spread smooth; fog fills up to `depth` above it.
    pub fn pool(&mut self, depth: f32, k: f32, reach: f64, sea: bool) {
        let n = 512usize; let l = self.lv.iter().position(|l| l.half() > 45e3).unwrap(); let t = 2. * self.lv[l].half().min(6e4) / n as f64; let w = |i: usize| (i as f64 + 0.5 - n as f64 * 0.5) * t; let mut h: Vec<f32> = (0..n * n).map(|q| self.height(w(q % n), w(q / n), t).max(0.)).collect(); let m = (reach / t).round().max(1.) as usize;
        let pass = |h: &[f32], f: &(dyn Fn(&mut dyn Iterator<Item = f32>) -> f32 + Sync)| -> Vec<f32> { let mut a = vec![0f32; n * n]; for j in 0..n { for i in 0..n { a[j * n + i] = f(&mut (i.saturating_sub(m)..(i + m + 1).min(n)).map(|x| h[j * n + x])) } } let mut b = vec![0f32; n * n]; for j in 0..n { for i in 0..n { b[j * n + i] = f(&mut (j.saturating_sub(m)..(j + m + 1).min(n)).map(|y| a[y * n + i])) } } b };
        h = pass(&h, &|i| i.fold(1e9, f32::min)); for _ in 0..2 { h = pass(&h, &|i| { let (mut s, mut c) = (0., 0.); for v in i { s += v; c += 1. } s / c }) } for v in h.iter_mut() { *v += if !sea && *v < 12. { depth * *v / 12. } else { depth } } self.fog = Some(Fog { n, t, top: h, k })
    }
}
impl Fog { #[inline] pub fn at(&self, x: f64, y: f64) -> f32 { let g = |a: f64| { let u = (a / self.t + self.n as f64 * 0.5 - 0.5).clamp(0., self.n as f64 - 1.001); (u as usize, u.fract() as f32) }; let ((i, u), (j, v)) = (g(x), g(y)); let k = j * self.n + i; let m = &self.top; (m[k] * (1. - u) + m[k + 1] * u) * (1. - v) + (m[k + self.n] * (1. - u) + m[k + self.n + 1] * u) * v } }
struct Tally(u64);
impl Drop for Tally { fn drop(&mut self) { COUNT[1].fetch_add(self.0, std::sync::atomic::Ordering::Relaxed); } }
