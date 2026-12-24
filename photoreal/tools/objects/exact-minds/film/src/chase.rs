//! The ways of ending a chase, side by side for judges who are not told which is which; and one hunt out of the region's own plan.
use crate::{dolls, ras::*};
use rosse_exact_minds::{body::*, chase::*, company::*, digest, herd::*, plan::*, time::*};
use rosse_motion::{m::*, walk::*};
pub const FAWN: [f32; 3] = [0.50, 0.33, 0.20]; pub const PALE: [f32; 3] = [0.66, 0.50, 0.34]; pub const GREY: [f32; 3] = [0.30, 0.31, 0.34];
pub struct Played<'a> { pub run: &'a Run, pub i: usize, pub target: usize }
impl Track for Played<'_> {
    fn one(&self, s: i64) -> One { self.run.one(self.i, s.clamp(0, LONG)) }
    fn face(&self, s: i64) -> V { let s = s.clamp(0, LONG); if self.i == self.run.n { (self.run.one(self.target, s).p - self.run.one(self.i, s).p).flat().unit() } else { let a = TAU * chance(self.i as u64, 5); V(a.cos(), a.sin(), 0.0) } }
    fn mood(&self, st: i64) -> Order { let r = self.run; let mut o = Order::default(); let on = st >= r.burst; o.hurry = if on && st < r.over + 200 { 1.0 } else { 0.0 }; if self.i == r.n { if r.catch.is_some() && st > r.over + 60 { o.graze = 1.0; } } else if self.i == self.target && r.catch.is_some_and(|c| st > c.0 + 20) { o.lie = true; } else if !on { o.graze = 1.0; } else { o.alert = 1.0; } o }
}
/// Middle of the action, evened over a second and a half to each side. A formula too, so the camera is no less exact than what it sees.
pub fn eye_on(r: &dyn Fn(i64) -> V, s: i64) -> V { let mut p = O; let mut w = 0.0; for k in -9..=9i64 { let q = 1.0 - (k as f64 / 10.0).powi(2); p += r(s + k * 5) * q; w += q; } p * (1.0 / w) }
/// Paths from above in the last seconds, a dot each half second.
fn from_above(r: &Run, target: usize, w: usize, h: usize) -> Vec<u8> {
    let mut b = vec![235u8; 3 * w * h]; let (a, e) = (r.burst - 30, r.over + 45); let (mut lo, mut hi) = (V(1e9, 1e9, 0.0), V(-1e9, -1e9, 0.0));
    for st in a..=e { for i in [target, r.n] { let p = r.one(i, st).p; lo = V(lo.0.min(p.0), lo.1.min(p.1), 0.0); hi = V(hi.0.max(p.0), hi.1.max(p.1), 0.0); } }
    let k = ((w as f64 - 60.0) / (hi.0 - lo.0).max(1.0)).min((h as f64 - 60.0) / (hi.1 - lo.1).max(1.0)); let mid = (lo + hi) * 0.5; let at = |p: V| (w as f64 * 0.5 + (p.0 - mid.0) * k, h as f64 * 0.5 - (p.1 - mid.1) * k);
    let mut dot = |x: f64, y: f64, rad: f64, c: [u8; 3]| { let q = rad.ceil() as i64; for j in -q..=q { for i in -q..=q { if ((i * i + j * j) as f64) <= rad * rad { let (u, v) = (x as i64 + i, y as i64 + j); if u >= 0 && v >= 0 && (u as usize) < w && (v as usize) < h { let o = 3 * (v as usize * w + u as usize); b[o..o + 3].copy_from_slice(&c); } } } } };
    for i in 0..=r.n { let (c, big) = if i == target { ([190u8, 95, 20], 1.6) } else if i == r.n { ([30, 40, 70], 1.6) } else { ([205, 200, 190], 0.8) }; for st in a..e { let (p, q) = (at(r.one(i, st).p), at(r.one(i, st + 1).p)); for s in 0..12 { let t = s as f64 / 12.0; dot(p.0 + (q.0 - p.0) * t, p.1 + (q.1 - p.1) * t, big, c); } if big > 1.0 && (st - r.burst) % 15 == 0 { dot(p.0, p.1, if (st - r.burst) % 30 == 0 { 4.5 } else { 3.0 }, c); } } }
    for i in 0..(10.0 * k) as usize { dot(20.0 + i as f64, h as f64 - 18.0, 1.5, [0, 0, 0]); } // ten metres
    b
}
fn save(path: &str, w: usize, h: usize, b: &[u8]) { let p = format!("{path}.ppm"); let mut o = format!("P6\n{w} {h}\n255\n").into_bytes(); o.extend_from_slice(b); std::fs::write(&p, o).unwrap(); std::process::Command::new("ffmpeg").args(["-loglevel", "error", "-y", "-i", &p, &format!("{path}.png")]).status().unwrap(); std::fs::remove_file(p).unwrap(); }
/// Bodies of a run at a moment.
fn bodies(r: &Run, posers: &[(usize, Poser)], builds: &[Build], target: usize, t: T, near: V) -> Mesh { let mut m = Mesh::default(); for (k, (i, p)) in posers.iter().enumerate() { if (r.one(*i, t.step(30).0.clamp(0, LONG)).p - near).len() > 60.0 { continue; } let f = p.at(t); m.add(&dolls::walker(&builds[k], &f, if *i == r.n { GREY } else if *i == target { PALE } else { FAWN })); } m }
pub fn film(w: &Region, herd: u16, r: &Run, target: usize, first: i64, from: i64, to: i64, name: &str, sheet: bool, words: &[(&str, usize, usize, usize)]) {
    let gr = &w.ground; let land = |x: f64, y: f64| gr.at(x, y); let here: Vec<usize> = (0..=r.n).filter(|i| r.one(*i, 0).p.0 < 5e6).collect();
    let tr: Vec<Played> = here.iter().map(|i| Played { run: r, i: *i, target }).collect(); let l = &land;
    let ids: Vec<(Id, f64)> = here.iter().map(|i| if *i == r.n { let h = (Kind::Hunter, 0); let id = w.holder(h, 0, first); (id, 4.0) } else { let id = w.holder((Kind::Deer, herd), *i, first); (id, digest::age(id, first)) }).collect();
    let fresh: Vec<_> = ids.iter().map(|(id, a)| { let (id, a) = (*id, *a); move || digest::walker(id, a, l) }).collect(); let builds: Vec<Build> = fresh.iter().map(|f| f().b).collect();
    let posers: Vec<(usize, Poser)> = here.iter().zip(tr.iter().zip(&fresh)).map(|(i, (t, f))| (*i, Poser::new(t, *i as u64 * 13 + 5, f, l))).collect();
    let mid = |s: i64| { let s = s.clamp(0, LONG); let (a, b) = (r.one(target, s).p, r.one(r.n, s).p); (a * 0.6 + b * 0.4).flat() };
    let side = { let d = (mid(r.over) - mid(r.burst)).unit(); V(d.1, -d.0, 0.0) * 0.93 - d * 0.35 };
    let (vw, vh) = if sheet { (480, 270) } else { (1280, 720) }; let cam = |s: i64| { let c = eye_on(&mid, s); let e = c + side * 19.0; Cam { eye: V(e.0, e.1, l(e.0, e.1).max(l(c.0, c.1)) + 4.2), at: V(c.0, c.1, l(c.0, c.1) + 0.4), fov: if sheet { 24.0 } else { 34.0 } } };
    let shot = |t: T| { let s = t.step(30).0; let c = cam(s); let mut m = bodies(r, &posers, &builds, target, t, c.at); m.land(c.at.0, c.at.1, 260.0, 260, Mat::Earth, [0.40, 0.42, 0.20], l); paint(&m, &c, &Look { haze: 0.003, ..Look::default() }, vw, vh) };
    if sheet { // twenty pictures of the last six seconds and one after, and the paths from above
        let (cols, rows) = (4usize, 5usize); let mut b = vec![0u8; 3 * cols * vw * rows * vh]; for n in 0..cols * rows { let v = shot(T((r.over as i128 * 1000 / 30 - 5400 + n as i128 * 310) * SECOND / 1000)); let (cx, cy) = (n % cols, n / cols); for y in 0..vh { let o = 3 * ((cy * vh + y) * cols * vw + cx * vw); b[o..o + 3 * vw].copy_from_slice(&v[3 * y * vw..3 * (y + 1) * vw]); } }
        save(&format!("{name}-frames"), cols * vw, rows * vh, &b); save(&format!("{name}-above"), 1000, 800, &from_above(r, target, 1000, 800));
    } else { let mut reel = Reel::new(&format!("{name}.mp4"), vw, vh, 30, words, &[]); for s in from..to { if skip(s as usize) { continue; } reel.put(&[shot(T(s as i128 * SECOND / 30))]); } reel.done(); }
}
/// Twelve chases that end in a catch: three meetings, four ways. Names are letters in a mixed order; the key goes to a file of its own.
pub fn ends(out: &str) {
    let w = Region::new(9); let b = w.books.year(3); let mut key = String::new(); let mut n = 0; let order: Vec<usize> = { let mut o: Vec<usize> = (0..12).collect(); o.sort_by_key(|i| hash(4711, *i as u64)); o };
    for (q, h) in b.hunts.iter().filter(|h| h.caught).skip(1).step_by(2).take(3).enumerate() {
        let g = (Kind::Deer, h.prey.group); let f = h.at * 30; let e = w.at_encounter(g, f).unwrap(); let base = &e.hunt; let s = Herd { r: &w, g };
        // where a plan that knows nothing of the chase puts the end
        let d = (base.b - base.a).unit(); let end = base.a + turn(d, Z, 0.5 * (chance(h.seed, 91) - 0.5)) * (85.0 + 25.0 * chance(h.seed, 92)); let te = 14.0 + 3.0 * chance(h.seed, 93);
        for (k, way) in [Way::Free, Way::Field(end, te), Way::Nearest(end, te), Way::Told].iter().enumerate() {
            let mut hunt = base.clone(); hunt.way = *way; let mut r = hunt.solve(&s, f);
            // the free one is only fit to compare if it ends in a catch: take the first start where it happens to
            if k == 0 { for t in 1..400u64 { if r.catch.is_some() { break; } hunt.seed = hash(base.seed, t); r = hunt.solve(&s, f); } }
            let name = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L"][order[n]]; key += &format!("{name} meeting {q} {}\n", ["free", "field", "nearest", "told"][k]); println!("{name} caught {:?} burst {} over {}", r.catch.is_some(), r.burst, r.over);
            film(&w, g.1, &r, hunt.target, f, 0, 0, &format!("{out}/{name}"), true, &[]); n += 1;
        }
    }
    std::fs::write(format!("{out}/key.txt"), key).unwrap();
}
pub fn hunt(out: &str) {
    let w = Region::new(9); let b = w.books.year(3); let h = b.hunts.iter().filter(|h| h.caught).nth(3).unwrap(); let g = (Kind::Deer, h.prey.group); let f = h.at * 30; let e = w.at_encounter(g, f).unwrap(); let r = w.run(&e);
    film(&w, g.1, &r, e.hunt.target, f, (r.burst - 100).max(0), r.over + 130, &format!("{out}/hunt"), false, &[("A HUNT READ FROM THE PLAN: who and that it is caught are planned, where and when come from the chase", 24, 20, 20)]);
}
