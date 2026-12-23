// Reference pictures of plants: paths of light through real leaf shapes. living-draw SCENE VIEW OUT. The view is lines of "key numbers".
#![allow(non_snake_case)]
mod bvh; mod m; mod scene; mod sky;
use m::*; use scene::*; use sky::Sky; use std::collections::HashMap; use std::sync::{atomic::{AtomicUsize, Ordering}, Mutex};
struct Lit { n: V, refl: V, tran: V, rough: f32, f0: f32 }
fn ggx(nh: f32, a: f32) -> f32 { let a2 = a * a; let q = nh * nh * (a2 - 1.0) + 1.0; a2 / (3.14159265 * q * q) }
fn vis(nl: f32, nv: f32, a: f32) -> f32 { let k = a * 0.5; 0.25 / ((nl * (1.0 - k) + k) * (nv * (1.0 - k) + k)) }
fn fres(f0: f32, c: f32) -> f32 { f0 + (1.0 - f0) * (1.0 - c).max(0.0).powi(5) }
/// Colours and small relief at a hit.
fn dress(sc: &Scene, s: &Surf, p: V, time: f32) -> Lit {
    let m = &s.mat; let mut n = s.n; let (mut refl, mut tran, mut rough) = (m.refl * s.col, m.tran * s.col, m.rough);
    match m.kind {
        0 => if m.vein > 0 { // veins: paler above, darker against the light, a slight quilting between
            let (u, v) = (s.uv[0], s.uv[1]); let mid = (1.0 - (u.abs() / 0.05).min(1.0)).powi(2); let side = match m.vein { 1 => { let q = (v - 0.32 * u.abs()) * m.nv; let f = (q - q.floor() - 0.5).abs() * 2.0; smooth(0.86, 1.0, f) * smooth(1.0, 0.6, u.abs()) } 2 => { let q = u * m.nv; smooth(0.6, 1.0, (q - q.floor() - 0.5).abs() * 2.0) * 0.6 } _ => { let a = u.abs().atan2(v + 0.02) * m.nv; smooth(0.9, 1.0, (a - a.floor() - 0.5).abs() * 2.0) } }; let w = sat(mid + 0.45 * side); refl = mix(refl, V(0.20, 0.24, 0.10).max(refl * 1.3), 0.55 * w); tran = tran * (1.0 - 0.5 * w); let b = noise(V(u * 9.0, v * 30.0, 0.5)); refl = refl * (1.0 + 0.10 * b); tran = tran * (1.0 + 0.10 * b); let (a, c) = basis(n); n = (n + a * (0.10 * noise(V(u * 5.0, v * 16.0, 3.0))) + c * (0.10 * noise(V(u * 5.0, v * 16.0, 9.0)))).unit(); },
        1 => { let t = &sc.tex[m.tex]; let w = smooth(-0.18, 0.18, noise(p * 1.3) + 0.4 * noise(p * 5.1)); let at = |u: f32, v: f32| { let a = t.at(u, v); if w <= 0.0 { return a; } let b = t.at(u + 0.37, v * 0.86 + 0.29); let mut o = [0.0; 4]; for i in 0..4 { o[i] = a[i] * (1.0 - w) + b[i] * w; } o }; // two places of the skin, mixed in patches, hide its repeat
            let c = at(s.uv[0], s.uv[1]); refl = V(c[0] * c[0], c[1] * c[1], c[2] * c[2]) * s.col; if m.bump > 0.0 && s.du.len() > 0.0 { let e = 1.0 / t.w as f32; let (hu, hv) = ((at(s.uv[0] + e, s.uv[1])[3] - at(s.uv[0] - e, s.uv[1])[3]) / (2.0 * e) * m.bump, (at(s.uv[0], s.uv[1] + e)[3] - at(s.uv[0], s.uv[1] - e)[3]) / (2.0 * e) * m.bump); let (lu, lv) = (s.du.dot(s.du), s.dv.dot(s.dv)); let g = s.du * (hu / lu.max(1e-9)) + s.dv * (hv / lv.max(1e-9)); let gl = g.len(); n = (n - g * (1.0f32.min(1.6 / gl.max(1e-6)))).unit(); }
            if m.moss > 0.0 { let k = fbm(p * 2.3, 4) + 0.35 * fbm(p * 21.0, 3) + 0.55 * n.2 - 0.30 * (s.local.2 - 0.6).max(0.0).min(6.0) + 0.22 * n.1; let w = smooth(0.0, 0.25, k - 0.75 + m.moss) * 0.9; refl = mix(refl, V(0.055, 0.085, 0.018) * (1.0 + 0.6 * noise(p * 90.0)), w); } }
        2 if s.open < 0.97 => { // crowns from afar: a surface as rough as they are, dark between them
            let w = 1.0 - s.open; let q = V(p.0 / 8.5, p.1 / 8.5, p.2 / 14.0); let g = |d: V| noise(q + d) + 0.45 * noise((q + d) * 2.7); let (h, e) = (g(V::all(0.0)), 0.12); let t = V(g(V(e, 0.0, 0.0)) - h, g(V(0.0, e, 0.0)) - h, 0.0) * (0.55 / e); refl = refl * (1.0 - w * 0.42 + w * 0.42 * (h * 1.1).max(-1.0)); n = (n - t * w).unit(); }
        2 => { let k = 1.0 + 0.30 * fbm(p * 1.1, 3) + 0.45 * fbm(p * 17.0, 5); refl = refl * k; if m.bump > 0.0 { let e = 0.004; let f = |q: V| fbm(q * 14.0, 6) + 0.5 * fbm(q * 1.7, 3); let h = f(p); n = (n - V(f(p + V(e, 0.0, 0.0)) - h, f(p + V(0.0, e, 0.0)) - h, f(p + V(0.0, 0.0, e)) - h) * (m.bump / e)).unit(); }
            if m.moss > 0.0 { let l = fbm(p * 9.0, 5) + 0.5 * n.2; let w = smooth(0.35, 0.5, l - 0.5 + m.moss); refl = mix(refl, if noise(p * 5.0) > 0.1 { V(0.24, 0.26, 0.19) } else { V(0.07, 0.10, 0.025) }, w * 0.85); } }
        3 => { let q = |f: f32, a: f32, s: f32| { let x = V(p.0 * f + time * s, p.1 * f * 0.7, time * 0.7 + f); V(noise(x), noise(x + V(31.0, 7.0, 3.0)), 0.0) * a }; n = (n + q(1.6, m.bump, 0.9) + q(5.3, m.bump * 0.7, 1.6) + q(17.0, m.bump * 0.4, 3.0)).unit(); }
        _ => { rough = m.rough; }
    }
    if n.dot(s.ng) < 0.05 { n = (n + s.ng * (0.05 - n.dot(s.ng))).unit(); }
    let c = refl.max(tran); let top = c.0.max(c.1).max(c.2); if top > 0.62 { refl = refl * (0.62 / top); tran = tran * (0.62 / top); } Lit { n, refl, tran, rough, f0: m.f0 }
}
struct Cam { eye: V, f: V, r: V, u: V, tan: f32, lens: f32, focus: f32 }
struct Job<'a> { sc: &'a Scene, sky: &'a Sky, sunr: f32, bounces: usize, clampv: f32, time: f32, engine: bool }
impl Job<'_> {
    fn sun(&self, r: &mut Rng) -> V { let (a, b) = basis(self.sky.sun); let q = self.sunr * r.u().sqrt(); let t = 6.2831853 * r.u(); (self.sky.sun + a * (q * t.cos()) + b * (q * t.sin())).unit() }
    fn path(&self, mut o: V, mut d: V, r: &mut Rng, depth: &mut f32) -> V {
        let mut out = V::all(0.0); let mut w = V::all(1.0); let mut tint: Option<V> = None; let mut air: Option<(V, V)> = None;
        for k in 0..self.bounces + 1 {
            let h = self.sc.trace::<false>(o, d, 1e-4 * (1.0 + o.len() * 1e-3), 1e9, r); let mut add = V::all(0.0); let mut end = false; let mut nw = w; let (mut no, mut nd) = (o, d);
            if let Some(h) = h { if k == 0 { *depth = h.t; air = Some(self.sky.air(d, h.t, o.2.max(0.0))); }
                if let Some(a) = tint.take() { w = w * (-(a * h.t)).exp(); nw = w; }
                let p = o + d * h.t; let s = self.sc.surf(&h, o, d); let l = dress(self.sc, &s, p, self.time); let v = -d; let nv = l.n.dot(v).abs().max(0.02); let e = 2e-4 * (1.0 + h.t * 0.02 + p.len() * 2e-3);
                if s.mat.kind == 3 { let f = fres(0.02, nv); if r.u() < f { nd = d - l.n * (2.0 * d.dot(l.n)); if nd.2 < 0.0 { nd.2 = -nd.2; } nd = nd.unit(); no = p + V(0.0, 0.0, e); let sp = self.sun(r); let hh = (sp + v).unit(); let a = 0.06; let nl = l.n.dot(sp); if nl > 0.0 && k == 0 && self.sc.trace::<true>(no, sp, e, 1e9, r).is_none() { add += self.sky.e * (ggx(l.n.dot(hh), a) * vis(nl, nv, a) * nl); } } else { let eta = 1.0 / 1.33; let c = nv; let q = 1.0 - eta * eta * (1.0 - c * c); nd = (d * eta + l.n * (eta * c - q.max(0.0).sqrt())).unit(); no = p - V(0.0, 0.0, e); tint = Some(s.mat.tran); } }
                else {
                    let sd = self.sun(r); let nl = l.n.dot(sd); let side = if s.vol { nl } else { s.ng.dot(sd) }; let lit = if nl * side > 0.0 || s.mat.kind == 0 { let q = p + if s.vol { sd * e } else { s.ng * if side > 0.0 { e } else { -e } }; if (side <= 0.0 && l.tran.lum() <= 0.0) || self.sc.trace::<true>(q, sd, e, 1e9, r).is_some() { 0.0 } else { 1.0 } } else { 0.0 };
                    if lit > 0.0 { let a = (l.rough * l.rough).max(0.02); let base = if side > 0.0 { l.refl } else { l.tran }; let mut b = base * (0.31830989 * nl.abs()); if side > 0.0 && nl > 0.0 { let hh = (sd + v).unit(); let sp = ggx(l.n.dot(hh).max(0.0), a) * vis(nl, nv, a) * fres(l.f0, v.dot(hh).max(0.0)) * nl; b += V::all(if k == 0 { sp } else { sp.min(1.0) }); } add += self.sky.e * b; }
                    if self.engine { let up = 0.5 + 0.5 * l.n.2; let open = s.open.min(1.0); add += (self.sky.mean * (0.35 + 0.65 * up) + self.sky.e * V(0.02, 0.028, 0.01)) * (l.refl + l.tran) * open; end = true; }
                    else { let fr = fres(l.f0, nv) * (1.0 - 0.7 * l.rough); let ps = if k < 2 { (fr * 1.5).max(0.08).min(0.6) } else { 0.0 };
                        if r.u() < ps { let a = (l.rough * l.rough).max(0.02); let u = r.u(); let ct = ((1.0 - u) / (1.0 + (a * a - 1.0) * u)).max(0.0).sqrt(); let st = (1.0 - ct * ct).max(0.0).sqrt(); let t = 6.2831853 * r.u(); let (x, y) = basis(l.n); let hh = (x * (st * t.cos()) + y * (st * t.sin()) + l.n * ct).unit(); nd = d - hh * (2.0 * d.dot(hh)); let nl = l.n.dot(nd); if nl <= 0.0 || nd.dot(s.ng) <= 0.0 { end = true; } else { let vh = v.dot(hh).max(0.02); nw = w * (fres(l.f0, vh) * vis(nl, nv, a) * nl * 4.0 * vh / ct.max(0.02) / ps); no = p + s.ng * e; } }
                        else { let (rl, tl) = (l.refl.lum(), l.tran.lum()); let pr = rl / (rl + tl).max(1e-9); let up = r.u() < pr; let nn = if up { l.n } else { -l.n }; let (x, y) = basis(nn); let q = r.u().sqrt(); let t = 6.2831853 * r.u(); nd = (x * (q * t.cos()) + y * (q * t.sin()) + nn * (1.0 - q * q).max(0.0).sqrt()).unit(); nw = w * if up { l.refl * (1.0 / pr.max(1e-6)) } else { l.tran * (1.0 / (1.0 - pr).max(1e-6)) } * (1.0 / (1.0 - ps)); no = p + if s.vol { nd * e } else { s.ng * if nd.dot(s.ng) > 0.0 { e } else { -e } }; } } }
            } else { let dd = if d.2 < 0.004 { V(d.0, d.1, 0.004).unit() } else { d }; let mut c = self.sky.at(dd, k == 0); if k == 0 { *depth = 1e9; let a = d.dot(self.sky.sun); if a > (1.0 - self.sunr * self.sunr * 0.5) { c += self.sky.e * (1.0 / (3.14159 * self.sunr * self.sunr)); } } add = c; end = true; }
            let mut g = w * add; if k > 0 { let m = g.0.max(g.1).max(g.2); if m > self.clampv { g = g * (self.clampv / m); } } out += g; if end { break; } w = nw; o = no; d = nd; if k >= 1 { let q = w.0.max(w.1).max(w.2).min(0.95); if r.u() >= q { break; } w = w * (1.0 / q); }
        }
        if let Some((t, g)) = air { out = out * t + g; } out
    }
}
fn main() {
    let a: Vec<String> = std::env::args().collect(); let mut k: HashMap<String, Vec<f32>> = HashMap::new(); for l in std::fs::read_to_string(&a[2]).unwrap().lines() { let mut p = l.split_whitespace(); if let Some(n) = p.next() { k.insert(n.into(), p.filter_map(|x| x.parse().ok()).collect()); } }
    let g = |n: &str, d: &[f32]| k.get(n).cloned().unwrap_or(d.to_vec()); let one = |n: &str, d: f32| g(n, &[d])[0]; let vv = |x: Vec<f32>| V(x[0], x[1], x[2]);
    let t0 = std::time::Instant::now(); let sc = Scene::read(&a[1]); let t1 = t0.elapsed().as_secs_f32();
    let (az, el) = { let s = g("sun", &[200.0, 40.0]); (s[0].to_radians(), s[1].to_radians()) }; let mut sky = Sky::new(V(az.cos() * el.cos(), az.sin() * el.cos(), el.sin()), vv(g("star", &[20.0, 19.6, 18.4])), one("thick", 1.0), one("haze", 0.12), one("cloud", 0.22)); sky.airlit = one("airlit", 1.0); sky.wind = one("cloudseed", 0.0);
    let (w, h) = { let s = g("size", &[1600.0, 1000.0]); (s[0] as usize, s[1] as usize) }; let eye = vv(g("eye", &[0.0, -10.0, 2.0])); let f = (vv(g("look", &[0.0, 0.0, 2.0])) - eye).unit(); let r = f.cross(V(0.0, 0.0, 1.0)).unit(); let c = Cam { eye, f, r, u: r.cross(f), tan: (one("fov", 60.0).to_radians() * 0.5).tan(), lens: one("lens", 0.0), focus: one("focus", 10.0) };
    let spp = one("spp", 16.0) as usize; let job = Job { sc: &sc, sky: &sky, sunr: one("sunr", 0.00465), bounces: one("bounces", 5.0) as usize, clampv: one("clamp", 12.0) * 1.0, time: one("time", 0.0), engine: one("engine", 0.0) > 0.0 }; let seed = one("seed", 1.0) as u64;
    let out = Mutex::new(vec![0f32; w * h * 4]); let next = AtomicUsize::new(0);
    std::thread::scope(|q| { for _ in 0..one("threads", 4.0) as usize { q.spawn(|| loop { let y = next.fetch_add(1, Ordering::Relaxed); if y >= h { break; } let mut row = vec![0f32; w * 4]; for x in 0..w { let mut r = Rng::new((y * w + x) as u64, seed); let mut s = V::all(0.0); let mut dm = 0.0; let (ox, oy) = (r.u(), r.u());
        for i in 0..spp { let (jx, jy) = ((ox + i as f32 * 0.7548777).fract(), (oy + i as f32 * 0.5698403).fract()); let tri = |u: f32| if u < 0.5 { (2.0 * u).sqrt() - 1.0 } else { 1.0 - (2.0 - 2.0 * u).sqrt() }; let px = ((x as f32 + 0.5 + tri(jx)) / w as f32 * 2.0 - 1.0) * c.tan; let py = (1.0 - (y as f32 + 0.5 + tri(jy)) / h as f32 * 2.0) * c.tan * h as f32 / w as f32; let d = c.f + c.r * px + c.u * py; let (mut o, mut dir) = (c.eye, d.unit()); if c.lens > 0.0 { let q = c.lens * r.u().sqrt(); let t = 6.2831853 * r.u(); let off = c.r * (q * t.cos()) + c.u * (q * t.sin()); dir = (d * c.focus - off).unit(); o = c.eye + off; } let mut dp = 0.0; let v = job.path(o, dir, &mut r, &mut dp); if v.0.is_finite() && v.1.is_finite() && v.2.is_finite() { s += v; } dm += dp.min(1e6); }
        let k = 1.0 / spp as f32; row[x * 4] = s.0 * k; row[x * 4 + 1] = s.1 * k; row[x * 4 + 2] = s.2 * k; row[x * 4 + 3] = dm * k; } out.lock().unwrap()[y * w * 4..(y + 1) * w * 4].copy_from_slice(&row); }); } });
    let o = out.into_inner().unwrap(); let mut b = Vec::with_capacity(o.len() * 4 + 40); b.extend_from_slice(&(w as u32).to_le_bytes()); b.extend_from_slice(&(h as u32).to_le_bytes()); for v in [sky.e, sky.mean, V(sky.sun.2, 0.0, 0.0)] { for i in 0..3 { b.extend_from_slice(&v[i].to_le_bytes()); } } for v in &o { b.extend_from_slice(&v.to_le_bytes()); } std::fs::write(&a[3], b).unwrap();
    println!("read {:.1} s, drew {:.1} s, {} ground instances, {:.1} M triangles if none were shared", t1, t0.elapsed().as_secs_f32() - t1, sc.inst.len(), sc.tris as f64 / 1e6);
}
