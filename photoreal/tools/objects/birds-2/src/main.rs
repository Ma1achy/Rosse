//! birds-2 portrait KIND OUT.raw [how= az= rise= w= h= spp= fov= sun=az,el near= look=head|body bare=1 grey=1 coarse= wet= wear= fluff= band=]
use rosse_feathers::pigment::*;
use rosse_birds_2::{bird, kinds, m::*, mesh::*, place, sky::Sky, trace::*};
pub fn sun(az: f32, el: f32) -> V { let (a, e) = (az.to_radians(), el.to_radians()); V(a.cos() * e.cos(), a.sin() * e.cos(), e.sin()) }
struct Args(Vec<String>);
impl Args { fn s(&self, n: &str, d: &str) -> String { self.0.iter().find_map(|x| x.strip_prefix(&format!("{n}=")).map(|v| v.to_string())).unwrap_or(d.into()) } fn f(&self, n: &str, d: f32) -> f32 { self.s(n, "").parse().unwrap_or(d) } fn pair(&self, n: &str, d: (f32, f32)) -> (f32, f32) { let s = self.s(n, ""); let mut i = s.split(',').filter_map(|x| x.parse().ok()); match (i.next(), i.next()) { (Some(a), Some(b)) => (a, b), _ => d } } }
fn main() {
    let a = Args(std::env::args().collect()); let t0 = std::time::Instant::now();
    match a.0[1].as_str() {
        "portrait" => {
            let k = kinds::find(&a.0[2]); let r = k.record(); let mut q = k.posture(&a.s("how", "")); q.bare = a.f("bare", 0.0) > 0.0; q.mood.coarse = a.f("coarse", 1.0); q.mood.wet = a.f("wet", q.mood.wet); q.mood.wear = a.f("wear", q.mood.wear); q.mood.fluff = a.f("fluff", q.mood.fluff); q.mood.moult = a.f("moult", 0.0); q.mood.seed = a.f("seed", 1.0) as u64;
            let b = bird::build(&*k, &r, &q, 0); let (vol, mid) = b.body.weigh(60); eprintln!("{}: {} feathers, {} barbs, {} strips, {:.0} MB; flesh {:.1} cm3, middle {:.4} ahead of the feet; built {:.1?}", r.name, b.plume.feathers.len(), b.plume.barbs.len(), b.plume.strips(), b.plume.bytes() as f32 / 1e6, vol * 1e6, mid.0 - 0.5 * (q.legs[0].1 .0 + q.legs[1].1 .0), t0.elapsed());
            let (lo, hi) = { let (mut l, mut h) = (V::all(1e9), V::all(-1e9)); for p in b.plume.pts.iter().map(|p| p.p).chain(b.mesh.p.iter().copied()) { l = l.min(p); h = h.max(p); } (l, h) };
            let head = b.body.head.out(V(0.15 * r.H, 0.0, -0.02 * r.H)); let H = r.H;
            let (sa, se) = a.pair("sun", (40.0, 35.0)); let mut w = World::new(Sky::new(sun(sa, se), V(1.0, 0.98, 0.93) * 10.0, 1.0, 0.12, 0.0)); w.sun_size = 0.0047 * a.f("soft", 1.0); w.map = a.f("map", 0.0) > 0.0; w.grey = a.f("grey", 0.0) > 0.0 || q.bare; w.bands = match a.s("band", "vis").as_str() { "nir" => NEAR_IR, "uv" => ULTRAVIOLET, _ => VISIBLE };
            w.add(b, &*k); k.record(); if a.s("on", "twig") == "twig" && q.feet && q.perch.is_none() { let mut m = Mesh::default(); let s = r.foot.r * 5.0; let _ = s; let rad = a.f("twig", 0.010); let p: Vec<(V, f32)> = (0..7).map(|i| { let x = i as f32 - 3.0; (V(x * 0.06 * 0.3, x * 0.06, -rad + 0.0 + 0.0015 * (x * 1.7).sin()), rad) }).collect(); place::twig(&mut m, &p, 3); w.mesh.join(m); }
            if let Some((o, ax, rad)) = q.perch { let mut m = Mesh::default(); let p: Vec<(V, f32)> = (0..9).map(|i| { let x = i as f32 - 4.0; (o + ax.unit() * (x * 0.5 * r.L.max(0.06)) + V(0.0, 0.0, -0.004 * x * x * rad), rad * 0.97) }).collect(); place::twig(&mut m, &p, 5); w.mesh.join(m); }
            if a.s("on", "") == "water" { w.water = Some(place::Water { z: a.f("line", 0.0), murk: 2.0, rough: 0.25, seed: 1.0, rings: vec![] }); }
            w.back = Some(|d: V| { let k = fbm(V(d.0 * 3.0, d.1 * 3.0, d.2 * 5.0), 3); if d.2 < 0.30 + 0.2 * k { V(0.055, 0.075, 0.035) * (1.0 + 0.8 * k) } else { V::all(-1.0) } });
            w.done(); eprintln!("tree {:.0} MB, {:.1?}", w.bytes() as f32 / 1e6, t0.elapsed());
            let az = a.f("az", 75.0).to_radians(); let rise = a.f("rise", 6.0).to_radians(); let (wd, ht) = (a.f("w", 1600.0) as usize, a.f("h", 1067.0) as usize); let d = V(az.cos() * rise.cos(), az.sin() * rise.cos(), rise.sin());
            let headed = a.s("look", "body") == "head"; let (c, rad) = if headed { (head, 1.05 * H) } else { ((lo + hi) * 0.5, 0.5 * ((hi.2 - lo.2) * 1.12).max((hi.0 - lo.0) * 1.12 * ht as f32 / wd as f32)) }; let rad = rad * a.f("near", 1.0); let c = c + V(a.f("dx", 0.0), a.f("dy", 0.0), a.f("dz", 0.0)); let fov = a.f("fov", 9.0); let dist = rad / ((0.5 * fov.to_radians()).tan() * ht as f32 / wd as f32);
            let e = w.eyes[0][if az >= 0.0 && az < 3.1416 { 0 } else { 1 }].c; let eye = c + d * dist; let l = Lens { eye, look: c, fov, open: a.f("open", if headed { 0.02 } else { 0.03 }) * rad * 1.2, focus: (e - eye).dot((c - eye).unit()), w: wd, h: ht, spp: a.f("spp", 32.0) as usize, seed: 1 };
            let px = w.render(&l); w.save(&a.0[3], &l, &px); eprintln!("done {:.1?}", t0.elapsed()); }
        x => panic!("unknown {x}") } }
