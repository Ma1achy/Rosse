// Reference pictures of life on other chemistries: paths of light through real bodies of glass, silicone, melt, wax, metal, crystal and dust.
// other-draw SCENE STUFF VIEW OUT [VIEW OUT ...]. SCENE is the file of living-ground/kit.ts, STUFF the table of matter.ts, VIEW lines of "key numbers".
#![allow(non_snake_case, dead_code)]
#[path = "../../../living-ground/draw/src/bvh.rs"] mod bvh;
#[path = "../../../living-ground/draw/src/calm.rs"] mod calm;
#[path = "../../../living-ground/draw/src/m.rs"] mod m;
#[path = "../../../living-ground/draw/src/more.rs"] mod more;
#[path = "../../../living-ground/draw/src/scene.rs"] mod scene;
mod air; mod stuff;
use air::Air; use m::*; use scene::*; use std::collections::HashMap; use std::sync::{atomic::{AtomicUsize, Ordering}, Mutex}; use stuff::*;

/// Bodies a ray is inside of, innermost last: material and temperature.
#[derive(Clone, Copy)]
struct Within { q: [(u32, f32); 12], n: usize }
impl Within {
    fn new() -> Within { Within { q: [(0, 0.0); 12], n: 0 } }
    fn enter(&mut self, id: u32, t: f32) { if self.n < 12 { self.q[self.n] = (id, t); self.n += 1; } }
    fn leave(&mut self, id: u32) { for i in (0..self.n).rev() { if self.q[i].0 == id { for j in i..self.n - 1 { self.q[j] = self.q[j + 1]; } self.n -= 1; return; } } }
}
/// Loss, scatter and own light where a ray is now.
struct Gas { lose: V, scat: V, g: f32, glow: V, flow: f32, lines: f32, cloud: bool, ior: f32, id: u32 }
#[derive(Default, Clone, Copy)] struct First { alb: V, nrm: V, dep: f32, set: bool }
struct Cam { eye: V, f: V, r: V, u: V, tan: f32, lens: f32, focus: f32 }
struct Job<'a> { sc: &'a Scene, st: &'a [Option<Stuff>], air: Air, far: Option<more::Heaven>, um: V, wide: f32, sunr: f32, pix: f32, clamp: f32, rest: f32, deep: usize, time: f32 }

fn ggx(nh: f32, a: f32) -> f32 { let a2 = a * a; let q = nh * nh * (a2 - 1.0) + 1.0; a2 / (3.14159265 * q * q) }
fn vis(nl: f32, nv: f32, a: f32) -> f32 { let k = a * 0.5; 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k)) }
fn hg(g: f32, c: f32) -> f32 { 0.0795775 * (1.0 - g * g) / (1.0 + g * g - 2.0 * g * c).max(1e-5).powf(1.5) }
fn top(v: V) -> f32 { v.0.max(v.1).max(v.2) }
fn round(r: &mut Rng) -> V { let z = 1.0 - 2.0 * r.u(); let q = (1.0 - z * z).max(0.0).sqrt(); let a = 6.2831853 * r.u(); V(q * a.cos(), q * a.sin(), z) }
fn lean(n: V, a: f32, r: &mut Rng) -> V { if a < 1e-4 { return n; } let u = r.u(); let ct = ((1.0 - u) / (1.0 + (a * a - 1.0) * u)).max(0.0).sqrt(); let s = (1.0 - ct * ct).max(0.0).sqrt(); let t = 6.2831853 * r.u(); let (x, y) = basis(n); (x * (s * t.cos()) + y * (s * t.sin()) + n * ct).unit() }
/// Cells in space: distance to the wall between the two nearest, and a number for the cell.
fn cells(p: V) -> (f32, f32) {
    let (i, j, k) = (p.0.floor(), p.1.floor(), p.2.floor()); let (mut a, mut b, mut id) = (9.0f32, 9.0f32, 0.0);
    for w in -1..2 { for v in -1..2 { for u in -1..2 { let c = V(i + u as f32, j + v as f32, k + w as f32); let h = |s: f32| 0.5 + 0.48 * noise(V(c.0 * 7.31 + 0.5 + s, c.1 * 5.17 + 0.5, c.2 * 6.43 + 0.5)); let q = V(c.0 + h(1.5), c.1 + h(28.5), c.2 + h(57.5)) - p; let d = q.dot(q); if d < a { b = a; a = d; id = h(91.0); } else if d < b { b = d; } } } }
    (b.sqrt() - a.sqrt(), id)
}
/// Skin of lava by seconds since it was laid bare: points of planet-lava/thermal.ts, straight between them in log time.
fn cooled(s: f32) -> f32 { let x = s.max(0.5).log10(); let q = [(-0.3, 1400.0), (0.0, 1356.0), (1.0, 1222.0), (2.0, 969.0), (3.556, 577.0), (5.0, 420.0)]; for w in q.windows(2) { if x <= w[1].0 { let t = sat((x - w[0].0) / (w[1].0 - w[0].0)); return w[0].1 + (w[1].1 - w[0].1) * t; } } 420.0 }
/// Flow lines in a body that was once soft: thin sheets of darker matter, folded.
fn lines(p: V, f: f32) -> f32 { let w = V(noise(p * (0.31 * f)), noise(p * (0.31 * f) + V(5.0, 1.0, 9.0)), noise(p * (0.31 * f) + V(2.0, 7.0, 3.0))); let q = p * (0.22 * f) + w * 0.9; let a = noise(V(q.0 * 0.5, q.1 * 0.5, q.2 * 4.5)) + 0.6 * noise(V(q.0, q.1, q.2 * 13.0)); a * a * a.signum() * 2.2 }

