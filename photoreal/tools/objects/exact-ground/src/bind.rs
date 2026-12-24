//! Plain numbers in, plain numbers out: the door for TypeScript through WebAssembly. `land/core.ts` wraps it.
use crate::{firm, probe, Footing, Land};
use std::cell::RefCell;
struct Store { grounds: Vec<Option<Footing>>, io: Vec<f64> }
thread_local! { static S: RefCell<Store> = RefCell::new(Store { grounds: vec![], io: vec![0.0; 256] }); }
fn with<T>(k: usize, f: impl FnOnce(&mut Footing, &mut Vec<f64>) -> T) -> T { S.with(|s| { let s = &mut *s.borrow_mut(); f(s.grounds[k].as_mut().unwrap(), &mut s.io) }) }
/// Room for 256 numbers, where every answer is laid.
#[no_mangle] pub extern "C" fn io() -> *mut f64 { S.with(|s| s.borrow_mut().io.as_mut_ptr()) }
#[no_mangle] pub extern "C" fn ground_new(seed: i32, gravity: f64, oldest_gyr: f64, radius: f64) -> usize { let g = Footing::new(firm(Land { seed, gravity, oldest_gyr }, radius)); S.with(|s| { let v = &mut s.borrow_mut().grounds; v.push(Some(g)); v.len() - 1 }) }
#[no_mangle] pub extern "C" fn ground_free(k: usize) { S.with(|s| s.borrow_mut().grounds[k] = None) }
/// 81 heights.
#[no_mangle] pub extern "C" fn ground_block(k: usize, face: i32, a: i32, b: i32) { with(k, |f, io| io[..81].copy_from_slice(&f.maker.block(face, a, b))) }
/// Height, then the way the ground rises.
#[no_mangle] pub extern "C" fn ground_at(k: usize, x: f64, y: f64, z: f64) { with(k, |f, io| { let (h, e) = f.at([x, y, z]); io[..4].copy_from_slice(&[h, e[0], e[1], e[2]]) }) }
/// Lowest and highest of a cell.
#[no_mangle] pub extern "C" fn ground_bound(k: usize, face: i32, i: i32, j: i32) { with(k, |f, io| { let b = f.bound(face, i, j); io[..2].copy_from_slice(&[b.low, b.high]) }) }
/// The sum of world `case` of cases.txt over one kind of places, as two halves of 32 bits.
#[no_mangle] pub extern "C" fn ground_probe(case: usize, kind: usize, stride: usize) { let c = &probe::cases()[case]; let s = probe::probe(&mut Footing::new(firm(c.land, c.radius)), kind, &c.steep, stride); S.with(|t| t.borrow_mut().io[..2].copy_from_slice(&[(s >> 32) as f64, s as u32 as f64])) }
