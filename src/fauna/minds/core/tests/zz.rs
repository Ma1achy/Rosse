use rosse_exact_minds::{leaves::*, season::*, time::*};
#[test] fn zz() { let air = Weather::new(4); let land = |x: f64, y: f64| 0.1 * x + 0.05 * y; let o = Oak::new(77, rosse_motion::m::V(3.0, 4.0, 0.0), 11.0, 4000, Sky::home(), &air, &land);
 let (mut n, mut over, mut worst, mut rough) = (0u64, 0u64, 0.0f64, 0.0f64);
 for s in 0..4000 { let f = o.fall(s, 5); let mut was = o.drift(&f, 5, f.go).p; let mut t = f.go; while t < f.down.add_milli(1500) { let t1 = t.add_milli(16); let p = o.drift(&f, 5, t1).p; let v = air.at(p, 8.0, t1).len(); let d = (p - was).len(); let lim = 0.016 * (1.7 * v + 7.0); n += 1; if d >= lim { over += 1; if d / lim > worst { worst = d / lim; }
   let mut q = was; let mut most = 0.0f64; for k in 1..=16 { let r = o.drift(&f, 5, T(t.0 + (t1.0 - t.0) * k / 16)).p; most = most.max((r - q).len()); q = r; } rough = rough.max(most / (d / 16.0)); println!("leaf {s} {:.4} m, limit {:.4}, finest step {:.2} of an even one, speed {:.2} m/s, {:.2} s after", d, lim, most / (d / 16.0), d / 0.016, t1.since(f.go)); } was = p; t = t1; } }
 println!("ZZ {n} steps of 4000 leaves, {over} over, worst {worst:.4} of the limit, roughest {rough:.3}"); }