struct Lit { n: V, refl: V, tran: V, rough: f32, emis: V, t: f32 }
impl Job<'_> {
    fn heat(&self, t: f32) -> V { V(planck(self.um.0, t), planck(self.um.1, t), planck(self.um.2, t)) }
    fn sun(&self, r: &mut Rng) -> V { let (a, b) = basis(self.air.sun); let q = self.sunr * r.u().sqrt(); let t = 6.2831853 * r.u(); (self.air.sun + a * (q * t.cos()) + b * (q * t.sin())).unit() }
    fn of(&self, s: &Surf) -> Option<&Stuff> { self.st.get(s.id as usize).and_then(|x| x.as_ref()) }
    fn gas(&self, w: &Within) -> Option<Gas> {
        if w.n == 0 { return None; } let solid = (0..w.n).rev().find(|&i| self.st[w.q[i].0 as usize].unwrap().skin == Skin::Clear);
        if let Some(i) = solid { let (id, t) = w.q[i]; let s = self.st[id as usize].unwrap(); return Some(Gas { lose: s.lose, scat: s.scat, g: s.g, glow: self.heat(t), flow: s.flow, lines: s.lines, cloud: false, ior: s.ior, id }); }
        let mut g = Gas { lose: V::all(0.0), scat: V::all(0.0), g: 0.0, glow: V::all(0.0), flow: 0.0, lines: 1.0, cloud: true, ior: 1.0, id: w.q[w.n - 1].0 }; let mut k = 0.0;
        for i in 0..w.n { let (id, t) = w.q[i]; let s = self.st[id as usize].unwrap(); g.lose += s.lose; g.scat += s.scat; let q = s.scat.lum() + 1e-9; g.g += s.g * q; k += q; g.glow += s.line + s.lose * self.heat(t); g.flow = g.flow.max(s.flow); g.lines = s.lines.max(g.lines); } g.g /= k; Some(g)
    }
    /// How dense a cloud is here, about 1 on average.
    fn puff(&self, g: &Gas, p: V) -> f32 { if g.flow <= 0.0 { return 1.0; } let q = p * g.lines + V(0.0, 0.0, -0.8 * self.time); let a = fbm(q, 4) * 1.6; ((a * g.flow * 2.2).exp() * (1.0 - 0.18 * g.flow)).min(3.0) }
    /// Share of sunlight that comes straight through all clear things on the way.
    fn through(&self, mut p: V, d: V, mut w: Within, xi: f32, r: &mut Rng) -> V {
        let mut k = V::all(1.0); for _ in 0..28 {
            let h = self.sc.trace::<false>(p, d, 1e-5, 1e9, xi, r); let gas = self.gas(&w); let Some(h) = h else { return k; };
            if let Some(g) = &gas { let q = if g.cloud { self.puff(g, p + d * (h.t * r.u())) } else { 1.0 }; k = k * ((g.lose + g.scat) * (-h.t * q)).exp(); if top(k) < 1e-5 { return V::all(0.0); } }
            let q = p + d * h.t; let s = self.sc.surf(&h, p, d); let Some(m) = self.of(&s) else { return V::all(0.0) }; let c = s.n.dot(d).abs().max(0.02);
            match m.skin { Skin::Dull | Skin::Metal => return V::all(0.0), Skin::Film => { k = k * (V::all(1.0) - airy3(c, self.um, self.wide, m.ior, V::all(0.0), s.uv[1], V::all(1.0), V::all(0.0))) * m.tran; }
                Skin::Cloud => if s.inner { w.leave(s.id) } else { w.enter(s.id, s.uv[0]) },
                Skin::Clear => { if m.crust > 0.0 && r.u() < self.dirt(m, &s, q) { return V::all(0.0); } let (a, b) = if s.inner { (m.ior, 1.0) } else { (1.0, m.ior) }; k = k * (1.0 - border(c, a / b).0.min(0.98)); if s.inner { w.leave(s.id) } else { w.enter(s.id, s.uv[0]) } } }
            p = q + d * (2e-5 * (1.0 + q.len())); if top(k) < 1e-5 { return V::all(0.0); } } V::all(0.0)
    }
    /// Share of a place hidden by old crust: more where it faces up, in hollows and with age.
    fn crusted(m: &Stuff, l: V) -> f32 { let q = l * (1.0 / m.patch.max(1e-4)); let f = fbm(q, 5) * 1.5; if m.sharp < 1.5 { return f; } let w = q * 1.15 + V(noise(q * 1.9), noise(q * 1.9 + V(3.0, 8.0, 1.0)), noise(q * 1.9 + V(6.0, 2.0, 9.0))) * 0.30; let (e, id) = cells(w); 0.55 * f + 1.25 * smooth(0.02, 0.30, e) - 0.62 + 0.5 * (id - 0.5) } // sharp of 2: scabs, plates with what is under them showing in the cracks
    fn dirt(&self, m: &Stuff, s: &Surf, p: V) -> f32 { let _ = p; let q = Self::crusted(m, s.local) + 0.35 * s.n.2; smooth(0.12, -0.02, 1.0 - 1.35 * m.crust - q - 0.35 * (1.0 - s.open.min(1.0))).clamp(0.0, 1.0) }
    /// Slope of the crust: it stands up from the skin, steep at its broken edge and lumpy on top.
    fn flake(&self, m: &Stuff, s: &Surf, fp: f32) -> V { let e = (0.012 * m.patch).max(fp); let l = s.local; let h = |q: V| { let x = Self::crusted(m, q) + 0.35 * s.n.2 - 1.0 + 1.35 * m.crust; 0.10 * smooth(-0.05, 0.22, x) + 0.05 * x.max(0.0) + 0.012 * noise(q * (22.0 / m.patch)) }; let h0 = h(l); let g = V(h(l + V(e, 0.0, 0.0)) - h0, h(l + V(0.0, e, 0.0)) - h0, h(l + V(0.0, 0.0, e)) - h0) * (m.patch / e); let g = g - s.n * g.dot(s.n); let k = g.len(); (s.n - g * (1.0f32.min(1.6 / k.max(1e-6)))).unit() }
    fn relief(&self, m: &Stuff, n: V, p: V, fp: f32) -> V { if m.bump <= 0.0 { return n; } let mut g = V(0.0, 0.0, 0.0); let mut w = m.grain; let mut a = 1.0; for _ in 0..4 { let k = sat(1.5 - 1.6 * fp / w); if k <= 0.0 { break; } let q = p * (1.0 / w); g += V(noise(q), noise(q + V(19.0, 3.0, 11.0)), noise(q + V(7.0, 23.0, 5.0))) * (a * k); a *= 0.75; w *= 0.37; } (n + g * m.bump).unit() }
    fn dress(&self, s: &Surf, m: Option<&Stuff>, p: V, far: f32, near: bool) -> Lit {
        let fp = (far * self.pix).max(1e-6); let Some(m) = m else { // rock and the rest of the shared table
            let q = &s.mat; let (mut c, mut n, mut rough) = (q.refl * s.col, s.n, q.rough); if q.kind == 5 { let l = if q.tex > 0 { s.local } else { p }; let (a, b, r) = more::rock(c, q.tran * s.col, q.nv, q.bump, q.moss, q.lichen, q.spot, l, n, fp.max(0.0015), near); c = a; n = b; rough = r * q.rough; } return Lit { n, refl: c, tran: if q.kind == 0 { q.tran * s.col } else { V::all(0.0) }, rough, emis: V::all(0.95), t: self.air.warm }; };
        let l = s.local; let mut n = self.relief(m, s.n, l, fp); let w = if m.patch > 0.0 { let q = l * (1.0 / m.patch); let v = fbm(q, 5) * 1.5 + 0.18 * noise(q * 41.0) * sat(1.5 - fp * 41.0 / m.patch); smooth(-0.5 / m.sharp.max(0.05), 0.5 / m.sharp.max(0.05), v + m.crust - 0.5) } else { 0.0 };
        let v = 1.0 + 0.22 * fbm(l * (3.1 / m.patch.max(1e-3)), 4) + 0.16 * noise(l * (3.0 / m.grain.max(1e-4))) * sat(1.5 - 3.0 * fp / m.grain.max(1e-4)); let refl = (mix(m.refl, m.refl2, w) * s.col * v).min(V::all(0.92)); let mut t = if s.uv[0] > 1.0 { s.uv[0] } else { self.air.warm }; let mut emis = m.emis;
        if m.plate > 0.0 { // a skin of plates over something hotter: lava, or a body that wakes
            let q = l * (1.0 / m.plate); let q = q + V(noise(q * 1.7), noise(q * 1.7 + V(5.0, 2.0, 1.0)), noise(q * 1.7 + V(1.0, 9.0, 4.0))) * 0.24 + V(noise(q * 9.0), noise(q * 9.0 + V(3.0, 2.0, 1.0)), 0.0) * 0.06; let (e, id) = cells(q); let e = e * 0.5 * m.plate;
            if m.inside > 0.0 { let (e2, _) = cells(q * 4.3); let open = 0.5 + 0.8 * noise(q * 0.8); let age = e / (0.010 * smooth(0.0, 0.7, open)).max(0.0006) + 0.4 + 420.0 * id * smooth(0.0, 0.15 * m.plate, e); let fine = if e2 * 0.116 * m.plate < 0.004 * m.plate && id > 0.62 { 200.0 * id } else { 1e9 }; let hot = cooled(age.min(fine)); let hot = hot * m.inside / 1400.0; let give = smooth(0.35, 0.75, s.uv[1]); t = t.max(hot * give); n = (n + s.n * 0.0 + V(noise(q * 3.0), noise(q * 3.0 + V(2.0, 1.0, 0.0)), 0.0) * 0.25).unit(); }
            else { let c = smooth(0.05 * m.plate, 0.0, e); n = (n + V(noise(q * 5.0), noise(q * 5.0 + V(8.0, 1.0, 2.0)), noise(q * 5.0 + V(1.0, 4.0, 6.0))) * (0.5 * c)).unit(); emis = emis * (1.0 - 0.3 * c); } }
        if n.dot(s.ng) < 0.05 { n = (n + s.ng * (0.05 - n.dot(s.ng))).unit(); }
        let o = s.open.min(1.0); Lit { n, refl: refl * (0.45 + 0.55 * o), tran: m.tran * s.col, rough: (m.rough + 0.12 * (v - 1.0)).clamp(0.08, 1.0), emis, t }
    }
    fn path(&self, mut o: V, mut d: V, r: &mut Rng, f: &mut First, xi: f32) -> V {
        let mut out = V::all(0.0); let mut w = V::all(1.0); let mut inn = Within::new(); let (mut dull, mut turns, mut clear) = (0, 0, true); let (eye, look) = (o, d); let mut seen = 1e6f32; let mut plain = true; let mut bounced = false; // clear: only mirrors and borders so far. plain: nothing met yet
        let e0 = self.air.e; let put = |out: &mut V, v: V, first: bool| { let m = top(v); if m.is_finite() { *out += if !first && m > self.clamp { v * (self.clamp / m) } else { v }; } };
        for step in 0..420 {
            let gas = self.gas(&inn); let mut turn = false; let next = match &gas { Some(g) if !g.cloud && top(g.scat) > 0.0 => { let c = [g.scat.0, g.scat.1, g.scat.2][((r.u() * 3.0) as usize).min(2)]; -(1.0 - r.u()).ln() / c.max(1e-9) } _ => 1e9 }; // where light would turn next inside a body: no need to look farther than that
            let h = self.sc.trace::<false>(o, d, 1e-5, next.min(1e9), xi, r); let mut len = h.as_ref().map(|h| h.t).unwrap_or(next);
            if let Some(g) = gas { if h.is_none() && next >= 1e4 { inn.n = 0; } else {
                let s = g.scat; if top(s) > 0.0 { if g.cloud { let big = 3.0 * top(s); let mut t = 0.0; loop { t += -(1.0 - r.u()).ln() / big; if t >= len { break; } if r.u() * 3.0 < self.puff(&g, o + d * t) { len = t; turn = true; w = w * s * (1.0 / top(s)); break; } } }
                    else { let a = (s * -len).exp(); if h.is_none() { turn = true; let q = s * a; w = w * q * (3.0 / (q.0 + q.1 + q.2).max(1e-20)); } else { w = w * a * (3.0 / (a.0 + a.1 + a.2).max(1e-20)); } } }
                let bend = if g.cloud { if g.flow > 0.0 { (self.puff(&g, o + d * (len * r.u())) + self.puff(&g, o + d * (len * r.u()))) * 0.5 } else { 1.0 } } else if g.flow > 0.0 { let k = if turns > 1 { 1 } else { 4 }; let mut s = 0.0; for i in 0..k { let q = o + d * (len * (i as f32 + r.u()) / k as f32); s += (1.0 + g.flow * lines(q, g.lines)).max(0.05); } s / k as f32 } else { 1.0 };
                let keep = (g.lose * (-len * bend)).exp(); let give = if g.cloud { g.glow * (len * bend) } else { g.glow * (V::all(1.0) - keep) }; if top(give) > 0.0 { put(&mut out, w * give, clear); } w = w * keep;
                if turn { if plain { seen = (o + d * len - eye).len(); plain = false; } if !f.set && turns == 0 && g.cloud { f.set = true; f.alb = V::all(1.0); f.dep = seen; f.nrm = V(0.0, 0.0, 0.0); } o = o + d * len; turns += 1; clear = false;
                    let gg = if turns > 10 { g.g * 0.0 } else { g.g }; let sd = self.sun(r); if top(e0) > 0.0 && r.u() < 1.0f32.min(4.0 / turns as f32) { let k = 1.0f32.max(turns as f32 / 4.0); let l = self.through(o, sd, inn, xi, r); put(&mut out, w * l * e0 * (hg(gg, d.dot(sd)) * k), false); }
                    let c = if gg.abs() < 1e-3 { 1.0 - 2.0 * r.u() } else { let q = (1.0 - gg * gg) / (1.0 - gg + 2.0 * gg * r.u()); (1.0 + gg * gg - q * q) / (2.0 * gg) }; let s = (1.0 - c * c).max(0.0).sqrt(); let t = 6.2831853 * r.u(); let (x, y) = basis(d); d = (x * (s * t.cos()) + y * (s * t.sin()) + d * c).unit();
                    if turns > 12 { let q = top(w).min(0.98); if r.u() >= q { break; } w = w * (1.0 / q); } continue; } } }
            let Some(h) = h else { // the sky
                let mut c = self.air.at(d); if let Some(q) = &self.far { let (x, solid) = q.at(d, self.air.sun); let keep = ((self.air.gas + self.air.haze) * (-1.0 / d.2.max(0.03))).exp(); if solid && clear { c = self.air.clear(d); } if clear || solid { c += x * keep; } } if clear && d.dot(self.air.sun) > 1.0 - self.sunr * self.sunr * 0.5 && !bounced { c += e0 * (1.0 / (3.14159 * self.sunr * self.sunr)); } put(&mut out, w * c, plain); if !f.set { f.set = true; f.dep = 1e6; f.alb = V::all(1.0); } break; };
            let p = o + d * h.t; let s = self.sc.surf(&h, o, d); let m = self.of(&s); let e = 1.5e-5 * (1.0 + p.len()) + 1e-6 * h.t; let far = (p - eye).len();
            if let Some(m) = m { if m.skin == Skin::Cloud { if !f.set && !s.inner && plain { f.set = true; f.alb = V::all(1.0); f.dep = h.t; f.nrm = V(0.0, 0.0, 0.0); } if s.inner { inn.leave(s.id) } else { inn.enter(s.id, s.uv[0]) } o = p + d * e; continue; } }
            if plain { seen = h.t; plain = false; }
            let v = -d; let skin = m.map(|m| m.skin).unwrap_or(Skin::Dull); let dirty = match m { Some(m) if (skin == Skin::Clear || skin == Skin::Metal) && m.crust > 0.0 => r.u() < self.dirt(m, &s, p), _ => false };
            match (skin, m) {
                (Skin::Clear, Some(m)) if !dirty => {
                    if !f.set { f.set = true; f.alb = V::all(1.0); f.nrm = s.n; f.dep = far; }
                    let n0 = self.relief(m, s.n, s.local, far * self.pix); let n0 = if n0.dot(v) < 0.02 { s.n } else { n0 }; let rough = m.rough * m.rough; let below = { let mut q = inn; if s.inner { q.leave(s.id); } self.gas(&q).map(|g| g.ior).unwrap_or(1.0) }; let (a, b) = if s.inner { (m.ior, below) } else { (below, m.ior) };
                    if !s.inner && top(e0) > 0.0 && turns == 0 && dull < 2 { let sd = self.sun(r); let nl = n0.dot(sd); let nv = n0.dot(v).max(0.02); if nl > 0.0 { let hh = (sd + v).unit(); let ra = rough.max(0.0016); let q = ggx(n0.dot(hh).max(0.0), ra) * vis(nl, nv, ra) * nl * border(v.dot(hh).max(0.0), a / b).0; if q > 1e-5 { let l = self.through(p + s.ng * e, sd, inn, xi, r); put(&mut out, w * e0 * l * q.min(60.0), clear); } } }
                    let nn = lean(n0, rough, r); let nn = if nn.dot(v) <= 0.0 { n0 } else { nn }; let c = nn.dot(v).max(0.0); let (fr, ct) = border(c, a / b); if r.u() < fr { bounced = true; d = (d + nn * (2.0 * c)).unit(); if d.dot(s.ng) <= 0.0 { d = (d - s.ng * (2.0 * d.dot(s.ng))).unit(); } o = p + s.ng * e; } else { let eta = a / b; d = (d * eta + nn * (eta * c - ct)).unit(); if d.dot(s.ng) >= 0.0 { d = (d - s.ng * (2.0 * d.dot(s.ng) + 1e-4)).unit(); } o = p - s.ng * e; if s.inner { inn.leave(s.id) } else { inn.enter(s.id, s.uv[0]) } }
                    if !clear || step > 24 { let q = top(w).min(0.97); if r.u() >= q { break; } w = w * (1.0 / q); }
                }
                (Skin::Metal, Some(m)) if !dirty => {
                    let n = self.relief(m, s.n, s.local, far * self.pix); let n = if n.dot(v) < 0.02 { s.n } else { n }; if !f.set { f.set = true; f.alb = V::all(1.0); f.nrm = n; f.dep = far; } let l = s.local * (1.0 / m.patch.max(1e-4)); let nm = (s.uv[1] * (1.0 + 0.35 * fbm(l, 4) + 0.06 * noise(l * 37.0))).max(0.0); let a = (m.rough * m.rough).max(0.002); let back = |c: f32| airy3(c, self.um, self.wide, m.fn_, m.fk, nm, m.n, m.k) * s.col.min(V::all(1.0)) * (0.35 + 0.65 * s.open.min(1.0)); let nv = n.dot(v).max(0.02);
                    let t = if s.uv[0] > 1.0 { s.uv[0] } else { self.air.warm }; put(&mut out, w * (V::all(1.0) - back(nv)) * self.heat(t), clear);
                    if top(e0) > 0.0 { let sd = self.sun(r); let nl = n.dot(sd); if nl > 0.0 { let hh = (sd + v).unit(); let q = ggx(n.dot(hh).max(0.0), a) * vis(nl, nv, a) * nl; if q > 1e-5 { let l = self.through(p + s.ng * e, sd, inn, xi, r); put(&mut out, w * e0 * l * back(v.dot(hh).max(0.02)) * q.min(80.0), clear); } } }
                    let hh = lean(n, a, r); let nd = d - hh * (2.0 * d.dot(hh)); let (nl, vh) = (n.dot(nd), v.dot(hh)); if nl <= 0.0 || vh <= 0.0 || nd.dot(s.ng) <= 0.0 { break; } bounced = true; w = w * back(vh) * (vis(nl, nv, a) * nl * 4.0 * vh / n.dot(hh).max(0.02)).min(4.0); d = nd.unit(); o = p + s.ng * e; dull += 1; if a > 0.02 { clear = false; } if dull > self.deep + 2 { break; }
                }
                (Skin::Film, Some(m)) => {
                    if !f.set { f.set = true; f.alb = V::all(1.0); f.nrm = s.n; f.dep = far; } let n = self.relief(m, s.n, s.local, far * self.pix); let c = n.dot(v).abs().max(0.03); let l = s.local * (1.0 / m.patch.max(1e-4)); let nm = (s.uv[1] * (1.0 + 0.45 * fbm(l, 4))).max(8.0); let q = airy3(c, self.um, self.wide, m.ior, V::all(0.0), nm, V::all(1.0), V::all(0.0));
                    if top(e0) > 0.0 { let sd = self.sun(r); let nl = n.dot(sd); if nl > 0.0 { let hh = (sd + v).unit(); let a = (m.rough * m.rough).max(0.004); let k = ggx(n.dot(hh).max(0.0), a) * vis(nl, c, a) * nl; if k > 1e-5 { let l = self.through(p + s.ng * e, sd, inn, xi, r); put(&mut out, w * e0 * l * q * k.min(80.0), clear); } } }
                    let pr = q.lum().clamp(0.05, 0.9); if r.u() < pr { bounced = true; let hh = lean(n, m.rough * m.rough, r); d = (d - hh * (2.0 * d.dot(hh))).unit(); o = p + s.ng * if d.dot(s.ng) > 0.0 { e } else { -e }; w = w * q * (1.0 / pr); } else { w = w * (V::all(1.0) - q) * m.tran * (1.0 / (1.0 - pr)); o = p + d * e; }
                }
                _ => {
                    let l = if dirty { let m = m.unwrap(); let n = self.relief(&Stuff { bump: 0.35, ..*m }, self.flake(m, &s, far * self.pix), s.local, far * self.pix); let v = 1.0 + 0.35 * fbm(s.local * (3.0 / m.patch.max(1e-4)), 4); Lit { n: if n.dot(s.ng) < 0.05 { s.ng } else { n }, refl: m.refl2 * v, tran: V::all(0.0), rough: 0.9, emis: V::all(1.0) - m.refl2, t: if s.uv[0] > 1.0 { s.uv[0] } else { self.air.warm } } } else { self.dress(&s, m, p, far, dull < 2) };
                    if !f.set { f.set = true; f.alb = (l.refl + l.tran).max(V::all(0.02)); f.nrm = l.n; f.dep = far; } let g = self.heat(l.t) * l.emis; if top(g) > 0.0 { put(&mut out, w * g, clear); }
                    let nv = l.n.dot(v).abs().max(0.02); let a = (l.rough * l.rough).max(0.01); let f0 = 0.035; let shine = sat(200.0 * (l.refl.lum() + l.tran.lum())); let sch = |c: f32| shine * f0 + shine * (1.0 - f0) * (1.0 - c).max(0.0).powi(5) * (1.0 - 0.75 * l.rough);
                    if top(e0) > 0.0 { let sd = self.sun(r); let nl = l.n.dot(sd); let side = s.ng.dot(sd); let mut b = V::all(0.0); if nl > 0.0 && side > 0.0 { let hh = (sd + v).unit(); b = l.refl * (nl * 0.31830989) + V::all(ggx(l.n.dot(hh).max(0.0), a) * vis(nl, nv, a) * sch(v.dot(hh).max(0.0)) * nl).min(V::all(if clear { 20.0 } else { 1.0 })); } else if side < 0.0 && top(l.tran) > 0.0 { b = l.tran * (nl.abs() * 0.31830989); } if top(b) > 0.0 { let t = self.through(p + s.ng * if side > 0.0 { e } else { -e }, sd, inn, xi, r); put(&mut out, w * e0 * b * t, clear); } }
                    dull += 1; if dull > self.deep { put(&mut out, w * l.refl * self.air.clear(V(0.0, 0.3, 0.95)) * self.rest, false); break; }
                    let ps = if dull < 3 { (sch(nv) * 1.5).clamp(0.06, 0.5) } else { 0.0 }; if r.u() < ps { bounced = true; let hh = lean(l.n, a, r); let nd = d - hh * (2.0 * d.dot(hh)); let nl = l.n.dot(nd); let vh = v.dot(hh); if nl <= 0.0 || vh <= 0.0 || nd.dot(s.ng) <= 0.0 { break; } w = w * (sch(vh) * vis(nl, nv, a) * nl * 4.0 * vh / l.n.dot(hh).max(0.02) / ps); d = nd.unit(); o = p + s.ng * e; if a > 0.02 { clear = false; } }
                    else { let (rl, tl) = (l.refl.lum(), l.tran.lum()); let pr = rl / (rl + tl).max(1e-9); let up = r.u() < pr; let nn = if up { l.n } else { -l.n }; let (x, y) = basis(nn); let q = r.u().sqrt(); let t = 6.2831853 * r.u(); d = (x * (q * t.cos()) + y * (q * t.sin()) + nn * (1.0 - q * q).max(0.0).sqrt()).unit(); w = w * if up { l.refl * (1.0 / pr.max(1e-6)) } else { l.tran * (1.0 / (1.0 - pr).max(1e-6)) } * (1.0 / (1.0 - ps)); o = p + s.ng * if d.dot(s.ng) > 0.0 { e } else { -e }; clear = false; }
                    if dull > 1 { let q = top(w).min(0.95); if r.u() >= q { break; } w = w * (1.0 / q); }
                }
            }
        }
        if seen < 9e5 { let (k, g) = self.air.between(look, seen, eye.2); out = out * k + g; f.alb = f.alb * k + V::all(1.0) - k; } out
    }
}
/// Lone sparks, one pixel in one half of the samples, are held to a few times the third brightest of their neighbours. It loses a little light; the filter would smear them otherwise.
fn tame(a: Vec<V>, b: Vec<V>, w: usize, h: usize) -> (Vec<V>, Vec<V>) {
    let one = |q: &Vec<V>, o: &Vec<V>| { let mut out = q.clone(); for y in 0..h { for x in 0..w { let v = q[y * w + x]; let l = v.lum(); if l < 0.25 { continue; } let mut top = [0.0f32; 3]; for j in y.saturating_sub(1)..(y + 2).min(h) { for i in x.saturating_sub(1)..(x + 2).min(w) { for (k, s) in [q, o].iter().enumerate() { if k == 0 && i == x && j == y { continue; } let t = s[j * w + i].lum(); if t > top[0] { top = [t, top[0], top[1]]; } else if t > top[1] { top = [top[0], t, top[1]]; } else if t > top[2] { top[2] = t; } } } } let lim = 2.2 * top[2] + 0.05; if l > lim { out[y * w + x] = v * (lim / l); } } } out };
    (one(&a, &b), one(&b, &a))
}
fn main() {
    let a: Vec<String> = std::env::args().collect(); let t0 = std::time::Instant::now(); let mut sc = Scene::read(&a[1]); let st = Stuff::read(&a[2]); let t1 = t0.elapsed().as_secs_f32(); for q in a[3..].chunks(2) { if q.len() == 2 { picture(&mut sc, &st, &q[0], &q[1], t1); } }
}
fn picture(sc: &mut Scene, st: &[Option<Stuff>], view: &str, to: &str, t1: f32) {
    let mut k: HashMap<String, Vec<f32>> = HashMap::new(); for l in std::fs::read_to_string(view).unwrap().lines() { let mut p = l.split_whitespace(); if let Some(n) = p.next() { k.insert(n.into(), p.filter_map(|x| x.parse().ok()).collect()); } }
    let g = |n: &str, d: &[f32]| k.get(n).cloned().unwrap_or(d.to_vec()); let one = |n: &str, d: f32| g(n, &[d])[0]; let vv = |n: &str, d: [f32; 3]| { let x = g(n, &d); V(x[0], x[1], x[2]) }; let t0 = std::time::Instant::now(); sc.frame = one("frame", 0.0); let sc: &Scene = sc;
    let (az, el) = { let s = g("sun", &[200.0, 40.0]); (s[0].to_radians(), s[1].to_radians()) }; let sun = V(az.cos() * el.cos(), az.sin() * el.cos(), el.sin()); let um = vv("um", [0.61, 0.55, 0.465]); let star = vv("star", [1650.0, 1870.0, 2030.0]);
    let air = Air::new(sun, star, vv("gas", [0.05, 0.1, 0.2]), vv("haze", [0.1, 0.1, 0.1]), vv("white", [0.95, 0.95, 0.95]), one("hazeg", 0.72), one("scale", 8000.0), vv("night", [0.0, 0.0, 0.0]), one("warm", 288.0), um, one("cloud", 0.0), one("cloudseed", 1.0)); let mut air = air; if one("dusk", 0.0) > 0.0 { air.dusk(one("dusk", 0.0)); }
    let (w, h) = { let s = g("size", &[1600.0, 1000.0]); (s[0] as usize, s[1] as usize) }; let eye = vv("eye", [0.0, -10.0, 2.0]); let f = (vv("look", [0.0, 0.0, 2.0]) - eye).unit(); let r = f.cross(V(0.0, 0.0, 1.0)).unit(); let c = Cam { eye, f, r, u: r.cross(f), tan: (one("fov", 60.0).to_radians() * 0.5).tan(), lens: one("lens", 0.0), focus: one("focus", 10.0) }; let pix = 2.0 * c.tan / w as f32;
    let far = { let o = g("orb", &[]); let s = one("stars", 0.0); if o.is_empty() && s <= 0.0 { None } else { Some(more::Heaven { orbs: o.chunks(8).filter(|c| c.len() == 8).map(|c| { let (a, e) = (c[0].to_radians(), c[1].to_radians()); more::Orb { d: V(a.cos() * e.cos(), a.sin() * e.cos(), e.sin()), r: c[2], c: V(c[3], c[4], c[5]), kind: c[6], tilt: c[7] } }).collect(), stars: s, glow: V::all(0.0), pix, star }) } };
    let lit = { let mut s = 0.0; for i in 0..64 { let z = (i as f32 + 0.5) / 64.0; let a = i as f32 * 2.39996; let q = (1.0 - z * z).sqrt(); s += air.at(V(q * a.cos(), q * a.sin(), z)).lum() / 64.0; } s + air.e.lum() * 0.31 * air.sun.2.max(0.05) + one("glowing", 0.0) }; let spp = one("spp", 16.0) as usize; let job = Job { sc, st, air, far, um, wide: one("wide", 0.07), sunr: one("sunr", 0.00465), pix, clamp: one("clamp", 12.0) * lit, rest: one("rest", 0.5), deep: one("deep", 4.0) as usize, time: one("time", 0.0) }; let seed = one("seed", 1.0) as u64;
    type Px = ([V; 4], f32); let out = Mutex::new(vec![vec![]; h]); let next = AtomicUsize::new(0);
    std::thread::scope(|q| { for _ in 0..one("threads", 4.0) as usize { q.spawn(|| loop { let y = next.fetch_add(1, Ordering::Relaxed); if y >= h { break; } let mut row: Vec<Px> = Vec::with_capacity(w); for x in 0..w { let mut r = Rng::new((y * w + x) as u64, seed); let mut a = [V::all(0.0); 4]; let mut dm = 0.0; let (ox, oy, oz) = (r.u(), r.u(), r.u());
        for i in 0..spp { let (jx, jy) = ((ox + i as f32 * 0.7548777).fract(), (oy + i as f32 * 0.5698403).fract()); let tri = |u: f32| if u < 0.5 { (2.0 * u).sqrt() - 1.0 } else { 1.0 - (2.0 - 2.0 * u).sqrt() }; let px = ((x as f32 + 0.5 + 0.8 * tri(jx)) / w as f32 * 2.0 - 1.0) * c.tan; let py = (1.0 - (y as f32 + 0.5 + 0.8 * tri(jy)) / h as f32 * 2.0) * c.tan * h as f32 / w as f32; let d = c.f + c.r * px + c.u * py; let (mut o, mut dir) = (c.eye, d.unit()); if c.lens > 0.0 { let q = c.lens * r.u().sqrt(); let t = 6.2831853 * r.u(); let off = c.r * (q * t.cos()) + c.u * (q * t.sin()); dir = (d * c.focus - off).unit(); o = c.eye + off; }
            let mut f = First::default(); let v = job.path(o, dir, &mut r, &mut f, (oz + i as f32 * 0.61803399).fract()); if (v.0 + v.1 + v.2).is_finite() { a[i % 2] += v; } a[2] += f.alb; a[3] += f.nrm; dm += 1.0 / f.dep.max(0.001); }
        let k = 1.0 / spp as f32; a[0] = a[0] * (1.0 / ((spp + 1) / 2) as f32); a[1] = a[1] * (1.0 / (spp / 2).max(1) as f32); a[2] = a[2] * k; a[3] = a[3] * k; row.push((a, 1.0 / (dm * k).max(1e-6))); } out.lock().unwrap()[y] = row; }); } });
    let px: Vec<Px> = out.into_inner().unwrap().concat(); let t2 = t0.elapsed().as_secs_f32(); let pick = |k: usize| px.iter().map(|p| p.0[k]).collect::<Vec<V>>(); let dep: Vec<f32> = px.iter().map(|p| p.1).collect();
    // the filter compares numbers near 1: a night is lifted for it and put back
    let mean = (px.iter().map(|p| (p.0[0].lum() + 1e-9).ln()).sum::<f32>() / px.len() as f32).exp(); let up = 0.2 / mean.max(1e-12); let lift = |v: Vec<V>| v.into_iter().map(|x| x * up).collect::<Vec<V>>(); let (ha, hb) = tame(lift(pick(0)), lift(pick(1)), w, h); let b = calm::Buf { w, h, a: ha, b: hb, alb: pick(2), nrm: pick(3), dep };
    let done: Vec<V> = if one("clean", 1.0) > 0.0 && spp > 1 { calm::calm(&b, one("rad", 5.0) as i32, one("soft", 0.6), if c.lens > 0.0 { 0.5 } else { 1.0 }) } else { b.a.iter().zip(&b.b).map(|(x, y)| if spp > 1 { (*x + *y) * 0.5 } else { *x }).collect() };
    let mut o = Vec::with_capacity(w * h * 12 + 8); o.extend_from_slice(&(w as u32).to_le_bytes()); o.extend_from_slice(&(h as u32).to_le_bytes()); for v in &done { for i in 0..3 { o.extend_from_slice(&(v[i] / up).to_le_bytes()); } } std::fs::write(to, o).unwrap();
    println!("read {:.1} s, drew {:.1} s with {:.1} s of filter, {:.2} M triangles", t1, t2, t0.elapsed().as_secs_f32() - t2, sc.tris as f64 / 1e6);
}
