// The rock put into places: the lake and the valley of `photo-real` with their walls as crags, and one wall for each kind of rock seen from 5 km to 2 m.
use crate::{air::*, crag::*, draw::*, m::*, mass::*, net::*, noise::*, relief::*, scene::*, valley::*};
use std::sync::Mutex;
static MADE: Mutex<Vec<(u32, Relief)>> = Mutex::new(vec![]);
pub fn env(n: &str, d: f32) -> f32 { std::env::var(n).ok().and_then(|x| x.parse().ok()).unwrap_or(d) }
/// Way toward the sun used by snow and stains: set before a place is built.
pub static SUN: Mutex<V> = Mutex::new(V(-0.6, -0.5, 0.62));
/// A massif behind a foot line of `photo-real`: its crest line sets how wide it is, and so how high its slopes can meet.
pub fn shape(w: &mut Wall) {
    let k = w.top / 500.0; let n = 200; let pts: Vec<(V, V, f32)> = (0..=n).map(|i| { let s = w.len * i as f32 / n as f32; let (p, q) = w.place(s); (p, q, w.crest(s)) }).collect(); let deep = 1.25 * w.top + 150.0;
    let (mut a, mut b) = (V::all(1e9), V::all(-1e9)); for (p, q, _) in &pts { for d in [0.0, deep] { let c = *p + *q * d; a = a.min(c); b = b.max(c); } }
    let g = env("GRID", 6.0) * if w.top > 1200.0 { 2.0 } else { 1.0 }; let seed = w.seed; let t = std::time::Instant::now(); let me = &*w; let inside = |x: f32, y: f32| { let (s, d) = me.near(x, y); if s <= 0.5 || s >= me.len - 0.5 { return -1.0; } let half = 0.5 * (me.crest(s) / 1.35 + 60.0) * 1.15; let end = (s.min(me.len - s) / 260.0).min(1.0); let i = -d; if i <= 0.0 { i } else { i.min(2.0 * half * end - i) } };
    let to = { let (p, _) = w.place(w.len * 0.5); let (q, _) = w.place(w.len * 0.5 + 1.0); (q - p).unit() }; let lie = Lie { to, dip: w.st.dip * 1.5, fold: 0.0, wave: 300.0, seed: seed * 7 }; let unit = layers(0, seed + 3, -900.0, 4200.0, k.max(1.0).powf(0.8));
    let r = Relief::new(&Plan { x: (a.0 - 30.0, b.0 + 30.0), y: (a.1 - 30.0, b.1 + 30.0), g, inside: &inside, base: w.base - 25.0, cut: env("CUT", 14.0), seed: seed + 900, lie, unit, fault: [to.1.atan2(to.0) + 1.25, to.1.atan2(to.0) + 1.95] });
    // where its gullies come out, fans of fallen stone lie
    let mut cut: Vec<Couloir> = vec![]; let m = (w.len / 6.0) as usize; let a: Vec<f32> = (0..m).map(|i| { let s = i as f32 * 6.0; let (p, q) = w.place(s); (1..5).map(|d| { let c = p + q * (d as f32 * 6.0); r.drains(c.0, c.1) }).fold(0.0, f32::max) }).collect();
    for i in 2..m.max(4) - 2 { let v = a[i]; if v > 9000.0 * k && (1..=8).all(|d| a[i.max(d) - d] <= v && a[(i + d).min(m - 1)] <= v) { let s = i as f32 * 6.0; let (p, q) = w.place(s); let c = (26.0 * (v / 10000.0).powf(0.36)).min(110.0 * k.min(1.6)); cut.push(Couloir { at: (p.0 + q.0 * 14.0, p.1 + q.1 * 14.0), s, w: 20.0, a: 40.0, cone: c }); } }
    eprintln!("massif {}: {} x {}, {:.0} m high, {} gullies, {:.1} s", seed, r.w, r.h, r.hi - r.lo, cut.len(), t.elapsed().as_secs_f32()); w.cut = cut; MADE.lock().unwrap().push((seed, r));
}
/// Stands in for `valley::walls`.
pub fn walls(b: &mut Build, list: &[Wall], px: f32, hfov: f32) {
    let t = std::time::Instant::now(); let mut made = MADE.lock().unwrap(); let mut all = vec![]; for w in list { let i = made.iter().position(|m| m.0 == w.seed).expect("wall was shaped"); let r = made.swap_remove(i).1; all.push(Crag { under: w.base - 60.0, mass: Mass::new(r, LIMESTONE, w.seed + 40), tone: TONES[0], snow: sat(0.62 + w.snow), green: env("GREEN", 480.0), sun: *SUN.lock().unwrap() }); } drop(made);
    let eye = V(0.0, 0.0, env("EYE", 3.0)); let all = All(all); let f = Fan::new(eye, 0.0, hfov * 0.54, env("LO", 0.0), env("HI", 0.62), px, 2.6, 1.2, env("NEAR", 150.0), env("FAR", 11500.0)); let s = skin(&f, &all); eprintln!("rock: {} x {} ways, {:.2} M corners, {:.1} M questions, {:.1} s", f.az.len(), f.el.len(), s.pos.len() as f32 / 1e6, s.asked as f32 / 1e6, t.elapsed().as_secs_f32());
    put(b, &s, &|p, n, fp| all.paint(p, n, fp)); eprintln!("rock painted {:.1} s", t.elapsed().as_secs_f32());
}
/// One wall about a kilometre and a half long on open ground, facing the eye down the y axis: the middle of its foot is at (0, 0).
pub fn wall(kind: usize, sun: V) -> All {
    let rock = [LIMESTONE, GRANITE, SANDSTONE, SCHIST, BASALT][kind]; let seed = [5u32, 12, 21, 33, 47][kind]; let top = [560.0f32, 680.0, 330.0, 480.0, 210.0][kind]; let lie = match kind { 0 => Lie { to: V(1.0, 0.0, 0.0), dip: 0.14, fold: 0.0, wave: 300.0, seed }, 1 => Lie { to: V(0.8, 0.6, 0.0), dip: 0.10, fold: 0.0, wave: 300.0, seed }, 2 => Lie { to: V(0.9, 0.44, 0.0), dip: 0.035, fold: 0.0, wave: 300.0, seed }, 3 => Lie { to: V(0.95, 0.31, 0.0), dip: 0.42, fold: 34.0, wave: 210.0, seed }, _ => Lie { to: V(1.0, 0.0, 0.0), dip: 0.05, fold: 0.0, wave: 300.0, seed } };
    let deep = top * 1.9; let line = move |x: f32| 70.0 * gn(V(x / 420.0, 0.5, 0.5), seed + 60) + 26.0 * gn(V(x / 130.0, 0.5, 0.5), seed + 61); let inside = move |x: f32, y: f32| { let a = y - line(x); let e = 900.0 - x.abs(); a.min(deep - a).min(e) };
    let unit = layers(kind, seed + 3, -900.0, 2600.0, 1.0); let r = Relief::new(&Plan { x: (-960.0, 960.0), y: (-110.0, deep + 60.0), g: env("GRID", 5.0), inside: &inside, base: -12.0, cut: [14.0, 21.0, 19.0, 11.0, 15.0][kind], seed: seed + 900, lie, unit, fault: [1.25, 1.95] });
    All(vec![Crag { under: -40.0, mass: Mass::new(r, rock, seed + 40), tone: TONES[kind], snow: [0.35, 0.30, 0.0, 0.0, 0.0][kind], green: [150.0, 120.0, -50.0, 330.0, 400.0][kind], sun }])
}
/// The ground before a wall: scree falling away from its foot, then open turf.
fn floor(x: f32, y: f32, fp: f32, kind: usize) -> (f32, V) { let s = 990 + kind as u32; let a = 95.0 + 30.0 * gn(V(x / 210.0, 0.5, 0.5), s) + 22.0 * gn(V(x / 70.0, 0.5, 0.5), s + 1); let up = (y + a * 1.6).max(0.0) * 0.62; let tal = smooth(0.0, 14.0, up); let p = V(x, y, 0.5); let g = grain(p, 2.2, fp, s + 2); let t = fbm(p * (1.0 / 30.0), 0.65, fp / 30.0, s + 3); let far = -y; let z = up.min(80.0) - 9.0 - 0.10 * (far - 100.0).max(0.0).min(900.0) * 0.5 + 14.0 * smooth(300.0, 900.0, far) * gn(V(x / 260.0, y / 260.0, 0.5), s + 4) + 1.2 * t + 0.5 * tal * g + 0.10 * fbm(p * 0.7, 0.6, fp * 0.7, s + 5);
    let k = &TONES[kind]; let scree = mix(k.skin, k.fresh, 0.30) * (1.0 + 0.8 * g + 0.3 * t); let dry = kind == 2; let turf = if dry { mix(V(0.24, 0.135, 0.075), V(0.14, 0.115, 0.055), smooth(0.0, 0.4, g + t)) } else { mix(V(0.070, 0.082, 0.030), V(0.130, 0.112, 0.055), sat(0.45 + 0.9 * t)) } * (1.0 + 0.55 * g); (z, mix(turf, scree, smooth(0.25, 0.75, tal + 0.5 * t))) }
