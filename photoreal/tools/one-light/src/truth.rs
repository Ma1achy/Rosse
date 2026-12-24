//! Exact light by chance: paths from the eye, every turn, no bias in any part.
//! Parts kept apart: strong lights at the first turn, weak lights, light of the surroundings (sky, glowing matter,
//! glowing ground), everything that turned twice or more.
use crate::{base::*, eye::*, scene::*};

pub type Parts = [C; 4];
/// Turns followed; only the sampling rival shortens it.
pub static MOST: std::sync::atomic::AtomicUsize = std::sync::atomic::AtomicUsize::new(2000);
pub static SEED: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);

/// A light chosen by its pull at `x`, a point on it, what arrives.
fn next_strong(sc: &Scene, st: &[Light], x: V, ago: f32, r: &mut Rng) -> Option<(V, C)> {
    if st.is_empty() { return None }
    let w: Vec<f32> = st.iter().map(|l| l.to(x).2 * l.i.sum() + 1e-30).collect();
    let s: f32 = w.iter().sum();
    let (mut u, mut j) = (r.f() * s, 0);
    while j + 1 < w.len() && u > w[j] { u -= w[j]; j += 1 }
    let l = &st[j];
    let (d, dist, a) = l.pick(x, r);
    let on = if sc.c > 0. { l.when(ago + if l.far { 0. } else { dist / sc.c }) } else { l.on };
    if on <= 0. { return None }
    let t = sc.through(x, d, dist);
    Some((d, l.i * t * (a * on * s / w[j])))
}
fn next_weak(sc: &Scene, x: V, r: &mut Rng) -> Option<(V, C)> {
    let (l, p) = sc.tree.pick(x, r)?;
    let (d, dist, a) = l.pick(x, r);
    Some((d, l.i * sc.through(x, d, dist) * (a * l.on / p)))
}

/// Follow light backward from a turn at `x`, leaving along `d`. `first`: what it meets counts as surroundings.
fn follow(sc: &Scene, st: &[Light], r: &mut Rng, mut x: V, mut d: V, mut w: C, mut len: f32, out: &mut Parts) {
    let mut part = 2;
    for turn in 0..MOST.load(std::sync::atomic::Ordering::Relaxed) {
        let th = sc.hit(x, d, 1e9);
        let far = th.unwrap_or(1e9);
        // The band that sets the length, by what is left of each.
        let u = r.f() * w.sum();
        let band = if u < w.0 { 0 } else if u < w.0 + w.1 { 1 } else { 2 };
        let goal = -(1. - r.f()).max(1e-9).ln() / sc.k.at(band).max(1e-12);
        let (mut a, mut at) = (0f32, None);
        let mut e = V::O;
        let glow = sc.glow.is_some();
        sc.walk(x, d, 0., far, |t0, t1, p, q, s| {
            let da = (t1 - t0) * (p + 4. * q + s) / 6.;
            if glow { e += sc.emission(x + d * (0.5 * (t0 + t1))) * (-(sc.k * (a + 0.5 * da))).exp() * (t1 - t0) }
            if at.is_none() && a + da >= goal { at = Some((t0 + inside(p, q, s, t1 - t0, goal - a) * (t1 - t0), goal)); }
            a += da;
            glow || at.is_none()
        });
        let q = w / w.sum();
        if glow { out[part] += w * e }
        // Light of what stands behind, weighted by the whole way; found only when no turn was drawn.
        match at {
            Some((t, a)) => {
                let tr = (-(sc.k * a)).exp() * sc.k;
                w = w * tr * sc.alb * (1. / q.dot(tr).max(1e-30));
                x += d * t;
                len += t;
            }
            None => {
                let tr = (-(sc.k * a)).exp();
                w = w * tr * (1. / q.dot(tr).max(1e-30));
                let Some(t) = th else { out[part] += w * (sc.sky)(d); return };
                x += d * t;
                len += t;
                let n = sc.normal(x);
                let m = (sc.mat)(x, n);
                out[part] += w * m.glow;
                w = w * m.alb;
                x += n * sc.hs.0.min(sc.hs.2) * 0.1;
                if w.max() <= 0. { return }
                for s in [next_strong(sc, st, x, len / sc.c.max(1e-9), r), next_weak(sc, x, r)] {
                    if let Some((l, c)) = s { let k = n.dot(l); if k > 0. { out[3] += w * c * (k / std::f32::consts::PI) } }
                }
                d = cosine(n, r);
                part = 3;
                if roulette(&mut w, turn, r) { return }
                continue;
            }
        }
        if w.max() <= 0. { return }
        for s in [next_strong(sc, st, x, len / sc.c.max(1e-9), r), next_weak(sc, x, r)] {
            if let Some((l, c)) = s { out[3] += w * c * hg(sc.g, l.dot(d)) }
        }
        d = hg_pick(sc.g, d, r);
        part = 3;
        if roulette(&mut w, turn, r) { return }
    }
}
fn roulette(w: &mut C, turn: usize, r: &mut Rng) -> bool {
    if turn < 3 { return false }
    let p = w.max().min(0.98);
    if p < 0.3 || turn > 30 { let p = (p / 0.3).min(0.98); if r.f() > p { return true } *w = *w / p; }
    false
}
pub fn cosine(n: V, r: &mut Rng) -> V { let c = r.f().sqrt(); around(n, c, 6.2831853 * r.f()) }
/// Share of a cell at which the column reaches `goal`; density a parabola through start, middle, end.
pub fn inside(p: f32, q: f32, s: f32, len: f32, goal: f32) -> f32 {
    let (b, c) = (4. * q - 3. * p - s, 2. * p - 4. * q + 2. * s);
    let (mut lo, mut hi) = (0f32, 1f32);
    for _ in 0..14 { let m = 0.5 * (lo + hi); if len * m * (p + m * (b / 2. + m * c / 3.)) < goal { lo = m } else { hi = m } }
    0.5 * (lo + hi)
}

