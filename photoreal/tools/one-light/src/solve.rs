//! Filling a store. Three carriers for the soft light: rays gathered at each point, planes of cells swept along
//! 24 directions, cascades. All work in eased matter (scene.rs `eased`) and end each solve the same way: the
//! turned light is a fixed point, found by a few rounds with Anderson's mixing, no chance and no memory.
use crate::{base::*, beam::*, scene::*, store::*};

#[derive(Default)]
pub struct Fields { pub strong: Vec<Sh>, pub weak: Vec<Sh>, pub env: Vec<Sh>, pub rep: Vec<Sh> }
#[derive(Clone, Copy)]
pub struct Opts { pub rays: usize, pub nc: usize, pub rounds: usize, /// Lamps nearer than two cells are left to the reader.
    pub split: bool, pub open: f32, /// How fast steps grow with distance, over the width between rays.
    pub wide: f32, /// Rays for the first gathering.
    pub first: usize }

/// Share of a lamp at distance `d` that belongs to the store, not the reader.
#[inline] pub fn far_share(d: f32, side: f32) -> f32 { smooth(side, 2. * side, d) }
fn is_used(sc: &Scene, st: &Store, i: usize) -> bool {
    if !st.ok[i] { return false }
    let s = st.side[i];
    if sc.dist(st.pts[i]) < 2.5 * s { return true }
    if sc.glow.is_none() && sc.rho.iter().step_by(4097).all(|&r| r > 0.) { return true }
    let l = (s / sc.h.0.min(sc.h.1).min(sc.h.2)).max(1.).log2().ceil() as usize + 1;
    let m = &sc.mips[l.min(sc.mips.len() - 1)];
    let q = st.pts[i] - sc.lo;
    let c = |a: usize| ((q.at(a) / m.h.at(a)) as i32).clamp(0, m.n[a] as i32 - 1);
    let (x, y, z) = (c(0), c(1), c(2));
    for d in 0..27 {
        let (a, b, e) = (x + d % 3 - 1, y + d / 3 % 3 - 1, z + d / 9 - 1);
        if a < 0 || b < 0 || e < 0 || a >= m.n[0] as i32 || b >= m.n[1] as i32 || e >= m.n[2] as i32 { continue }
        if m.rho[a as usize + m.n[0] * (b as usize + m.n[1] * e as usize)] > 0. { return true }
    }
    false
}

