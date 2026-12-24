use one_light::{base::*, eye::*, rivals::*, scene::*, score::*, *};
use std::{fs, io::Write, time::Instant};

fn load(p: &str, n: usize) -> Option<Vec<f32>> { let b = fs::read(p).ok()?; if b.len() != n * 4 { return None } Some(b.chunks_exact(4).map(|c| f32::from_le_bytes([c[0], c[1], c[2], c[3]])).collect()) }
fn save(p: &str, v: &[f32]) { let mut b = Vec::with_capacity(v.len() * 4); for x in v { b.extend(x.to_le_bytes()) } fs::File::create(p).unwrap().write_all(&b).unwrap() }
fn flat(v: &[truth::Parts]) -> Vec<f32> { v.iter().flat_map(|p| p.iter().flat_map(|c| [c.0, c.1, c.2])).collect() }
fn parts(v: &[f32]) -> Vec<truth::Parts> { v.chunks_exact(12).map(|c| std::array::from_fn(|i| V(c[3 * i], c[3 * i + 1], c[3 * i + 2]))).collect() }

/// The truth, kept on disk once traced.
fn exact(sc: &Scene, t: f32, w: usize, h: usize, spp: usize) -> [Vec<truth::Parts>; 2] {
    let p = |i| format!("out/truth-{}-{t}-{w}-{spp}-{i}.f32", sc.name);
    if let (Some(a), Some(b)) = (load(&p(0), w * h * 12), load(&p(1), w * h * 12)) { return [parts(&a), parts(&b)] }
    let s = Instant::now();
    let r = truth::trace(sc, w, h, spp);
    eprintln!("{} truth {:.0} s", sc.name, s.elapsed().as_secs_f32());
    save(&p(0), &flat(&r[0])); save(&p(1), &flat(&r[1]));
    r
}
fn picture(p: &str, base: &[C], v: &[truth::Parts]) {
    save(p, &base.iter().zip(v).flat_map(|(b, q)| { let c = *b + q[0] + q[1] + q[2] + q[3]; [c.0, c.1, c.2] }).collect::<Vec<_>>());
}
pub fn make(how: &str, sc: &Scene, bytes: usize) -> Kept {
    let mut c = Choice::at(bytes);
    match how {
        "plan" => plan(sc, bytes), "cache" => cache(sc, bytes), "cascade" => cascade(sc, bytes), "probes" => probes(sc, bytes),
        h if h.starts_with("choice") => {
            for o in h.split('+').skip(1) { let (k, v) = o.split_once('=').unwrap(); match k { "nc" => c.nc = v.parse().unwrap(), "rays" => c.rays = v.parse().unwrap(), "rounds" => c.rounds = v.parse().unwrap(), "open" => c.open = v.parse().unwrap(), "split" => c.split = v == "1", "guard" => c.guard = v == "1", _ => panic!("{k}") } }
            mixture(sc, &c)
        }
        _ => panic!("{how}"),
    }
}
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let opt = |k: &str, d: &str| a.iter().find_map(|x| x.strip_prefix(&format!("{k}=")).map(String::from)).unwrap_or(d.into());
    let num = |k: &str, d: usize| opt(k, &d.to_string()).parse::<usize>().unwrap();
    let names: Vec<String> = { let s = opt("scene", "all"); if s == "all" { scenes::NAMES.iter().map(|s| s.to_string()).collect() } else { s.split(',').map(String::from).collect() } };
    fs::create_dir_all("out").unwrap();
    let (w, spp, mb) = (num("w", 384), num("spp", 128), opt("mb", "6").parse::<f32>().unwrap());
    let (h, aa) = (num("h", w * 9 / 16), num("aa", 2));
    for name in names {
        let t: f32 = opt("t", &scenes::still(&name).to_string()).parse().unwrap();
        let s0 = Instant::now();
        let sc = scenes::at(&name, t);
        eprintln!("{name} built {:.1} s, {} strong, {} weak", s0.elapsed().as_secs_f32(), sc.strong().len(), sc.tree.list.len());
        match a[0].as_str() {
            "truth" => { let r = exact(&sc, t, w, h, spp); let b = base(&sc, w, h, 3); let m: Vec<_> = r[0].iter().zip(&r[1]).map(|(p, q)| std::array::from_fn(|i| (p[i] + q[i]) * 0.5)).collect(); picture(&format!("out/pic-{name}-{t}-{w}-truth.f32"), &b, &m) }
            "score" => {
                let r = exact(&sc, t, w, h, spp);
                let b = base(&sc, w, h, 3);
                for how in opt("how", "plan,cache,cascade,probes,sampler,choice").split(',') {
                    let s = Instant::now();
                    let cnt = Count::default();
                    let (v, bytes, fill) = if how == "sampler" { let (v, f) = sampler(&sc, w, h, num("n", 8), 0); (v, 0, f) } else {
                        let k = make(how, &sc, (mb * 1e6) as usize);
                        (draw(&sc, &k, w, h, aa, &cnt), k.bytes(), k.fill())
                    };
                    let c = cnt.get();
                    let px = (w * h * aa * aa) as f32;
                    for (row, q) in rows(&v, &r, &b, w, h) {
                        if q.share < 1e-3 { continue }
                        println!("{name}\t{how}\t{row}\t{:.3}\t{:+.3}\t{:.4}\t{:.4}\t{:.4}\t{:.3}\t{:.3}\t{:.2}\t{:.1}\t{:.1}\t{:.2}\t{:.1}\t{:.1}\t{:.2}", q.share, q.bias, q.mid, q.worst, q.noise, q.detail, q.leak, bytes as f32 / 1e6, fill.reads as f32 / 1e6, fill.sums as f32 / 1e6, fill.rays as f32 / 1e6, c.reads as f32 / px, c.sums as f32 / px, c.rays as f32 / px);
                    }
                    eprintln!("{name} {how} {:.1} s", s.elapsed().as_secs_f32());
                    if opt("pic", "1") == "1" { picture(&format!("out/pic-{name}-{t}-{w}-{}.f32", how.replace(['+', '='], "_")), &b, &v) }
                }
            }
            _ => panic!("truth | score"),
        }
    }
}
