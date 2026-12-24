//! Bare legs and feet: horn plates in front, small round scales behind, pads under the toes, claws that grow from the last joint.
use crate::{m::*, mesh::*};
#[derive(Clone, Debug)]
pub struct Foot { /** Half thickness of the shank. */ pub r: f32, /** Toe lengths without claw: inner, middle, outer, hind. */ pub toes: [f32; 4], /** Angles from straight ahead. */ pub spread: [f32; 4], pub claw: f32, pub curve: f32, /** 0 none, 1 full web between the front toes. */ pub web: f32, /** Front plates on the shank. */ pub plates: f32, pub toe_r: f32, /** Outer and middle toes grown together over this share (kingfishers). */ pub joined: f32 }
#[derive(Clone, Copy, Debug)]
pub struct Stance { pub ankle: V, pub foot: V, pub ahead: V, /** Twig held: a point on its middle line, its way, its radius. */ pub perch: Option<(V, V, f32)>, /** 0 toes spread flat .. 1 drawn into a ball. */ pub curl: f32, pub side: f32 }
fn plates(n: f32, deep: f32) -> impl Fn(f32, f32) -> f32 { move |u, v| {
    // v 0 in front. Plates overlap downward: each is thickest at its lower edge
    let d = (v - v.round()).abs(); let front = 1.0 - smooth(0.17, 0.24, d); let k = u * n; let t = k - k.floor();
    let plate = deep * (t.powf(1.6) - 0.5) - deep * 1.4 * smooth(0.93, 1.0, t);
    // behind: round scales in a net
    let (a, b) = (v * 13.0, u * n * 2.2); let row = b.floor(); let (x, y) = (a + 0.5 * (row as i32 & 1) as f32, b - row - 0.5); let x = x - x.floor() - 0.5; let net = deep * 0.55 * (1.0 - smooth(0.15, 0.55, (x * x + y * y).sqrt()) * 1.8);
    1.0 + plate * front + net * (1.0 - front) } }
pub fn leg(f: &Foot, s: &Stance, out: &mut Mesh) {
    let r = f.r; let fwd = s.ahead; let knee = s.ankle; let down = (s.foot - knee).unit(); let back = -fwd;
    let n = plates(f.plates, 0.055);
    let up = knee - down * (r * 5.0) + fwd * (r * 1.5);
    out.tube(&[(up, r * 1.5), (knee + back * (r * 0.35), r * 1.42), (knee + down * (r * 3.0), r * 1.06), (mix(knee, s.foot, 0.5), r * 0.92), (mix(knee, s.foot, 0.88), r * 1.02), (s.foot - down * (r * 0.6), r * 1.32)], fwd, 260, 40, Kind::Leg, &n);
    let up_v = V(0.0, 0.0, 1.0);
    let mut ends: Vec<Vec<V>> = vec![];
    for t in 0..4 {
        let ang = f.spread[t] * -s.side * if t == 3 { 1.0 } else { 1.0 }; let (c, si) = (ang.cos(), ang.sin()); let left = up_v.cross(fwd).unit(); let dir = (fwd * c + left * si).unit(); let len = f.toes[t]; if len <= 0.0 { ends.push(vec![]); continue; }
        let tr = f.toe_r * if t == 3 { 0.9 } else { 1.0 }; let joints = 11; let mut p: Vec<(V, f32)> = vec![];
        let place = |d: f32| -> V { match s.perch {
            Some((o, axis, pr)) => { // round the twig: forward toes over the front, hind toe over the back
                let axis = axis.unit(); let along = dir.dot(axis); let across = (dir - axis * along).unit(); let ra = pr + tr * 0.9; let hub = o + axis * (s.foot - o).dot(axis); let th = d * (1.0 - along * along).sqrt().max(0.55) / ra; let topv = (up_v - axis * up_v.dot(axis)).unit(); hub + axis * (along * d * 0.8) + topv * (ra * th.cos()) + across * (ra * th.sin()) }
            None => { let k = s.curl; let bend = k * 2.4; let x = d / len; let a = bend * x; let arch = 0.10 * len * (std::f32::consts::PI * (x * 1.15).min(1.0)).sin() * (1.0 - k); let flat = if bend > 0.01 { (dir * (a.sin()) - up_v * (1.0 - a.cos())) * (len / bend) } else { dir * d }; s.foot + flat + up_v * (tr * 0.9 + arch) } } };
        for j in 0..=joints { let x = j as f32 / joints as f32; let pad = 1.0 + 0.16 * (x * if t == 3 { 1.0 } else { 3.0 } * std::f32::consts::TAU + 0.6).cos(); p.push((place(x * len), tr * (1.12 - 0.42 * x) * pad)); }
        p[0].0 = mix(s.foot, p[0].0, 0.3); let np = plates((len / tr * 0.75).max(6.0), 0.05); let front = (p[0].0 - p[joints].0).cross(p[joints / 2].0 - p[0].0); let _ = front; let hubf = match s.perch { Some((o, axis, _)) => { let m = p[joints / 2].0; (m - o - axis.unit() * (m - o).dot(axis.unit())).unit() } None => up_v };
        out.tube(&p, hubf, 120, 20, Kind::Leg, &np);
        // claw: a horn cone that bends down
        let tip = p[joints].0; let way = (p[joints].0 - p[joints - 1].0).unit(); let nrm = (hubf - way * hubf.dot(way)).unit(); let cl = f.claw * if t == 3 { 1.1 } else if t == 1 { 1.05 } else { 0.92 }; let c: Vec<(V, f32)> = (0..8).map(|j| { let x = j as f32 / 7.0; let a = f.curve * x; (tip - way * (tr * 0.4) + nrm * (tr * 0.15) + (way * a.sin() - nrm * (1.0 - a.cos())) * (cl / f.curve), tr * 0.62 * (1.0 - x).powf(0.75) + 1e-6) }).collect(); out.tube(&c, nrm, 28, 14, Kind::Claw, &|_, v| 1.0 - 0.22 * smooth(0.3, 0.5, (v - v.round()).abs()));
        ends.push(p.iter().map(|x| x.0).collect());
    }
    if f.web > 0.0 { for (a, b) in [(0usize, 1usize), (1, 2)] { let (pa, pb) = (ends[a].clone(), ends[b].clone()); out.grid(24, 22, false, Kind::Web, &|u, v| { let reach = f.web * (1.0 - 0.20 * (std::f32::consts::PI * v).sin()); let x = u * reach * 0.97 * 11.0; let g = |p: &Vec<V>| { let i = (x as usize).min(10); mix(p[i], p[i + 1], x - i as f32) }; let q = mix(g(&pa), g(&pb), v); q - V(0.0, 0.0, 1.0) * (0.5 * f.toe_r * (1.0 - (std::f32::consts::PI * v).sin() * 0.3)) + V(0.0, 0.0, 1.0) * (0.12 * f.toe_r * (v * 31.0).sin() * (std::f32::consts::PI * v).sin()) }); } }
}
