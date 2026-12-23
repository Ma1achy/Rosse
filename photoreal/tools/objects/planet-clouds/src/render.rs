//! One march through air and cloud to the ground, ten wavelengths at once. Air light comes from the solved tables of
//! planet-atmospheres (all orders); cloud light is its fitted two-depth diffusion source, with both depths marched through the same field.
use crate::clouds::*; use crate::m::{mix, smooth, par, P}; use crate::noise::*; use crate::weather::*;
pub const N: usize = 10; pub type S = [f32; N];
#[inline(always)] fn xe(x: f32) -> f32 { crate::m::exp(x) }
pub struct Air { pub r: Vec<f64>, at: Vec<f32>, ax: Vec<f32>, th: Vec<f32>, pub lam: Vec<f32>, pub rgb: [[f32; 3]; N], pub e: S, ground: S, ext: Vec<S>, om: Vec<S>, g3: Vec<S>, sca: Vec<Vec<S>>, tau: Vec<S>, m: Vec<[S; 3]>, gd: Vec<S>, ph: Vec<Vec<S>>, pub drop: Vec<f32>, pub ice: Vec<f32>, /** By angle: cloud drops and rain at each wavelength; empty if the world has none. */ pub hue: Vec<[S; 2]>, pub wd: S, pub wi: S, nat: usize, nax: usize }
/// Numbers in the table before the coloured phase functions.
fn o_(_: &[f32], nc: usize, nl: usize, nr: usize, nat: usize, nax: usize, nth: usize) -> usize { 7 + nr + nat + nax + nth + nl + nl * 3 + nl * (2 + 3 * (nr - 1) + nc * (nr - 1) + nr * nat + nr * nax * 3 + nax + nc * nth) + 2 * nth + 2 * nl }
impl Air {
    pub fn load(p: &str) -> Air {
        let f: Vec<f32> = std::fs::read(p).unwrap().chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect(); let mut o = 0; let mut t = |n: usize| { o += n; f[o - n..o].to_vec() }; let h = t(7); let (nl, nr, nat, nax, nc, nth) = (h[0] as usize, h[1] as usize, h[2] as usize, h[3] as usize, h[4] as usize, h[5] as usize); assert_eq!(nl, N);
        let r32 = t(nr); let r: Vec<f64> = r32.iter().map(|&x| x as f64 * 1e-3).collect(); let (at, ax, th, lam) = (t(nat), t(nax), t(nth), t(nl)); let mt = t(nl * 3); let mut rgb = [[0f32; 3]; N]; for i in 0..N { for k in 0..3 { rgb[i][k] = mt[i * 3 + k]; } }
        let z = [0f32; N]; let mut a = Air { r, at, ax, th, lam, rgb, e: z, ground: z, ext: vec![z; nr - 1], om: vec![z; nr - 1], g3: vec![z; nr - 1], sca: vec![vec![z; nr - 1]; nc], tau: vec![z; nr * nat], m: vec![[z; 3]; nr * nax], gd: vec![z; nax], ph: vec![vec![z; nth]; nc], drop: vec![], ice: vec![], hue: vec![], wd: z, wi: z, nat, nax };
        for l in 0..N { let v = t(2); a.e[l] = v[0]; a.ground[l] = v[1]; let x = t(nr - 1); let s = t(nr - 1); let g = t(nr - 1); for k in 0..nr - 1 { a.ext[k][l] = x[k] * 1e3; a.om[k][l] = s[k] / x[k].max(1e-30); a.g3[k][l] = g[k]; } for c in 0..nc { let s = t(nr - 1); for k in 0..nr - 1 { a.sca[c][k][l] = s[k] * 1e3; } }
            let x = t(nr * nat); for k in 0..nr * nat { a.tau[k][l] = x[k]; } let x = t(nr * nax * 3); for k in 0..nr * nax { for q in 0..3 { a.m[k][q][l] = x[k * 3 + q]; } } let x = t(nax); for k in 0..nax { a.gd[k][l] = x[k]; } let x = t(nc * nth); for c in 0..nc { for k in 0..nth { a.ph[c][k][l] = x[c * nth + k]; } } }
        a.drop = t(nth); a.ice = t(nth); let (x, y) = (t(nl), t(nl)); for l in 0..N { a.wd[l] = x[l]; a.wi[l] = y[l]; } let used = o_(&f, h[4] as usize, nl, nr, nat, nax, nth); if f.len() >= used + 2 * nl * nth { a.hue = vec![[z; 2]; nth]; for m in 0..2 { for l in 0..N { for k in 0..nth { a.hue[k][m][l] = f[used + (m * nl + l) * nth + k]; } } } }
        // the camera is balanced for its star: a white card in open space comes out white, luminance unchanged
        let mut w = [0f32; 3]; for l in 0..N { for k in 0..3 { w[k] += a.e[l] * a.rgb[l][k]; } } let y = 0.2126 * w[0] + 0.7152 * w[1] + 0.0722 * w[2]; for l in 0..N { for k in 0..3 { a.rgb[l][k] *= y / w[k]; } } a
    }
    /// False colour: the violet end of the spectrum shown as blue, the middle as green, the red end as red; white stays white.
    pub fn violet(&mut self) { let mut w = [0f32; 3]; for l in 0..N { let b = [if l > 6 { 1.0 } else { 0.0 }, if (2..6).contains(&l) { 1.0 } else { 0.0 }, if l < 2 { 1.0 } else { 0.0 }]; for k in 0..3 { self.rgb[l][k] = b[k]; w[k] += b[k] * self.e[l]; } } for l in 0..N { for k in 0..3 { self.rgb[l][k] *= 133100.0 / w[k]; } } }
    fn loc(ax: &[f32], x: f32) -> (usize, f32) { let i = ax.partition_point(|&a| a < x).clamp(1, ax.len() - 1) - 1; (i, ((x - ax[i]) / (ax[i + 1] - ax[i])).clamp(0.0, 1.0)) }
    fn shell(&self, r: f64) -> (usize, f32) { let n = self.r.len(); let i = self.r.partition_point(|&a| a <= r).clamp(1, n - 1) - 1; (i, (((r - self.r[i]) / (self.r[i + 1] - self.r[i])) as f32).clamp(0.0, 1.0)) }
    pub fn angle(&self, cs: f32) -> (usize, f32) { Air::loc(&self.th, cs.clamp(-1.0, 1.0).acos()) }
    pub fn phase(&self, t: &[f32], cs: f32) -> f32 { let (i, f) = self.angle(cs); t[i] * (1.0 - f) + t[i + 1] * f }
    /// Share of the star's disc above the horizon of a round planet, and its light after the air, per unit irradiance outside.
    pub fn sun(&self, r: f64, mu: f32) -> S {
        let h = (1.0 - (self.r[0] / r.max(self.r[0])).powi(2)).max(0.0).sqrt() as f32; let lit = smooth(-0.0052, 0.0052, mu + h); let mut o = [0f32; N]; if lit <= 0.0 { return o } let (k, a) = self.shell(r); let (j, f) = Air::loc(&self.at, mu); let (t0, t1, t2, t3) = (&self.tau[k * self.nat + j], &self.tau[k * self.nat + j + 1], &self.tau[(k + 1) * self.nat + j], &self.tau[(k + 1) * self.nat + j + 1]);
        for l in 0..N { o[l] = lit * xe(-((t0[l] * (1.0 - f) + t1[l] * f) * (1.0 - a) + (t2[l] * (1.0 - f) + t3[l] * f) * a)); } o
    }
    /// Mean and flux of the diffuse light: J, F up, F toward the star.
    pub fn diffuse(&self, r: f64, mu: f32) -> [S; 3] { let (k, a) = self.shell(r); let (j, f) = Air::loc(&self.ax, mu); let (m0, m1, m2, m3) = (&self.m[k * self.nax + j], &self.m[k * self.nax + j + 1], &self.m[(k + 1) * self.nax + j], &self.m[(k + 1) * self.nax + j + 1]); let mut o = [[0f32; N]; 3]; let (w0, w1, w2, w3) = ((1.0 - a) * (1.0 - f), (1.0 - a) * f, a * (1.0 - f), a * f); for q in 0..3 { for l in 0..N { o[q][l] = m0[q][l] * w0 + m1[q][l] * w1 + m2[q][l] * w2 + m3[q][l] * w3; } } o }
    pub fn skyfall(&self, mu: f32) -> S { let (j, f) = Air::loc(&self.ax, mu); let mut o = [0f32; N]; for l in 0..N { o[l] = self.gd[j][l] * (1.0 - f) + self.gd[j + 1][l] * f; } o }
}
/// The band that holds the green oxygen line.
fn a_band(a: &Air) -> usize { let mut b = 0; for i in 0..N { if (a.lam[i] - 0.5577).abs() < (a.lam[b] - 0.5577).abs() { b = i } } b }
/// Fitted constants of planet-atmospheres/clouds.py.
const FIT: [f32; 8] = [0.738, 0.841, 0.996, 0.481, 0.674, 0.064, 0.970, 1.177];
fn hg(mu: f32, g: f32) -> f32 { (1.0 - g * g) / (1.0 + g * g - 2.0 * g * mu).powf(1.5) }
/// Diffusion solution of a slab: 4 pi / 3 times the mean scattered light at transport depth t of T, star at cosine m.
#[inline] fn eddington(t: f32, tt: f32, m: f32) -> f32 { let e = xe(-tt / m); let b = -m * (m * (1.0 - e) + 2.0 / 3.0 * (1.0 + e)) / (tt + 4.0 / 3.0); let a = m * m + 2.0 / 3.0 * (b + m); (a + b * t - m * m * xe(-t / m)).max(0.0) }

