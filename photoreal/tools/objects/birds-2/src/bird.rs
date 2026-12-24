//! One bird from its record and a posture: bones, flesh, skin, wings, coat, tail, face and feet, in that order.
use rosse_feathers::{lie::*, pigment::*, plume::*, vane::*, wing};
use crate::{body::*, coat::*, face, leg, m::*, mesh::*};

/// x, z, y (mirrored when not 0), half sizes along x, y, z, and pitch. Trunk volumes in trunk lengths, head volumes in skull lengths.
pub type Lump = [f32; 7];
#[derive(Clone, Debug)]
pub struct Record {
    pub name: &'static str,
    pub mass: f32, /** Tail base to front of breast, m. */ pub L: f32, /** Back of skull to the bill's feathers, m. */ pub H: f32,
    pub trunk: Vec<Lump>, pub head: Vec<Lump>,
    /// Melting distance for trunk, neck, head, m.
    pub melt: [f32; 3],
    /// Half thickness of the neck from trunk to skull, m.
    pub neck: Vec<f32>,
    /// Where the neck leaves the trunk and enters the skull.
    pub root: V, pub occiput: V,
    /// Eye: out from the middle, size of the ball (skull lengths), turned forward from straight sideways (rad), up (rad), iris, pupil, lid opening (rad), lid thickness.
    pub eye: [f32; 8],
    pub bill: face::Bill,
    pub wing: wing::Plan, pub tail: Tail, pub foot: leg::Foot,
    /// Thigh: hip and knee in trunk lengths, half thickness at hip, knee, ankle, m.
    pub thigh: (V, V, [f32; 3]),
    /// Height of the coat pressed under a shut wing, m; layer gap, m; tail base in trunk lengths.
    pub press: f32, pub gap: f32, pub tailbase: V,
    /// The face is a sound dish: radius in skull lengths.
    pub disc: f32,
    /// Share of the shank that is feathered.
    pub boot: f32,
    /// Bones in the neck.
    pub necks: usize,
}
#[derive(Clone, Copy, Debug)]
pub struct WingAt { /** Shoulder, elbow, wrist, hand tip in trunk lengths, y out. */ pub bone: [V; 4], pub open: f32, pub bend: f32, pub twist: f32, pub slats: f32, pub up: V, pub up_hand: V }
#[derive(Clone, Debug)]
pub struct Posture {
    /// World place of the trunk's origin (tail base), and its turn.
    pub at: V, pub yaw: f32, pub pitch: f32, pub roll: f32,
    /// Bends of the neck between root and skull, trunk lengths in the trunk's frame.
    pub neck: Vec<V>,
    /// Eye point in trunk lengths (trunk's frame), turn of the head in the world.
    pub head: V, pub look: (f32, f32, f32),
    /// Ankle and foot in the world, m; y is as it is (left +).
    pub legs: [(V, V); 2], pub ahead: V, pub perch: Option<(V, V, f32)>, pub curl: f32, pub feet: bool,
    pub wing: [WingAt; 2],
    pub fan: f32, pub tail: f32, pub gape: f32, pub lids: f32, pub mood: Mood,
    pub moult: Option<(usize, f32)>, /** Only flesh, for the grey model. */ pub bare: bool,
    /// Flesh from the shared body builder (default); without it, our own outline volumes alone.
    pub shared: bool,
    /// Without wings and tail: they are grown apart, frame by frame.
    pub core: bool,
    /// Wings and tail on bare skin, to judge the wing.
    pub naked: bool,
}
/// Horn, skin and eye colours.
#[derive(Clone, Copy, Debug)]
pub struct Bare { pub dose: Dose, pub rough: f32, pub shine: f32, /** Hollows and ridges for the light, in metres. */ pub bump: f32 }
pub trait Species: Sync + Send {
    fn record(&self) -> Record;
    fn posture(&self, how: &str) -> Posture;
    fn tract(&self, r: &Record, s: &Site) -> Option<Tract>;
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose;
    /// `at` is in the head's measure for bill, lids and eyes.
    fn bare(&self, k: Kind, uv: [f32; 2], at: V) -> Bare;
    fn iris(&self) -> Dose;
}
#[derive(Clone)]
pub struct Bird { pub plume: Plume, pub mesh: Mesh, pub eyes: Vec<face::Eye>, pub body: Body, pub who: u16, /** Tint of the skin under the coat, by point: down of the feathers that grow there. */ pub under: Vec<Dose> }

