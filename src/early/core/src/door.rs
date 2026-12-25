//! What the page's workers ask. Numbers go in through `room`, tables through `load`; answers lie at `at`, `size` words of 32 bits.
use crate::{cluster, field, layer, sphere, table::Tables};
use std::cell::RefCell;

#[derive(Default)]
struct Hall { given: Vec<f64>, bytes: Vec<u8>, tables: Tables, out: Vec<f32>, sky: Option<((u64, usize, bool), sphere::Sky)> }
thread_local! { static HALL: RefCell<Hall> = RefCell::new(Hall::default()); }
fn hall<T>(f: impl FnOnce(&mut Hall) -> T) -> T { HALL.with(|h| f(&mut h.borrow_mut())) }

#[no_mangle] pub extern "C" fn at() -> *const f32 { hall(|h| h.out.as_ptr()) }
#[no_mangle] pub extern "C" fn size() -> usize { hall(|h| h.out.len()) }
/// Room for n numbers of 64 bits.
#[no_mangle] pub extern "C" fn room(n: usize) -> *mut f64 { hall(|h| { h.given = vec![0.0; n]; h.given.as_mut_ptr() }) }
#[no_mangle] pub extern "C" fn file(n: usize) -> *mut u8 { hall(|h| { h.bytes = vec![0; n]; h.bytes.as_mut_ptr() }) }
#[no_mangle] pub extern "C" fn load() { hall(|h| { h.tables = Tables::read(&h.bytes); h.bytes = vec![]; }) }
/// Lets go of the last answer and what was given.
#[no_mangle] pub extern "C" fn clear() { hall(|h| { h.out = vec![]; h.given = vec![]; h.sky = None; }) }

const TILE: usize = 72;
/// Given: directions. `what`: 0 temperature, 1 potential of polarisation, 2 potential of the bending.
#[no_mangle] pub extern "C" fn project(what: usize, bottom: usize, top: usize, seed: f64, x: f64, y: f64, z: f64) {
    hall(|h| { let s = [field::Source::T, field::Source::E, field::Source::L][what]; h.out = field::project(&h.tables, s, &h.given, bottom, top, seed as u64, [x, y, z], TILE).iter().map(|&v| v as f32).collect(); })
}
/// A piece of the sky of rings, dT/T. Given: the bending's potential on `rings` rings, twice as many points in each, or nothing.
#[no_mangle] pub extern "C" fn sky(nlat: usize, row: usize, rows: usize, col: usize, cols: usize, top: usize, random: usize, rings: usize, seed: f64, x: f64, y: f64, z: f64) {
    hall(|h| {
        let key = (seed as u64, nlat, random != 0);
        if h.sky.as_ref().is_none_or(|s| s.0 != key) { h.sky = None; h.sky = Some((key, sphere::Sky::new(&h.tables, nlat, key.0, key.2, (rings > 0).then_some((&h.given[..], rings))))); }
        let (t, sky) = (&h.tables, &h.sky.as_ref().unwrap().1);
        h.out = sky.piece(row, rows, col, cols, |d| field::project(t, field::Source::T, d, 0, top, key.0, [x, y, z], TILE));
    })
}
/// Given: the axis, half width and height, steps across and in depth, number of noise bands. Then columns and rows wanted.
#[no_mangle] pub extern "C" fn bake(seed: f64, i0: usize, i1: usize, j0: usize, j1: usize) { hall(|h| { let s = slab(&h.given); h.out = layer::bake(&h.tables, &s, seed as u64, [i0, i1], [j0, j1]); }) }
fn slab(g: &[f64]) -> layer::Slab { layer::Slab { axis: [g[0], g[1], g[2]], half: [g[3], g[4]], du: g[5], dr: g[6], bands: g[7] as usize } }
#[no_mangle] pub extern "C" fn depth(dr: f64) -> usize { hall(|h| layer::Slab { axis: [1.0, 0.0, 0.0], half: [0.0; 2], du: 1.0, dr, bands: 0 }.nr(&h.tables)) }
/// Given: the bending's potential on `rings` rings. Its two slopes.
#[no_mangle] pub extern "C" fn deflection(rings: usize) { hall(|h| h.out = sphere::deflection(&h.given, rings)) }
/// Angles from the pole of the rings of a sky, the south first.
#[no_mangle] pub extern "C" fn rings(n: usize) { hall(|h| h.out = sphere::leggauss(n).0.iter().map(|m| m.acos() as f32).collect()) }
#[no_mangle] pub extern "C" fn merger(w: usize, h: usize, step: f64, row: usize, rows: usize, n: usize) { hall(|a| a.out = cluster::merger(&a.tables, w, h, step, row, rows, n)) }