/// Weak lights by the fixed cut, each group behind one shadow ray. Returns (all, the reader's near share left out).
pub fn weak(sc: &Scene, st: &Store, o: &Opts, cnt: &Count) -> (Vec<Sh>, Vec<Sh>) {
    let mut v = vec![[SH0; 2]; st.pts.len()];
    if sc.tree.nodes.is_empty() { return (vec![SH0; v.len()], vec![SH0; v.len()]) }
    par(&mut v, 64, |s, out| {
        let mut t = Tally::default();
        for (j, e) in out.iter_mut().enumerate() {
            if !is_used(sc, st, s + j) { continue }
            let x = st.pts[s + j];
            let side = st.side[s + j];
            sc.tree.cut(x, o.open, &mut |m: &Node| {
                let q = m.p - x;
                let d = q.len().max(1e-6);
                let l = q / d;
                t.sums += 1; t.rays += 1;
                if !sc.sdf.is_empty() { t.reads += 12; if sc.hit(x, l, d).is_some() { return } }
                let mut a = 0.;
                sc.coarse(x, l, d, 1, 0.2, &mut t, |a0, a1, r, _, _| { a += r * (a1 - a0); true });
                let c = m.i * (-(sc.k * a)).exp() / (d * d).max(0.25 * side * side);
                sh_add(&mut e[0], l, c, o.nc);
                let f = if o.split { far_share(d, side) } else { 1. };
                if f > 0. { sh_add(&mut e[1], l, m.i * (-(sc.k * a)).exp() * (f / (d * d)), o.nc) }
            });
        }
        cnt.add(t);
    });
    (v.iter().map(|e| e[0]).collect(), v.iter().map(|e| e[1]).collect())
}
/// For each box one fixed cut of at most `most` groups, the same for all its points, and at each point how much of
/// each group gets through (its middle band). Read back, the groups are summed whole with their true direction.
#[derive(Default)]
pub struct Cuts { pub most: usize, pub node: Vec<Vec<u32>>, pub through: Vec<f32> }
pub fn cuts(sc: &Scene, st: &Store, most: usize, nc: usize, cnt: &Count) -> (Cuts, Vec<Sh>) {
    let nb = st.pts.len() / 125;
    let tr = &sc.tree;
    let mut node = vec![vec![]; nb];
    par(&mut node, 16, |s, out| {
        let mut t = Tally::default();
        for (j, e) in out.iter_mut().enumerate() {
            let p = &st.pts[(s + j) * 125..(s + j) * 125 + 125];
            let c = p[62];
            let r = (p[124] - c).len();
            // Open the group that could be most wrong until the list is full. Ties fall to the lower number.
            let pull = |k: u32| { let m = &tr.nodes[k as usize]; let d = ((m.p - c).len() - r).max(0.35 * r); let q = m.i.sum() / (d * d); (q, if m.kids.is_empty() { 0. } else { q * (m.wide / d).min(1.) }) };
            let mut l: Vec<(f32, u32)> = vec![(pull(0).1, 0)];
            loop {
                let Some(b) = (0..l.len()).filter(|&i| l[i].0 > 0. && l.len() - 1 + tr.nodes[l[i].1 as usize].kids.len() <= most).max_by(|&a, &b| l[a].0.total_cmp(&l[b].0).then(l[b].1.cmp(&l[a].1))) else { break };
                let k = l.swap_remove(b).1;
                for &c in &tr.nodes[k as usize].kids { l.push((pull(c).1, c)); t.sums += 1 }
            }
            let mut l: Vec<u32> = l.into_iter().map(|x| x.1).collect();
            l.sort();
            *e = l;
        }
        cnt.add(t);
    });
    let mut v = vec![(SH0, 0f32); 0];
    v.resize(st.pts.len(), (SH0, 0.));
    let mut through = vec![0f32; st.pts.len() * most];
    par(&mut through, 125 * most, |s, out| {
        let b = s / (125 * most);
        let mut t = Tally::default();
        for i in 0..125 {
            let x = st.pts[b * 125 + i];
            if !is_used(sc, st, b * 125 + i) { continue }
            for (q, &k) in node[b].iter().enumerate() {
                let m = &tr.nodes[k as usize];
                let g = m.p - x;
                let d = g.len().max(1e-6);
                t.rays += 1;
                if !sc.sdf.is_empty() { t.reads += 12; if sc.hit(x, g / d, d).is_some() { continue } }
                let mut a = 0.;
                sc.coarse(x, g / d, d, 1, 0.2, &mut t, |a0, a1, r, _, _| { a += r * (a1 - a0); true });
                out[i * most + q] = (-(sc.k.1 * a)).exp();
            }
        }
        cnt.add(t);
    });
    let mut all = vec![SH0; st.pts.len()];
    par(&mut all, 125, |s, out| for (i, e) in out.iter_mut().enumerate() { for (q, &k) in node[s / 125].iter().enumerate() {
        let w = through[(s + i) * most + q];
        if w <= 0. { continue }
        let m = &tr.nodes[k as usize];
        let g = m.p - st.pts[s + i];
        let d2 = g.dot(g).max(1e-9);
        sh_add(e, g / d2.sqrt(), m.i * bands(sc, w) * (1. / d2.max(m.wide * m.wide).max(0.25 * st.side[s + i] * st.side[s + i])), nc)
    } });
    (Cuts { most, node, through }, all)
}
/// What gets through in every band, from the middle one.
pub fn bands(sc: &Scene, w: f32) -> C { if sc.k.1 <= 0. { return V::I * w } let q = |k: f32| w.powf(k / sc.k.1); V(q(sc.k.0), w, q(sc.k.2)) }
/// Strong lights put into the harmonics too (the caching rival's own way).
pub fn strong_sh(sc: &Scene, st: &Store, ls: &[Light], nc: usize, cnt: &Count) -> Vec<Sh> {
    let (k, _, _) = sc.eased();
    let mut v = vec![SH0; st.pts.len()];
    par(&mut v, 64, |s, out| {
        let mut t = Tally::default();
        for (j, e) in out.iter_mut().enumerate() {
            if !is_used(sc, st, s + j) { continue }
            let x = st.pts[s + j];
            for l in ls {
                let (d, dist, w) = l.to(x);
                t.rays += 1;
                if !sc.sdf.is_empty() { t.reads += 24; if sc.hit(x, d, dist).is_some() { continue } }
                let mut a = 0.;
                sc.coarse(x, d, dist, 0, 0.02, &mut t, |a0, a1, r, _, _| { a += r * (a1 - a0); true });
                sh_add(e, d, l.i * (-(k * a)).exp() * (w * l.on), nc);
            }
        }
        cnt.add(t);
    });
    v
}
/// Light of sky, glowing matter and glowing ground by rays.
pub fn env(sc: &Scene, st: &Store, o: &Opts, cnt: &Count) -> Vec<Sh> {
    let (k, _, _) = sc.eased();
    let dirs = sphere(o.rays);
    let om = 12.566371 / o.rays as f32;
    let col = sc.glow.as_ref().map(|g| g.1).unwrap_or([V::O; 2]);
    let mut v = vec![SH0; st.pts.len()];
    par(&mut v, 64, |s, out| {
        let mut t = Tally::default();
        for (j, e) in out.iter_mut().enumerate() {
            if !is_used(sc, st, s + j) { continue }
            let x = st.pts[s + j];
            for &d in &dirs {
                let th = sc.hit(x, d, 1e9);
                t.reads += if sc.sdf.is_empty() { 0 } else { 12 };
                t.rays += 1;
                let (mut a, mut c) = (0., V::O);
                sc.coarse(x, d, th.unwrap_or(1e9), 0, o.wide * om.sqrt(), &mut t, |t0, t1, r, m, i| {
                    let da = r * (t1 - t0);
                    if !m.glow.is_empty() { let g = m.glow[i]; if g[0] + g[1] > 0. { c += (col[0] * g[0] + col[1] * g[1]) * (-(k * (a + 0.5 * da))).exp() * (t1 - t0) } }
                    a += da;
                    true
                });
                let tr = (-(k * a)).exp();
                match th { Some(q) => { let y = x + d * q; c += tr * (sc.mat)(y, sc.normal(y)).glow } None => c += tr * (sc.sky)(d) }
                sh_add(e, d, c * om, o.nc);
            }
        }
        cnt.add(t);
    });
    v
}

