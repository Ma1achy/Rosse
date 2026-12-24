use rosse_exact_minds::{digest::*, time::*};
fn main() { for kind in 0..2 { let w = World::new(9); let t = moment(&w, kind, 3); for n in [1usize, 30, 120] { let times: Vec<T> = (0..n as i128).map(|i| T(t.0 - (n as i128 - 1 - i) * SECOND / 60)).collect(); let t0 = std::time::Instant::now(); let a = show(&w, kind, &times, 5); println!("{kind} {n} {a:x} {:?}", t0.elapsed()); } } }
