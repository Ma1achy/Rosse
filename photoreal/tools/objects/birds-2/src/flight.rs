//! Flight through the shared motion system: `motion::fly` says where the body goes and how hard the wings push; here that becomes
//! bones, and the feathers answer: tips bend up under load, leading edges twist down, primaries open like slats as the wing rises.
use rosse_motion::{fly, m as mm};
use crate::{bird::*, body::*, m::*, place::*, sky::Sky, trace::*, scenes::sun};
pub fn flier(r: &Record) -> fly::Flier { let p = &r.wing; let span = 2.0 * (0.9 * (p.humerus + p.ulna + p.hand) + 0.93 * p.primaries[0] + 0.17 * r.L) as f64; let chord = p.secondaries.iter().sum::<f32>() / p.secondaries.len() as f32 + 1.2 * p.arm; fly::Flier { mass: r.mass as f64, span, area: span * chord as f64 * 0.93, leg: 0.1, glide: 0.35, bounds: false, soft: 0.05, skin: false } }
/// One wing's bones from the motion system's angles.
pub fn wing(r: &Record, w: &fly::Wing) -> WingAt {
    let (o, up, hd, sw, tw) = (w.open as f32, w.up as f32, w.hand as f32, w.sweep as f32, w.twist as f32); let c = 1.0 - o; let p = &r.wing; let L = r.L;
    let d = |back: f32, el: f32| { let a = back + sw * 0.8; V(-a.sin(), a.cos() * el.cos(), a.cos() * el.sin()) };
    let s = V(0.78, 0.15, 0.085); let e = s + d(0.62 + 0.75 * c, up * 0.85) * (p.humerus / L); let wr = e + d(-0.38 - 1.15 * c, up + 0.35 * hd) * (p.ulna / L); let t = wr + d(0.20 + 1.45 * c, up + hd) * (p.hand / L);
    // the wing's face is square to its bones, leading edge turned by the twist
    let face = |a: V, b: V, tw: f32| { let along = (b - a).unit(); let flat = V(1.0, 0.0, 0.0); let fwd = (flat - along * flat.dot(along)).unit(); let n = fwd.cross(along).unit(); let n = if n.2 < 0.0 && up.abs() < 1.2 { -n } else { n }; (n + fwd * tw).unit() };
    let load = w.bend as f32; WingAt { bone: [s, e, wr, t], open: smooth(0.0, 0.85, o) , bend: load.clamp(-0.12, 0.30), twist: (0.10 + 1.1 * load).clamp(-0.25, 0.45), slats: 0.0, up: face(e, wr, tw), up_hand: face(wr, t, tw * 1.4) } }
pub struct Clip<'a> { k: &'a dyn Species, r: Record, q: Posture, core: Bird, fly: fly::Bird, pub vc: f64 }
fn v(p: mm::V) -> V { V(p.0 as f32, p.1 as f32, p.2 as f32) }
impl<'a> Clip<'a> {
    pub fn new(k: &'a dyn Species, coarse: f32, seed: u64) -> Clip<'a> { let r = k.record(); let mut q = k.posture("fly"); q.mood.coarse = coarse; q.core = true; let core = build(k, &r, &q, 0); let f = flier(&r); let air = fly::Air { g: 9.81, rho: 1.2 }; let vc = f.cruise(air) * 0.72; let b = fly::Bird::flying(f, air, seed, mm::V(0.0, 0.0, 2.2), mm::V(vc, 0.0, 0.0)); Clip { k, r, q, core, fly: b, vc } }
    pub fn beat(&self) -> f64 { self.fly.k.beat(self.fly.air) }
    /// The bird at time t; frames are asked for in order.
    pub fn at(&mut self, t: f64) -> (Bird, fly::Pose) {
        let vc = self.vc; self.fly.run(t + 1.0 / 240.0, &|s| fly::Act::To(mm::V(400.0, 1.2 * (0.9 * s).sin(), 2.2 + 0.5 * (0.8 * s).sin()), vc)); let f = self.fly.frame(t);
        let mut q = self.q.clone(); let rise = (-(std::f64::consts::TAU * f.phase).sin()).max(0.0) as f32 * f.power.min(1.0) as f32; for i in 0..2 { q.wing[i] = wing(&self.r, &f.wing[i]); q.wing[i].slats = 0.75 * rise; } q.fan = 0.25 + 0.6 * f.fan as f32; q.tail = f.tail as f32;
        let mut b = self.core.clone(); let pl = plumes(&self.r, &q, &b.body, 0); b.plume.join(pl); let a = f.axes; b.carry(Frame { o: v(f.p), x: v(a.0), y: v(a.1), z: v(a.2) }); (b, f) }
    pub fn world(&mut self, t: f64, w: usize, h: usize, spp: usize) -> (World<'a>, Lens) {
        let (b, f) = self.at(t); let mid = b.body.trunk.out(V(0.55, 0.0, 0.05) * self.r.L); let eye = V(mid.0 + 3.6, 5.4, 2.55 + 0.10 * (0.7 * t as f32).sin()); let look = V(mid.0 - 0.02, mid.1, mid.2 * 0.75 + 0.25 * 2.2); let mut x = World::new(Sky::new(sun(84.0, 11.0), V(1.0, 0.98, 0.93) * 10.0, 1.0, 0.18, 0.0)); let head = b.eyes[0].c; x.add(b, self.k); let _ = f;
        // rough pasture under a dark hedge, far out of focus; it slides by as the eye turns with the bird
        let s = mid.0; let mut m = crate::mesh::Mesh::default(); let from = m.who.len(); m.grid(260, 60, false, crate::mesh::Kind::Far, &|u, q| { let gx = ((s / 0.5).floor() * 0.5) + (u - 0.62) * 70.0; let y = -4.0 - 26.0 * q; let hedge = 9.0 * smooth(0.60, 0.90, q) * (1.0 + 0.5 * fbm(V(gx * 0.5, 2.0, 1.0), 3)); V(gx, y, 0.10 * fbm(V(gx * 0.8, y * 0.6, 0.0), 3) + hedge) }); m.mark(from, 1400); x.mesh.join(m);
        x.done(); let l = Lens { eye, look, fov: 8.6, open: 0.05, focus: (head - eye).dot((look - eye).unit()), w, h, spp, seed: 1 }; (x, l) }
}