fn lump(l: &Lump, f: &Frame, s: f32, tag: Tag, flow: V, melt: f32, out: &mut Vec<Vol>) {
    for side in if l[2] == 0.0 { &[1.0f32][..] } else { &[1.0f32, -1.0][..] } {
        let (sp, cp) = l[6].sin_cos();
        out.push(Vol { shape: Shape::Egg { c: f.out(V(l[0], l[2] * side, l[1]) * s), x: f.dir(V(cp, 0.0, sp)), y: f.y, z: f.dir(V(-sp, 0.0, cp)), r: V(l[3], l[4], l[5]) * s }, flow, tag, melt });
    }
}
pub fn body(r: &Record, q: &Posture) -> Body {
    let t = Frame::new(q.at, q.yaw, q.pitch, q.roll); let h = Frame::new(t.out(q.head * r.L), q.look.0, q.look.1, q.look.2); let mut v = vec![];
    { let tl = r.tail.quills[0] / r.L; let base = t.out(r.tailbase * r.L); let f2 = Frame::new(base, q.yaw, q.pitch + q.tail, q.roll); let g = Vol { shape: Shape::Egg { c: f2.out(V(-0.30 * tl, 0.0, 0.0) * r.L), x: f2.x, y: f2.y, z: f2.z, r: V(0.50 * tl, 0.065 + 0.03 * tl, 0.022) * r.L }, flow: -f2.x, tag: Tag::Tail, melt: r.melt[0] * 0.35 }; v.push(g); }
    for l in &r.trunk { let tail = l[0] < -0.02; if tail { continue; } lump(l, &t, r.L, if tail { Tag::Tail } else { Tag::Trunk }, t.dir(V(-1.0, 0.0, if tail { 0.0 } else { -0.30 * smooth(0.3, 0.9, l[0]) })), if tail { r.melt[0] * 0.5 } else { r.melt[0] }, &mut v); }
    for l in &r.head { lump(l, &h, r.H, Tag::Head, -h.x - h.z * (0.10 + 0.55 * smooth(0.0, -0.10, l[1])), r.melt[2], &mut v); }
    // neck: a smooth line through its bends, thick and thin as the record says; its back faces up and behind
    let mut k: Vec<V> = vec![t.out(r.root * r.L)]; k.extend(q.neck.iter().map(|p| t.out(*p * r.L))); k.push(h.out(r.occiput * r.H)); let m = k.len() - 1; let steps = if q.neck.len() > 3 { 26 } else { 9 };
    let line: Vec<V> = (0..=steps).map(|i| { let x = i as f32 / steps as f32 * m as f32; let j = (x as usize).min(m - 1); let u = x - j as f32; let g = |i: i32| if i < 0 { k[0] - (t.x * 0.7 + t.z * 0.3) * (k[1] - k[0]).len() } else if i as usize > m { k[m] + h.x * (k[m] - k[m - 1]).len() } else { k[i as usize] }; let j = j as i32; let (a, b, c, d) = (g(j - 1), g(j), g(j + 1), g(j + 2)); b + ((c - a) + (a * 2.0 - b * 5.0 + c * 4.0 - d + ((b - c) * 3.0 + d - a) * u) * u) * (0.5 * u) }).collect();
    let nn = r.neck.len() - 1; let rad = |x: f32| { let y = x * nn as f32; let i = (y as usize).min(nn - 1); r.neck[i] + (r.neck[i + 1] - r.neck[i]) * (y - i as f32) };
    let mut neck = vec![]; for i in 0..=steps { let d = (line[(i + 1).min(steps)] - line[i.max(1) - 1]).unit(); let s = mix(t.y, h.y, i as f32 / steps as f32).unit(); /* pointing up the neck, left is y: back = d x left */ neck.push((line[i], d.cross(s).unit())); }
    for i in 0..steps { let (a, b) = (line[i], line[i + 1]); v.push(Vol { shape: Shape::Limb { a, b, ra: rad(i as f32 / steps as f32), rb: rad((i + 1) as f32 / steps as f32) }, flow: (a - b).unit(), tag: Tag::Neck, melt: r.melt[1] }); }
    // thighs stay inside the flank; only the drumstick comes out
    if q.feet { for (i, side) in [1.0f32, -1.0].iter().enumerate() { let g = |p: V| t.out(V(p.0, p.1 * side, p.2) * r.L); let (hip, knee, ankle) = (g(r.thigh.0), g(r.thigh.1), q.legs[i].0); let w = r.thigh.2; v.push(Vol { shape: Shape::Limb { a: hip, b: knee, ra: w[0], rb: w[1] }, flow: (ankle - knee).unit() * 0.6 - t.x * 0.6, tag: Tag::Trunk, melt: r.melt[0] }); let mid = mix(knee, ankle, 0.35); v.push(Vol { shape: Shape::Limb { a: knee, b: mid, ra: w[1] * 1.02, rb: w[1] * 0.80 }, flow: (ankle - knee).unit(), tag: Tag::Thigh, melt: r.melt[0] * 0.6 }); v.push(Vol { shape: Shape::Limb { a: mid, b: ankle, ra: w[1] * 0.80, rb: w[2] }, flow: (ankle - knee).unit(), tag: Tag::Thigh, melt: r.melt[0] * 0.4 }); if r.boot > 0.0 { let foot = q.legs[i].1; v.push(Vol { shape: Shape::Limb { a: ankle, b: mix(ankle, foot, r.boot), ra: w[2], rb: w[2] * 0.62 }, flow: (foot - ankle).unit(), tag: Tag::Thigh, melt: r.melt[0] * 0.3 }); } } }
    // the ball sits in the flesh where that is found, and stands out of it by a set share
    let mut b = Body { vols: v, trunk: t, L: r.L, head: h, H: r.H, neck, eyes: [(V::all(1e6), 1e-6); 2], bill: h.out(V(r.bill.base.0, 0.0, r.bill.base.1) * r.H), disc: r.disc, flesh: None };
    if q.shared { b.flesh = Some(crate::flesh::grow(r, q, &b)); }
    let er = r.eye[1] * r.H; let mut seat = [(V::all(0.0), er); 2];
    for (i, s) in [1.0f32, -1.0].iter().enumerate() { let ax = h.dir(V(r.eye[2].sin(), r.eye[2].cos() * s, 0.0)); let o = h.out(V(0.0, 0.10 * s, 0.0) * r.H); let mut t = 0.0; for _ in 0..40 { let d = rosse_feathers::lie::Skin::dist(&b, o + ax * t); if d > -1e-6 { break; } t -= d.min(-2e-6); } seat[i] = (o + ax * (t - er * (1.0 - r.eye[0])), er); }
    b.eyes = seat; b
}
pub fn wing_pose(r: &Record, b: &Body, w: &WingAt, side: f32) -> wing::Pose { let g = |p: V| b.trunk.out(V(p.0, p.1 * side, p.2) * r.L); let d = |p: V| b.trunk.dir(V(p.0, p.1 * side, p.2)).unit(); wing::Pose { shoulder: g(w.bone[0]), elbow: g(w.bone[1]), wrist: g(w.bone[2]), tip: g(w.bone[3]), up: d(w.up), up_hand: d(w.up_hand), open: w.open, bend: w.bend, twist: w.twist, slats: w.slats, side } }

