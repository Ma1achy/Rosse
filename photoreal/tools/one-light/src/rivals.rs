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
    /// The choice: repeated light of each group of strong lights by itself, for white light of strength 1.
    pub own: Vec<Own>, pub cuts: Cuts, pub opt: Option<Choice>,
}
pub struct Own { pub first: usize, pub made: Vec<Light>, pub rep: Vec<Sh> }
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
            let short = if q.n.is_none() && !sc.discs.is_empty() { self.opt.map_or(0, |o| o.short) } else { 0 };
            let (mut own, mut go) = (0., 0.);
            for s in 0..short { let h = (sc.h.0.min(sc.h.1).min(sc.h.2) * (1 << (s / 2)) as f32).min(0.9 * (dist - go)).max(0.); own += h * sc.density(q.x + d * (go + 0.5 * h)); go += h; t.reads += 1 }
            let off = q.n.map_or(V::O, |n| n * b.grain(q.x));
            let (a, see) = b.read(sc, &self.st, q.x + d * go + off, t);
            let a = a + own;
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
                    // Nothing comes before the straight way: a gamma law from there with this mean and spread, over the pulse.
                    let d0 = dist / sc.c;
                    let a = (m - d0).max(0.05 * width);
                    let v = v.max(0.02 * a * a);
                    let (shape, scale) = ((a * a / v).max(1.), if a * a / v < 1. { a } else { v / a });
                    let mut s = 0.;
                    for i in 0..5 { let x = at - q.ago - d0 + (i as f32 - 2.) * 0.32 * width; if x > 0. { s += [0.09, 0.24, 0.34, 0.24, 0.09][i] * ((shape - 1.) * (x / scale).ln() - x / scale - ln_gamma(shape)).exp() / scale } }
                    flash = l.on * width * s;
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
        if self.cuts.most > 0 && !n.is_empty() {
            let (b, most) = (n[0].0 as usize / 125, self.cuts.most);
            t.reads += (self.cuts.node[b].len()).div_ceil(4);
            for (j, &k) in self.cuts.node[b].iter().enumerate() {
                let m = &sc.tree.nodes[k as usize];
                let l = Light::new(0, m.p, m.wide.max(1e-3), m.i, false);
                let (d, dist, w) = along(&l, q);
                let ph = match q.n { Some(n) => d.dot(n).max(0.) * 0.31830989, None => hg(g, d.dot(q.d)) };
                t.sums += 1;
                if ph <= 0. { continue }
                let mut see: f32 = n.iter().map(|&(i, w)| w * self.cuts.through[i as usize * most + j]).sum();
                // A single lamp nearer than two cells: its own short ray, faded in by distance.
                if self.split && m.kids.is_empty() && !sc.sdf.is_empty() { let side = self.st.side[n[0].0 as usize]; let f = 1. - far_share(dist, side); if f > 0. { t.rays += 1; t.reads += 8; let clear = if sc.hit(q.x, d, dist).is_some() { 0. } else { 1. }; see = see * (1. - f) + clear * f } }
                p[1] += m.i * bands(sc, see) * (w * ph);
            }
        }
        p[2] = turn(&mix(&self.f.env, &near, self.nc));
        if !self.f.rep.is_empty() { p[3] += turn(&mix(&self.f.rep, &near, self.nc)) * flash }
        for o in &self.own { let l = &self.ls[o.first]; let w = l.i * if sc.c > 0. { flash } else { l.on }; if w.max() > 0. { p[3] += turn(&mix(&o.rep, &near, self.nc)) * w } }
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

/// Ways, slices, and ways for hard things of a sun view: a far light's slices are even, so it takes fewer and more ways.
pub const VIEW: (usize, usize, usize) = (48, 32, 256);
pub const FAR_VIEW: (usize, usize) = (76, 12);
pub fn views(sc: &Scene, ls: &[Light], cnt: &Count) -> Vec<Beam> { ls.iter().map(|l| Beam::View({ let (a, b) = if l.far { FAR_VIEW } else { (VIEW.0, VIEW.1) }; View::new(sc, l, a, b, VIEW.2, cnt) })).collect() }
fn finish(st: Store, ls: Vec<Light>, beams: Vec<Beam>, f: Fields, nc: usize, split: bool, size: usize, cnt: &Count) -> Kept {
    Kept { st, ls, beams, f, nc, split, seen: vec![], late: vec![], size, spent: cnt.get(), own: vec![], cuts: Cuts::default(), opt: None }
}