/// Counts for the cost table: rays, march steps, steps in cloud, field reads by shadow rays.
pub static COUNT: [std::sync::atomic::AtomicU64; 4] = [const { std::sync::atomic::AtomicU64::new(0) }; 4];
fn tally(i: usize, n: u64) { COUNT[i].fetch_add(n, std::sync::atomic::Ordering::Relaxed); }
pub struct Cam { pub o: V, pub f: V, pub u: V, pub fov: f64, pub w: usize, pub h: usize, pub spp: usize }
pub struct Flash { pub p: V, pub e: f32 }
/// One straight piece of a lightning channel: ends in km, light in the units of `Flash` per km.
pub struct Spark { pub a: V, pub b: V, pub e: f32 }
/// A channel from a to b: crooked at every size, with branches that die on the way down.
pub fn channel(a: V, b: V, e: f32, seed: u32) -> Vec<Spark> {
    fn walk(a: V, b: V, e: f32, seed: u32, branch: i32, out: &mut Vec<Spark>) {
        let mut p = vec![a, b]; let mut amp = 0.17;
        for lv in 0..6 { let mut q = vec![p[0]]; for i in 0..p.len() - 1 { let v = add(p[i + 1], p[i], -1.0); let l = dot(v, v).sqrt(); let h = |k: i32| (hash(i as i32, lv, k, seed) & 0xffff) as f64 / 65536.0 - 0.5; let m = add(p[i], v, 0.5 + 0.2 * h(9)); let j = [h(0) * amp * 2.0 * l, h(1) * amp * 2.0 * l, h(2) * amp * 2.0 * l]; q.push(add(m, j, 1.0)); q.push(p[i + 1]); } p = q; amp *= 0.97; }
        let n = p.len() - 1; let len = dot(add(b, a, -1.0), add(b, a, -1.0)).sqrt();
        for i in 0..n { let f = i as f32 / n as f32; let fade = if branch > 0 { (1.0 - f).powi(2) } else { 1.0 }; out.push(Spark { a: p[i], b: p[i + 1], e: e * fade });
            if branch < 2 && i % 7 == 3 && (hash(i as i32, 77, branch, seed) & 255) < 120 { let v = unit(add(b, a, -1.0)); let h = |k: i32| (hash(i as i32, 55, k, seed) & 0xffff) as f64 / 65536.0 - 0.5; let g = unit(add(v, [h(0), h(1), h(2)], 2.1)); let l = len * (0.12 + 0.35 * (h(3) + 0.5)) * (1.0 - 0.6 * f as f64); walk(p[i], add(p[i], g, l), e * 0.22, seed ^ (i as u32 * 7919 + 13), branch + 1, out); } }
    }
    let mut o = vec![]; walk(a, b, e, seed, 0, &mut o); o
}
pub struct Scene<'a> { /** Changes the grain from frame to frame. */ pub grain: i32, /** Stored depth toward the star, fine to coarse; empty: march every time. */ pub vols: Vec<crate::sunvol::SunVol>, pub sky: &'a Sky, pub air: &'a Air, pub s: V, pub q: f32, pub clouds: bool, pub flash: Vec<Flash>, pub sparks: Vec<Spark>, pub shafts: bool, pub heat: bool, /** Cheap setting: a short march to the star, and what lies beyond a point read from its column. */ pub cheap: bool, /** Airglow at the zenith, cd/m2: a green layer near 96 km. */ pub glow: f32 }

