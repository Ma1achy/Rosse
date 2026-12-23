#![allow(clippy::needless_range_loop)]
mod climate; mod grid; mod m; mod noise; mod record;
use climate::*; use record::*;
fn rd(p: &str) -> Vec<f32> { std::fs::read(p).unwrap_or_else(|e| panic!("{p}: {e}")).chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect() }
fn wr(p: &str, a: &[f32]) { let b: Vec<u8> = a.iter().flat_map(|x| x.to_le_bytes()).collect(); std::fs::write(p, b).unwrap() }
fn main() {
    let a: Vec<String> = std::env::args().collect(); let opt = |k: &str, d: &str| a.iter().position(|x| x == k).map(|i| a[i + 1].clone()).unwrap_or(d.into());
    match a.get(1).map(|s| s.as_str()).unwrap_or("") {
        // climate WORLD --crust FILE --out DIR : FILE holds height for 6 x n x n cells (sea bed below 0), then the share of sea
        "climate" => { let w = world(&a[2]); let raw = rd(&opt("--crust", "")); let c = raw.len() / 2; let n = ((c / 6) as f64).sqrt() as usize; let sea = raw[c..].to_vec(); let h: Vec<f32> = raw[..c].iter().zip(&sea).map(|(x, s)| if *s > 0.5 { 0.0 } else { x.max(0.0) }).collect(); let depth = raw[..c].iter().map(|x| (-x).max(0.0)).collect(); let sea = sea.iter().map(|s| if *s > 0.5 { 1.0 } else { 0.0 }).collect();
            let mut cl = Climate::new(w, n, h, depth, sea); cl.run_all(opt("--years", "6").parse().unwrap()); let o = opt("--out", "out"); std::fs::create_dir_all(&o).unwrap(); dump(&cl, &o); }
        x => panic!("unknown command {x}"),
    }
}
fn dump(cl: &Climate, o: &str) {
    let all = |v: &Vec<Vec<f32>>| v.concat(); for (n, f) in [("t", &cl.t), ("rain", &cl.rain), ("evap", &cl.evap), ("pet", &cl.pet), ("vap", &cl.vap), ("snow", &cl.snow), ("soil", &cl.soil), ("cloud", &cl.cloud), ("hum", &cl.hum), ("run", &cl.run)] { wr(&format!("{o}/{n}.f32"), &all(f)) }
    let w: Vec<f32> = cl.wind.iter().flatten().flatten().cloned().collect(); wr(&format!("{o}/wind.f32"), &w); wr(&format!("{o}/cur.f32"), &cl.cur.iter().flatten().cloned().collect::<Vec<_>>()); wr(&format!("{o}/rise.f32"), &cl.rise); wr(&format!("{o}/h.f32"), &cl.h); wr(&format!("{o}/sea.f32"), &cl.sea); wr(&format!("{o}/ice.f32"), &cl.ice); wr(&format!("{o}/area.f32"), &cl.g.area); wr(&format!("{o}/dir.f32"), &cl.g.dir.iter().flatten().cloned().collect::<Vec<_>>());
    let b = &cl.bud; let k = 1e-15; println!("water, 1000 km3 a year | sea: up {:.1} down {:.1} | land: down {:.1} up {:.1} runs off {:.1} | ice grows {:.1} ground {:.2} air {:.3} | made by clipping {:.3}", b.sea_evap * k, b.sea_rain * k, b.land_rain * k, b.land_evap * k, b.runoff * k, b.ice_growth * k, b.ground_change * k, b.air_change * k, b.clipped * k);
    let mut bond=[0f64;2]; for m in 0..12 { for i in 0..cl.g.c { let q=cl.sun(cl.g.dir[i],m); let a=cl.albedo(i,m,q.1,cl.r.red()); bond[0]+=(q.0*a*cl.g.area[i]) as f64; bond[1]+=(q.0*cl.g.area[i]) as f64 } } println!("light sent back {:.3}", bond[0]/bond[1]); let up = b.sea_evap + b.land_evap; let down = b.sea_rain + b.land_rain; println!("evaporation less rain less change in the air, over the rain: {:.2e}; heat left over {:.2} W/m2", (up - down - b.air_change + b.clipped) / down, cl.balance); for (n, s) in &cl.secs { println!("  {n:14} {s:.2} s") }
}