/// (a) What `volumes.md` plans: a beam share in cells for each strong light, four numbers a cell for the rest, swept;
/// for a galaxy the table of today.
pub fn plan(sc: &Scene, bytes: usize, nc: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    if !sc.discs.is_empty() && !sc.rest {
        let st = Store::rings(sc, [64, 64, 12]);
        let o = Opts { rays: 192, nc: 9, rounds: 3, split: false, open: 0.3, wide: 1., first: 0 };
        let env = env(sc, &st, &o, &cnt);
        let (_, w) = weak(sc, &st, &o, &cnt);
        let beams = ls.iter().map(|l| Beam::cells(sc, &st, l, &cnt)).collect::<Vec<_>>();
        let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
        let rep = repeated(sc, &st, &add(&env, &w), &pair, &o, &cnt);
        let size = st.pts.len() * (54 + 4 * ls.len());
        return finish(st, ls, beams, Fields { strong: vec![], weak: w, env, rep }, 9, false, size, &cnt);
    }
    let st = Store::even(sc, bytes / (6 * nc + 4 * ls.len()), false);
    let beams: Vec<Beam> = ls.iter().map(|l| Beam::cells(sc, &st, l, &cnt)).collect();
    let pair: Vec<(Light, &Beam)> = ls.iter().copied().zip(&beams).collect();
    let f = sweep_all(sc, &st, &pair, 12, nc, &cnt);
    let size = st.pts.len() * (6 * nc + 4 * ls.len());
    finish(st, ls, beams, f, nc, false, size, &cnt)
}
/// (b) Hierarchical caching: all light, strong lights too, in nine harmonics in boxes that halve.
pub fn cache(sc: &Scene, bytes: usize) -> Kept {
    let (cnt, ls) = (Count::default(), sc.strong());
    let st = Store::boxes(sc, bytes / 54, false);
    let o = Opts { rays: 32, nc: 9, rounds: 6, split: false, open: 0.35, wide: 0.25, first: 96 };
    let strong = strong_sh(sc, &st, &ls, 9, &cnt);
    let env = env(sc, &st, &Opts { rays: 128, ..o }, &cnt);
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
    let o = Opts { rays: 96, nc: 4, rounds: 6, split: false, open: 0.35, wide: 0.25, first: 96 };
    let env = env(sc, &st, &Opts { rays: 128, ..o }, &cnt);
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
pub struct Choice { pub bytes: usize, pub nc: usize, pub rays: usize, pub rounds: usize, pub open: f32, pub split: bool, pub guard: bool, /// Even blocks instead of boxes that halve.
    pub even: bool,
    /// Rays for sky, glowing matter and glowing ground: cast once, not every round.
    pub sky: usize,
    /// Groups of weak lamps in a box's cut; 0: keep them in the harmonics instead.
    pub cut: usize,
    /// Fine steps from a place toward each strong light before its view takes over; only in flat things, where they pay.
    pub short: usize, pub wide: f32, pub first: usize }
impl Choice {
    pub fn at(bytes: usize) -> Choice { Choice { bytes, nc: 9, rays: 32, rounds: 6, open: 0.35, split: true, guard: false, even: false, sky: 128, cut: 32, short: 4, wide: 0.25, first: 96 } }
    fn opts(&self) -> Opts { Opts { rays: self.rays, nc: self.nc, rounds: self.rounds, split: self.split, open: self.open, wide: self.wide, first: self.first } }
}
fn groups(ls: &[Light]) -> Vec<Vec<usize>> { let mut g: Vec<Vec<usize>> = vec![]; for i in 0..ls.len() { match g.iter_mut().find(|v| ls[v[0]].grp == ls[i].grp) { Some(v) => v.push(i), None => g.push(vec![i]) } } g }
/// (f) The mixture: a view from each strong light, near lamps one by one, a fixed cut and rays for the rest,
/// kept in boxes that halve, in each thing's own frame; repeated light apart for each strong light.
pub fn mixture(sc: &Scene, c: &Choice) -> Kept {
    let ls: Vec<Light> = sc.lights.iter().filter(|l| l.strong).copied().collect();
    // A galaxy's soft light has no hard edge to follow: four numbers and more places serve it better (section 5).
    let c = &Choice { nc: if sc.discs.is_empty() || sc.rest { c.nc } else { 4 }, ..*c };
    let gs = groups(&ls);
    let hard = if sc.sdf.is_empty() { 0 } else { VIEW.2 * VIEW.2 };
    let v = 2 * ls.len() * (VIEW.0 * VIEW.0 * VIEW.1 + hard);
    let lamps = if c.even || sc.tree.nodes.is_empty() { 0 } else { c.cut };
    let each = c.nc * 6 * (1 + gs.len()) + lamps + if sc.c > 0. { 4 } else { 0 };
    let count = c.bytes.saturating_sub(v).max(c.bytes / 4) / each;
    let st = if c.even { Store::even(sc, count, c.guard) } else { Store::boxes(sc, count, c.guard) };
    let size = st.pts.len() * each + v;
    let cnt = Count::default();
    let mut k = finish(st, vec![], vec![], Fields::default(), c.nc, c.split, size, &cnt);
    k.opt = Some(*c);
    k.refresh(sc, true, true);
    k
}
impl Kept {
    /// Bring the store to the scene as it is now, doing only what its changes ask for. The answer is the one a fresh
    /// store gives. `weak`: a lamp of the group changed. `still`: sky, glow or matter changed. Returns the work.
    pub fn refresh(&mut self, sc: &Scene, weak_changed: bool, still: bool) -> Tally {
        let cnt = Count::default();
        let o = self.opt.unwrap().opts();
        let now: Vec<Light> = sc.lights.iter().filter(|l| l.strong).copied().collect();
        // Views: by place and size alone.
        let mut old: Vec<(Light, Option<Beam>)> = std::mem::take(&mut self.ls).into_iter().zip(std::mem::take(&mut self.beams).into_iter().map(Some)).collect();
        for l in &now {
            let same = if still { None } else { old.iter_mut().find(|(m, b)| b.is_some() && m.id == l.id && m.p == l.p && m.r == l.r) };
            self.beams.push(match same { Some((_, b)) => b.take().unwrap(), None => views(sc, &[*l], &cnt).pop().unwrap() });
        }
        self.ls = now;
        if still { self.f.env = env(sc, &self.st, &Opts { rays: self.opt.unwrap().sky, ..o }, &cnt) }
        if still || weak_changed {
            let most = self.opt.unwrap().cut;
            let all = if most > 0 && !self.opt.unwrap().even && !sc.tree.nodes.is_empty() { let (c, all) = cuts(sc, &self.st, most, o.nc, &cnt); self.cuts = c; self.f.weak = vec![]; all }
                else { let (all, far) = weak(sc, &self.st, &o, &cnt); self.f.weak = if o.split { far } else { all.clone() }; all };
            let kept = add(&self.f.env, &all);
            self.f.rep = if kept.iter().all(|s| s[0].sum() == 0.) { vec![] } else { repeated(sc, &self.st, &kept, &[], &o, &cnt) };
        }
        // Each strong group's repeated light, for white light: kept while its lights only change by one factor a band.
        let mut had = std::mem::take(&mut self.own);
        for g in groups(&self.ls) {
            let f = self.ls[g[0]];
            let made: Vec<Light> = g.iter().map(|&i| { let l = self.ls[i]; let q = if f.on > 0. { l.on / f.on } else { 1. }; let r = |a: f32, b: f32| if b > 0. { a / b } else { 0. };
                Light { i: if g.len() == 1 { V::I } else { V(r(l.i.0, f.i.0), r(l.i.1, f.i.1), r(l.i.2, f.i.2)) * q }, on: 1., curve: Curve::Steady, ..l } }).collect();
            let like = |a: &Light, b: &Light| a.id == b.id && a.p == b.p && a.r == b.r && (a.i - b.i).map(f32::abs).max() < 1e-4;
            if !still { if let Some(k) = had.iter().position(|h| h.made.len() == made.len() && (f.on <= 0. || h.made.iter().zip(&made).all(|(a, b)| like(a, b)))) { let mut h = had.swap_remove(k); h.first = g[0]; self.own.push(h); continue } }
            let pair: Vec<(Light, &Beam)> = made.iter().copied().zip(g.iter().map(|&i| &self.beams[i])).collect();
            let rep = repeated(sc, &self.st, &vec![SH0; self.st.pts.len()], &pair, &o, &cnt);
            if sc.c > 0. { self.late = delays(sc, &self.st, &rep, &pair, &o, &cnt) }
            self.own.push(Own { first: g[0], made, rep });
        }
        // Once a frame the answers are added up by their weights into the one store that is read: counted here.
        cnt.add(Tally { reads: self.st.pts.len() * self.own.len() * (self.nc * 3).div_ceil(4), sums: 0, rays: 0 });
        self.spent = cnt.get();
        self.spent
    }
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

/// ln of the gamma function above 1 (Stirling after shifting up by 5).
pub fn ln_gamma(x: f32) -> f32 { let mut p = 0.; let mut y = x; while y < 6. { p += y.ln(); y += 1. } (y - 0.5) * y.ln() - y + 0.918938533 + 1. / (12. * y) - p }
