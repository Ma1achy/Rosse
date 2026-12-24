//! From the eye: the same for the truth and for every method, so that only the light differs.
use crate::{base::*, scene::*, truth::Parts};

/// A straight stretch of a line of sight; `len` is what the light still has to go to the eye.
pub struct Seg { pub o: V, pub d: V, pub t: f32, pub w: C, pub end: Option<(V, Mat)>, pub len: f32 }
pub fn segments(sc: &Scene, o: V, d: V) -> Vec<Seg> {
    let mut v = vec![];
    let (mut o, mut d, mut w, mut len) = (o, d, V::I, 0.);
    for _ in 0..2 {
        let t = sc.hit(o, d, 1e9);
        let end = t.map(|t| { let x = o + d * t; let n = sc.normal(x); (n, (sc.mat)(x, n)) });
        let far = t.unwrap_or_else(|| sc.span(o, d, 1e9).map_or(0., |s| s.1));
        v.push(Seg { o, d, t: far, w, end, len });
        let Some((n, m)) = end else { break };
        if m.mirror <= 0. || sc.k.max() <= 0. && false { break }
        w = w * (-(sc.k * sc.column(o, d, 0., far))).exp();
        // Small waves: a slope from noise at the place.
        let x = o + d * far;
        let f = far * 0.004;
        let rip = |s: u64| (noise(V(x.0 * 2.2, x.1 * 2.2, s as f32), s) - 0.5) + 0.5 * (noise(V(x.0 * 5.1, x.1 * 5.1, s as f32), s + 9) - 0.5);
        let n = (n + V(rip(1), rip(2), 0.) * (0.10 / (1. + f))).unit();
        let c = (-d.dot(n)).clamp(0., 1.);
        let fr = 0.02 + 0.98 * (1. - c).powi(5);
        w = w * (m.mirror * fr);
        d = (d + n * (2. * c)).unit();
        if d.2 < 0.01 { d.2 = 0.01; d = d.unit() }
        o = x + V(0., 0., sc.hs.2 * 0.3);
        len += far;
    }
    v
}

/// Light that comes straight from what shines: glowing matter, sky, glowing ground, the lamps' own discs.
pub fn base(sc: &Scene, w: usize, h: usize, aa: usize) -> Vec<C> {
    let mut v = vec![V::O; w * h];
    par(&mut v, w, |s, row| for (i, px) in row.iter_mut().enumerate() {
        let (x, y) = ((s + i) % w, (s + i) / w);
        for a in 0..aa * aa {
            let (o, d) = sc.ray(x as f32 + ((a % aa) as f32 + 0.5) / aa as f32, y as f32 + ((a / aa) as f32 + 0.5) / aa as f32, w as f32, h as f32);
            let mut c = V::O;
            for g in segments(sc, o, d) {
                let mut a = 0.;
                sc.walk(g.o, g.d, 0., g.t, |t0, t1, p, q, r| {
                    let da = (t1 - t0) * (p + 4. * q + r) / 6.;
                    if sc.glow.is_some() { c += g.w * sc.emission(g.o + g.d * (0.5 * (t0 + t1))) * (-(sc.k * (a + 0.5 * da))).exp() * (t1 - t0) }
                    a += da;
                    true
                });
                let tr = g.w * (-(sc.k * a)).exp();
                match g.end { Some((_, m)) => c += tr * m.glow, None => c += tr * (sc.sky)(g.d) }
                for l in &sc.lights {
                    if l.far {
                        let q = g.d.dot(l.p);
                        if g.end.is_none() && q > (1. - l.r * l.r).sqrt() { c += tr * l.i * (l.on / (3.14159 * l.r * l.r)).min(300.) }
                        continue;
                    }
                    let v = l.p - g.o;
                    let m = v.dot(g.d);
                    // A lamp smaller than a pixel still covers its share of one.
                    let px = m * (sc.cam.fov.to_radians() / w as f32) * 0.7;
                    let see = l.r.max(px);
                    if m <= 0. || m > g.t + l.r { continue }
                    let q = v.dot(v) - m * m;
                    if q > see * see { continue }
                    let on = l.when((g.len + m) / sc.c.max(1e-9)) * if sc.c > 0. { 1. } else { 1. };
                    c += g.w * (-(sc.k * sc.column(g.o, g.d, 0., m.min(g.t)))).exp() * l.i * (on / (3.14159 * see * see));
                }
            }
            *px += c / (aa * aa) as f32;
        }
    });
    v
}