/// Light a strong light sends to a place in eased matter, per steradian it comes from: (direction, light).
#[inline] pub fn arrive(sc: &Scene, st: &Store, l: &Light, b: &Beam, x: V, k: C, t: &mut Tally) -> (V, C) {
    let (d, dist, w) = l.to(x);
    let (a, see) = b.read(sc, st, x, t);
    t.sums += 1;
    let w = if sc.slow > 0. && !l.far { w * (-sc.slow * dist).exp() } else { w };
    (d, l.i * (-(k * a)).exp() * (w * see * l.on))
}
/// What a ray from `x` along `d` picks up of light turned in matter and thrown back by hard things.
/// `kept` is the light arriving everywhere; strong lights come through their beams.
fn pick_up(sc: &Scene, st: &Store, x: V, d: V, spread: f32, spread_true: f32, kept: Option<&[Sh]>, ls: &[(Light, &Beam)], nc: usize, t: &mut Tally) -> C {
    let (k, alb, chi) = sc.eased();
    let th = sc.hit(x, d, 1e9);
    t.reads += if sc.sdf.is_empty() { 0 } else { 12 };
    t.rays += 1;
    let (mut a, mut c) = (0., V::O);
    let mut tt = Tally::default();
    sc.coarse(x, d, th.unwrap_or(1e9), 1, spread, t, |t0, t1, r, _, _| {
        if r <= 0. { return true }
        let da = r * (t1 - t0);
        let y = x + d * (0.5 * (t0 + t1));
        let w = (-(k * a)).exp() * alb * (k * da).map(|q| 1. - (-q).exp()) * (-sc.slow * 0.5 * (t0 + t1)).exp();
        let mut s = V::O;
        if let Some(f) = kept { let n = st.near_for(sc, y, false, &mut tt); tt.reads += 3; s += sh_eval(&mix(f, &n, 4), d, chi, 4) } // eased matter has no second moment
        for (l, b) in ls { let (ld, li) = arrive(sc, st, l, b, y, k, &mut tt); s += li * (0.07957747 * (1. + 3. * chi[1] * ld.dot(d)).max(0.)) }
        c += w * s;
        a += da;
        (k * a).0 < 9.
    });
    if let Some(q) = th {
        let y = x + d * q;
        let n = sc.normal(y);
        let m = (sc.mat)(y, n);
        let y = y + n * sc.hs.0.min(sc.hs.2) * 0.3;
        let mut s = V::O;
        if let Some(f) = kept { let e = st.near(sc, y, &mut tt); tt.reads += (nc * 3).div_ceil(4); s += sh_eval(&mix(f, &e, nc), n, COS, nc) }
        // A spot by a near lamp is seen as the mean over what this ray stands for, not as its peak.
        let foot = (0.25 * spread_true * q).powi(2);
        for (l, b) in ls { let (ld, li) = arrive(sc, st, l, b, y, k, &mut tt); let near = if l.far { 1. } else { let d2 = (l.p - y).dot(l.p - y); d2 / (d2 + foot) }; s += li * (ld.dot(n).max(0.) * 0.31830989 * near) }
        c += (-(k * a)).exp() * m.alb * s * (-sc.slow * q).exp();
    }
    t.reads += tt.reads; t.sums += tt.sums;
    c
}
pub fn gather(sc: &Scene, st: &Store, kept: Option<&[Sh]>, ls: &[(Light, &Beam)], o: &Opts, cnt: &Count) -> Vec<Sh> {
    let dirs = sphere(o.rays);
    let om = 12.566371 / o.rays as f32;
    let mut v = vec![SH0; st.pts.len()];
    par(&mut v, 64, |s, out| {
        let mut t = Tally::default();
        for (j, e) in out.iter_mut().enumerate() {
            if !is_used(sc, st, s + j) { continue }
            for &d in &dirs { sh_add(e, d, pick_up(sc, st, st.pts[s + j], d, o.wide * om.sqrt(), om.sqrt(), kept, ls, o.nc, &mut t) * om, o.nc) }
        }
        cnt.add(t);
    });
    v
}

