//! Sows the body's feathers tract by tract and lays them; sets the tail; lets the coat pass over and under the shut wing.
use rosse_feathers::{lie::*, plume::*, vane::*, wing};
use crate::{body::*, m::*, mesh::*};

/// Where a feather is rooted, in measures that move with the bird.
#[derive(Clone, Copy, Debug)]
pub struct Site { /** Trunk measure: x 0 tail base .. 1 breast, y out (always +), z up; trunk length = 1. */ pub body: V, /** Skull measure, eye at 0, y out. */ pub head: V, /** Shares of trunk, neck, head, thigh, tail. */ pub tag: [f32; 5], /** Along the neck, and nape (+1) to throat (-1). */ pub neck: (f32, f32), pub normal: V, /** Shut wing over it, 0..1. */ pub under: f32, pub side: f32 }
#[derive(Clone, Copy, Debug)]
pub struct Tract { pub id: u16, pub len: f32, /** Half width over length. */ pub slim: f32, /** Distance between roots. */ pub space: f32, /** Height of the coat over the skin at a feather's tip. */ pub coat: f32, pub bed: f32, pub make: Make, pub mess: f32, pub follow: f32, pub tip: f32, pub camber: f32, /** Lies over the shut wing. */ pub over: f32 }
/// Body tracts, shared numbering.
pub const CROWN: u16 = 20; pub const FACE: u16 = 21; pub const LORE: u16 = 22; pub const NAPE: u16 = 23; pub const THROAT: u16 = 24; pub const BREAST: u16 = 25; pub const BELLY: u16 = 26; pub const FLANK: u16 = 27; pub const MANTLE: u16 = 28; pub const SCAPULAR: u16 = 29; pub const RUMP: u16 = 30; pub const OVERTAIL: u16 = 31; pub const UNDERTAIL: u16 = 32; pub const THIGH: u16 = 33; pub const PLUME: u16 = 34; pub const DISC: u16 = 35; pub const RUFF: u16 = 36; pub const FORENECK: u16 = 37;
#[derive(Clone, Copy, Debug)]
pub struct Mood { /** 1 at ease, below tight, above fluffed. */ pub fluff: f32, pub wet: f32, pub wear: f32, /** Share of body feathers in growth. */ pub moult: f32, /** Spacing of barbs against the true one. */ pub coarse: f32, pub seed: u64 }
impl Default for Mood { fn default() -> Self { Mood { fluff: 1.0, wet: 0.0, wear: 0.05, moult: 0.0, coarse: 1.0, seed: 1 } } }

/// Points of the shut wings, hashed, to ask how near the wing is.
pub struct Cover { cell: f32, map: std::collections::HashMap<(i32, i32, i32), Vec<V>>, pub thick: f32, soft: f32 }
impl Cover {
    pub fn none() -> Cover { Cover { cell: 1.0, map: Default::default(), thick: 0.0, soft: 1.0 } }
    pub fn new(feet: Vec<V>, soft: f32, thick: f32) -> Cover { let cell = soft; let mut map: std::collections::HashMap<(i32, i32, i32), Vec<V>> = Default::default(); for p in feet { map.entry(((p.0 / cell).floor() as i32, (p.1 / cell).floor() as i32, (p.2 / cell).floor() as i32)).or_default().push(p); } Cover { cell, map, thick, soft } }
    pub fn at(&self, p: V) -> f32 { if self.map.is_empty() { return 0.0; } let k = ((p.0 / self.cell).floor() as i32, (p.1 / self.cell).floor() as i32, (p.2 / self.cell).floor() as i32); let mut d = f32::MAX; for i in -1..=1 { for j in -1..=1 { for l in -1..=1 { if let Some(v) = self.map.get(&(k.0 + i, k.1 + j, k.2 + l)) { for q in v { d = d.min((*q - p).len()); } } } } } 1.0 - smooth(0.25 * self.soft, self.soft, d) }
}
pub fn site(b: &Body, p: V, n: V, under: f32) -> Site { let t = b.trunk.local(p) * (1.0 / b.L); let h = b.head.local(p) * (1.0 / b.H); let side = if t.1 * 0.5 + h.1 >= 0.0 { 1.0 } else { -1.0 }; let tag = b.tags(p); let side = if tag[2] > 0.5 { if h.1 >= 0.0 { 1.0 } else { -1.0 } } else if t.1 >= 0.0 { 1.0 } else { -1.0 }; Site { body: V(t.0, t.1.abs(), t.2), head: V(h.0, h.1.abs(), h.2), tag, neck: b.on_neck(p, n), normal: n, under, side } }

