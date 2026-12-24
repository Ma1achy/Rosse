//! The ways to light everything, each with the same bytes to spend. All but the sampler share one reader.
use crate::{base::*, beam::*, eye::*, scene::*, solve::*, store::*, truth::Parts};

pub struct Kept {
    pub st: Store, pub ls: Vec<Light>, pub beams: Vec<Beam>, pub f: Fields, pub nc: usize,
    /// Lamps nearer than two cells are summed by the reader, each behind its own short ray.
    pub split: bool,
    /// Probes: mean distance to hard things and its square, 8 x 8 ways a probe.
    pub seen: Vec<[f32; 2]>,
    /// Mean delay of the repeated light and its spread (seconds), for lights that change faster than light crosses.
    pub late: Vec<[f32; 2]>,
    pub size: usize, pub spent: Tally,
}
impl Kept {
    fn weights(&self, sc: &Scene, q: &Ask, t: &mut Tally) -> Near {
        let guard = self.st.guard && q.n.is_some();
        let mut n = self.st.near_for(sc, q.x, guard, t);
        if self.seen.is_empty() || sc.sdf.is_empty() { t.reads += (self.nc * 3).div_ceil(4) * if guard { 8 } else { 1 }; return n }
        // Chebyshev's bound on being seen, as probe fields do.
        let mut s = 0.;
        for e in n.0[..n.1].iter_mut() {
            let v = q.x - self.st.pts[e.0 as usize];
            let d = v.len().max(1e-6);
            let (a, b) = oct(v / d);
            let c = |u: f32| (((u * 0.5 + 0.5) * 8.) as usize).min(7);
            let [m, m2] = self.seen[e.0 as usize * 64 + c(a) + 8 * c(b)];
            t.reads += 4;
            if d > m { let var = (m2 - m * m).abs().max(1e-6); let p = var / (var + (d - m) * (d - m)); e.1 *= (p * p * p).max(0.02) }
            if let Some(n) = q.n { let c = (0.5 - 0.5 * (v / d).dot(n)).powi(2) + 0.1; e.1 *= c }
            s += e.1;
        }
        if s > 0. { for e in n.0[..n.1].iter_mut() { e.1 /= s } }
        n
    }
}
impl Method for Kept {
    fn light(&self, sc: &Scene, q: &Ask, t: &mut Tally) -> Parts {
        let mut p = [V::O; 4];
        let g = sc.g;
        let turn = |s: &Sh| match q.n { Some(n) => sh_eval(s, n, COS, self.nc), None => sh_eval(s, q.d, [1., g, g * g], self.nc) };
        let (ke, _, _) = sc.eased();
        let near = self.weights(sc, q, t);
        let n = &near.0[..near.1];
        for (l, b) in self.ls.iter().zip(&self.beams) {
            let (d, dist, w) = along(l, q);
            let on = if sc.c > 0. { l.when(q.ago + if l.far { 0. } else { dist / sc.c }) } else { l.on };
            t.sums += 1;
            if on <= 0. { continue }
            let ph = match q.n { Some(n) => d.dot(n).max(0.) * 0.31830989, None => hg(g, d.dot(q.d)) };
            if ph <= 0. { continue }
            let (a, see) = b.read(sc, &self.st, q.x, t);
            let tr = (-(sc.k * a)).exp();
            p[0] += l.i * tr * (w * on * see * ph);
            // Light bent a little on its way: what the eased beam holds beyond the true one.
            if g > 0. { let wide = match q.n { Some(_) => ph, None => hg(g * g, d.dot(q.d)) }; p[3] += l.i * ((-(ke * a)).exp() - tr) * (w * on * see * wide) }
        }
        let mut flash = 1.;
        if sc.c > 0. { if let Some(l) = self.ls.first() {
            let (_, dist, _) = l.to(q.x);
            flash = l.when(q.ago + dist / sc.c);
            if !self.f.strong.is_empty() { p[0] = turn(&mix(&self.f.strong, &near, self.nc)) * flash }
            if !self.late.is_empty() {
                let (mut m, mut v) = (0., 0.);
                for &(i, w) in n { let e = self.late[i as usize]; m += w * e[0]; v += w * e[1] }
                t.reads += 1;
                if let Curve::Pulse { at, width } = l.curve {
                    let sd = (v + 0.08 * width * width).max(1e-6).sqrt();
                    let x = (at - q.ago - m) / sd;
                    flash = l.on * width * 0.3989 / sd * (-0.5 * x * x).exp();
                }
            }
        } } else if !self.f.strong.is_empty() { p[0] = turn(&mix(&self.f.strong, &near, self.nc)) }
        if !self.f.weak.is_empty() && !sc.tree.nodes.is_empty() {
            p[1] = turn(&mix(&self.f.weak, &near, self.nc));
            if self.split {
                let side: f32 = n.iter().map(|&(i, w)| w * self.st.side[i as usize]).sum();
                if side > 0. { p[1] += self.lamps(sc, q, side, t) }
            }
        }
        p[2] = turn(&mix(&self.f.env, &near, self.nc));
        p[3] += turn(&mix(&self.f.rep, &near, self.nc)) * flash;
        p
    }
    fn bytes(&self) -> usize { self.size }
    fn fill(&self) -> Tally { self.spent }
}
impl Kept {
    /// The lamps nearer than two cells, one by one.
    fn lamps(&self, sc: &Scene, q: &Ask, side: f32, t: &mut Tally) -> C {
        let mut s = V::O;
        let mut st = vec![0u32];
        let rho = if q.n.is_none() { sc.density(q.x) } else { 0. };
        while let Some(k) = st.pop() {
            let m = &sc.tree.nodes[k as usize];
            if (m.p - q.x).len() - m.wide > 2. * side { continue }
            if !m.kids.is_empty() { t.reads += 1; st.extend(m.kids.iter()); continue }
            for l in &sc.tree.list[m.from as usize..m.to as usize] {
                let (d, dist, w) = along(l, q);
                let f = 1. - far_share(dist, side);
                if f <= 0. { continue }
                t.sums += 1;
                let ph = match q.n { Some(n) => d.dot(n).max(0.) * 0.31830989, None => hg(sc.g, d.dot(q.d)) };
                if ph <= 0. { continue }
                if !sc.sdf.is_empty() { t.rays += 1; t.reads += 8; if sc.hit(q.x, d, dist).is_some() { continue } }
                s += l.i * (-(sc.k * (rho * dist))).exp() * (l.on * f * w * ph);
            }
        }
        s
    }
}