/// A look at the wall: from `far` metres to the point aimed at; `el` rows of sky and ground follow the lens.
pub struct Shot { pub cam: Cam, pub scene: Scene, pub air: Air, pub work: String }
/// Where the eye looks and stands for a way out of `far` metres; along one line, so that shots and clips fit together.
pub fn stand(all: &All, far: f32, aim: V) -> (V, V) { let _ = all; let up = 0.10 * far; let e = V(aim.0 - 0.30 * far, aim.1 - 0.95 * far, aim.2 - up.min(aim.2 * 0.75 + 4.0) + if far > 900.0 { 0.02 * far } else { 0.0 }); let d = (aim - e).unit(); let _ = d; (e, (aim - e).unit()) }
/// First rock met from o along d.
pub fn hit(all: &All, o: V, d: V, far: f32, fp: f32) -> Option<f32> { let mut t = 0.0; while t < far { let a = all.at(o + d * t, fp); if a.v > 0.0 { return Some(t); } t += a.safe.max(fp); } None }
pub fn picture(all: &All, kind: usize, eye: V, fwd: V, w: usize, h: usize, lens: f32, cell: f32, sun: V, ground: bool) -> Shot {
    let t = std::time::Instant::now(); let px = 36.0 / lens / w as f32; let c = px * cell; let half = (18.0 / lens).atan(); let vh = (18.0 / lens * h as f32 / w as f32).atan(); let mid = fwd.0.atan2(fwd.1); let e = fwd.2.asin(); let mut b = Build::default(); let first = hit(all, eye, fwd, 9000.0, 0.05).unwrap_or(1000.0);
    let f = Fan::new(eye, mid, half * 1.06, (e - vh * 1.1).max(-1.4), (e + vh * 1.1).min(1.4), c, half + 0.7, (e + vh + 0.6).min(1.5), (first * 0.25).min(300.0).max(0.2), (first * 3.0).max(1800.0) + 1500.0); let s = skin(&f, all); let n = s.pos.len(); put(&mut b, &s, &|p, n, fp| all.paint(p, n, fp));
    if ground { let mut az = vec![]; let mut a = -2.6f32; while a < 2.6 { az.push(a); a += c * if a.abs() < half * 1.1 { 1.2 } else { 8.0 }; } let mut rr = vec![]; let mut r = 1.0f32; while r < 9000.0 { rr.push(r); r *= 1.0 + c * 2.0; } let (gw, gh) = (az.len(), rr.len()); let rows = par(gh, |j| az.iter().map(|a| { let r = rr[j]; let a = a + mid; let (x, y) = (eye.0 + r * a.sin(), eye.1 + r * a.cos()); let (z, q) = floor(x, y, r * c, kind); (V(x, y, z.min(eye.2 - 0.0 * r).min(if r < 40.0 { eye.2 - 1.5 } else { 1e9 })), code(q, 0.0)) }).collect::<Vec<_>>()); let (mut p, mut q) = (vec![], vec![]); for r in rows { for v in r { p.push(v.0); q.push(v.1); } } b.sheet(gw, gh, &p, &q, false, Kind::Ground, |_| true); }
    let scene = b.done(); let fp = first * c; let (l, nz) = all.0[0].mass.work(fp); let work = format!("{:.2} M corners, {:.1} questions a corner, {l} block sizes, {nz} noises, first rock {first:.1} m, {:.1} s", n as f32 / 1e6, s.asked as f32 / n.max(1) as f32, t.elapsed().as_secs_f32());
    let mut air = Air::new(1500.0, sun, V::all(1.0), 2.0e-5, 1200.0); air.cirrus = 0.10; Shot { cam: Cam { eye, fwd, lens, open: (first * 0.0006).min(0.0025), focus: first, w, h }, scene, air, work }
}
/// The sun `away` degrees round from behind the eye, `el` degrees high.
pub fn sun_at(fwd: V, away: f32, el: f32) -> V { let (a, e) = (away.to_radians(), el.to_radians()); let b = (-fwd.0).atan2(-fwd.1) + a; V(b.sin() * e.cos(), b.cos() * e.cos(), e.sin()) }