pub fn build(s: &dyn Species, r: &Record, q: &Posture, who: u16) -> Bird {
    let b = body(r, q); let mut mesh = skin(&b, if q.neck.len() > 3 { 300 } else { 190 }); let mut plume = Plume::default(); let feet = std::sync::Mutex::new(vec![]);
    let whole = mesh.clone(); if !q.bare { mesh = no_tail(mesh, &b); }
    if !q.bare {
        for (i, side) in [1.0f32, -1.0].iter().enumerate() {
            if q.core { break; }
            let w = &q.wing[i]; let p = wing_pose(r, &b, w, *side); let shut = 1.0 - w.open; let trunk = b.trunk; let reach = 0.16 * r.L;
            let drape = |flat: V, up: V, h: f32, a: f32| -> V {
                // the bend of the wing sinks into the breast's coat
                let h = h * (1.0 - 0.80 * shut * smooth(0.70, 0.95, trunk.local(flat).0 / r.L));
                let free = flat + up * h; if shut < 0.02 { return free; }
                if a < 0.0 { let d = b.dist(flat); let want = r.press * q.mood.fluff * 0.6 + h.max(0.0); return if d < want { flat + b.normal(flat) * (want - d) } else { flat }; }
                let d = b.dist(flat); let k = shut * (1.0 - smooth(reach * (1.0 - 0.6 * a.min(1.0)), reach * (2.6 - 1.2 * a.min(1.0)), d));
                if k <= 0.0 { return free; }
                let (s, n) = b.settle(flat); if a < 1.05 && w.open < 0.5 { feet.lock().unwrap().push(s); }
                mix(free, s + n * (r.press * q.mood.fluff + h.max(0.0)), smooth(0.0, 0.9, k))
            };
            let care = wing::Care { coarse: q.mood.coarse, seed: q.mood.seed * 2 + i as u64 + who as u64 * 1000, wet: q.mood.wet, wear: q.mood.wear, moult: q.moult, gap: r.gap, shut: w.open < 0.3 };
            let mut pl = wing::build(&r.wing, &p, &care, &drape); for f in &mut pl.feathers { f.tract += who * 100; } plume.join(pl);
        }
        let n = r.wing.primaries.len() + r.wing.secondaries.len(); let cover = if q.wing[0].open < 0.3 && !q.core { let mut f = feet.into_inner().unwrap(); let k = (f.len() / 30000).max(1); f = f.into_iter().step_by(k).collect(); Cover::new(f, 0.11 * r.L, r.gap * (n as f32 + 26.0) + r.press + r.wing.arm * 0.12) } else { Cover::none() };
        let hb = r.bill.base; let bill = |p: V| { let h = b.head.local(p) * (1.0 / r.H); let u = (h.0 - hb.0) / r.bill.len; if u < -0.02 { return false; } let u = u.max(0.0); let (t, k) = (face::curve(&r.bill.ridge, u) + hb.1, face::curve(&r.bill.keel, u) + hb.1); h.2 < t && h.2 > k && h.1.abs() < face::curve(&r.bill.wide, u) };
        let rule = |x: &Site| s.tract(r, x);
        if !q.naked { plume.join(sow(&b, &whole, &cover, &bill, &q.mood, &rule, who)); }
        let root = Frame::new(b.trunk.out(r.tailbase * r.L), q.yaw, q.pitch + q.tail, q.roll); if !q.core { plume.join(tail(&r.tail, &root, q.fan, &q.mood, r.gap * 1.4, 0.03, who)); }
    }
    let under: Vec<Dose> = par(mesh.p.len(), |i| { let x = site(&b, mesh.p[i], mesh.n[i], 0.0); let id = s.tract(r, &x).map(|t| t.id).unwrap_or(BELLY); let mut f = Feather { tract: id, side: x.side, seed: 1 + i as u32, at: x.body, head: x.head, ..Default::default() }; if x.tag[1] + x.tag[2] > 0.5 { f.at = V(1.0 + x.neck.0, x.neck.1, x.body.2); } let mut d = s.paint(&f, 0.85, 0.3); d.film = 0.0; d.blue *= 0.5; d.eu = d.eu * 2.2 + 0.8; d.ph *= 1.3; d });
    for (i, q) in mesh.uv.iter_mut().enumerate() { q[0] = i as f32; }
    let mut eyes = vec![]; let mut hm = Mesh::default();
    for (i, side) in [1.0f32, -1.0].iter().enumerate() { let (fw, up) = (r.eye[2], r.eye[3]); let ax = b.head.dir(V(fw.sin() * up.cos(), fw.cos() * up.cos() * side, up.sin())); let e = face::Eye { c: b.eyes[i].0, r: b.eyes[i].1 * 0.98, axis: ax, up: b.head.z, iris: r.eye[4], pupil: r.eye[5] }; face::eye(&e, i, r.eye[6] * q.lids, r.eye[7], who as usize, &mut hm); eyes.push(e); }
    face::bill(&r.bill, &b.head, r.H, q.gape, &mut hm);
    if q.feet { for (i, side) in [1.0f32, -1.0].iter().enumerate() { leg::leg(&r.foot, &leg::Stance { ankle: q.legs[i].0, foot: q.legs[i].1, ahead: q.ahead, perch: q.perch, curl: q.curl, side: *side }, &mut hm); } }
    mesh.join(hm); mesh.mark(0, who); Bird { plume, mesh, eyes, body: b, who, under }
}
/// Wings and tail alone, for a bird in the air: the body's own coat is grown once and kept.
pub fn plumes(r: &Record, q: &Posture, b: &Body, who: u16) -> Plume { let mut out = Plume::default(); for (i, side) in [1.0f32, -1.0].iter().enumerate() { let w = &q.wing[i]; let p = wing_pose(r, b, w, *side); let care = wing::Care { coarse: q.mood.coarse, seed: q.mood.seed * 2 + i as u64 + who as u64 * 1000, wet: q.mood.wet, wear: q.mood.wear, moult: q.moult, gap: r.gap, shut: false }; let mut pl = wing::build(&r.wing, &p, &care, &|f, u, h, _| f + u * h); for f in &mut pl.feathers { f.tract += who * 100; } out.join(pl); }
    let root = Frame::new(b.trunk.out(r.tailbase * r.L), q.yaw, q.pitch + q.tail, q.roll); out.join(tail(&r.tail, &root, q.fan, &q.mood, r.gap * 1.4, 0.03, who)); out }
