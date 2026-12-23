// The picture: paths from the eye through true shapes, sun and sky by their own light, every bounce with its colour. No denoiser.
use crate::{air::*, m::*, noise::*, scene::*};
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};
#[derive(Clone, Copy, PartialEq)] pub enum Look { Full, /** one grey for all: is the light and shape right? */ Grey, /** colour alone in even light */ Flat }
pub struct Cam { pub eye: V, pub fwd: V, /** focal length on 36 mm wide film, mm */ pub lens: f32, /** opening, m, and distance of focus, m */ pub open: f32, pub focus: f32, pub w: usize, pub h: usize }
impl Cam { pub fn px(&self) -> f32 { 36.0 / self.lens / self.w as f32 } }
const G1: f32 = 0.7548777; const G2: f32 = 0.5698403;
/// Even points in the square for sample k, moved by a hash for each pixel and use.
#[inline] fn pair(k: u32, h: u32, use_: u32) -> (f32, f32) { let (a, b) = (bit(h, use_ * 2 + 1), bit(h, use_ * 2 + 2)); ((a + (k as f32 * G1).fract()).fract(), (b + (k as f32 * G2).fract()).fract()) }
#[inline] fn disc(u: f32, v: f32) -> (f32, f32) { let (r, a) = (u.sqrt(), v * 6.2831853); (r * a.cos(), r * a.sin()) }
#[inline] fn lobe(n: V, u: f32, v: f32) -> V { let (x, y) = disc(u, v); let (t, b) = basis(n); (t * x + b * y + n * (1.0 - u).max(0.0).sqrt()).unit() }
#[inline] pub fn fresnel(c: f32, n: f32) -> f32 { let g = (n * n - 1.0 + c * c).max(0.0).sqrt(); let a = (g - c) / (g + c); let b = (c * (g + c) - 1.0) / (c * (g - c) + 1.0); 0.5 * a * a * (1.0 + b * b) }
/// Rough matte share toward l and v (Oren and Nayar, the qualitative form with energy kept by Fujii): sigma 0..1.
#[inline] fn matte(n: V, l: V, v: V, sg: f32) -> f32 { let (a, b) = (n.dot(l).max(0.0), n.dot(v).max(1e-3)); let s = l.dot(v) - a * b; let t = if s > 0.0 { a.max(b).max(1e-3) } else { 1.0 }; let k = 1.0 / (3.14159265 + (1.5707963 - 0.6666667) * sg); (1.0 + sg * s / t).max(0.0) * k }
pub struct Out { pub rgb: Vec<f32>, pub rays: u64 }
pub fn draw(sc: &Scene, air: &Air, cam: &Cam, spp: u32, look: Look, water: V) -> Out {
    let (w, h) = (cam.w, cam.h); let right = cam.fwd.cross(V(0.0, 0.0, 1.0)).unit(); let up = right.cross(cam.fwd); let px = cam.px(); let (st, sb) = basis(air.sun); let rays = AtomicUsize::new(0); let tile = 16; let (tw, th) = ((w + tile - 1) / tile, (h + tile - 1) / tile);
    let tiles = par(tw * th, |q| { let (x0, y0) = (q % tw * tile, q / tw * tile); let (x1, y1) = ((x0 + tile).min(w), (y0 + tile).min(h)); let mut o = Vec::with_capacity(tile * tile); let mut nr = 0usize;
        for y in y0..y1 { for x in x0..x1 { let id = hash(x as i32, y as i32, 77, 1); let mut rng = Rng::new((y * w + x) as u64, 991); let mut sum = V::default();
            for k in 0..spp { let (a, b) = pair(k, id, 0); let tent = |u: f32| if u < 0.5 { (2.0 * u).sqrt() - 1.0 } else { 1.0 - (2.0 - 2.0 * u).sqrt() }; let (dx, dy) = (tent(a) * 0.95, tent(b) * 0.95); let dir = cam.fwd + right * ((x as f32 + 0.5 + dx - w as f32 * 0.5) * px) - up * ((y as f32 + 0.5 + dy - h as f32 * 0.5) * px);
                let (la, lb) = pair(k, id, 1); let (lx, ly) = disc(la, lb); let mut o = cam.eye + (right * lx + up * ly) * (cam.open * 0.5); let mut d = (cam.eye + dir * cam.focus - o).unit();
                if look == Look::Flat { nr += 1; if let Some(t) = sc.trace::<false>(o, d, 0.01, 1e6) { sum += sc.surf(&t, o, d).col; } else { sum += V::all(1.0); } continue; }
                let (mut l, mut t) = (V::default(), V::all(1.0)); let mut inside = false;
                for b in 0..12u32 { nr += 1; let hit = sc.trace::<false>(o, d, 1e-4, 1e6);
                    let Some(ht) = hit else { l += t * air.sky(d); break; };
                    let s = sc.surf(&ht, o, d);
                    if inside { t = t * (-(water * ht.t)).exp(); }
                    else if ht.t > 30.0 || b == 0 { let u = pair(k, id, 2 + b).0; let m = Air::place(o, d, ht.t, u); let lit = if ht.t > 150.0 { nr += 1; sc.trace::<true>(m, air.sun, 1e-3, 3e4).is_none() } else { true }; l += t * air.between(o, d, ht.t, u, lit as i32 as f32); t = t * air.thru(o, d, ht.t); }
                    let e = 2e-4 + ht.t * 2e-5;
                    if s.kind == Kind::Water { let n = 1.333; let c = -s.n.dot(d); let f = if inside { let q = 1.0 - n * n * (1.0 - c * c); if q <= 0.0 { 1.0 } else { fresnel(q.sqrt(), n) } } else { fresnel(c.max(0.0), n) };
                        if rng.u() < f { d = (d + s.n * (2.0 * c)).unit(); if d.dot(s.ng) < 0.0 { d = (d - s.ng * (d.dot(s.ng) * 1.02)).unit(); } o = s.p + s.ng * e; } else { let r = if inside { n } else { 1.0 / n }; let q = (1.0 - r * r * (1.0 - c * c)).max(0.0).sqrt(); d = (d * r + s.n * (r * c - q)).unit(); o = s.p - s.ng * e; inside = !inside; } continue; }
                    if s.back && s.kind == Kind::Ground { break; } // inside the rock: no light
                    let col = if look == Look::Grey { V::all(0.35) } else { s.col }; let v = -d; let sg = 0.7 * (1.0 - s.w); let (u1, u2) = pair(k, id, 20 + 2 * b); let (sx, sy) = disc(u1, u2); let sd = (air.sun + (st * sx + sb * sy) * air.width).unit();
                    // passes light: a leaf seen from its shaded side
                    let thin = s.kind == Kind::Leaf; let (cs, cg) = (s.n.dot(sd), s.ng.dot(sd)); let tr = if thin { V(col.0 * 0.75, col.1 * 0.95, col.2 * 0.45) } else { V::default() };
                    let sun = if inside { 1.0 - fresnel(air.sun.2, 1.333) } else { 1.0 };
                    if cg > 0.0 && cs > 0.0 { let q = s.p + s.ng * e; nr += 1; if sc.trace::<true>(q, sd, 1e-4, 3e4).is_none() { let mut z = air.beam(s.p.2) * sun; if inside { z = z * (-(water * ((-s.p.2).max(0.0) / air.sun.2.max(0.1)))).exp(); } l += t * z * col * (cs * matte(s.n, sd, v, sg)); } } else if thin && cg < 0.0 { let q = s.p - s.ng * e; nr += 1; if sc.trace::<true>(q, sd, 1e-4, 3e4).is_none() { l += t * air.beam(s.p.2) * tr * (-cs).max(0.0) * 0.3183; } }
                    let (u1, u2) = pair(k, id, 21 + 2 * b); let mut n = s.n; let mut f = col; let mut g = s.ng; if thin { let p = tr.lum() / (tr.lum() + col.lum()).max(1e-6); if rng.u() < p { n = -n; g = -g; f = tr * (1.0 / p.max(1e-3)); } else { f = col * (1.0 / (1.0 - p).max(1e-3)); } }
                    d = lobe(n, u1, u2); if d.dot(g) <= 0.0 { d = (d - g * (2.0 * d.dot(g))).unit(); } o = s.p + g * e; t = t * f; if b > 2 { let p = t.0.max(t.1).max(t.2).min(0.97); if rng.u() > p { break; } t = t * (1.0 / p); } }
                sum += l; }
            o.push((x, y, sum * (1.0 / spp as f32))); } }
        rays.fetch_add(nr, Relaxed); o });
    let mut rgb = vec![0f32; w * h * 3]; for t in tiles { for (x, y, c) in t { let i = (y * w + x) * 3; rgb[i] = c.0; rgb[i + 1] = c.1; rgb[i + 2] = c.2; } } Out { rgb, rays: rays.load(Relaxed) as u64 }
}
/// Linear floats, little-endian: width, height, then rgb rows from the top.
pub fn save(path: &str, w: usize, h: usize, d: &[f32]) { let mut b = Vec::with_capacity(8 + d.len() * 4); b.extend((w as u32).to_le_bytes()); b.extend((h as u32).to_le_bytes()); for x in d { b.extend(x.to_le_bytes()); } if let Some(p) = std::path::Path::new(path).parent() { let _ = std::fs::create_dir_all(p); } std::fs::write(path, b).expect("write picture"); }