/// x = first + step(x), by Anderson's mixing over the last few rounds.
pub fn settle(first: Vec<Sh>, rounds: usize, nc: usize, step: impl Fn(&[Sh]) -> Vec<Sh>) -> Vec<Sh> {
    const M: usize = 4;
    let n = first.len();
    let mut x = first.clone();
    let mut old: Vec<(Vec<Sh>, Vec<Sh>)> = vec![];
    let dot = |a: &[Sh], b: &[Sh]| -> f64 { let mut s = 0f64; for i in 0..a.len() { for c in 0..nc { s += a[i][c].dot(b[i][c]) as f64 } } s };
    for _ in 0..rounds {
        let mut g = step(&x);
        for i in 0..n { for c in 0..nc { g[i][c] += first[i][c] } }
        let r: Vec<Sh> = (0..n).map(|i| { let mut s = SH0; for c in 0..nc { s[c] = g[i][c] - x[i][c] } s }).collect();
        if dot(&r, &r) < 1e-4 * dot(&g, &g) { return g }
        old.push((g, r));
        if old.len() > M { old.remove(0); }
        let m = old.len();
        // Weights that sum to one and make the mixed remainder least.
        let (last, d): (usize, usize) = (m - 1, m - 1);
        let mut a = vec![vec![0f64; d + 1]; d];
        let df = |i: usize| -> Vec<Sh> { (0..n).map(|q| { let mut s = SH0; for c in 0..nc { s[c] = old[i].1[q][c] - old[last].1[q][c] } s }).collect() };
        let ds: Vec<Vec<Sh>> = (0..d).map(df).collect();
        for i in 0..d { for j in 0..d { a[i][j] = dot(&ds[i], &ds[j]) } a[i][i] *= 1. + 1e-6; a[i][i] += 1e-30; a[i][d] = -dot(&ds[i], &old[last].1) }
        for i in 0..d { let p = a[i][i]; for j in i..=d { a[i][j] /= p } for r in 0..d { if r != i { let f = a[r][i]; for j in i..=d { a[r][j] -= f * a[i][j] } } } }
        let mut w: Vec<f32> = (0..d).map(|i| a[i][d] as f32).collect();
        if w.iter().any(|v| !v.is_finite() || v.abs() > 50.) { w = vec![0.; d] }
        w.push(1. - w.iter().sum::<f32>());
        x = (0..n).map(|i| { let mut s = SH0; for (j, o) in old.iter().enumerate() { for c in 0..nc { s[c] += o.0[i][c] * w[j] } } s }).collect();
    }
    x
}
pub fn add(a: &[Sh], b: &[Sh]) -> Vec<Sh> { a.iter().zip(b).map(|(p, q)| { let mut s = *p; for c in 0..9 { s[c] += q[c] } s }).collect() }
/// Everything turned twice or more, by gathered rays.
pub fn repeated(sc: &Scene, st: &Store, kept: &[Sh], ls: &[(Light, &Beam)], o: &Opts, cnt: &Count) -> Vec<Sh> {
    // Light turned for the first time can come from small bright spots: that gathering is done once and with more rays.
    let first = gather(sc, st, Some(kept), ls, &Opts { rays: o.first.max(o.rays), ..*o }, cnt);
    settle(first, o.rounds, o.nc, |x| gather(sc, st, Some(x), &[], o, cnt))
}