/// One sample of the light turned toward the eye along one stretch of its ray.
fn sample(sc: &Scene, st: &[Light], s: &Seg, r: &mut Rng, out: &mut Parts) {
    // In the matter: half by where matter is seen, half by angle round a strong light.
    let total = sc.column(s.o, s.d, 0., s.t);
    if total > 1e-7 {
        let near: Vec<&Light> = st.iter().filter(|l| !l.far).collect();
        let (t0, t1) = sc.span(s.o, s.d, s.t).unwrap_or((0., s.t));
        let kb = sc.k.at((r.f() * 3.) as usize % 3);
        let by_angle = !near.is_empty() && r.f() < 0.5;
        // The light for the angle: any, evenly; the chance sums over all of them.
        let ang = |l: &Light, t: f32| -> f32 { let m = (l.p - s.o).dot(s.d); let h = ((s.o + s.d * m) - l.p).len().max(0.3 * l.r); let (a, b) = (((t0 - m) / h).atan(), ((t1 - m) / h).atan()); h / ((b - a) * (h * h + (t - m) * (t - m))) };
        let (mut t, mut a) = (0f32, 0f32);
        if by_angle {
            let l = near[(r.f() * near.len() as f32) as usize % near.len()];
            let m = (l.p - s.o).dot(s.d); let h = ((s.o + s.d * m) - l.p).len().max(0.3 * l.r);
            let (p, q) = (((t0 - m) / h).atan(), ((t1 - m) / h).atan());
            t = (m + h * (p + (q - p) * r.f()).tan()).clamp(t0, t1);
            a = sc.column(s.o, s.d, 0., t);
        } else {
            let goal = -(1. - r.f() * (1. - (-kb * total).exp())).max(1e-12).ln() / kb;
            sc.walk(s.o, s.d, 0., s.t, |p, q, x, y, z| { let da = (q - p) * (x + 4. * y + z) / 6.; if a + da >= goal { t = p + inside(x, y, z, q - p, goal - a) * (q - p); a = goal; return false } a += da; t = q; true });
        }
        let x = s.o + s.d * t;
        let rho = sc.density(x);
        if rho > 0. {
            let mut pdf = 0.;
            for b in 0..3 { let k = sc.k.at(b); pdf += rho * k * (-k * a).exp() / (1. - (-k * total).exp()).max(1e-12) / 3. }
            if !near.is_empty() { pdf = 0.5 * pdf + 0.5 * near.iter().map(|l| ang(l, t)).sum::<f32>() / near.len() as f32 }
            let w = s.w * sc.alb * sc.k * (-(sc.k * a)).exp() * (rho / pdf);
            let len = s.len + t;
            if let Some((l, c)) = next_strong(sc, st, x, len / sc.c.max(1e-9), r) { out[0] += w * c * hg(sc.g, l.dot(s.d)) }
            if let Some((l, c)) = next_weak(sc, x, r) { out[1] += w * c * hg(sc.g, l.dot(s.d)) }
            let d = hg_pick(sc.g, s.d, r);
            follow(sc, st, r, x, d, w, len, out);
        }
    }
    if let Some((n, m)) = s.end {
        let w = s.w * (-(sc.k * total)).exp() * m.alb * (1. - m.mirror);
        if w.max() > 0. {
            let x = s.o + s.d * s.t + n * sc.hs.0.min(sc.hs.2) * 0.1;
            let len = s.len + s.t;
            if let Some((l, c)) = next_strong(sc, st, x, len / sc.c.max(1e-9), r) { out[0] += w * c * (n.dot(l).max(0.) / std::f32::consts::PI) }
            if let Some((l, c)) = next_weak(sc, x, r) { out[1] += w * c * (n.dot(l).max(0.) / std::f32::consts::PI) }
            let d = cosine(n, r);
            follow(sc, st, r, x, d, w, len, out);
        }
    }
}

/// Two pictures of half the samples each, so that their difference is the noise.
pub fn trace(sc: &Scene, w: usize, h: usize, spp: usize) -> [Vec<Parts>; 2] {
    let st = sc.strong();
    let mut both = vec![[[V::O; 4]; 2]; w * h];
    par(&mut both, w, |s, row| for (i, px) in row.iter_mut().enumerate() {
        let (x, y) = ((s + i) % w, (s + i) / w);
        for k in 0..spp {
            let mut r = Rng::new((s + i) as u64 ^ hash(sc.name.len() as u64 * 77 + sc.name.as_bytes()[0] as u64 + SEED.load(std::sync::atomic::Ordering::Relaxed)), k as u64);
            let (o, d) = sc.ray(x as f32 + r.f(), y as f32 + r.f(), w as f32, h as f32);
            let mut p = [V::O; 4];
            for g in segments(sc, o, d) { sample(sc, &st, &g, &mut r, &mut p) }
            for j in 0..4 { if p[j].sum().is_finite() { px[k & 1][j] += p[j] / (spp as f32 / 2.) } }
        }
    });
    [both.iter().map(|b| b[0]).collect(), both.iter().map(|b| b[1]).collect()]
}