impl<'a> Scene<'a> {
    fn hs(&self) -> f64 { (self.air.r.last().unwrap() - self.air.r[0]) / 100.0 }
    /// Optical depth from a point along +s (to the star) or -s (onward), water and ice together.
    fn depth(&self, p: V, dir: V, foot: f64, n: usize, first: f64, jit: f32) -> f32 {
        let r = self.sky.r; let rr = dot(p, p).sqrt(); let m = dot(p, dir) / rr; let out = r + self.sky.top; let b2 = rr * rr * (1.0 - m * m); if rr > out { return 0.0 } let mut l = -rr * m + (out * out - b2).max(0.0).sqrt(); if m < 0.0 && b2 < r * r { l = l.min(-rr * m - (r * r - b2).max(0.0).sqrt()) } let l = l.min(420.0 * self.sky.top / 19.0); if l < 1e-4 { return 0.0 }
        // steps grow geometrically from `first` to fill the way out
        let g = { let mut g = 1.05f64; for _ in 0..14 { let s = first * (g.powi(n as i32) - 1.0) / (g - 1.0); g *= (l / s).powf(1.0 / n as f64); g = g.max(1.0001) } g }; let mut t = 0.0; let mut d = first; let mut s = 0f32; tally(3, n as u64); for i in 0..n { let j = (jit as f64 + i as f64 * 0.618).fract(); let x = t + d * j; let (a, b, c_, _) = self.sky.ext(add(p, dir, x), foot.max(d * 0.5)); let a = if c_[11] > 0.5 { a + self.sky.rain(add(p, dir, x), foot, &c_) } else { a }; s += (a + b) * d as f32; t += d; d *= g; if t >= l || s > 90.0 { break } } s
    }
    /// Depth toward the star with the stored blocks: a few short steps through the true field, then one read.
    fn star(&self, p: V, foot: f64, n: usize, first: f64, jit: f32) -> f32 {
        let z = (dot(p, p).sqrt() - self.sky.r) as f32; let m = (dot(unit(p), self.s)).max(0.03);
        for v in &self.vols { let reach = (1.3 * v.cell).max(1.0 * v.step(z) / m).min(6.0 * v.cell); if let Some(rest) = v.read(add(p, self.s, reach)) { if rest > 40.0 { return rest }
            let ns = 4usize; let mut s = 0f32; let mut t = 0.0; for i in 0..ns { let d = reach * [0.08, 0.17, 0.30, 0.45][i]; let (a, b, _, _) = self.sky.ext(add(p, self.s, t + d * (jit as f64 + i as f64 * 0.618).fract()), foot.max(d * 0.5)); s += (a + b) * d as f32; t += d; } tally(3, ns as u64); return s + rest } }
        self.depth(p, self.s, foot, n, first, jit)
    }
    /// The same for air and ground, where one read is enough.
    fn star_soft(&self, p: V, foot: f64, n: usize, first: f64, jit: f32) -> f32 { for v in &self.vols { if let Some(t) = v.read(p) { return t } } self.depth(p, self.s, foot, n, first, jit) }
    fn ground(&self, p: V, d: V, foot: f64, t: f32) -> S {
        let a = self.air; let n0 = unit(p); let r = self.sky.r; let mu0 = dot(n0, self.s) as f32; let mut f = [0f32; C]; self.sky.fine.read(n0, &mut f); let ld = self.sky.land.read(n0); let v = sc(d, -1.0); let mv = (dot(n0, v) as f32).max(0.02); let pk = sc(n0, r); let mut out = [0f32; N]; let _ = t;
        let ts = if mu0 > -0.12 && self.clouds { self.star_soft(add(p, n0, 0.01), foot, 12, (0.12 + foot * 0.02).min(1.0), 0.5) } else { 0.0 }; let sun = a.sun(r + 0.02, mu0); let dif = a.skyfall(mu0); let thru = 1.0 / (1.0 + 0.105 * ts * mu0.max(0.1)); let beam = xe(-ts * 0.55); let mv0 = mu0.max(0.0);
        // height, coast and cover, with finer detail than the map
        let (n1, _) = fbm(pk, 60.0, 0.05, foot, 0.55, 301); let (n2, _) = fbm(pk, 9.0, 0.05, foot, 0.4, 311); let h = ld[0] + if ld[0].abs() < 700.0 { 90.0 * n1 * (1.0 - (ld[0].abs() / 700.0)) } else { 0.0 }; let ts_ = f[ch::TS]; let tl = ts_ - 6.5e-3 * h.max(0.0); let rain = ld[3] * (1.0 + 0.25 * n1).max(0.2);
        let lerp = |x: &[f32; 4], l: f32| { let q = [0.40f32, 0.50, 0.60, 0.70]; let i = if l < 0.5 { 0 } else if l < 0.6 { 1 } else { 2 }; x[i] + (x[i + 1] - x[i]) * ((l - q[i]) / 0.1).clamp(-0.2, 1.0) };
        if self.sky.kind > 0 { // Mars: dust, dark rock and sand, craters, frost; Titan in the infrared: dark sand seas, bright ice; the others are not seen, or glow
            let mut mv0 = mv0; let mut dk = 0f32; if self.sky.kind == 1 { let (ea, no) = frame(n0); let e = 9.0 / r; let q = |x: f64, y: f64| self.sky.land.read(unit(add(add(n0, ea, x), no, y)))[0] as f64 * 1e-3; let mut sx = (q(e, 0.0) - q(-e, 0.0)) / 18.0; let mut sy = (q(0.0, e) - q(0.0, -e)) / 18.0;
                for (i, (sz, pr)) in [(520.0f64, 0.22f32), (210.0, 0.40), (88.0, 0.55), (37.0, 0.6), (15.0, 0.6)].into_iter().enumerate() { let v = 1.0 - smooth(0.03, 0.10, (foot / sz) as f32); if v <= 0.0 { continue } let old = smooth(0.5, -0.4, n0[2] as f32 + 0.5 * noise(sc(pk, 1.0 / 1700.0), 370)); // the southern highlands are older
                    spots(pk, r, sz, 380 + i as u32, 0.42, |dv, h| { if (h & 255) as f32 / 255.0 > pr * (0.35 + 0.65 * old) { return } let b = (h >> 8 & 255) as f64 / 255.0; let rad = sz * (0.05 + 0.17 * b * b); let l = dot(dv, dv).sqrt(); let x = l / rad; if x > 1.9 { return } let wear = 0.35 + 0.65 * (h >> 16 & 255) as f64 / 255.0; let dep = 0.20 * rad.powf(0.55) * wear; // depth of large craters grows as the root of size
                        let sl = if x < 0.55 { 0.0 } else if x < 1.0 { 3.0 * (x - 0.55) / 0.45 } else { -0.9 * (1.0 - (x - 1.0) / 0.9) } * dep / rad * v as f64; dk += 0.10 * v * smooth(1.0, 0.7, x as f32); sx += sl * dot(dv, ea) / l.max(1e-6); sy += sl * dot(dv, no) / l.max(1e-6); }); }
                let nn = unit(add(add(n0, ea, -1.6 * sx), no, -1.6 * sy)); mv0 = (dot(nn, self.s) as f32).max(0.0) * smooth(-0.02, 0.06, mu0); }
            for l in 0..N { let lm = a.lam[l]; let al = match self.sky.kind { 1 => { let la = n0[2] as f32; let dark = smooth(0.25, 0.75, 0.42 + 0.62 * fbm(pk, 3400.0, 20.0, foot, 0.48, 351).0 + 0.35 * (-((la + 0.42) / 0.26).powi(2)).exp() + 0.25 * (-((la - 0.80) / 0.12).powi(2)).exp() - 0.30 * smooth(0.0, 0.35, la) * smooth(0.7, 0.4, la) + 0.10 * n1 + 0.5 * dk) * (0.80 + 0.22 * fbm(pk, 700.0, 8.0, foot, 0.4, 355).0).clamp(0.45, 1.0); let ds = lerp(&[0.048, 0.082, 0.205, 0.345], lm); let rk = lerp(&[0.045, 0.062, 0.115, 0.145], lm); mix(mix(ds, rk, dark) * (1.0 + 0.06 * n2), 0.72, smooth(0.955, 0.975, n0[2].abs() as f32 + 0.006 * n1)) } 2 => 0.10, 3 => if lm > 0.8 { let la = n0[2] as f32; let sand = smooth(0.42, 0.62, 0.50 + 0.42 * fbm(pk, 2300.0, 20.0, foot, 0.62, 361).0 + 0.40 * (-(la / 0.30).powi(2)).exp() - 0.25); mix(0.30 + 0.05 * n1, 0.075, sand) } else { lerp(&[0.04, 0.08, 0.14, 0.18], lm) }, _ => 0.0 };
                let e = if self.sky.kind == 4 { let t = f[ch::T].max(400.0); 1.191043e8 / (lm.powi(5) * ((14387.77 / (lm * t)).min(80.0).exp() - 1.0)) / a.e[l] } else { 0.0 }; out[l] = al / std::f32::consts::PI * (sun[l] * mv0 * thru + dif[l] * (0.35 + 0.65 * thru)) + e; }
            return out }
        if h > 0.0 {
            let snow = smooth(272.5, 266.0, tl + 2.0 * n1); let green = smooth(0.30, 1.0, rain) * smooth(268.0, 280.0, tl); let trees = green * smooth(0.8, 2.0, rain + 0.3 * n2); let slope = { let e = 25.0 / 6371.0; let (ea, no) = frame(n0); let q = |x: f64, y: f64| self.sky.land.read(unit(add(add(n0, ea, x), no, y)))[0]; [(q(e, 0.0) - q(-e, 0.0)) / 50e3, (q(0.0, e) - q(0.0, -e)) / 50e3] }; let (ea, no) = frame(n0); let rough = (ld[1].min(1.0) * 0.16) as f64; let nn = unit(add(add(n0, ea, -(slope[0] as f64) * 3.0 + rough * noise(sc(pk, 1.0 / 14.0), 330) as f64), no, -(slope[1] as f64) * 3.0 + rough * noise(sc(pk, 1.0 / 14.0), 331) as f64)); let m = (dot(nn, self.s) as f32).max(0.0) * smooth(-0.02, 0.06, mu0);
            for l in 0..N { let lm = a.lam[l]; let soil = lerp(&[0.085, 0.165, 0.30, 0.36], lm) * (1.0 + 0.10 * n1 + 0.06 * n2); let grass = lerp(&[0.030, 0.060, 0.065, 0.10], lm) * (1.0 + 0.15 * n2); let gp = (-(((lm - 0.552) / 0.03) as f32).powi(2)).exp(); let grass = grass + 0.035 * gp; let tree = lerp(&[0.018, 0.026, 0.026, 0.055], lm) + 0.018 * gp; let g = mix(mix(soil, grass, green), tree, trees); let al = mix(g, lerp(&[0.80, 0.82, 0.80, 0.77], lm), snow); out[l] = al / std::f32::consts::PI * (sun[l] * m * thru + dif[l] * (0.35 + 0.65 * thru)); }
        } else {
            let ice = smooth(263.0, 259.5, ts_ + 1.2 * n1 + 0.8 * n2); let depth = -h; let shallow = xe(-depth / 25.0); let w = (f[ch::UL].powi(2) + f[ch::UL + 1].powi(2)).sqrt().clamp(1.5, 16.0) * (1.0 + 0.12 * n1); let m2 = 0.003 + 0.00512 * w; let hv = unit(add(v, self.s, 1.0)); let cb = (dot(hv, n0) as f32).max(1e-3); let ci = (dot(hv, v) as f32).clamp(0.0, 1.0); let fr = |c: f32| 0.02 + 0.98 * (1.0 - c).max(0.0).powi(5); let pr = xe(-((1.0 - cb * cb) / (cb * cb)) / m2) / (std::f32::consts::PI * m2); let gl = if mu0 > 0.0 { fr(ci) * pr / (4.0 * (mv + 0.03) * cb.powi(4)) } else { 0.0 }; let foam = (2.95e-6 * w.powf(3.52)).min(0.05) * 0.5; let fs = 0.02 + 0.98 * (1.0 - mv).powi(5) / (1.0 + 22.0 * m2 * (1.0 - mv)); let sky = a.diffuse(r + 0.02, mu0);
            for l in 0..N { let lm = a.lam[l]; let deep = lerp(&[0.050, 0.022, 0.0025, 0.0004], lm); let turq = lerp(&[0.10, 0.20, 0.10, 0.03], lm); let wat = mix(deep, turq, shallow * 0.7) + foam; let up = sun[l] * mv0 * thru + dif[l] * (0.35 + 0.65 * thru); let s = wat / std::f32::consts::PI * up + sun[l] * beam * gl + fs * sky[0][l] * 1.4 * (0.3 + 0.7 * thru); out[l] = mix(s, lerp(&[0.62, 0.66, 0.60, 0.50], lm) / std::f32::consts::PI * up, ice); }
        }
        out
    }
    /// Radiance per wavelength (star irradiance included) and what is left of a beam to infinity.
    pub fn ray(&self, o: V, d: V, px: f64, jit: f32) -> (S, f32) { let (mut l, t) = self.ray_(o, d, px, jit); if self.glow > 0.0 { // a thin shell seen edge-on: exact path through a layer 9 km thick
            let r0 = self.sky.r; let od = dot(o, d); let b2 = dot(o, o) - od * od; let hit = b2 < r0 * r0 && od < 0.0; let end = if hit { -od - (r0 * r0 - b2).sqrt() } else { 1e9 }; let mut g = 0f64; for i in 0..12 { let z = 88.0 + 1.5 * i as f64; let w = (-((z - 96.0) / 5.0).powi(2)).exp(); let ball = |q: f64| -> f64 { let k = q * q - b2; if k <= 0.0 { return 0.0 } let k = k.sqrt(); ((-od + k).min(end).max(0.0) - (-od - k).max(0.0)).max(0.0) }; g += w * (ball(r0 + z + 0.75) - ball(r0 + z - 0.75)); }
            let g = (g / 8.8) as f32 * self.glow; let n = a_band(self.air); l[n] += g / (self.air.rgb[n][0] * 0.2126 + self.air.rgb[n][1] * 0.7152 + self.air.rgb[n][2] * 0.0722); } (l, t) }
    fn ray_(&self, o: V, d: V, px: f64, jit: f32) -> (S, f32) {
        let a = self.air; let r0 = self.sky.r; let atop = *a.r.last().unwrap(); let mut l_ = [0f32; N]; let mut ta = [1f32; N]; let od = dot(o, d); let oo = dot(o, o); let b2 = oo - od * od; let da = atop * atop - b2; if da <= 0.0 || (od > 0.0 && oo > atop * atop) { return (l_, 1.0) }
        let t0 = (-od - da.sqrt()).max(0.0); let hit = b2 < r0 * r0 && od < 0.0; let t1 = if hit { -od - (r0 * r0 - b2).sqrt() } else { -od + da.sqrt() }; let cs = dot(d, self.s) as f32; let (ia, fa) = a.angle(cs); let nc = a.ph.len();
        let src = |ph: f32| -> [f32; 3] { let q = 1.0 / (4.0 * std::f32::consts::PI); [FIT[4] * ph * q, FIT[5] * hg(cs, FIT[6]) * q, FIT[2] * hg(cs, FIT[3]) * q] }; let (sw, si) = (src(a.phase(&a.drop, cs)), src(a.phase(&a.ice, cs))); let hue = !a.hue.is_empty(); let mut tint = [[0f32; N]; 2]; if hue { for m in 0..2 { for l in 0..N { tint[m][l] = FIT[4] / (4.0 * std::f32::consts::PI) * (a.hue[ia][m][l] * (1.0 - fa) + a.hue[ia + 1][m][l] * fa); } } } let (q0, q2) = (1.0 - FIT[0], 1.0 - FIT[1]); let q1 = (q0 * q2).sqrt();
        let swap = 1.2 / (0.45 + 1.1 * jit as f64); // near and far methods change over at a slightly different size in every ray: no line shows
        let top_ = self.sky.top; let hs = self.hs(); let mut t = t0; let mut tc = 0f32; // depth of cloud so far
        let mut next = -1.0; let mut sa = [0f32; N]; let mut sun = [0f32; N]; let mut dj = [[0f32; N]; 3]; let mut wr = 0f32; let mut thin = 0i32; let mut kx = 0usize; let mut n = 0; let mut hz = jit as f64; let mut last_z = -99.0; let mut gone = [1f32; 3]; let mut close = 0i32; let mut inside = 0u64;
        // channels in this pixel: how far, how bright. A channel is far thinner than a pixel, so its light is spread over one
        let mut lit: Vec<(f64, f32)> = vec![]; for sp in &self.sparks { let u = add(sp.b, sp.a, -1.0); let w = add(sp.a, o, -1.0); let (uu, ud, wu, wd) = (dot(u, u), dot(u, d), dot(w, u), dot(w, d)); let den = uu - ud * ud; let q = if den > 1e-12 { ((ud * wd - wu) / den).clamp(0.0, 1.0) } else { 0.5 }; let c = add(w, u, q); let at = dot(c, d); if at <= 0.0 { continue } let v = add(c, d, -at); let sg = (0.75 * px * at).max(0.004); let x2 = dot(v, v) / (2.0 * sg * sg); if x2 < 9.0 { let endless = (den / uu).sqrt().max(0.05); lit.push((at, sp.e / (4.0 * std::f32::consts::PI) * ((-x2).exp() / (sg * 2.5066) / endless) as f32)); } }
        // neighbouring pieces overlap at their joints: the brightest counts
        let bolt = lit.iter().fold((0f64, 0f32), |m, x| if x.1 > m.1 { *x } else { m }); let mut bolt_left = bolt.1 > 0.0;
        while t < t1 - 1e-6 && n < 4000 { n += 1;
            let p = add(o, d, t); let rr = dot(p, p).sqrt(); let z = rr - r0; let up = sc(p, 1.0 / rr); let mv = dot(up, d); let foot = (t * px).max(0.004); let am = mv.abs().max(0.012);
            // step for the air: a part of the local scale height, straight or slanted
            let mut dt = if self.sky.kind == 3 { 0.5 } else { 1.0 } * ((0.9 * hs + 0.16 * z.max(0.0)) / am).min(9.0 * hs + 0.6 * z.max(0.0)) * (0.55 + 0.6 * hz); let mut e = (0f32, 0f32); let mut cl = false; let mut tx = 0.0; let mut c = [0f32; K];
            if z < top_ && self.clouds && tc * q2 < 5.5 { let near_ = foot < swap && self.sky.kind == 0; let mg = if near_ { 0.9 } else { 0.0 }; let q = self.sky.read(up); c = q.0; tx = q.1; let zf = z as f32; let l4 = LAY.map(|l| (c[l], c[l + 1], c[l + 2])); let slab = [l4[0], l4[1], l4[2], l4[3], (0.0, c[3].max(0.5) + 0.25, if c[11] > 0.5 { 0.1 } else { 0.0 })]; let mut gap = 1e9f64; let mut inn = 1e9f64; let mut hard = false;
                for (i, (b, h, k)) in slab.into_iter().enumerate() { if k <= 0.0 { continue } let (b, h) = (b - mg * 0.4, h + mg); if zf >= b && zf <= h { inn = inn.min((h - b) as f64); hard |= i < 2 } else { gap = gap.min(if zf > h { (zf - h) as f64 } else { (b - zf) as f64 }) } }
                let fine = (0.022 + 2.2 * foot) * (1.0 + 0.35 * (tc as f64).min(8.0)) / self.q as f64; let side = (0.10 + 0.012 * t).min(0.6 * tx.max(0.1)).max(fine);
                if inn < 1e8 { let v = inn / 13.0 / am / self.q as f64; let fine = if hard { fine } else if thin > 0 { (0.12 + 1.5 * foot).min(1.0) } else { (fine * 5.0).min(3.0) }; let slow = ((0.6 * foot).max(0.012) * (1.0 + 0.45 * (tc as f64).min(12.0)) / self.q as f64).min(fine); dt = dt.min(if near_ { v.min(if close > 0 { slow } else { fine }) } else { v.min(tx * 1.2) }); let x = add(p, d, dt * hz); let f = self.sky.ext(x, foot); let ra = if f.2[11] > 0.5 { self.sky.rain(x, foot, &f.2) } else { 0.0 }; wr = ra / (f.0 + f.1 + ra).max(1e-9); e = (f.0 + ra, f.1); cl = e.0 + e.1 > 1e-5;
                    // the long steps only look for cloud; once found, this stretch is walked again with short ones
                    if near_ && !hard && cl && thin <= 0 && (e.0 + e.1) as f64 * dt > 0.25 && dt > 0.05 { thin = 10; hz = (hz + 0.618_034).fract(); continue } thin -= 1;
                    if near_ && hard && cl && close <= 0 && (e.0 + e.1) as f64 * dt > 0.05 { close = 8; hz = (hz + 0.618_034).fract(); continue } if cl { close = 8 } else { close -= 1 } }
                else { let v = (gap * 0.92 / am).max(0.03); let leap = self.sky.clear(up, zf).map_or(0.0, |(s, g)| s.min(g.min(1e6) / am)); dt = dt.min((if near_ { v.min(side) } else { v.min(tx * 1.5) }).max(leap)); } }
            else if z >= top_ && mv < 0.0 { dt = dt.min(((z - top_) / am).max(0.05) + 0.01) }
            let dt = dt.min(t1 - t); hz = (hz + 0.618_034).fract();
            if t >= next || (z - last_z).abs() > (0.25 * hs + 0.06 * z.abs()) * (0.5 + hz) { let m = add(p, d, 0.5 * dt); let rm = dot(m, m).sqrt().max(r0 + 0.001); let um = sc(m, 1.0 / rm); let ms = dot(um, self.s) as f32; sun = a.sun(rm, ms); dj = a.diffuse(rm, ms); let (k, _) = a.shell(rm); kx = k; let dz = dot(um, d) as f32; let dh = (cs - ms * dz) / (1.0 - ms * ms).max(1e-9).sqrt(); let shade = if self.shafts && z < top_ { let s = self.star_soft(m, 0.3 + foot, 6, 0.5, jit); 0.25 / (1.0 + 0.1 * s) + 0.75 * xe(-0.5 * s) } else { 1.0 };
                for l in 0..N { let mut s = 0.0; for c in 0..nc { s += a.sca[c][k][l] * (a.ph[c][ia][l] * (1.0 - fa) + a.ph[c][ia + 1][l] * fa); } sa[l] = s / (4.0 * std::f32::consts::PI * a.ext[k][l].max(1e-12)) * sun[l] * shade + a.om[k][l] * (dj[0][l] - a.g3[k][l] * (dj[1][l] * dz + dj[2][l] * dh)).max(0.0); } next = t + if self.sky.kind == 3 { 0.35 } else { 1.0 } * ((0.9 * hs + 0.16 * z.max(0.0)) / am).min(9.0 * hs + 0.6 * z.max(0.0)) * (0.35 + 0.9 * hz); if self.shafts && z < 9.0 { next = next.min(t + (0.25 + 0.03 * t) * (0.5 + hz)) } last_z = z; }
            // air over this step, seen through the cloud passed so far
            let tcl = xe(-tc); let tcs = tcl.max(xe(-tc * q2) * 0.0); for l in 0..N { let w = 1.0 - xe(-a.ext[kx][l] * dt as f32); l_[l] += ta[l] * tcs * w * sa[l]; ta[l] *= 1.0 - w; }
            if cl { inside += 1; let x = add(p, d, dt * hz); let k = e.0 + e.1; let dd = k * dt as f32; let ms = dot(unit(x), self.s) as f32; let wi = e.1 / k; let first = (0.03 + 0.4 * foot).min(0.6) * (top_ / 19.0).max(1.0); let nl = if self.cheap { 3 + if ms < 0.16 { 2 } else { 0 } } else { (if foot < 1.2 { 8 } else { 7 }) + if ms < 0.16 { 6 } else { 0 } }; let jit = hz as f32;
                let zx = (dot(x, x).sqrt() - r0) as f32; let far = foot > swap || self.sky.kind > 0;
                // seen from afar a deck is thinner than a shadow step: its own part is integrated exactly, the march starts at its top
                let own = if far { let mut o = (0f32, 0f32); for (b, h, kk) in LAY.map(|l| (c[l], c[l + 1], c[l + 2])) { if kk > 0.0 && zx > b && zx < h { o.0 += kk * (h - zx); o.1 = o.1.max(h - zx) } } o } else { (0.0, 0.0) };
                let sheet = !far && foot > 0.09 && c[2] > 0.0 && zx > c[0] && zx < c[1] && c[10] < 0.6 && self.sky.kind == 0; let own = if sheet { (c[2] * (c[1] - zx), c[1] - zx) } else { own };
                let ts = if ms <= -0.13 { 300.0 } else if (far && (own.1 / ms.max(0.02)) < 3.0 * tx as f32 || sheet && (own.1 / ms.max(0.02)) < 12.0 * tx as f32) && ms > 0.03 { let l = own.1 / ms; own.0 / ms + self.star_soft(add(x, self.s, l as f64 + 0.02), foot, nl, (0.8 + 0.1 * foot) * (top_ / 19.0).max(1.0), jit) } else { self.star(x, foot, nl, first, jit) }; let tb = if ms > -0.13 { if self.cheap || sheet || foot > 1.67 * swap || self.sky.kind > 0 { let zz = (dot(x, x).sqrt() - r0) as f32; let mut s = 0.0; for (b, h, kk) in LAY.map(|l| (c[l], c[l + 1], c[l + 2])) { s += kk * (zz.min(h) - b).max(0.0) } s / ms.max(0.08) } else if let Some(w) = self.vols.iter().find_map(|v| v.whole(x)) { (w - ts).max(0.0) } else { self.depth(x, sc(self.s, -1.0), foot * 2.0, 4, first * 1.6, jit) } } else { 0.0 };
                let heap = (if (dot(x, x).sqrt() - r0) as f32 > c[1] { c[9] } else { c[10] }) * (1.0 - 0.5 * smooth(1.0, 6.0, foot as f32)) * (1.0 - wi); let lvl = zx < c[1] + 0.05 && c[2] > 0.0; let (gx, gy) = if self.sky.kind > 0 { (0.0, 0.0) } else if lvl { (c[16], c[17]) } else { (c[18], c[19]) };
                // light meets the cloud's own face, tilted as its top is. Sideways light in the cloud softens slopes shorter than the light's reach
                let flat = if gx != 0.0 || gy != 0.0 { let soft_ = smooth(0.0, 0.5, foot as f32) * 0.78; let nf = self.sky.face(unit(x), gx * soft_, gy * soft_); (dot(nf, self.s) as f32).max(0.06 + 0.25 * ms.max(0.0)) } else { ms.max(0.05) }; let m0 = mix(flat, flat.max(0.30 + 0.65 * xe(-ts * q2)), heap); let ew = [gone[0], gone[1], gone[2]]; let step = [xe(-q0 * dd), xe(-q1 * dd), xe(-q2 * dd)]; let w = [ew[0] * (1.0 - step[0]) / q0, ew[1] * (1.0 - step[1]) / q1, ew[2] * (1.0 - step[2]) / q2]; for i in 0..3 { gone[i] *= step[i] }
                let s = [mix(sw[0], si[0], wi), mix(sw[1], si[1], wi), mix(sw[2], si[2], wi)]; let q2i = q2 * mix(1.0, 1.35, wi); let first_ = w[0] * xe(-q0 * ts); let sharp = if hue { 0.0 } else { first_ * s[0] } + w[1] * s[1] * xe(-q1 * ts) + w[2] * q2 * s[2] * xe(-q2 * ts); let soft = w[2] * q2 * FIT[7] / (1.0 + 0.15 * heap * ts * q2) * 3.0 / (4.0 * std::f32::consts::PI) * eddington(ts * m0 * q2i, (ts + tb) * m0 * q2i, m0);
                let f = tcl * (1.0 - xe(-dd)); let msp = ms.max(0.0); let amb = 0.58 / (1.0 + 0.13 * ts * msp.max(0.15)) + 0.07; let bounce = f * 0.05 * msp / (2.0 * std::f32::consts::PI) / (1.0 + 0.10 * tb * msp); let bd = ts * m0 * q2;
                for l in 0..N { let mut al = mix(a.wd[l], a.wi[l], wi); if self.sky.kind == 2 { al -= 0.20 * c[9] * xe(-((a.lam[l] - 0.35) / 0.055).powi(2)) } let loss = if al < 0.99995 { let k = (3.0 * (1.0 - al) * (1.0 - al * 0.8)).sqrt(); xe(-k * (bd * 6.0).min(40.0) - 2.6 * ((1.0 - al) / (1.0 - 0.8 * al)).sqrt()) } else { 1.0 }; let sharp = if hue { sharp + first_ * (tint[0][l] * (1.0 - wi - wr).max(0.0) + tint[1][l] * wr + si[0] * wi) } else { sharp }; l_[l] += ta[l] * (sun[l] * (sharp * al * al + soft * loss + bounce) + f * amb * dj[0][l] * loss); }
                for fl in &self.flash { let v = add(x, fl.p, -1.0); let r2 = dot(v, v); if r2 < 3600.0 { let rad = r2.sqrt() as f32; let kd = (0.45 * k * q2 * 3.0).min(3.0); let g = fl.e * f / (4.0 * std::f32::consts::PI * (r2 as f32 + 0.6)) * xe(-rad * (0.10 + 0.05 * kd)); for l in 0..N { l_[l] += ta[l] * g * (1.9 - 1.3 * (l as f32 / 9.0).powf(0.6)); } } }
                tc += dd; }
            t += dt; if bolt_left && t >= bolt.0 { bolt_left = false; let c = xe(-tc); for l in 0..N { l_[l] += ta[l] * c * bolt.1 * (1.9 - 1.3 * (l as f32 / 9.0).powf(0.6)); } } }
        tally(0, 1); tally(1, n as u64); tally(2, inside); if hit { let g = self.ground(add(o, d, t1), d, (t1 * px).max(0.004), t1 as f32); let c = xe(-tc); for l in 0..N { l_[l] += ta[l] * c * g[l]; } return (self.lit(l_), 0.0) }
        let c = xe(-tc) * ta[4]; (self.lit(l_), c)
    }
    /// Heat, for the hot giant: light it gives off itself at 4.5, 2.2 and 1.25 um as red, green and blue, a black body at 1700 K being white.
    /// Deep air glows at the simulated temperature; silicate cloud hides it and glows at its own, cooler top. No scattering, no gas bands: APPROXIMATE.
    fn heat(&self, o: V, d: V) -> [f32; 4] {
        let r = self.sky.r + 1050.0; let od = dot(o, d); let k = od * od - dot(o, o) + r * r; if k < 0.0 || od > 0.0 { return [0.0, 0.0, 0.0, 1.0] } let n = unit(add(o, d, -od - k.sqrt())); let mu = (-dot(n, d) as f32).max(0.05); let mut f = [0f32; C]; self.sky.fine.read(n, &mut f); let c = self.sky.read(n).0; let tr = xe(-c[8] * (c[7] - c[6]) * 0.45 / mu);
        let b = |l: f32, t: f32| 1.0 / ((14387.77 / (l * t)).min(80.0).exp() - 1.0); let t = f[ch::T] * (1.0 - 0.10 * (1.0 - mu)); let mut q = [0f32; 4]; for (i, l) in [4.5f32, 2.2, 1.25].into_iter().enumerate() { q[i] = 40000.0 * (b(l, t) * tr + b(l, 0.80 * t) * (1.0 - tr)) / b(l, 1700.0); } q
    }
    fn lit(&self, mut l: S) -> S { for i in 0..N { l[i] *= self.air.e[i]; } l }
    /// Linear colour in cd/m2 and the share of the background seen, four floats a pixel.
    pub fn draw(&self, c: &Cam) -> Vec<f32> {
        let mut out = vec![0f32; c.w * c.h * 4]; let p = P(out.as_mut_ptr()); let rt = unit(cross(c.f, c.u)); let up = cross(rt, c.f); let k = (c.fov.to_radians() * 0.5).tan() * 2.0 / c.w as f64; let ns = c.spp;
        par(c.h, |j| { let row = p.slice(j * c.w * 4, c.w * 4); for i in 0..c.w { let mut s = [0f32; 4]; for q in 0..ns { let h = hash(i as i32, j as i32, q as i32, 9); let (hx, hy) = ((h & 0xffff) as f64 / 65536.0, (h >> 16) as f64 / 65536.0); let m = (ns as f64).sqrt().round().max(1.0); let (sx, sy) = if m * m == ns as f64 { (((q as f64 % m) + hx) / m, ((q as f64 / m).floor() + hy) / m) } else { (hx, hy) };
                    let x = (i as f64 + sx - c.w as f64 * 0.5) * k; let y = (c.h as f64 * 0.5 - j as f64 - sy) * k; let d = unit(add(add(c.f, rt, x), up, y)); let g = (hash(i as i32, j as i32, 77 + self.grain, 5) & 0xffff) as f32 / 65536.0; if self.heat { let q = self.heat(c.o, d); for z in 0..4 { s[z] += q[z] } continue } let (l, t) = self.ray(c.o, d, k, (g + q as f32 * 0.618_034).fract()); for w in 0..N { for z in 0..3 { s[z] += l[w] * self.air.rgb[w][z]; } } s[3] += t; } for z in 0..4 { row[i * 4 + z] = s[z] / ns as f32; } } });
        out
    }
}