/// Planes of cells along 24 directions, four numbers a cell: the grid of `sky-light.md`, plain form.
pub struct Sweep { pub n: [usize; 3], h: V, dirs: Vec<(V, usize)>, rho: Vec<f32>, wall: Vec<Option<(V, Mat, u32)>>, glow: Vec<C>, lamps: Vec<C>, nc: usize }
impl Sweep {
    pub fn new(sc: &Scene, st: &Store, nc: usize) -> Sweep {
        let Kind::Even { n } = st.parts[0].1 else { panic!("even blocks only") };
        let h = V(sc.size.0 / n[0] as f32, sc.size.1 / n[1] as f32, sc.size.2 / n[2] as f32);
        let mut dirs = vec![];
        for a in 0..3 { for s in 0..8 { let g = |b: usize| if s >> b & 1 == 1 { 1. } else { -1. }; let mut d = V::O; for i in 0..3 { d.set(i, g(i) * if i == a { 0.908248 } else { 0.295876 }) } dirs.push((d.unit(), a)) } }
        let m = st.pts.len();
        let mut cell = vec![(0f32, None, V::O); m];
        par(&mut cell, 256, |s, out| for (j, e) in out.iter_mut().enumerate() {
            let x = st.pts[s + j];
            let mut hard = 0;
            for q in 0..64 {
                let y = x + V((q % 4) as f32 / 4. - 0.375, (q / 4 % 4) as f32 / 4. - 0.375, (q / 16) as f32 / 4. - 0.375) * h;
                e.0 += sc.density(y) / 64.; e.2 += sc.emission(y) / 64.;
                if sc.dist(y) < 0. { hard += 1 }
            }
            if hard > 31 {
                let nn = sc.normal(x);
                let y = x - nn * sc.dist(x);
                let m = (sc.mat)(y, nn);
                // The open cell it looks into.
                let q = (x + nn * (1.2 * h.max()) - sc.lo) * V(1. / h.0, 1. / h.1, 1. / h.2);
                let c = |a: usize| (q.at(a).max(0.) as usize).min(n[a] - 1);
                e.1 = Some((nn, m, (c(0) + n[0] * (c(1) + n[1] * c(2))) as u32));
            }
        });
        let mut lamps = vec![V::O; m];
        for l in &sc.tree.list { let q = (l.p - sc.lo) * V(1. / h.0, 1. / h.1, 1. / h.2); let c = |a: usize| (q.at(a).max(0.) as usize).min(n[a] - 1); lamps[c(0) + n[0] * (c(1) + n[1] * c(2))] += l.i * (l.on / (h.0 * h.1 * h.2)) }
        Sweep { n, h, dirs, rho: cell.iter().map(|c| c.0).collect(), wall: cell.iter().map(|c| c.1).collect(), glow: cell.iter().map(|c| c.2).collect(), lamps, nc }
    }
    /// One pass. `seed`: 0 lamps only, 1 sky and glow only, 2 light turned from `kept` and from `beam` (a cell's strong light, turned once).
    pub fn pass(&self, sc: &Scene, seed: usize, kept: &[Sh], beam: &(dyn Fn(usize, V) -> C + Sync), cnt: &Count) -> Vec<Sh> {
        let (n, (k, alb, chi)) = (self.n, sc.eased());
        let m = self.rho.len();
        let mut all: Vec<Vec<C>> = vec![vec![]; self.dirs.len()];
        par(&mut all, 1, |s, out| {
            let (w, a) = self.dirs[s]; // the way light goes
            let mut v = vec![V::O; m];
            let st = [1, n[0], n[0] * n[1]];
            let (b, c) = ((a + 1) % 3, (a + 2) % 3);
            let up = if w.at(a) > 0. { -1i32 } else { 1 };
            let ds = self.h.at(a) / w.at(a).abs();
            let ob = -w.at(b) * ds / self.h.at(b);
            let oc = -w.at(c) * ds / self.h.at(c);
            let sky = if seed == 1 { (sc.sky)(-w) } else { V::O };
            for i in 0..n[a] {
                let i = if up < 0 { i } else { n[a] - 1 - i };
                for y in 0..n[c] { for x in 0..n[b] {
                    let o = i * st[a] + x * st[b] + y * st[c];
                    if let Some((nn, mt, to)) = &self.wall[o] {
                        v[o] = if nn.dot(w) <= 0. { V::O } else if seed == 1 { mt.glow } else if seed == 2 { mt.alb * (sh_eval(&kept[*to as usize], *nn, COS, self.nc) + beam(o, V::O)) } else { V::O };
                        continue;
                    }
                    let j = i as i32 + up;
                    let (mut l, mut ru) = (V::O, 0.);
                    if j < 0 || j >= n[a] as i32 { l = sky; ru = self.rho[o] } else {
                        let (fb, fc) = (ob.abs().min(1.), oc.abs().min(1.));
                        for (db, dc, g) in [(0, 0, (1. - fb) * (1. - fc)), (1, 0, fb * (1. - fc)), (0, 1, (1. - fb) * fc), (1, 1, fb * fc)] {
                            let (p, q) = (x as i32 + if ob > 0. { db } else { -db }, y as i32 + if oc > 0. { dc } else { -dc });
                            if p < 0 || q < 0 || p >= n[b] as i32 || q >= n[c] as i32 { l += sky * g; ru += self.rho[o] * g; continue }
                            let e = j as usize * st[a] + p as usize * st[b] + q as usize * st[c];
                            l += v[e] * g; ru += self.rho[e] * g;
                        }
                    }
                    let da = 0.5 * (ru + self.rho[o]) * ds;
                    let tr = (-(k * da)).exp();
                    let mut src = V::O;
                    if seed == 2 { src = alb * (sh_eval(&kept[o], -w, chi, 4) + beam(o, -w)) * tr.map(|x| 1. - x) }
                    if seed == 1 { src = self.glow[o] * ds }
                    if seed == 0 { src = self.lamps[o] * ds }
                    v[o] = l * tr + src;
                } }
            }
            out[0] = v;
        });
        cnt.add(Tally { reads: m * 24 * 5, sums: 0, rays: 0 });
        let om = 12.566371 / self.dirs.len() as f32;
        let mut f = vec![SH0; m];
        par(&mut f, 512, |s, out| for (j, e) in out.iter_mut().enumerate() { for (d, v) in all.iter().enumerate() { sh_add(e, -self.dirs[d].0, v[s + j] * om, self.nc) } });
        f
    }
}
pub fn sweep_all(sc: &Scene, st: &Store, ls: &[(Light, &Beam)], rounds: usize, nc: usize, cnt: &Count) -> Fields {
    let sw = Sweep::new(sc, st, nc);
    let (k, _, chi) = sc.eased();
    let none = |_: usize, _: V| V::O;
    let weak = if sc.tree.list.is_empty() { vec![SH0; st.pts.len()] } else { sw.pass(sc, 0, &[], &none, cnt) };
    let env = sw.pass(sc, 1, &[], &none, cnt);
    // Strong light turned once, cell by cell: arriving light kept as a few directions.
    let got: Vec<Vec<(V, C)>> = { let mut g = vec![vec![]; st.pts.len()]; par(&mut g, 256, |s, out| { let mut t = Tally::default(); for (j, e) in out.iter_mut().enumerate() {
        let x = match &sw.wall[s + j] { Some((n, _, _)) => { let y = st.pts[s + j]; y - *n * (sc.dist(y) - sc.hs.0 * 0.5) } None => st.pts[s + j] };
        for (l, b) in ls { e.push(arrive(sc, st, l, b, x, k, &mut t)) }
    } cnt.add(t) }); g };
    let beam = |o: usize, d: V| -> C { let mut s = V::O; match &sw.wall[o] { Some((n, _, _)) => for (l, c) in &got[o] { s += *c * (l.dot(*n).max(0.) * 0.31830989) }, None => for (l, c) in &got[o] { s += *c * (0.07957747 * (1. + 3. * chi[1] * l.dot(d)).max(0.)) } } s };
    let first = sw.pass(sc, 2, &add(&weak, &env), &beam, cnt);
    let rep = settle(first, rounds, nc, |x| sw.pass(sc, 2, x, &none, cnt));
    Fields { strong: vec![], weak, env, rep }
}

