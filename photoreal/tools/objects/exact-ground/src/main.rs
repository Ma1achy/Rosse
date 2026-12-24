//! check: every sum of cases.txt on this machine. `check time`: what blocks cost.
use rosse_exact_ground::{firm, probe::*, Footing};
use std::time::Instant;
fn main() {
    println!("native {} {}", std::env::consts::ARCH, std::env::consts::OS);
    if std::env::args().nth(1).as_deref() == Some("time") { return time(); }
    let t = Instant::now();
    let off: usize = std::thread::scope(|s| {
        let all: Vec<_> = cases().into_iter().map(|c| s.spawn(move || {
            let got: Vec<String> = (0..KINDS.len()).map(|k| format!("{:016x}", probe(&mut Footing::new(firm(c.land, c.radius)), k, &c.steep, 7919))).collect();
            let off = got.iter().zip(&c.sums).filter(|(a, b)| a != b).count() + KINDS.len().abs_diff(c.sums.len());
            println!("{:8} {} {}", c.name, got.join(" "), if off == 0 { "agrees" } else { "DIFFERS" });
            off
        })).collect();
        all.into_iter().map(|h| h.join().unwrap()).sum()
    });
    println!("{} sums differ; {:.1} s", off, t.elapsed().as_secs_f64());
    std::process::exit((off > 0) as i32);
}
fn time() {
    for c in cases() {
        let mut f = Footing::new(firm(c.land, c.radius));
        let m = f.across / 8;
        let t = Instant::now();
        for n in 0..600 { let g = |k: f64| ((n as f64 * k).fract() * m as f64) as i32; f.maker.block(n % 6, g(0.61803), g(0.75488)); }
        let far = t.elapsed().as_secs_f64() / 600.0;
        let (x, y) = ((m as f64 * 0.4) as i32, (m as f64 * 0.66) as i32);
        for n in 0..2500 { f.block(1, x + n % 50, y + n / 50); }
        let t = Instant::now();
        for n in 0..2500 { f.maker.block(1, x + 50 + n % 50, y + n / 50); }
        let near = t.elapsed().as_secs_f64() / 2500.0;
        let t = Instant::now();
        let mut s = 0.0;
        for n in 0..1_000_000 { let h = 4.0 * m as f64; s += f.at(rosse_exact_ground::maker::on_face(1, (x as f64 * 8.0 + (n % 300) as f64) / h - 1.0, (y as f64 * 8.0 + (n % 7) as f64) / h - 1.0)).0; }
        println!("{:8} far block {:.3} ms, next to the last {:.3} ms, known read {:.2} us ({:.0})", c.name, far * 1e3, near * 1e3, t.elapsed().as_secs_f64(), s / 1e6);
    }
}
