//! Late motion. One chain serves tail, ear, dewlap, long fur, train feathers, threads, tentacles, hanging vines and cloth strips:
//! links that cannot stretch, a pull back to the resting shape, weight less what floats, and drag on the medium's own flow.
//! The solve is ours; keeping length by one pass from the root, with the speed given back, follows the idea of Mueller, Kim and Chentanez 2012 (PRIOR).
use crate::m::*;
#[derive(Clone, Debug)]
pub struct Chain {
    /// Length of each link, m.
    pub l: Vec<f64>,
    /// Way of each link in the holder's own axes when at rest.
    pub rest: Vec<V>,
    /// Pull to the resting shape, rad/s, for each link: high for a stiff root, 0 for a thread.
    pub stiff: Vec<f64>,
    /// Share of critical damping of that pull.
    pub damp: f64,
    /// Weight felt over weight in empty space: 1 in air, near 0 for a floating thing, below 0 if it rises.
    pub heavy: f64,
    /// 1/s: how fast a part takes on the speed of air or water across it.
    pub drag: f64,
    pub p: Vec<V>, pub v: Vec<V>, pub q: Vec<V>, pub u: Vec<V>,
}
impl Chain {
    pub fn new(l: Vec<f64>, rest: Vec<V>, stiff: Vec<f64>, damp: f64, heavy: f64, drag: f64) -> Chain { let n = l.len(); Chain { l, rest, stiff, damp, heavy, drag, p: vec![O; n + 1], v: vec![O; n + 1], q: vec![O; n + 1], u: vec![O; n + 1] } }
    /// An even strand of n links hanging down, no stiffness.
    pub fn thread(len: f64, n: usize, heavy: f64, drag: f64) -> Chain { Chain::new(vec![len / n as f64; n], vec![-Z; n], vec![0.0; n], 0.3, heavy, drag) }
    /// Laid out at rest from a root.
    pub fn lay(&mut self, root: V, axes: R) { let mut p = root; self.p[0] = p; for i in 0..self.l.len() { p += axes.of(self.rest[i]) * self.l[i]; self.p[i + 1] = p; } for v in &mut self.v { *v = O } self.q = self.p.clone(); self.u = self.v.clone(); }
    /// One step of DT. root: where it is held now; rv: speed of the hold; flow: speed of air or water at a place.
    pub fn step(&mut self, root: V, rv: V, axes: R, g: f64, flow: &dyn Fn(V) -> V) {
        self.q.clone_from(&self.p); self.u.clone_from(&self.v); let n = self.l.len();
        // four small steps: stiff roots stay steady at 480 a second
        const M: usize = 4; let h = DT / M as f64; let r0 = self.p[0];
        for k in 0..M {
            let s = (k + 1) as f64 / M as f64; let hold = mixv(r0, root, s); self.p[0] = hold; self.v[0] = rv; let mut parent = axes;
            for i in 0..n {
                let d0 = (self.p[i + 1] - self.p[i]).unit(); let mut v = self.v[i + 1]; let air = flow(self.p[i + 1]); let rel = v - air;
                // drag across a thread is about three times that along it
                let al = d0 * rel.dot(d0); let ac = rel - al; v = air + al * (-self.drag * 0.35 * h).exp() + ac * (-self.drag * h).exp(); v += -Z * (g * self.heavy * h);
                let w = self.stiff[i]; let want = parent.of(self.rest[i]).unit(); if w > 0.0 { let goal = self.p[i] + want * self.l[i]; let (mut x, mut y) = (self.p[i + 1] - goal, v - self.v[i]); springv(&mut x, &mut y, O, w, self.damp, h); let np = goal + x; v = (np - self.p[i + 1]) * (1.0 / h); if (v - self.v[i + 1]).len() > 1e6 { v = self.v[i + 1]; } }
                let free = self.p[i + 1] + v * h; let d = (free - self.p[i]).unit(); let np = self.p[i] + d * self.l[i];
                self.v[i + 1] = (np - self.p[i + 1]) * (1.0 / h); self.p[i + 1] = np; parent = R::arc(want, d).then(parent);
            }
        }
    }
    /// Shape at a share s of the way between the last two steps.
    pub fn at(&self, s: f64) -> Vec<V> { (0..self.p.len()).map(|i| hermite(self.q[i], self.u[i], self.p[i], self.v[i], DT, s)).collect() }
    pub fn bytes(&self) -> usize { self.p.len() * 24 }
}
/// A soft mass on a spring: belly, hump, dewlap, wing root. Offset from its place, driven by how that place is shaken.
#[derive(Clone, Copy, Debug, Default)]
pub struct Soft { pub x: V, pub v: V, pub x0: V, pub v0: V }
impl Soft { /** acc: acceleration of the place it hangs on; hz: its own beat; z: damping. */ pub fn step(&mut self, acc: V, hz: f64, z: f64) { self.x0 = self.x; self.v0 = self.v; let w = TAU * hz; springv(&mut self.x, &mut self.v, acc * (-1.0 / (w * w)), w, z, DT); } pub fn at(&self, s: f64) -> V { hermite(self.x0, self.v0, self.x, self.v, DT, s) } }