pub const VIEW: (usize, usize, usize) = (48, 32, 256);
pub fn views(sc: &Scene, ls: &[Light], cnt: &Count) -> Vec<Beam> { ls.iter().map(|l| Beam::View(View::new(sc, l, VIEW.0, VIEW.1, VIEW.2, cnt))).collect() }
fn finish(st: Store, ls: Vec<Light>, beams: Vec<Beam>, f: Fields, nc: usize, split: bool, size: usize, cnt: &Count) -> Kept {
    Kept { st, ls, beams, f, nc, split, seen: vec![], late: vec![], size, spent: cnt.get() }
}

/// (a) What `volumes.md` plans: a beam share in cells for each strong light, four numbers a cell for the rest, swept;
/// for a galaxy the table of today.
pub fn plan(sc: &Scene, bytes: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    if !sc.discs.is_empty() {
        let st = Store::rings(sc, [64, 64, 12]);
        let o = Opts { rays: 192, nc: 9, rounds: 3, split: false, open: 0.3 };
        let env = env(sc, &st, &o, &cnt);
        let (_, w) = weak(sc, &st, &o, &cnt);
        let beams = ls.iter().map(|l| Beam::cells(sc, &st, l, &cnt)).collect::<Vec<_>>();
        let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
        let rep = repeated(sc, &st, &add(&env, &w), &pair, &o, &cnt);
        let size = st.pts.len() * (54 + 4 * ls.len());
        return finish(st, ls, beams, Fields { strong: vec![], weak: w, env, rep }, 9, false, size, &cnt);
    }
    let st = Store::even(sc, bytes / (24 + 4 * ls.len()), false);
    let beams: Vec<Beam> = ls.iter().map(|l| Beam::cells(sc, &st, l, &cnt)).collect();
    let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
    let f = sweep_all(sc, &st, &pair, 12, &cnt);
    let size = st.pts.len() * (24 + 4 * ls.len());
    finish(st, ls, beams, f, 4, false, size, &cnt)
}
/// (b) Hierarchical caching: all light, strong lights too, in nine harmonics in boxes that halve.
pub fn cache(sc: &Scene, bytes: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    let st = Store::boxes(sc, bytes / 54, false);
    let o = Opts { rays: 64, nc: 9, rounds: 8, split: false, open: 0.35 };
    let strong = strong_sh(sc, &st, &ls, 9, &cnt);
    let env = env(sc, &st, &o, &cnt);
    let (_, w) = weak(sc, &st, &o, &cnt);
    let rep = repeated(sc, &st, &add(&add(&strong, &env), &w), &[], &o, &cnt);
    let size = st.pts.len() * 54;
    let ls = if sc.c > 0. { ls } else { vec![] };
    finish(st, ls, vec![], Fields { strong, weak: w, env, rep }, 9, false, size, &cnt)
}
/// (c) Cascades in three dimensions, all light in them.
pub fn cascade(sc: &Scene, bytes: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    let st = Store::even(sc, bytes / 240, false);
    let (f, size) = cascades(sc, &st, 4, 8, &ls, &cnt);
    let ls = if sc.c > 0. { ls } else { vec![] };
    finish(st, ls, vec![], f, 9, false, size, &cnt)
}
/// (d) An even field of probes with the distance to what they see; strong lights through sun views.
pub fn probes(sc: &Scene, bytes: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    let beams = views(sc, &ls, &cnt);
    let v: usize = beams.iter().map(|b| b.bytes()).sum();
    let each = if sc.sdf.is_empty() { 24 } else { 24 + 256 };
    let st = Store::even(sc, bytes.saturating_sub(v).max(bytes / 4) / each, false);
    let o = Opts { rays: 128, nc: 4, rounds: 8, split: false, open: 0.35 };
    let env = env(sc, &st, &o, &cnt);
    let (_, w) = weak(sc, &st, &o, &cnt);
    let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
    let rep = repeated(sc, &st, &add(&env, &w), &pair, &o, &cnt);
    let mut seen = vec![];
    if !sc.sdf.is_empty() {
        seen = vec![[0f32; 2]; st.pts.len() * 64];
        par(&mut seen, 64, |s, out| { let x = st.pts[s / 64]; let far = 1.5 * st.side[s / 64] * 1.8; for (i, e) in out.iter_mut().enumerate() { for j in 0..4 {
            let d = unoct(((i % 8) as f32 + 0.25 + 0.5 * (j & 1) as f32) / 4. - 1., ((i / 8) as f32 + 0.25 + 0.5 * (j >> 1) as f32) / 4. - 1.);
            let q = sc.hit(x, d, far).unwrap_or(far).min(far); e[0] += q / 4.; e[1] += q * q / 4. } } });
    }
    let size = st.pts.len() * each + v;
    let mut k = finish(st, ls, beams, Fields { strong: vec![], weak: w, env, rep }, 4, false, size, &cnt);
    k.seen = seen;
    k
}
/// Parameters of the choice; the trials of section 5 change one at a time.
#[derive(Clone, Copy, Debug)]
pub struct Choice { pub bytes: usize, pub nc: usize, pub rays: usize, pub rounds: usize, pub open: f32, pub split: bool, pub guard: bool }
impl Choice { pub fn at(bytes: usize) -> Choice { Choice { bytes, nc: 4, rays: 64, rounds: 8, open: 0.35, split: true, guard: true } } }
/// (f) The mixture: a view from each strong light, near lamps one by one, a fixed cut and rays for the rest,
/// kept in boxes that halve, in each thing's own frame.
pub fn mixture(sc: &Scene, c: &Choice) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    let beams = views(sc, &ls, &cnt);
    let v: usize = beams.iter().map(|b| b.bytes()).sum();
    let each = c.nc * 6;
    let st = Store::boxes(sc, c.bytes.saturating_sub(v).max(c.bytes / 4) / each, c.guard);
    let o = Opts { rays: c.rays, nc: c.nc, rounds: c.rounds, split: c.split, open: c.open };
    let env = env(sc, &st, &o, &cnt);
    let (all, far) = weak(sc, &st, &o, &cnt);
    let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
    let rep = repeated(sc, &st, &add(&env, &all), &pair, &o, &cnt);
    let late = if sc.c > 0. && !ls.is_empty() { delays(sc, &st, &rep, &pair, &o, &cnt) } else { vec![] };
    let size = st.pts.len() * (each + if late.is_empty() { 0 } else { 4 }) + v;
    let mut k = finish(st, ls, beams, Fields { strong: vec![], weak: if c.split { far } else { all }, env, rep }, c.nc, c.split, size, &cnt);
    k.late = late;
    k
}
/// The delay of repeated light from two more solves with a small loss per length: what is lost tells how far it went.
fn delays(sc: &Scene, st: &Store, rep: &[Sh], ls: &[(Light, &Beam)], o: &Opts, cnt: &Count) -> Vec<[f32; 2]> {
    let e = 0.25 / sc.size.len();
    let mut s2 = Scene::share(sc);
    let zero = vec![SH0; st.pts.len()];
    let mut run = |s: f32| { s2.slow = s; let r = repeated(&s2, st, &zero, ls, o, cnt); r };
    let (a, b) = (run(e), run(2. * e));
    (0..rep.len()).map(|i| {
        let l = |f: &[Sh]| (f[i][0].sum().max(1e-30)).ln();
        let (p, q, r) = (l(rep), l(&a), l(&b));
        // ln of the mean of exp(-s L) is -s mean + s^2 var / 2.
        let (x, y) = (q - p, r - p);
        let var = ((y - 2. * x) / (e * e)).max(0.);
        let mean = -(x / e) + 0.5 * e * var;
        [mean.max(0.) / sc.c, var / (sc.c * sc.c)]
    }).collect()
}

