//! Errors against the truth, by part, with the truth's own noise known from its two halves.
use crate::{base::*, truth::Parts};

fn lum(c: C) -> f32 { 0.25 * c.0 + 0.55 * c.1 + 0.2 * c.2 }
/// Means over blocks of `b` pixels.
pub fn blocks(v: &[f32], w: usize, h: usize, b: usize) -> Vec<f32> {
    let (bw, bh) = (w / b, h / b);
    (0..bw * bh).map(|i| { let (x, y) = (i % bw * b, i / bw * b); let mut s = 0.; for q in 0..b * b { s += v[x + q % b + w * (y + q / b)] } s / (b * b) as f32 }).collect()
}
fn blur(v: &[f32], w: usize, h: usize, r: i32) -> Vec<f32> {
    let mut a = v.to_vec();
    for ax in 0..2 { let o = a.clone(); for y in 0..h as i32 { for x in 0..w as i32 { let (mut s, mut n) = (0., 0.); for d in -2 * r..=2 * r { let (p, q) = if ax == 0 { (x + d, y) } else { (x, y + d) }; if p < 0 || q < 0 || p >= w as i32 || q >= h as i32 { continue } let g = (-0.5 * (d * d) as f32 / (r * r) as f32).exp(); s += g * o[p as usize + w * q as usize]; n += g } a[x as usize + w * y as usize] = s / n } } }
    a
}
#[derive(Clone, Copy, Debug, Default)]
pub struct Score { pub share: f32, pub bias: f32, pub mid: f32, pub worst: f32, pub noise: f32, pub detail: f32, pub leak: f32 }
/// `whole`: brightness of the finished picture, base included, so that an error counts by what the eye sees there.
pub fn score(m: &[f32], a: &[f32], b: &[f32], whole: &[f32], w: usize, h: usize) -> Score {
    let t: Vec<f32> = a.iter().zip(b).map(|(x, y)| 0.5 * (x + y)).collect();
    let n = 4;
    let (mb, tb, ab, bb, all) = (blocks(m, w, h, n), blocks(&t, w, h, n), blocks(a, w, h, n), blocks(b, w, h, n), blocks(whole, w, h, n));
    let mean = all.iter().sum::<f32>() / all.len() as f32;
    let floor = 0.05 * mean;
    let mut e: Vec<f32> = mb.iter().zip(&tb).zip(&all).map(|((m, t), w)| (m - t).abs() / (w + floor)).collect();
    let mut z: Vec<f32> = ab.iter().zip(&bb).zip(&all).map(|((a, b), w)| 0.5 * (a - b).abs() / (w + floor)).collect();
    // The eye does not look into plain black: only blocks with something in them.
    let keep: Vec<bool> = all.iter().map(|w| *w > 0.02 * mean).collect();
    let mut i = 0; e.retain(|_| { i += 1; keep[i - 1] });
    i = 0; z.retain(|_| { i += 1; keep[i - 1] });
    e.sort_by(f32::total_cmp); z.sort_by(f32::total_cmp);
    let (st, sm): (f32, f32) = (t.iter().sum(), m.iter().sum());
    let hp = |v: &[f32]| -> Vec<f32> { let s = blur(v, w, h, 3); let wt: Vec<f32> = blur(whole, w, h, 3); v.iter().zip(s).zip(wt).map(|((x, y), z)| (x - y) / (z + floor)).collect() };
    let (ha, hb, hm) = (hp(a), hp(b), hp(m));
    let top: f32 = (0..hm.len()).map(|i| hm[i] * 0.5 * (ha[i] + hb[i])).sum();
    let low: f32 = (0..hm.len()).map(|i| ha[i] * hb[i]).sum();
    // Leak: light too much in the tenth of the blocks where this part is darkest, against its mean.
    let mut ix: Vec<usize> = (0..tb.len()).filter(|&i| keep[i]).collect();
    ix.sort_by(|&a, &b| (tb[a] / (all[a] + floor)).total_cmp(&(tb[b] / (all[b] + floor))));
    ix.truncate(ix.len() / 10 + 1);
    let leak = ix.iter().map(|&i| (mb[i] - tb[i]).max(0.)).sum::<f32>() / ix.len() as f32 / (tb.iter().sum::<f32>() / tb.len() as f32).max(1e-12);
    let q = |v: &[f32], f: f32| if v.is_empty() { 0. } else { v[((v.len() - 1) as f32 * f) as usize] };
    Score { share: st / whole.iter().sum::<f32>(), bias: (sm - st) / st.max(1e-12), mid: e.iter().sum::<f32>() / e.len().max(1) as f32, worst: q(&e, 0.99), noise: z.iter().sum::<f32>() / z.len().max(1) as f32, detail: if low > 0.3 * hm.iter().map(|x| x * x).sum::<f32>() { top / low } else { f32::NAN }, leak }
}
/// Which parts make a row: strong, weak, surroundings with repeated light, all.
pub const ROWS: [(&str, [usize; 4], usize); 4] = [("strong", [0, 0, 0, 0], 1), ("weak", [1, 0, 0, 0], 1), ("rest", [2, 3, 0, 0], 2), ("all", [0, 1, 2, 3], 4)];
pub fn rows(m: &[Parts], tr: &[Vec<Parts>; 2], base: &[C], w: usize, h: usize) -> Vec<(&'static str, Score)> {
    let whole: Vec<f32> = (0..w * h).map(|i| { let s: f32 = (0..4).map(|p| 0.5 * (lum(tr[0][i][p]) + lum(tr[1][i][p]))).sum(); s + lum(base[i]).min(20. * s + 1e3 * 0.) }).collect();
    ROWS.iter().map(|(name, p, n)| { let g = |v: &[Parts]| -> Vec<f32> { v.iter().map(|q| p[..*n].iter().map(|&i| lum(q[i])).sum()).collect() }; (*name, score(&g(m), &g(&tr[0]), &g(&tr[1]), &whole, w, h)) }).collect()
}
