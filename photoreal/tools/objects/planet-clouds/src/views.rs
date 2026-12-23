//! Named views. Lengths in km.
use crate::{clouds::*, render::*, weather::*, gcm};
pub fn draw(arg: &dyn Fn(&str, &str) -> String) {
    let dir = arg("--out", "w"); let k: f64 = arg("--scale", "1").parse().unwrap(); let t = std::time::Instant::now(); let num = |n: &str, d: f64| -> f64 { arg(n, &d.to_string()).parse().unwrap() };
    let rd = |p: &str| -> Vec<f32> { std::fs::read(p).unwrap_or_else(|e| panic!("{p} {e}")).chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect() };
    let model = Model::load(&dir, gcm::record(&arg("--world", "earth"))); let fd = rd(&format!("{dir}/fine.f32")); let fw = ((fd.len() / C * 2) as f64).sqrt() as usize; let ld = rd(&arg("--land", "")); let lw = ((ld.len() / 6 * 2) as f64).sqrt() as usize;
    let air = Air::load(&arg("--air", "")); let r = air.r[0]; let mut sky = Sky { fine: Fine { w: fw, d: fd }, model, r, land: Land::new(lw, ld), pages: vec![], kind: num("--kind", 0.0) as u32, top: num("--top", 19.0) };
    let (lon, lat) = (num("--lon", 0.0), num("--lat", 10.0)); let c = lonlat(lon, lat); let (e, n) = frame(c); let w = (num("--w", 1600.0) * k) as usize; let h = (num("--h", 1600.0) * k) as usize; let pk = num("--page", 1.0); let spp = num("--spp", 4.0) as usize;
    // star by its height and bearing at the point below the camera
    let (el, az) = (num("--el", 50.0).to_radians(), num("--az", 200.0).to_radians()); let s = unit(add(add([c[0] * el.sin(), c[1] * el.sin(), c[2] * el.sin()], n, el.cos() * az.cos()), e, el.cos() * az.sin()));
    let alt = num("--alt", 20000.0); let pitch = num("--pitch", -90.0).to_radians(); let hd = num("--head", 0.0).to_radians(); let o = [c[0] * (r + alt), c[1] * (r + alt), c[2] * (r + alt)]; let fwd = add([n[0] * hd.cos(), n[1] * hd.cos(), n[2] * hd.cos()], e, hd.sin()); let f = unit(add(sc_(c, pitch.sin()), fwd, pitch.cos())); let u = unit(add(sc_(c, pitch.cos()), fwd, -pitch.sin()));
    // pages: squares around the point below, each finer one smaller; "half:size"
    for p in arg("--pages", "11000:5000").split(',') { let q: Vec<f64> = p.split(':').map(|x| x.parse().unwrap()).collect(); let ahead = if q.len() > 2 { q[2] } else { 0.0 } / r; let pc = unit(add(sc_(c, ahead.cos()), fwd, ahead.sin())); sky.add_page(pc, q[0], (q[1] * pk) as usize); }
    // lightning in one exposure: strokes sit in the deepest rain within reach, 0.3 to 3 MJ of visible light each
    let mut flash = vec![]; for i in 0..num("--flash", 0.0) as usize * 60 { let h = crate::noise::hash(i as i32, 3, 9, 4); let (a, b) = ((h & 0xffff) as f64 / 65536.0 * 6.2832, ((h >> 16) as f64 / 65536.0).sqrt() * num("--reach", 900.0) / r); let ah = num("--ahead", 0.0) / r; let m = unit(add(sc_(c, ah.cos()), fwd, ah.sin())); let (me, mn) = frame(m); let d = unit(add(add(m, me, b * a.cos()), mn, b * a.sin())); let k = sky.read(d).0; if k[11] > 120.0 && flash.len() < num("--flash", 0.0) as usize { flash.push(Flash { p: sc_(d, r + (0.45 * k[4]) as f64 + 1.0), e: 0.0012 * 10f32.powf((h >> 7 & 255) as f32 / 255.0) }) } }
    eprintln!("flashes {}", flash.len()); eprintln!("pages {:?}", t.elapsed()); let sc = Scene { sky: &sky, air: &air, s, q: num("--q", 1.0) as f32, clouds: num("--clouds", 1.0) > 0.0, flash, shafts: num("--shafts", 0.0) > 0.0 };
    let img = sc.draw(&Cam { o, f, u, fov: num("--fov", 45.0), w, h, spp }); eprintln!("drawn {:?}", t.elapsed()); let name = arg("--name", "view"); let mut b: Vec<u8> = (w as u32).to_le_bytes().to_vec(); b.extend((h as u32).to_le_bytes()); b.extend(img.iter().flat_map(|x| x.to_le_bytes())); std::fs::write(format!("{dir}/{name}.lin"), b).unwrap();
}
fn sc_(a: V, k: f64) -> V { [a[0] * k, a[1] * k, a[2] * k] }
/// Flat map of columns: optical depth of the three layers and heights, for tuning and statistics.
pub fn map(arg: &dyn Fn(&str, &str) -> String) {
    let dir = arg("--out", "w"); let rd = |p: &str| -> Vec<f32> { std::fs::read(p).unwrap().chunks_exact(4).map(|b| f32::from_le_bytes(b.try_into().unwrap())).collect() }; let num = |n: &str, d: f64| -> f64 { arg(n, &d.to_string()).parse().unwrap() };
    let fd = rd(&format!("{dir}/fine.f32")); let fw = ((fd.len() / C * 2) as f64).sqrt() as usize; let ld = rd(&arg("--land", "")); let lw = ((ld.len() / 6 * 2) as f64).sqrt() as usize; let sky = Sky { fine: Fine { w: fw, d: fd }, model: Model::load(&dir, gcm::earth()), r: 6371.0, land: Land::new(lw, ld), pages: vec![], kind: 0, top: 19.0 };
    let w = num("--w", 1200.0) as usize; let (l0, a0, sp) = (num("--lon", 0.0), num("--lat", 0.0), num("--span", 360.0)); let h = w / 2; let tx = sp / 360.0 * 40030.0 / w as f64; let mut o = vec![0f32; w * h * K]; let p = crate::m::P(o.as_mut_ptr());
    crate::m::par(h, |j| { let row = p.slice(j * w * K, w * K); let mut f = [0f32; C]; for i in 0..w { let d = lonlat(l0 + ((i as f64 + 0.5) / w as f64 - 0.5) * sp, (a0 + (0.5 - (j as f64 + 0.5) / h as f64) * sp * 0.5).clamp(-90.0, 90.0)); sky.fine.read(d, &mut f); row[i * K..(i + 1) * K].copy_from_slice(&sky.column(d, tx, &f)); } });
    std::fs::write(format!("{dir}/map.f32"), o.iter().flat_map(|x| x.to_le_bytes()).collect::<Vec<u8>>()).unwrap();
}
