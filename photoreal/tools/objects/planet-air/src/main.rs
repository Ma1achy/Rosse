mod air; mod land; mod view;
use air::*;
use view::*; use land::*;
use std::collections::HashMap;
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect(); let kv: HashMap<&str, &str> = a.iter().filter_map(|s| s.split_once('=')).collect(); let g = |k: &str, d: f64| kv.get(k).map(|v| v.parse().unwrap()).unwrap_or(d);
    let t = std::time::Instant::now(); let mut air = Air::load(kv["air"]);
    if a[0] == "bend" { for e in kv["el"].split(',') { let e: f64 = e.parse().unwrap(); let (b, t, _) = air.bent(0., e.to_radians() + 1e-7, 8, true).unwrap(); println!("{} {}", b.to_degrees() * 60., t[8]) } return }
    let o = Opt { nodes_mu: g("mu", 40.) as usize, ups: g("ups", 8.) as usize, around: g("around", 8.) as usize, order: g("order", 4.) as usize, bend: g("bend", 1.) > 0., delta: g("delta", 1.) as f32, beta: g("beta", 0.7) as f32, quality: g("quality", 0.6) as f32 }; if a[0] == "view" { air.solve_kept(&o, kv["air"]) } else { air.solve(&o) }
    eprintln!("solve {:.2}s, {} sweeps, {} kB", t.elapsed().as_secs_f32(), air.sweeps, (air.a.len() + air.tsun.len()) * NL * 4 / 1024);
    air.halo = (g("ha", 6.5) as f32, g("hb", 2.5) as f32); air.quality = g("vq", g("quality", 0.6)) as f32;
    if a[0] == "probe" {   // stdin: height el az star_el (degrees) -> 16 radiances
        let s = std::io::read_to_string(std::io::stdin()).unwrap(); let (si, mu) = (g("single", 1.) > 0., g("multi", 1.) > 0.);
        for l in s.lines() { let v: Vec<f64> = l.split_whitespace().map(|x| x.parse().unwrap()).collect(); let dir = |e: f64, a: f64| { let (e, a) = (e.to_radians(), a.to_radians()); [e.cos() * a.cos(), e.cos() * a.sin(), e.sin()] }; if g("count", 0.) > 0. { let mut n = 0; air.walk(v[0], v[1].to_radians().sin(), |_, _, _, _| n += 1); println!("{n}"); continue } let (r, _) = air.ray([0., 0., air.r + v[0]], dir(v[1], v[2]), dir(v[3], 0.), si, mu); println!("{}", (0..NL).map(|i| format!("{:.6e}", r[i] * air.e[i])).collect::<Vec<_>>().join(" ")) }
    }
    // view: el az fov alt sun saz land=0/1/2(no sea) kind=0 earth,1 bare. Azimuth 0 is +x, the sea side.
    if a[0] == "view" {
        let rad = |k: &str, d: f64| g(k, d).to_radians(); let out = kv["out"]; let dir = std::path::Path::new(out).parent().unwrap().to_str().unwrap(); let landk = g("land", 0.) as u8; let mut land = if landk > 0 { Some(Land::new(landk == 1, g("height", 5000.) as f32, g("seed", 3.) as u64, dir)) } else { None }; if let Some(l) = land.as_mut() { l.rough = g("rough", 1.) as f32 }
        let (el, az) = (rad("sun", 10.), rad("saz", 0.)); let s = [el.cos() * az.cos(), el.cos() * az.sin(), el.sin()]; if let Some(l) = land.as_mut() { if g("shade", 1.) > 0. && el > -0.03 { l.shadows(el + 0.004 * (-el * 20.).exp().min(2.), az, air.sun.max(0.0015)) } }
        let (x, y) = (g("x", 0.), g("y", 0.)); let gz = land.as_ref().map(|l| l.height(x, y, 0.5).max(0.) as f64).unwrap_or(0.); let mut z = gz + g("alt", 2.); if kv.contains_key("z") { z = g("z", 0.) } let o = [x, y, air.r + z - if land.is_some() { (x * x + y * y) / (2. * air.r) } else { 0. }]; eprintln!("eye at {z:.0} m, ground {gz:.0} m");
        let (e, b) = (rad("el", 5.), rad("az", 0.)); let f = [e.cos() * b.cos(), e.cos() * b.sin(), e.sin()]; let right = [b.sin(), -b.cos(), 0.]; let up = cross(right, f); let roll = rad("roll", 0.); let (r2, u2) = (add([right[0] * roll.cos(), right[1] * roll.cos(), 0.], up, roll.sin()), add([up[0] * roll.cos(), up[1] * roll.cos(), up[2] * roll.cos()], right, -roll.sin()));
        // sheet=height:tau:size:cover:ice:stretch:seed,...
        let sheets = kv.get("sheets").map(|v| v.split(',').map(|c| { let q: Vec<f64> = c.split(':').map(|x| x.parse().unwrap()).collect(); Sheet { z: q[0], tau: q[1] as f32, size: q[2], cover: q[3] as f32, ice: q[4] > 0., stretch: q[5], seed: q[6] as u64 } }).collect()).unwrap_or_default();
        let fog = if g("fog", 0.) > 0. { Some(Fog { top: g("fog", 0.) as f32, ext: g("fogext", 0.012) as f32 }) } else { None };
        let weather = kv.get("weather").map(|p| { let b = std::fs::read(p).unwrap(); let u = |i: usize| u32::from_le_bytes(b[i..i + 4].try_into().unwrap()) as usize; (u(0), u(4), b[8..].chunks(4).map(|c| f32::from_le_bytes(c.try_into().unwrap())).collect::<Vec<f32>>()) });
        let table = |k: &str| kv.get(k).map(|p| std::fs::read(p).unwrap().chunks_exact(4 * NL).map(|c| { let mut v = ZERO; for i in 0..NL { v[i] = f32::from_le_bytes(c[4 * i..4 * i + 4].try_into().unwrap()) } v }).collect::<Vec<V>>());
        let v = View { w: g("w", 960.) as usize, h: g("h", 540.) as usize, ss: g("ss", 2.) as usize, o, f, r: r2, u: u2, tan: (rad("fov", 70.) * 0.5).tan(), s, land, sheets, fog, weather, kind: g("kind", 0.) as u8, detail: g("detail", 1.), shafts: g("shafts", 1.) > 0., spin: rad("spin", 0.), lon: g("lon", 0.) / 360., wind: g("wind", 6.), coarse: g("coarse", 1.), ice: table("ice"), drop: table("drop"), plate: table("plate"), rain: table("rain").map(|t| { let q: Vec<f64> = kv["shower"].split(':').map(|x| x.parse().unwrap()).collect(); (t, q.try_into().unwrap()) }) };
        let t = std::time::Instant::now(); let im = v.render(&air); eprintln!("view {:.1}s", t.elapsed().as_secs_f32()); let mut b: Vec<u8> = vec![]; b.extend((im.w as u32).to_le_bytes()); b.extend((im.h as u32).to_le_bytes()); for p in &im.px { for c in p { b.extend(c.to_le_bytes()) } } std::fs::write(out, b).unwrap();
    }
}
