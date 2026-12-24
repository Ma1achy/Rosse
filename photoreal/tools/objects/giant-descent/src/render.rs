//! The march itself.
use crate::{dot, expn, light::Lamp, par, volume::st, Scene, V};
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
const PI4: f32 = 12.566371;
/// Solid things among the clouds (cloud-life). `t` km along the ray, `l` light sent to the eye, `k` share of what lies behind that comes straight through.
#[derive(Clone, Copy)] pub struct Hit { pub t: f64, pub l: V, pub k: V }
pub trait Things: Sync { /** Skins the ray meets, nearest first. */ fn meet(&self, s: &Scene, eye: &[f64; 3], d: &[f64; 3], px: f32, seed: u32, amp: &[f32], out: &mut Vec<Hit>); /** Share of star light let past them at a point in the air. */ fn shade(&self, s: &Scene, p: &[f64; 3], seed: u32) -> f32; }
#[inline(always)] fn hg(c: f32, g: f32) -> f32 { let d = 1. + g * g - 2. * g * c; (1. - g * g) / (d * d.sqrt()) / PI4 }
fn hash(mut a: u32) -> f32 { a ^= a >> 16; a = a.wrapping_mul(0x7feb352d); a ^= a >> 15; a = a.wrapping_mul(0x846ca68b); a ^= a >> 16; a as f32 / 4294967296. }
impl Scene {
    /// Fine lumps below the voxel size, cut into the edge of every cloud; the mean density is kept to second order.
    #[inline(always)] pub fn cloud(&self, l: usize, mix: f32, x: f32, y: f32, z: f32, fp: f32, reads: &mut u32) -> [f32; 4] {
        *reads += 1; let mut c = if mix < 1. { self.code(l, x, y, z) } else { [0.; 4] }; if mix > 0. { *reads += 1; let o = self.code(l + 1, x, y, z); for q in 0..4 { c[q] += mix * (o[q] - c[q]) } } let m = c[0].max(c[1]).max(c[2]).max(c[3]); if m < 0.012 { return [0.; 4] } let u = self.u; let cell = self.lv[l].cell;
        if fp < 12. * u && cell < 45. * u && m < 0.995 { let mut n = 0.; let mut var = 0.;
            for (p, a, lo) in [(150. * u, 0.10 * st(12. * u, 30. * u, cell), 12. * u), (34. * u, 0.16 * st(2. * u, 6. * u, cell), 6. * u), (8.3 * u, 0.135, 1.7 * u), (1.31 * u, 0.085, 0.13 * u), (0.23 * u, 0.055, 0.022 * u)] { let k = 1. - st(0.35 * lo, lo, fp); if k * a > 0.001 { *reads += 1; n += k * a * self.tile.at(x / p, y / p, z / (0.86 * p)); var += k * k * a * a } }
            for q in 0..4 { let v = c[q]; if v > 0.012 { let e = if q == 3 { 0.4 } else { 1. } * (3.2 * v * (1.12 - v)).max(0.); let t = (v + e * n).max(0.); let f = e * e * var; c[q] = t * t * t * v * v / (v * v + 3. * f) } else { c[q] = 0. } } }
        else { for q in 0..4 { c[q] = c[q] * c[q] * c[q] } } c }
}
/// cam: eye[3] (planet-centred), right[3], up[3], forward[3], tan(half width), quality, frame number, near-shadow on, far clip. Out, 20 floats a pixel: light[8], share of sky light let through[8], true depth, distance of the light, final cos to the star, spare.
pub fn render(s: &Scene, w: usize, h: usize, cam: &[f64], amp: &[f32], out: &mut [f32], count: &mut [f64]) { render_with(s, w, h, cam, amp, out, count, None) }
/// The same march with solid things in it. Pixels whose last number comes in below zero are left out; it goes back as the number of skins met.
pub fn render_with(s: &Scene, w: usize, h: usize, cam: &[f64], amp: &[f32], out: &mut [f32], count: &mut [f64], things: Option<&dyn Things>) {
    let tn = cam[12]; let q = cam[13] as f32; let fr = cam[14] as u32; let shadow = cam[15] > 0.; let u = s.u; let top = (s.rz0 + s.rdz * (s.rows.len() as f32 - 1.)) as f64; let rt = s.rp + top; let px = 2. * tn / w as f64; let cs: Vec<AtomicU64> = (0..6).map(|_| AtomicU64::new(0)).collect(); let cs = &cs; let nf = s.lm[0].flash.len();
    par(out.chunks_mut(w * 20), |j, line| { let mut loc = [0u64; 6]; let mut hits: Vec<Hit> = vec![]; for i in 0..w { if line[i * 20 + 19] < 0. { continue }
        let seed = (i as u32).wrapping_mul(73856093) ^ (j as u32).wrapping_mul(19349663) ^ fr.wrapping_mul(83492791); let r0 = hash(seed); let (ja, jb) = (hash(seed ^ 0x1234567), hash(seed ^ 0x7654321));
        let a = ((i as f64 + ja as f64) / w as f64 * 2. - 1.) * tn; let b = (h as f64 / w as f64 - (j as f64 + jb as f64) / w as f64 * 2.) * tn; let mut d = [0f64; 3]; for k in 0..3 { d[k] = cam[9 + k] + a * cam[3 + k] + b * cam[6 + k] } let m = dot(&d, &d).sqrt(); for k in 0..3 { d[k] /= m }
        let eye = [cam[0], cam[1], cam[2]]; let mut p = eye; let mut t0 = 0f64; let bq = dot(&p, &d); let cq = dot(&p, &p) - rt * rt; let px_ = &mut line[i * 20..i * 20 + 20]; px_.fill(0.); let mut tr: V = [1.; 8]; let mut li: V = [0.; 8]; hits.clear(); if let Some(t) = things { t.meet(s, &eye, &d, px as f32, seed, amp, &mut hits) } let mut hn = 0usize; px_[19] = hits.len() as f32; let mut td = 0f32; let mut dw = 0f32; let mut ww = 0f32;
        if cq > 0. { let di = bq * bq - cq; if di <= 0. || bq > 0. { for h in &hits { for b in 0..8 { li[b] += tr[b] * h.l[b]; tr[b] *= h.k[b] } } for b in 0..8 { px_[b] = li[b]; px_[8 + b] = tr[b] } px_[18] = dot(&d, &s.sun) as f32; continue } t0 = -bq - di.sqrt(); for k in 0..3 { p[k] += t0 * d[k] } }
        let mut dist = t0; let mut ds = (0.05 * u).max(px as f32 * t0 as f32).min(6. * u) * (0.3 + r0); let mut esc = false; loc[0] += 1; let mut sig = 0f32; let mut again = 0; let (mut wait, mut keep, mut kf) = (1f32, [1f32; 8], 1f32); let save = cam[16] as f32; let done = if cam[17] > 0. { cam[17] as f32 } else { 0.004 };
        for _ in 0..2200 {
            while hn < hits.len() && hits[hn].t <= dist + 1e-9 { let h = &hits[hn]; for b in 0..8 { li[b] += tr[b] * h.l[b]; tr[b] *= h.k[b] } hn += 1 } if hn > 0 && tr.iter().fold(0f32, |a, b| a.max(*b)) < done { break } if hn < hits.len() { ds = ds.min((hits[hn].t - dist) as f32).max(1e-7) }
            for k in 0..3 { p[k] += 0.5 * ds as f64 * d[k] } let (x, y, z) = s.local(&p); let fp = (px * (dist + 0.5 * ds as f64)) as f32; let (l, mix) = s.pick(x, y, fp, 0); let lv = &s.lv[l]; let lm = &s.lm[l]; let dl = s.turn(&p, &d); let sl = s.turn(&p, &s.sun); let cosu = dl[2];
            let mut rd = 0u32; let inc = z < s.ctop && z > s.cbot; let clear = !inc || (s.empty(l, x, y, z) && (mix <= 0. || s.empty(l + 1, x, y, z))); let c = if clear { [0.; 4] } else { s.cloud(l, mix, x, y, z, fp, &mut rd) }; let g = s.row(z); let pg = s.pageat(l, x, y); let mu = dot(&d, &s.sun) as f32;
            let cor = lm.corners(x, y, z); let mut bm = Lamp::mix(&lm.beam, &cor); let mut ph = Lamp::mix(&lm.phi, &cor); let mut f3 = [0f32; 3]; for k in 0..8 { let v = &lm.fl[cor.0[k]]; for a in 0..3 { f3[a] += cor.1[k] * v[a] } } loc[1] += 1;
            let den = c[0] + c[1] + c[2] + c[3]; if den > 1e-4 { loc[2] += 1; if shadow && lm.cell < 200. * u {
                let mut xt = 0.; for q in 0..4 { xt += c[q] * (s.sp[q].ss[4] + s.sp[q].sa[4]) } let we = tr[4].max(tr[6]) * (1. - (-xt * ds).exp()); wait += we;
                if wait < save { for b in 0..8 { bm[b] = (bm[b] * keep[b]).min(1.); ph[b] *= kf } } else { wait = 0.; let mut tau = [0f32; 8]; let len = (2.0 * lm.cell).min(20. * u); let mut a0 = 0.; for m in 0..4 { let a1 = [0.12, 0.34, 0.65, 1.][m] * len; let e = 0.5 * (a0 + a1); let k = s.cloud(l, mix, x + sl[0] * e, y + sl[1] * e, z + sl[2] * e, fp.max(0.12 * e), &mut rd); loc[4] += 1; for b in 0..8 { for q in 0..4 { tau[b] += k[q] * (s.sp[q].ss[b] + s.sp[q].sa[b]) * (a1 - a0) } } a0 = a1 }
                let c2 = lm.corners(x + sl[0] * len, y + sl[1] * len, z + sl[2] * len); let far = Lamp::mix(&lm.beam, &c2); let e = expn(&tau); // later light has detail below the grid too: where the near march finds more or less cover than the grid did, the first few scatterings follow it
                let k = 0.30; let lift = |t: f32| 1. + 2.4 * t.max(1e-9).powf(k); let old = bm; for b in 0..8 { bm[b] = far[b] * e[b]; keep[b] = (bm[b] / old[b].max(1e-9)).min(20.) } kf = lift(bm[4]) / lift(old[4]); for b in 0..8 { ph[b] *= kf } } } }
            loc[3] += rd as u64;
            if let Some(t) = things.filter(|_| tr[4].max(tr[7]) * bm[4].max(bm[7]) > 0.002) { let k = t.shade(s, &p, seed ^ (loc[1] as u32).wrapping_mul(2654435761)); if k < 1. { for b in 0..8 { bm[b] *= k } } }
            // sources
            let ray = 0.75 * (1. + mu * mu) / PI4; let hh = hg(mu, s.haze_g / (1. + s.haze_g)); let cl = 0.63 * hg(mu, 0.80) + 0.37 * hg(mu, -0.12); let toward = -(f3[0] * dl[0] + f3[1] * dl[1] + f3[2] * dl[2]); let asym = 1. + 3. * 0.46 * toward; let mut ex = [0f32; 8]; let mut so = [0f32; 8];
            let mut fl = [0f32; 8]; if nf > 0 && l == 0 { for k in 0..nf { if amp[k] > 0. { let v = Lamp::mix(&lm.flash[k], &cor); for b in 0..8 { fl[b] += amp[k] * v[b] } } } }
            for b in 0..8 { let hs = g.hs[b] * pg[7]; let mut ab = g.abs[b] + g.ha[b] * pg[7] + g.dye[b] * pg[4]; let mut sc = 0.; for m in 0..4 { sc += c[m] * s.sp[m].ss[b]; ab += c[m] * s.sp[m].sa[b] } let e = s.e[b] * bm[b]; let f = (ph[b] + fl[b]) / PI4; ex[b] = g.sca[b] + hs + ab + sc; so[b] = (g.sca[b] * (ray * e + f) + hs * (hh * e + f) + sc * (cl * e + f * asym) + ab * g.pl[b]) / ex[b].max(1e-12) }
            if ex[4] * ds > 0.7 && again < 3 && ds > 0.06 * u { for k in 0..3 { p[k] -= 0.5 * ds as f64 * d[k] } ds *= 0.33; again += 1; continue } again = 0;
            let mut tau = [0f32; 8]; for b in 0..8 { tau[b] = ex[b] * ds } let e = expn(&tau); let mut mx = 0f32; for b in 0..8 { let w = tr[b] * (1. - e[b]); li[b] += w * so[b]; tr[b] *= e[b]; mx = mx.max(tr[b]); if b == 4 { dw += w * dist as f32; ww += w } }
            for m in 0..4 { td += c[m] * (s.sp[m].ss[4] + s.sp[m].sa[4]) * s.sp[m].full * ds } td += (ex[4] - den * 0.) * 0.0;
            // bend toward denser gas
            let bend = g.dnu * ds; if bend.abs() > 1e-9 { let r = dot(&p, &p).sqrt(); for k in 0..3 { d[k] += bend as f64 * (p[k] / r - cosu as f64 * d[k]) } let m = dot(&d, &d).sqrt(); for k in 0..3 { d[k] /= m } }
            for k in 0..3 { p[k] += 0.5 * ds as f64 * d[k] } dist += ds as f64; if mx < done { break } let r = dot(&p, &p).sqrt(); let zz = r - s.rp; if zz > top && dot(&p, &d) > 0. { esc = true; break } if zz < s.rz0 as f64 + 1. { break }
            // next step: voxels where there is cloud, whole blocks where there is none, never far past one mean free path
            let ac = cosu.abs().max(0.02); let sn = (1. - cosu * cosu).max(1e-4).sqrt(); let zn = zz as f32; let inc = zn < s.ctop && zn > s.cbot; let clear = clear || !inc; let dv = if inc { (lv.zs[lv.nz - 1] - lv.zs[0]) / lv.nz as f32 } else { 3. * u }; sig = 0.5 * sig + 0.5 * ex[4]; let near = 0.05 * u + 0.10 * dist as f32 * q;
            let base = q * 0.75 * (dv / ac).min((lv.cell / sn).max(1.2 * fp)); let mut n = if clear { let hop = if inc { let (xx, yy, zq) = s.local(&p); if s.empty(l, xx, yy, zq) && (mix <= 0. || s.empty(l + 1, xx, yy, zq)) { let a = s.leave(l, xx, yy, zq, &dl); (if mix > 0. { a.min(s.leave(l + 1, xx, yy, zq, &dl)) } else { a }) + 0.12 * lv.cell.min(dv) } else { base } } else { f32::MAX }; let gas = 0.16 / ex[1].max(1e-9); hop.min(q.max(0.7) * gas.min((7. * u).max(0.05 * dist as f32) * if inc { 1. } else { 4. })) } else { base.min(near).min((0.9 * q / sig.max(1e-6)).max(0.12 * base)) };
            if !inc { let edge = if zn > s.ctop && cosu < 0. { (zn - s.ctop) / ac + 0.02 * u } else if zn < s.cbot && cosu > 0. { (s.cbot - zn) / ac + 0.02 * u } else { f32::MAX }; let hs = if zn > s.ctop { (0.25 * u * 27. / ac).min(0.12 * (dist - t0) as f32 + 6. * u) } else { f32::MAX }; n = n.min(edge).min(hs).max(0.3 * u) }
            ds = n.max(0.02 * u) * if clear { 1. } else { 0.8 } * (if clear { 0.96 } else { 0.85 } + if clear { 0.04 } else { 0.3 } * hash(seed ^ (loc[1] as u32).wrapping_mul(2654435761)));
        }
        for b in 0..8 { px_[b] = li[b]; px_[8 + b] = if esc { tr[b] } else { 0. } } px_[16] = td; px_[17] = dw / ww.max(1e-9); px_[18] = dot(&d, &s.sun) as f32 } for k in 0..6 { cs[k].fetch_add(loc[k], Relaxed); } });
    for k in 0..6 { count[k] = cs[k].load(Relaxed) as f64 }
}