/// What a method is asked: a place, the way light leaves toward the eye, a surface or matter.
pub struct Ask { pub x: V, pub d: V, pub n: Option<V>, pub ago: f32,
    /// Stretch of the line of sight this stands for, about `x`: a strong light's fall is summed over it.
    pub ds: f32, pub px: f32 }
pub trait Method: Sync {
    /// Light turned toward the eye per unit of matter's loss times share scattered, or per reflectance: four parts.
    fn light(&self, sc: &Scene, q: &Ask, t: &mut Tally) -> Parts;
    fn bytes(&self) -> usize;
    /// Spent on filling its store.
    fn fill(&self) -> Tally;
}
/// Mean of 1/d^2 to a light along a stretch, its disc never nearer than its radius, and the direction from the middle.
pub fn along(l: &Light, q: &Ask) -> (V, f32, f32) {
    let (dir, dist, w) = l.to(q.x);
    if l.far || q.ds <= 0. || dist > 4. * q.ds { return (dir, dist, w) }
    let v = l.p - q.x;
    let m = v.dot(q.d);
    let h = (v.dot(v) - m * m).max(0.).sqrt().max(0.75 * l.r);
    let (a, b) = (((-0.5 * q.ds - m) / h).atan(), ((0.5 * q.ds - m) / h).atan());
    (dir, dist, (b - a) / (h * q.ds))
}
/// A picture by a method, a fixed pattern of `aa` x `aa` rays a pixel.
pub fn draw(sc: &Scene, m: &dyn Method, w: usize, h: usize, aa: usize, cnt: &Count) -> Vec<Parts> {
    let mut v = vec![[V::O; 4]; w * h];
    par(&mut v, w, |s, row| {
        let mut t = Tally::default();
        for (i, px) in row.iter_mut().enumerate() {
            let (x, y) = ((s + i) % w, (s + i) / w);
            for a in 0..aa * aa {
                let (o, d) = sc.ray(x as f32 + ((a % aa) as f32 + 0.5) / aa as f32, y as f32 + ((a / aa) as f32 + 0.5) / aa as f32, w as f32, h as f32);
                for g in segments(sc, o, d) {
                    let mut a = 0.;
                    sc.walk(g.o, g.d, 0., g.t, |t0, t1, p, q, r| {
                        let da = (t1 - t0) * (p + 4. * q + r) / 6.;
                        if da > 0. {
                            let seen = (sc.k * da).map(|x| 1. - (-x).exp()) * (-(sc.k * a)).exp() * sc.alb * g.w;
                            if seen.max() > 1e-6 {
                                let tm = 0.5 * (t0 + t1);
                                let e = m.light(sc, &Ask { x: g.o + g.d * tm, d: g.d, n: None, ago: (g.len + tm) / sc.c.max(1e-9), ds: t1 - t0, px: tm }, &mut t);
                                for j in 0..4 { px[j] += seen * e[j] }
                            }
                        }
                        a += da;
                        true
                    });
                    if let Some((n, mt)) = g.end {
                        let seen = g.w * (-(sc.k * a)).exp() * mt.alb * (1. - mt.mirror);
                        if seen.max() > 1e-6 {
                            let e = m.light(sc, &Ask { x: g.o + g.d * g.t + n * sc.hs.0.min(sc.hs.2) * 0.1, d: g.d, n: Some(n), ago: (g.len + g.t) / sc.c.max(1e-9), ds: 0., px: g.t }, &mut t);
                            for j in 0..4 { px[j] += seen * e[j] }
                        }
                    }
                }
            }
            for j in 0..4 { px[j] = px[j] / (aa * aa) as f32 }
        }
        cnt.add(t);
    });
    v
}
