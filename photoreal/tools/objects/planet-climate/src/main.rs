#![allow(clippy::needless_range_loop)]
mod climate; mod grid; mod m; mod noise; mod record; mod rivers;
use climate::*; use record::*;
fn rd(p: &str) -> Vec<f32> { std::fs::read(p).unwrap_or_else(|e| panic!("{p}: {e}")).chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect() }
fn wr(p: &str, a: &[f32]) { let b: Vec<u8> = a.iter().flat_map(|x| x.to_le_bytes()).collect(); std::fs::write(p, b).unwrap() }
/// Height and share of sea averaged to n cells a side; height is that of the land in the cell where land leads.
fn coarser(a: Vec<f32>, n: usize) -> Vec<f32> { let c = a.len() / 2; let s = ((c / 6) as f64).sqrt() as usize; if n == 0 || n >= s { return a } let k = s / n; let d = 6 * n * n; let (mut land, mut bed, mut wet) = (vec![0f32; d], vec![0f32; d], vec![0f32; d]); for i in 0..c { let j = i / (s * s) * n * n + i / s % s / k * n + i % s / k; if a[c + i] > 0.5 { wet[j] += 1.0; bed[j] += a[i] } else { land[j] += a[i] } } let q = (k * k) as f32; let mut o = vec![0f32; 2 * d]; for j in 0..d { let w = wet[j] / q; o[j] = if w > 0.5 { bed[j] / wet[j] } else { (land[j] / (q - wet[j])).max(1.0) }; o[d + j] = w; } o }
fn main() {
    let a: Vec<String> = std::env::args().collect(); let opt = |k: &str, d: &str| a.iter().position(|x| x == k).map(|i| a[i + 1].clone()).unwrap_or(d.into());
    match a.get(1).map(|s| s.as_str()).unwrap_or("") {
        // climate WORLD --crust FILE --out DIR : FILE holds height for 6 x n x n cells (sea bed below 0), then the share of sea
        "climate" => { let w = world(&a[2]); let raw = coarser(rd(&opt("--crust", "")), opt("--n", "0").parse().unwrap()); let c = raw.len() / 2; let n = ((c / 6) as f64).sqrt() as usize; let sea = raw[c..].to_vec(); let h: Vec<f32> = raw[..c].iter().zip(&sea).map(|(x, s)| if *s > 0.5 { 0.0 } else { x.max(0.0) }).collect(); let depth = raw[..c].iter().map(|x| (-x).max(0.0)).collect(); let sea = sea.iter().map(|s| if *s > 0.5 { 1.0 } else { 0.0 }).collect();
            let y: usize = opt("--years", "0").parse().unwrap(); let cl = if y > 0 { let mut c = Climate::new(w, n, h, depth, sea); c.run_all(y); c } else { Climate::quick(w, n, h, depth, sea) }; let o = opt("--out", "out"); std::fs::create_dir_all(&o).unwrap(); dump(&cl, &o);
            // rivers on the finer land, if it is given
            let fine = opt("--land", ""); if !fine.is_empty() { let t = std::time::Instant::now(); let raw = rd(&fine); let c = raw.len() / 2; let n = ((c / 6) as f64).sqrt() as usize; let r = rivers::Rivers::new(&cl, n, &raw[..c]); for (k, v) in [("q", &r.q), ("qc", &r.qc), ("qs", &r.qs), ("lake", &r.lake), ("salt", &r.salt), ("level", &r.level)] { wr(&format!("{o}/{k}.f32"), v) } let w = &r.count; println!("rivers, 1000 km3 a year | handed over {:.2} = to the sea {:.2} + dried in lakes {:.2} (difference {:.1e}); largest mouth {:.0} m3/s; lakes {:.2} % and closed basins {:.1} % of land; {:.2} s", w.given, w.to_sea, w.lakes, w.given - w.to_sea - w.lakes, w.largest, 100.0 * w.lake_area / w.land_area, 100.0 * w.closed_area / w.land_area, t.elapsed().as_secs_f64()); } }
        // record WORLD : what the land maker needs, as JSON
        "record" => { let r = world(&a[2]); println!("{{\"name\":\"{}\",\"seed\":{},\"radius\":{},\"g\":{},\"sea\":{},\"land\":{},\"tilt\":{},\"lapse\":{}}}", r.name, r.seed, r.radius, r.g, r.sea, r.land, r.tilt, r.lapse()); }
        x => panic!("unknown command {x}"),
    }
}
fn dump(cl: &Climate, o: &str) {
    let all = |v: &Vec<Vec<f32>>| v.concat(); for (n, f) in [("t", &cl.t), ("rain", &cl.rain), ("evap", &cl.evap), ("pet", &cl.pet), ("vap", &cl.vap), ("snow", &cl.snow), ("soil", &cl.soil), ("cloud", &cl.cloud), ("hum", &cl.hum), ("run", &cl.run)] { wr(&format!("{o}/{n}.f32"), &all(f)) }
    let w: Vec<f32> = cl.wind.iter().flatten().flatten().cloned().collect(); wr(&format!("{o}/wind.f32"), &w); wr(&format!("{o}/cur.f32"), &cl.cur.iter().flatten().cloned().collect::<Vec<_>>()); wr(&format!("{o}/rise.f32"), &cl.rise); wr(&format!("{o}/h.f32"), &cl.h); wr(&format!("{o}/sea.f32"), &cl.sea); wr(&format!("{o}/ice.f32"), &cl.ice); wr(&format!("{o}/area.f32"), &cl.g.area); wr(&format!("{o}/dir.f32"), &cl.g.dir.iter().flatten().cloned().collect::<Vec<_>>());
    let b = &cl.bud; let k = 1e-15; println!("water, 1000 km3 a year | sea: up {:.1} down {:.1} | land: down {:.1} up {:.1} runs off {:.1} | ice grows {:.1} ground {:.2} air {:.3} | made by clipping {:.3}", b.sea_evap * k, b.sea_rain * k, b.land_rain * k, b.land_evap * k, b.runoff * k, b.ice_growth * k, b.ground_change * k, b.air_change * k, b.clipped * k);
    let mut bond=[0f64;2]; for m in 0..12 { for i in 0..cl.g.c { let q=cl.sun(cl.g.dir[i],m); let a=cl.albedo(i,m,q.1,cl.r.red()); bond[0]+=(q.0*a*cl.g.area[i]) as f64; bond[1]+=(q.0*cl.g.area[i]) as f64 } } println!("light sent back {:.3}", bond[0]/bond[1]); let up = b.sea_evap + b.land_evap; let down = b.sea_rain + b.land_rain; println!("evaporation less rain less change in the air, over the rain: {:.2e}; heat left over {:.2} W/m2", (up - down - b.air_change + b.clipped) / down, cl.balance); for (n, s) in &cl.secs { println!("  {n:14} {s:.2} s") }
}