/// Cascades in space: points twice as far apart, four times the directions and twice the reach at each step up.
/// Lamps go into the direction they lie in, so that no lamp falls between rays.
pub fn cascades(sc: &Scene, st: &Store, base: usize, rounds: usize, ls: &[Light], cnt: &Count) -> (Fields, usize) {
    let Kind::Even { n } = st.parts[0].1 else { panic!("even blocks only") };
    let (k, alb, chi) = sc.eased();
    let side = st.side[0];
    let mut lv: Vec<([usize; 3], V, usize, f32, f32)> = vec![];
    let (mut r0, mut r1, mut m, mut q) = (0f32, 1.5 * side, n, base);
    loop {
        let h = V(sc.size.0 / m[0] as f32, sc.size.1 / m[1] as f32, sc.size.2 / m[2] as f32);
        let last = r1 > 0.6 * sc.size.len() || q >= 8 * base;
        lv.push((m, h, q, r0, if last { 1e9 } else { r1 }));
        if last { break }
        r0 = r1; r1 *= 2.; q *= 2; m = [m[0].div_ceil(2), m[1].div_ceil(2), m[2].div_ceil(2)];
    }
    let bytes: usize = lv.iter().map(|l| l.0[0] * l.0[1] * l.0[2] * l.2 * l.2 * 8).sum();
    let way = |i: usize, q: usize| { let (a, b) = (i % q, i / q); let z = 1. - (2 * b + 1) as f32 / q as f32; let p = 6.2831853 * (a as f32 + 0.5) / q as f32; let s = (1. - z * z).sqrt(); V(s * p.cos(), s * p.sin(), z) };
    let which = |d: V, q: usize| { let b = (((1. - d.2) * 0.5 * q as f32) as usize).min(q - 1); let a = d.1.atan2(d.0) / 6.2831853; b * q + (((a - a.floor()) * q as f32) as usize).min(q - 1) };
    // One solve: channels strong, weak, surroundings (or light turned from `kept`).
    let run = |kept: Option<&[Sh]>| -> [Vec<Sh>; 3] {
        let mut above: Vec<[C; 3]> = vec![];
        for (li, &(m, h, q, r0, r1)) in lv.iter().enumerate().rev() {
            let np = m[0] * m[1] * m[2];
            let mut v = vec![[V::O; 3]; np * q * q];
            let om = 12.566371 / (q * q) as f32;
            par(&mut v, q * q, |s, out| {
                let mut t = Tally::default();
                let i = s / (q * q);
                let c = [i % m[0], i / m[0] % m[1], i / m[0] / m[1]];
                let x = sc.lo + V(c[0] as f32 + 0.5, c[1] as f32 + 0.5, c[2] as f32 + 0.5) * h;
                if li == 0 && !is_used(sc, st, i) { return }
                let buried = sc.dist(x) <= 0.;
                for (di, e) in out.iter_mut().enumerate() {
                    let d = way(di, q);
                    let o = x + d * r0;
                    if buried && r0 == 0. { continue }
                    let len = r1 - r0;
                    // An upper point inside a hard thing sees from where its stretch comes out.
                    let th = if sc.dist(o) <= 0. { Some(0.) } else { sc.hit(o, d, len) };
                    t.reads += if sc.sdf.is_empty() { 0 } else { 8 };
                    t.rays += 1;
                    let (mut a, mut g) = (0., V::O);
                    let mut tt = Tally::default();
                    let col = sc.glow.as_ref().map(|g| g.1).unwrap_or([V::O; 2]);
                    sc.coarse(o, d, th.unwrap_or(len), 1, om.sqrt(), &mut t, |t0, t1, r, mp, ix| {
                        let da = r * (t1 - t0);
                        let tr = (-(k * a)).exp();
                        match kept {
                            Some(f) => if r > 0. { let nn = st.near_for(sc, o + d * (0.5 * (t0 + t1)), false, &mut tt); tt.reads += 3; g += tr * alb * (k * da).map(|z| 1. - (-z).exp()) * sh_eval(&mix(f, &nn, 4), d, chi, 4) },
                            None => if !mp.glow.is_empty() { let w = mp.glow[ix]; g += (col[0] * w[0] + col[1] * w[1]) * (-(k * (a + 0.5 * da))).exp() * (t1 - t0) }
                        }
                        a += da;
                        true
                    });
                    let mut tr = (-(k * a)).exp();
                    if let Some(z) = th {
                        if z > 0. {
                            let y = o + d * z;
                            let nn = sc.normal(y);
                            let mt = (sc.mat)(y, nn);
                            match kept { Some(f) => { let e = st.near(sc, y + nn * 0.3 * sc.hs.0, &mut tt); tt.reads += 7; g += tr * mt.alb * sh_eval(&mix(f, &e, 9), nn, COS, 9) } None => g += tr * mt.glow }
                        }
                        tr = V::O;
                    }
                    e[2] = g;
                    if tr.max() > 1e-4 {
                        if above.is_empty() { if kept.is_none() { e[2] += tr * (sc.sky)(d) } } else {
                            // Eight points above, the four directions inside this one.
                            let (m2, _, q2, _, _) = lv[li + 1];
                            let mut w = [0f32; 3]; let mut j = [0usize; 3];
                            for a in 0..3 { let p = ((c[a] as f32 + 0.5) / m[a] as f32 * m2[a] as f32 - 0.5).clamp(0., (m2[a] - 1).max(1) as f32 - 1e-3); j[a] = p as usize; w[a] = p - j[a] as f32 }
                            let (da, db) = (di % q, di / q);
                            let mut s3 = [V::O; 3];
                            for z in 0..8 {
                                let mut wt = 0.25; let mut ix = [0; 3];
                                for a in 0..3 { let u = z >> a & 1; wt *= if u == 1 { w[a] } else { 1. - w[a] }; ix[a] = (j[a] + u).min(m2[a] - 1) }
                                if wt <= 0. { continue }
                                let p = ix[0] + m2[0] * (ix[1] + m2[1] * ix[2]);
                                for y in 0..4 { let v = &above[p * q2 * q2 + (2 * db + y / 2) * q2 + 2 * da + y % 2]; for c in 0..3 { s3[c] += v[c] * wt } }
                            }
                            t.reads += 4;
                            for c in 0..3 { e[c] += tr * s3[c] }
                        }
                    }
                    t.reads += tt.reads;
                }
                if kept.is_none() && !buried {
                    let mut splat = |ch: usize, p: V, i: C, far: bool| {
                        let v = if far { p * 1e6 } else { p - x };
                        let dist = v.len();
                        if far && r1 < 1e8 || !far && (dist < r0 || dist >= r1) { return }
                        let d = v / dist.max(1e-9);
                        let o = x + d * r0;
                        t.rays += 1; t.sums += 1;
                        if !sc.sdf.is_empty() { t.reads += 12; if sc.dist(o) <= 0. || sc.hit(o, d, dist - r0).is_some() { return } }
                        let mut a = 0.;
                        sc.coarse(o, d, dist - r0, 1, 0.05, &mut t, |a0, a1, r, _, _| { a += r * (a1 - a0); true });
                        out[which(d, q)][ch] += i * (-(k * a)).exp() * (if far { 1. } else { 1. / (dist * dist).max(0.25 * side * side) } / om);
                    };
                    for l in ls { splat(0, l.p, l.i * l.on, l.far) }
                    sc.tree.cut(x, 0.35, &mut |m: &Node| splat(1, m.p, m.i, false));
                }
                cnt.add(t);
            });
            above = v;
        }
        let q = base;
        let mut f = [vec![SH0; st.pts.len()], vec![SH0; st.pts.len()], vec![SH0; st.pts.len()]];
        let om = 12.566371 / (q * q) as f32;
        for i in 0..st.pts.len() { for di in 0..q * q { let d = way(di, q); let v = &above[i * q * q + di]; for c in 0..3 { if v[c].0 + v[c].1 + v[c].2 != 0. { sh_add(&mut f[c][i], d, v[c] * om, 9) } } } }
        f
    };
    let [strong, weak, env] = run(None);
    let all = add(&add(&strong, &weak), &env);
    let first = { let [_, _, r] = run(Some(&all)); r };
    let rep = settle(first, rounds, 9, |x| { let [_, _, r] = run(Some(x)); r });
    (Fields { strong, weak, env, rep }, bytes)
}
