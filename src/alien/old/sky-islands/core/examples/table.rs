//! Counts of the pictures by the native program. For one run only.
fn main() {
    let mut names: Vec<String> = vec![];
    for k in ["holm-1", "holm-3", "holm-4", "holm-2", "tree-fern", "fig"] { for q in 0..3 { for v in 0..2 { names.push(format!("{k}/{q}/{v}/1")); } } }
    for k in ["rhododendron", "laurel-understory", "hazel"] { for v in 0..3 { names.push(format!("{k}/{v}")); } }
    for k in ["fern", "nest-fern", "bromeliad", "tree-orchid", "moss", "feather-moss", "haircap", "beard-lichen", "ivy", "philodendron", "heliconia", "begonia", "ginger", "sedge", "saxifrage", "seedling", "tussock", "twigs", "harebell", "dusk-fern"] { for f in 1..3 { for v in 0..4 { names.push(format!("{k}/{v}/{f}")); } } }
    let put = |t: &str| { let p = sky_isles::room(t.len()); unsafe { std::ptr::copy_nonoverlapping(t.as_ptr(), p, t.len()) }; t.len() };
    sky_isles::plant_names(put(&names.join("\n")));
    let v = std::env::args().nth(1).unwrap(); let t = std::time::Instant::now(); let n = sky_isles::stand(put(&format!("{v}\nw=160")));
    let w = unsafe { std::slice::from_raw_parts(sky_isles::at(), n) }; let many = (1..30).find(|k| w[n - 1 - k] == *k as u32).unwrap();
    println!("NATIVE {v} {} | words {n} | {:.0} s", w[n - many..].iter().map(|x| format!("{}", f32::from_bits(*x))).collect::<Vec<_>>().join(" "), t.elapsed().as_secs_f32());
}