/// (e) Sampling: each pixel follows `n` short paths that pick lamps by their pull, then a filter led by what is seen.
pub fn sampler(sc: &Scene, w: usize, h: usize, n: usize, seed: usize) -> (Vec<Parts>, Tally) {
    use std::sync::atomic::Ordering::Relaxed;
    crate::truth::MOST.store(3, Relaxed);
    crate::truth::SEED.store(seed as u64 + 1000, Relaxed);
    let [a, b] = crate::truth::trace(sc, w, h, n);
    crate::truth::MOST.store(20000, Relaxed);
    crate::truth::SEED.store(0, Relaxed);
    let mut v: Vec<Parts> = a.iter().zip(&b).map(|(p, q)| std::array::from_fn(|i| (p[i] + q[i]) * 0.5)).collect();
    // Guides: distance, normal, reflectance, matter in the way.
    let mut g = vec![(0f32, V::O, V::O, 0f32); w * h];
    par(&mut g, w, |s, row| for (i, e) in row.iter_mut().enumerate() {
        let (o, d) = sc.ray(((s + i) % w) as f32 + 0.5, ((s + i) / w) as f32 + 0.5, w as f32, h as f32);
        let q = &segments(sc, o, d)[0];
        *e = (q.t, q.end.map_or(V::O, |e| e.0), q.end.map_or(V::I, |e| e.1.alb), sc.column(o, d, 0., q.t) * sc.k.1);
    });
    for it in 0..5 {
        let st = 1i32 << it;
        let old = v.clone();
        par(&mut v, w, |s, row| for (i, e) in row.iter_mut().enumerate() {
            let (x, y) = (((s + i) % w) as i32, ((s + i) / w) as i32);
            let me = g[s + i];
            let lum = |p: &Parts| (p[0] + p[1] + p[2] + p[3]).sum();
            let l0 = lum(&old[s + i]);
            let (mut sum, mut ws) = ([V::O; 4], 0f32);
            for dy in -2..=2i32 { for dx in -2..=2i32 {
                let (a, b) = (x + dx * st, y + dy * st);
                if a < 0 || b < 0 || a >= w as i32 || b >= h as i32 { continue }
                let j = a as usize + w * b as usize;
                let q = g[j];
                let k = [0.375f32, 0.25, 0.0625][dx.unsigned_abs() as usize] * [0.375f32, 0.25, 0.0625][dy.unsigned_abs() as usize];
                let l = lum(&old[j]);
                let wt = k * (-((q.0 - me.0).abs() / (0.03 * me.0 * st as f32 + 1e-6))).exp() * (q.1.dot(me.1).max(0.) + (me.1.len() < 0.5) as i32 as f32).min(1.).powi(16)
                    * (-(q.3 - me.3).abs() / (0.15 * (0.2 + me.3))).exp() * (-(q.2 - me.2).len() * 10.).exp() * (-(l - l0).abs() / (1.5 * (l0 + l) / (1. + it as f32) + 1e-9)).exp();
                for c in 0..4 { sum[c] += old[j][c] * wt }
                ws += wt;
            } }
            for c in 0..4 { e[c] = sum[c] / ws.max(1e-9) }
        });
    }
    (v, Tally { reads: 0, sums: 0, rays: w * h * n * 9 })
}
