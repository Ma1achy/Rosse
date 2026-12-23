mod m; mod gcm; mod noise; mod weather; mod clouds; mod cyclone; mod sunvol; mod render; mod views; #[cfg(test)] mod tests;
use gcm::*;
fn readf(p: &str) -> Vec<f32> { std::fs::read(p).unwrap_or_else(|e| panic!("{p}: {e}")).chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect() }
pub fn writef(p: &str, d: &[f32]) { let b: Vec<u8> = d.iter().flat_map(|x| x.to_le_bytes()).collect(); std::fs::write(p, b).unwrap() }
fn main() {
    let a: Vec<String> = std::env::args().collect(); let arg = |k: &str, d: &str| a.iter().position(|x| x == k).map(|i| a[i + 1].clone()).unwrap_or(d.into());
    match a[1].as_str() {
        "climate" => climate({ let mut r = record(&arg("--world", "earth")); /* what many-suns/climate.rs worked out from every star */ let set = |k: &str, v: &mut f32| if let Ok(x) = arg(k, "").parse() { *v = x }; set("--teq", &mut r.t_eq); set("--tpole", &mut r.t_pole); set("--stand", &mut r.declination); r }, &arg("--land", ""), &arg("--out", "w"), arg("--nx", "128").parse().unwrap(), arg("--days", "30").parse().unwrap(), arg("--seed", "1").parse().unwrap()),
        "fine" => { let m = weather::Model::load(&arg("--out", "w"), record(&arg("--world", "earth"))); let t = std::time::Instant::now(); let f = weather::Fine::build(&m, arg("--w", "1024").parse().unwrap(), arg("--hours", "48").parse().unwrap(), if arg("--about", "").is_empty() { None } else { let q: Vec<f64> = arg("--about", "").split(':').map(|x| x.parse().unwrap()).collect(); Some((weather::lonlat(q[0], q[1]), q[2])) }); eprintln!("fine page {:?}", t.elapsed()); writef(&format!("{}/{}", arg("--out", "w"), arg("--fine", "fine.f32")), &f.d); }
        "draw" => views::draw(&arg), "map" => views::map(&arg),
        _ => panic!("climate | fine | draw"),
    }
}
/// Spin up, then keep a two-day history for the fine weather page.
fn climate(rec: Rec, land: &str, out: &str, nx: usize, days: f64, seed: u32) {
    let f = readf(land); let hw = ((f.len() / 6 * 2) as f64).sqrt() as usize; let h: Vec<f32> = f.chunks(6).map(|c| c[0]).collect(); let w: Vec<f32> = f.chunks(6).map(|c| c[3]).collect();
    let mut g = Gcm::new(rec, nx, &h, hw, &w, seed); let mut b = vec![]; let t0 = std::time::Instant::now(); let mut day = 0; let mut hist: Vec<f32> = vec![]; let mut next = days * 86400.0; let mut n = 0;
    while n < 17 { g.step(&mut b);
        if (g.time / 86400.0) as i32 > day { day = (g.time / 86400.0) as i32; if day as f64 > days * 0.5 { g.average(); } if day % 2 == 0 { let um = g.u.iter().fold(0f32, |a, &b| if b.is_finite() { a.max(b.abs()) } else { f32::INFINITY }); let k = g.ps.len() as f32; eprintln!("day {day} max u {um:.1} ps {:.0} rain {:.2}+{:.2} {:.1}s", g.ps.iter().sum::<f32>() / k, g.crain.iter().sum::<f32>() / k, g.lrain.iter().sum::<f32>() / k, t0.elapsed().as_secs_f32()); if !um.is_finite() { panic!("blew up") } } }
        if g.time < days * 86400.0 - 10800.0 { g.cond.fill(0.0); g.snap_reset(); }
        if g.time >= next { let s = g.snap(); for x in [&s.u, &s.v, &s.w, &s.t, &s.q, &s.s] { hist.extend_from_slice(x) } next += 10800.0; n += 1; }
    }
    std::fs::create_dir_all(out).unwrap(); let mm: Vec<f32> = g.mean.iter().map(|x| (x / g.nmean) as f32).collect(); writef(&format!("{out}/mean.f32"), &mm); writef(&format!("{out}/hist.f32"), &hist);
    let mut o = vec![nx as f32]; for x in [&g.ps, &g.crain, &g.lrain, &g.ctop, &g.sea, &g.phis] { o.extend_from_slice(x) } o.extend((0..g.ny).flat_map(|j| (0..nx).map(move |i| (i, j))).map(|(i, j)| g.tsurf(i, j)).collect::<Vec<_>>()); writef(&format!("{out}/now.f32"), &o);
}