impl Bird { /// Carries everything from one trunk frame to another.
    pub fn carry(&mut self, to: Frame) { let a = self.body.trunk; let d = |v: V| to.dir(a.back(v)); let p = |v: V| to.out(a.local(v)); for x in &mut self.plume.pts { x.p = p(x.p); x.s = d(x.s); } for x in &mut self.mesh.p { *x = p(*x); } for x in &mut self.mesh.n { *x = d(*x); } for e in &mut self.eyes { e.c = p(e.c); e.axis = d(e.axis); e.up = d(e.up); } let h = self.body.head; self.body.head = Frame { o: p(h.o), x: d(h.x), y: d(h.y), z: d(h.z) }; self.body.trunk = to; } }
/// Posture of a bird in the air, trunk level at the origin: feet drawn up, neck as given.
pub fn aloft(mut q: Posture, neck: Vec<V>, head: V) -> Posture { q.at = V::all(0.0); q.yaw = 0.0; q.pitch = 0.0; q.roll = 0.0; q.neck = neck; q.head = head; q.look = (0.0, -0.05, 0.0); q.feet = false; q.perch = None; q.mood.fluff = 0.85; q }
/// The common rule for a coat: tracts from place, numbers from the kind.
#[derive(Clone, Copy, Debug)]
pub struct Rule { /** Belly feather length, m; spacing of roots; height of the coat. */ pub len: f32, pub space: f32, pub coat: f32, /** The same on the crown. */ pub head: (f32, f32, f32), /** And on the neck. */ pub neck: (f32, f32, f32), /** Spacing of barbs, m. */ pub barb: f32, pub slim: f32, pub zip: f32, pub loose: f32, pub mess: f32, /** Flank and scapulars pass over the wing by this share. */ pub flank: f32, /** Lowest place round the body where scapulars root (0 belly .. 1 back). */ pub scap: f32, pub shaft: f32 }
pub fn rule(c: &Rule, s: &Site) -> Option<Tract> {
    let up = s.normal.dot(V(0.0, 0.0, 1.0)); let _ = up; let b = s.body; let head = s.tag[2]; let neck = s.tag[1];
    let mk = Make { barbs: c.barb, pts: 5, zip: c.zip, loose: c.loose, shaft: c.shaft, bend: 0.62, ..Default::default() };
    // trunk: height round the body, 0 belly .. 1 back
    let round = (b.2).atan2(b.1.max(1e-4)) / std::f32::consts::PI + 0.5;
    let (id, k, over) = if b.0 < 0.03 { if round > 0.5 { (OVERTAIL, 1.05, 0.0) } else { (UNDERTAIL, 1.1, 0.0) } }
        else if round > c.scap && b.0 > 0.46 && b.0 < 0.90 && round < 0.90 { (SCAPULAR, 0.85 + 0.35 * smooth(0.85, 0.5, b.0), 1.0) }
        else if round > 0.60 { if b.0 > 0.42 { (MANTLE, 0.95, 1.0) } else { (RUMP, 1.10, 0.0) } }
        else if b.0 > 0.70 { (BREAST, 0.80, 1.0) }
        else if round > 0.24 { (FLANK, 1.30, c.flank * (1.0 - if c.flank < 0.9 { smooth(0.40, 0.55, round) } else { smooth(0.52, 0.66, round) })) } else { (BELLY, 1.0, 0.0) };
    if s.tag[4] > 0.5 && b.0 < -0.10 { return None; }
    let mut t = Tract { id, len: c.len * k, slim: c.slim, space: c.space * k.sqrt(), coat: c.coat * k.powf(0.35), bed: 0.10 * c.coat, make: mk, mess: c.mess, follow: 0.35, tip: 0.0, camber: 0.22, over };
    if matches!(id, SCAPULAR | OVERTAIL | UNDERTAIL) { t.make.zip = (c.zip + 0.18).min(0.92); }
    // rooted well under the wing means under it; only scapulars, and a duck's long flank feathers, reach up over it
    if t.id != SCAPULAR && c.flank < 0.9 { t.over *= 1.0 - smooth(0.05, 0.5, s.under) * (1.0 - smooth(0.66, 0.76, b.0)); }
    let blend = |t: &mut Tract, q: (f32, f32, f32), w: f32| { let l = |a: f32, b: f32| (a.ln() + (b.ln() - a.ln()) * w).exp(); t.len = l(t.len, q.0); t.space = l(t.space, q.1); t.coat = l(t.coat, q.2); };
    if neck + head > 0.02 { let w = smooth(0.05, 0.75, neck + head); blend(&mut t, c.neck, w); if neck + head > 0.45 { t.id = if s.neck.1 > 0.25 { NAPE } else if s.neck.1 < -0.35 && s.head.2 < 0.0 { FORENECK } else { NAPE }; t.over = 0.0; } else { t.over = t.over.max(0.6 * w * (1.0 - smooth(0.05, 0.5, s.under))); } }
    if head > 0.05 { blend(&mut t, c.head, smooth(0.1, 0.8, head)); if head > 0.5 { let h = s.head; let near = smooth(-0.05, 0.42, h.0); t.len *= 1.0 - 0.62 * near; t.space *= 1.0 - 0.50 * near; t.coat *= 1.0 - 0.72 * near; t.id = if h.2 > 0.16 { CROWN } else if h.2 < -0.24 { THROAT } else if h.0 > 0.16 { LORE } else { FACE }; if t.id == LORE { t.make.zip *= 0.4; } } }
    t.make.barbs = c.barb * (t.len / c.len).clamp(0.15, 1.0).powf(0.45);
    if s.tag[3] > 0.4 { t.id = THIGH; t.len *= 0.60; t.space *= 0.60; t.coat *= 0.32; t.over = 0.0; }
    t.bed = 0.10 * t.coat; if matches!(t.id, OVERTAIL | UNDERTAIL) { t.follow = 0.10; t.coat *= 0.36; t.camber = 0.30; } Some(t)
}
/// The tail's blade only guides the coverts: it is not drawn.
fn no_tail(m: Mesh, b: &Body) -> Mesh { let cut: Vec<bool> = rosse_feathers::plume::par(m.p.len(), |i| b.tags(m.p[i])[4] > 0.75); let mut o = Mesh { p: m.p, n: m.n, uv: m.uv, ..Default::default() }; for (i, t) in m.f.iter().enumerate() { if !cut[t[0] as usize] { o.tri(t[0], t[1], t[2], m.kind[i]); } } o }