pub fn sow(b: &Body, skin: &Mesh, cover: &Cover, bill: &(dyn Fn(V) -> bool + Sync), mood: &Mood, tract: &(dyn Fn(&Site) -> Option<Tract> + Sync), who: u16) -> Plume {
    // darts by area, nearest first come: the spacing is the tract's own
    let mut area = vec![0.0f64]; for t in &skin.f { let (p, q, r) = (skin.p[t[0] as usize], skin.p[t[1] as usize], skin.p[t[2] as usize]); area.push(area.last().unwrap() + 0.5 * (q - p).cross(r - p).len() as f64); }
    let whole = *area.last().unwrap(); let mut r = Rng::new(mood.seed, 0x50);
    let least = 0.0006f32.max(b.L * 0.004); let tries = ((whole / (least * least) as f64) * 5.0) as usize; let tries = tries.min(900_000);
    let cand: Vec<(V, u32)> = (0..tries).map(|_| { let x = r.u() as f64 * whole + r.u() as f64 * whole * 6e-8; let i = area.partition_point(|a| *a <= x).clamp(1, skin.f.len()) - 1; let t = skin.f[i]; let (mut u, mut v) = (r.u(), r.u()); if u + v > 1.0 { u = 1.0 - u; v = 1.0 - v; } (skin.p[t[0] as usize] * (1.0 - u - v) + skin.p[t[1] as usize] * u + skin.p[t[2] as usize] * v, (r.u() * 4e9) as u32) }).collect();
    let info = par(cand.len(), |i| { let (p, n) = b.settle(cand[i].0); if bill(p) { return None; } for (c, r) in b.eyes { if (p - c).len() < 1.03 * r { return None; } } let s = site(b, p, n, cover.at(p)); tract(&s).map(|t| (p, n, s, t)) });
    let cell = b.L * 0.02; let key = |p: V| ((p.0 / cell).floor() as i32, (p.1 / cell).floor() as i32, (p.2 / cell).floor() as i32); let mut grid: std::collections::HashMap<(i32, i32, i32), Vec<(V, f32)>> = Default::default(); let mut keep = vec![];
    for (i, c) in info.iter().enumerate() { if let Some((p, _, _, t)) = c { let k = key(*p); let m = (t.space / cell).ceil() as i32; let mut ok = true; 'l: for a in -m..=m { for d in -m..=m { for e in -m..=m { if let Some(v) = grid.get(&(k.0 + a, k.1 + d, k.2 + e)) { for (q, s) in v { if (*q - *p).len() < 0.5 * (t.space + s) { ok = false; break 'l; } } } } } } if ok { grid.entry(k).or_default().push((*p, t.space)); keep.push(i); } } }
    let grown = par(keep.len(), |k| {
        let i = keep[k]; let (p, _, s, t) = info[i].unwrap(); let seed = cand[i].1; let mut f = Feather { tract: who * 100 + t.id, index: 0, side: s.side, seed, at: s.body, head: s.head, len: t.len, half: t.len * t.slim, wet: mood.wet, wear: mood.wear };
        f.at = if s.tag[1] + s.tag[2] > 0.5 { V(1.0 + s.neck.0, s.neck.1, s.body.2) } else { s.body };
        let me = f; let z = |k: u32| me.own(k) * 2.0 - 1.0; let moult = f.own(9) < mood.moult; let g = if moult { 0.25 + 0.6 * f.own(10) } else { 1.0 };
        let shrink = (1.0 + 0.10 * z(1)) * g; f.len *= shrink; f.half *= (1.0 + 0.07 * z(2)) * g.sqrt();
        // keep clear of the eye: a feather that would run into it ends short of it
        for (c, r) in b.eyes { let mut q = p; let st = f.len / 6.0; let mut was = (p - c).len(); for a in 0..6 { let fl = b.flow(q); let n = b.normal(q); q = b.settle(q + (fl - n * fl.dot(n)).unit() * st).0; let now = (q - c).len(); let nearer = now < was; was = now; if nearer && now < 1.06 * r + 0.65 * f.half { let cut = ((a as f32 + 0.6) / 6.0).max(0.2); f.len *= cut; f.half *= cut.sqrt(); break; } } }
        let loose = mood.fluff * (1.0 - 0.45 * mood.wet);
        let lift = t.coat * loose / t.len.max(1e-6);
        let set = Set { len: f.len, half: f.half, bed: t.bed, lift: lift * (1.0 + 0.10 * z(3)), yaw: t.mess * 0.30 * z(4) * z(5).abs().sqrt(), roll: s.side * 0.09 + 0.03 * z(6) * (1.0 + t.mess), camber: 0.45 * t.camber, follow: t.follow, tip: t.tip * (0.6 + 0.8 * f.own(7)) + 0.05 * (mood.fluff - 1.0).max(0.0) * f.own(8) };
        let mut sh = lay(b, p, &set);
        // under the shut wing the coat is pressed flat; scapulars and flank pass over it
        if cover.thick > 0.0 { for (q, n) in sh.p.iter_mut().zip(&sh.n) { let c = cover.at(*q - *n * (t.coat * 0.5)); if c > 0.0 { let d = b.dist(*q); if t.over > 0.0 { let front = 1.0 - 0.80 * smooth(0.60, 0.88, b.trunk.local(*q).0 / b.L); *q += *n * (c * t.over * (cover.thick * front - 0.55 * d).max(-0.5 * d)); } else { *q += *n * (-0.85 * c * d); } } } }
        // colour follows the part that is seen, not the root under other feathers
        { let (q, n) = sh.at(0.80, 0.0); let v = site(b, q, n, 0.0); f.head = v.head; f.at = if s.tag[1] + s.tag[2] > 0.5 { V(1.0 + v.neck.0, v.neck.1, v.body.2) } else { v.body }; }
        let mut mk = t.make; mk.barbs = (f.len / (mk.barbs * mood.coarse)).clamp(5.0, 400.0); mk.wet = mood.wet; mk.worn = mood.wear * (0.6 + 0.8 * f.own(12)); mk.grown = g; mk.splits *= 1.0 + 2.0 * mood.wear; mk.stray *= 0.7 + 0.6 * mood.fluff;
        let mut o = Plume::default(); grow(f, &mk, &sh, &mut o); o
    });
    let mut out = Plume::default(); for g in grown { out.join(g); } out
}
#[derive(Clone, Debug)]
pub struct Tail { /** Lengths of one side from the middle outward. */ pub quills: Vec<f32>, pub slim: f32, pub barb: f32, pub blunt: f32, pub zip: f32 }
/// `fan` 0 shut .. 1 wide, `lift` the angle against the trunk.
pub fn tail(t: &Tail, root: &Frame, fan: f32, mood: &Mood, gap: f32, bend: f32, who: u16) -> Plume {
    let n = t.quills.len(); let list: Vec<(usize, f32)> = (0..n).flat_map(|i| [(i, 1.0), (i, -1.0)]).collect();
    let parts = par(list.len(), |k| { let (i, side) = list[k]; let len = t.quills[i]; let half = len * t.slim; let x = i as f32 / (n - 1).max(1) as f32; let ang = (0.02 + x * (0.10 + 0.95 * fan)) * side; let dir = root.x * -ang.cos() + root.y * ang.sin(); let across = root.z.cross(dir).unit(); let start = root.o + root.y * (side * (0.10 + 0.9 * x) * half * 0.8);
        let f = Feather { tract: who * 100 + wing::TAIL, index: i as u16, side, seed: (mood.seed as u32).wrapping_mul(97) + k as u32 * 13, at: V(x, 0.0, 0.0), head: V::all(9.0), len, half, wet: mood.wet, wear: mood.wear };
        let layer = -(i as f32) * gap - if side < 0.0 { 0.5 * gap } else { 0.0 }; let na = 8; let mut sh = Sheet { p: vec![], n: vec![], na };
        for a in 0..na { let a = LONG * a as f32 / (na - 1) as f32; for j in 0..NY { let y = j as f32 / (NY - 1) as f32 * 2.0 - 1.0; let h = layer - 0.10 * y * y * half + bend * len * a * a - 0.10 * (x * side) * y * half; sh.p.push(start + dir * (a * len) + across * (y * half) + root.z * h - root.z * ((0.24 * (1.0 - fan) + 0.05) * x * x * (half * 1.6 + 0.10 * len * a))); } }
        for a in 0..na { for j in 0..NY { let g = |i: usize, j: usize| sh.p[i * NY + j]; let du = g((a + 1).min(na - 1), j) - g(a.max(1) - 1, j); let dv = g(a, (j + 1).min(NY - 1)) - g(a, j.max(1) - 1); sh.n.push(du.cross(dv).unit()); } }
        let lead = 0.95 - 0.40 * x; let left_out = side < 0.0; /* + side of the vane is left of its way, and it points back */ let mk = Make { barbs: (len / (t.barb * mood.coarse)).clamp(8.0, 900.0), pts: 6, outer: if left_out { 1.0 } else { lead }, inner: if left_out { lead } else { 1.0 }, angle: 0.62, widest: 0.72, blunt: t.blunt, down: 0.05, zip: t.zip, loose: 0.5, stray: 0.02, splits: 0.4 + mood.wear, shaft: 0.0045 * len, worn: mood.wear, wet: mood.wet, grown: 1.0, bend: 0.28 };
        let mut o = Plume::default(); grow(f, &mk, &sh, &mut o); o });
    let mut out = Plume::default(); for p in parts { out.join(p); } out
}
