//! nbody: does a set of worlds hold together under true gravity? Reads `mu R J2` of the middle body, then `name mu a e inc node peri mean` a line (SI, degrees).
//! Fourth-order leapfrog (Yoshida 1990), fixed step. usage: nbody YEARS STEPS_PER_SHORTEST_ORBIT < list
use std::io::Read;
type V = [f64; 3];
fn main() {
    let a: Vec<String> = std::env::args().collect(); let years: f64 = a[1].parse().unwrap(); let per: f64 = a[2].parse().unwrap();
    let mut s = String::new(); std::io::stdin().read_to_string(&mut s).unwrap(); let mut l = s.lines().filter(|l| !l.trim().is_empty());
    let c: Vec<f64> = l.next().unwrap().split_whitespace().map(|x| x.parse().unwrap()).collect(); let (m0, r0, j2) = (c[0], c[1], c[2]);
    let mut name = vec![]; let mut mu = vec![m0]; let mut x: Vec<V> = vec![[0.; 3]]; let mut v: Vec<V> = vec![[0.; 3]]; let mut short = f64::MAX; let mut start = vec![]; let mut inside = 0.0;
    for w in l { let f: Vec<&str> = w.split_whitespace().collect(); let n: Vec<f64> = f[1..].iter().map(|x| x.parse().unwrap()).collect(); let (q, sa, e) = (n[0], n[1], n[2]); let d = |i: usize| n[i].to_radians(); let (inc, node, peri, m) = (d(3), d(4), d(5), d(6));
        let mut ea = m; for _ in 0..60 { ea -= (ea - e * ea.sin() - m) / (1. - e * ea.cos()) } inside += q; let k = m0 + inside; short = short.min(std::f64::consts::TAU * (sa * sa * sa / k).sqrt());
        let (px, py) = (sa * (ea.cos() - e), sa * (1. - e * e).sqrt() * ea.sin()); let n1 = (k / sa.powi(3)).sqrt() / (1. - e * ea.cos()); let (vx, vy) = (-sa * n1 * ea.sin(), sa * n1 * (1. - e * e).sqrt() * ea.cos());
        let (co, so, cw, sw, ci, si) = (node.cos(), node.sin(), peri.cos(), peri.sin(), inc.cos(), inc.sin()); let t = |x: f64, y: f64| [x * (co * cw - so * sw * ci) - y * (co * sw + so * cw * ci), x * (so * cw + co * sw * ci) - y * (so * sw - co * cw * ci), x * sw * si + y * cw * si];
        name.push(f[0].to_string()); mu.push(q); x.push(t(px, py)); v.push(t(vx, vy)); start.push(sa) }
    let n = x.len(); let dt = short / per; let steps = (years * 31557600. / dt) as u64;
    let force = |x: &[V], g: &mut [V]| { for q in g.iter_mut() { *q = [0.; 3] } for i in 0..n { for j in i + 1..n { let d = [x[j][0] - x[i][0], x[j][1] - x[i][1], x[j][2] - x[i][2]]; let r2 = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]; let k = 1. / (r2 * r2.sqrt());
        let (mut fx, mut fz) = (k, k); if i == 0 && j2 != 0. { let z2 = d[2] * d[2] / r2; let q = 1.5 * j2 * r0 * r0 / r2; fx = k * (1. + q * (1. - 5. * z2)); fz = k * (1. + q * (3. - 5. * z2)) }
        for a in 0..3 { let f = d[a] * if a == 2 { fz } else { fx }; g[i][a] += mu[j] * f; g[j][a] -= mu[i] * f } } } };
    let w1 = 1. / (2. - 2f64.powf(1. / 3.)); let w = [w1, 1. - 2. * w1, w1]; let mut g = vec![[0.; 3]; n]; let mut lo = vec![[f64::MAX; 3]; n]; let mut hi = vec![[f64::MIN; 3]; n]; let mut es = vec![0.0; n]; let mut cnt = 0.0; let every = (per as u64 / 7).max(1); let mut near = f64::MAX; let mut who = (0, 0);
    let mut lap = [f64::MAX, f64::MIN]; let mut end = years;
    'run: for s in 0..steps { for k in w { for i in 0..n { for a in 0..3 { x[i][a] += v[i][a] * dt * k * 0.5 } } force(&x, &mut g); for i in 0..n { for a in 0..3 { v[i][a] += g[i][a] * dt * k; x[i][a] += v[i][a] * dt * k * 0.5 } } }
        if s % every == 0 { cnt += 1.; let mut ins = m0; for i in 1..n { ins += mu[i]; let (r, u) = ([x[i][0] - x[0][0], x[i][1] - x[0][1], x[i][2] - x[0][2]], [v[i][0] - v[0][0], v[i][1] - v[0][1], v[i][2] - v[0][2]]); let d = (r[0] * r[0] + r[1] * r[1] + r[2] * r[2]).sqrt(); let u2 = u[0] * u[0] + u[1] * u[1] + u[2] * u[2]; let sa = 1. / (2. / d - u2 / ins); let ru = r[0] * u[0] + r[1] * u[1] + r[2] * u[2]; let e = (0..3).map(|a| ((u2 - ins / d) * r[a] - ru * u[a]) / ins).map(|q| q * q).sum::<f64>().sqrt();
            let h = [r[1] * u[2] - r[2] * u[1], r[2] * u[0] - r[0] * u[2], r[0] * u[1] - r[1] * u[0]]; let inc = (h[2] / (h[0] * h[0] + h[1] * h[1] + h[2] * h[2]).sqrt()).acos().to_degrees(); for (a, q) in [sa / start[i - 1], e, inc].into_iter().enumerate() { lo[i][a] = lo[i][a].min(q); hi[i][a] = hi[i][a].max(q) } es[i] += e;
            if !(sa > 0. && e < 0.95 && (sa / start[i - 1] - 1.).abs() < 0.5) || d < r0 { end = s as f64 * dt / 31557600.; println!("BROKEN: {} leaves after {:.0} years", name[i - 1], end); break 'run }
            for j in 1..i { let q = (0..3).map(|a| (x[i][a] - x[j][a]).powi(2)).sum::<f64>().sqrt(); if q < near { near = q; who = (j, i) } } }
            if n > 3 { let l = |i: usize| (x[i][1] - x[0][1]).atan2(x[i][0] - x[0][0]); let p = (l(1) - 3. * l(2) + 2. * l(3)).to_degrees().rem_euclid(360.); lap[0] = lap[0].min(p); lap[1] = lap[1].max(p) } } }
    println!("{end:.0} years, {steps} steps; nearest pass {:.0} km ({} {})", near / 1e3, name[who.0.max(1) - 1], name[who.1.max(1) - 1]); if n > 3 { println!("L1-3L2+2L3 between {:.0} and {:.0} degrees", lap[0], lap[1]) }
    for i in 1..n { println!("{:12} a {:.4}..{:.4}  e {:.4}..{:.4} mean {:.4}  inc {:.2}..{:.2}", name[i - 1], lo[i][0], hi[i][0], lo[i][1], hi[i][1], es[i] / cnt, lo[i][2], hi[i][2]) }
}
