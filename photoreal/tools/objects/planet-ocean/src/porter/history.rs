//! How land is made and lost, as rules that run from a seed. An island is an address (belt, window of time, number in it); everything about it at any year is a
//! formula of that address and the year, so any moment can be asked for alone. Years are those of the world, 365.25 x 86400 s.
use super::law; use crate::{alien::world::World, core::{mix, smooth}}; use planet_water::noise::{hash, unit as frac};
#[derive(Clone, Copy, Debug, PartialEq)] pub enum Stage { /** lies on the floor, porters settle on it */ Loading, Climbing, /** back breaks the surface: bare wet rock */ Breaking, Greening, Middle, /** floats die, it leans */ Listing, Falling, /** a place of its own on the floor */ Drowned }
#[derive(Clone, Debug)] pub struct Land { pub id: u32, /** year the block broke loose */ pub born: f64, /** depth it broke at, m */ pub deep: f32, /** half length, m */ pub size: f32, /** density of the fresh rock */ pub rho: f32, /** years of each stage */ pub load: f32, pub climb: f32, pub life: f32, pub list: f32, /** share of the surplus gas burnt in a year on the way up */ pub burn: f32, pub belt: Belt, pub lean: f32 }
#[derive(Clone, Copy, Debug, PartialEq)] pub enum Belt { North, South }
/// All that a picture or a map needs to know of an island at one moment.
#[derive(Clone, Copy, Debug)] pub struct State { pub stage: Stage, /** years since it broke loose */ pub age: f32, /** how far under the sea its top lies, m; below 0: height of the top above the sea */ pub top: f32, /** porters alive over porters needed */ pub crew: f32, /** share of the rock not yet spent */ pub fresh: f32, pub green: f32, /** degrees */ pub list: f32, /** m/s, down */ pub speed: f32 }
/// Years to a window; islands begun in it are numbered from 0.
pub const WINDOW: f64 = 4.0; /// Blocks a window and belt that come up at all (OURS: gives some five hundred islands afloat).
pub const EACH: u32 = 5;
/// Longest any island takes from first to last, years: how far back windows must be asked.
pub const LONGEST: f64 = 700.0;
/// Sea years in s.
pub const YEAR: f64 = 365.25 * 86400.0;
pub fn land(w: &World, belt: Belt, window: i64, n: u32) -> Land {
    let id = hash(window as i32, n as i32, if belt == Belt::North { 1 } else { 2 }, w.seed ^ 0x4546); let g = |k: i32| frac(hash(k, 4, 6, id)); let size = 9.0 * (1.0 + 13.0 * g(1).powi(3)); // many small, few large
    let deep = 2300.0 + 1500.0 * g(2); let rho = mix(3080.0, 3300.0, g(3));
    // burning surplus gas is what paces the climb: need(z) falls 60-fold on the way, so years = ln(need(deep) / need(20)) / burn
    let burn = 0.42 + 0.35 * g(4); let climb = (law::need(w, deep, rho) / law::need(w, 20.0, rho)).ln() / burn; // big rock is eaten from its skin inward: life grows with size
    Land { id, born: (window as f64 + g(5) as f64) * WINDOW, deep, size, rho, load: 3.0 + 5.0 * g(6) + 0.05 * size, climb, life: 70.0 + 3.6 * size * (0.7 + 0.6 * g(7)), list: 6.0 + 9.0 * g(8), burn, belt, lean: 7.0 + 14.0 * g(9) } }
impl Land {
    /// Depth of a block that holds just the gas it needs, `y` years after it left the floor: gas left falls as exp(-burn y), depth is where that much is enough.
    pub fn climbed(&self, w: &World, y: f32) -> f32 { let have = law::need(w, self.deep, self.rho) * (-self.burn * y).exp(); let (mut a, mut b) = (0.0f32, self.deep); for _ in 0..40 { let m = 0.5 * (a + b); if law::need(w, m, self.rho) > have { b = m } else { a = m } } 0.5 * (a + b) }
    pub fn tall(&self) -> f32 { 0.17 * self.size + 2.0 }
    /// The fall: speed from what weight is left over as the gas is pressed small, by steps of 5 s from the moment the deck goes under. Depth of the top and speed after `s` seconds.
    pub fn fall(&self, w: &World, s: f32) -> (f32, f32) { let floor = w.deep - 0.8 * self.size; let mut z = 0.0f32; let mut v = 0.0f32; let mut t = 0.0; while t < s && z < floor { let gas = law::pressure(w, 25.0) / law::pressure(w, 25.0 + z); let over = 0.02 + 0.55 * (1.0 - gas); let top = law::falls(w, over, 0.9 * self.size); v += (top - v) * (1.0 - (-5.0 / (2.0 + 0.3 * self.size)).exp()); z += v * 5.0f32.min(s - t); t += 5.0; } (z.min(floor), if z < floor { v } else { 0.0 }) }
    pub fn dies(&self) -> f64 { self.born + (self.load + self.climb + self.life + self.list) as f64 }
    /// Everything at year `t`; None before it broke loose.
    pub fn at(&self, w: &World, t: f64) -> Option<State> { let age = t - self.born; if age < 0.0 { return None; } let a = age as f32; let tall = self.tall(); let s = |stage, top, crew, fresh, green, list, speed| Some(State { stage, age: a, top, crew, fresh, green, list, speed });
        let load = self.load; if a < load { let u = a / load; return s(Stage::Loading, self.deep, 1.0 / (1.0 + (-9.0 * (u - 0.5)).exp()), 1.0, 0.0, 0.0, 0.0); }
        let y = a - load; if y < self.climb { let z = self.climbed(w, y); let z1 = self.climbed(w, y + 1e-3); let top = z - 20.0 * smooth(400.0, 20.0, z) ; return s(Stage::Climbing, top, 1.0, 1.0, 0.0, 0.0, (z1 - z) / 1e-3 / YEAR as f32); }
        let y = y - self.climb; let up = tall * smooth(0.0, 6.0, y); let fresh = (-1.6 * y / self.life).exp(); if y < 1.5 { return s(Stage::Breaking, -up, 1.0, fresh, 0.0, 0.0, 0.0); } let green = smooth(1.5, 26.0, y); if y < 26.0 { return s(Stage::Greening, -up, 1.0, fresh, green, 0.0, 0.0); }
        if y < self.life { return s(Stage::Middle, -up, 1.0 + 0.10 * (1.0 - y / self.life), fresh, 1.0, 0.0, 0.0); }
        let y = y - self.life; if y < self.list { let u = y / self.list; return s(Stage::Listing, -up * (1.0 - u.powi(2)), 1.0 - 0.09 * u, fresh, 1.0 - 0.8 * u, self.lean * u.powf(1.5), 0.0); }
        let sec = (age - (self.dies() - self.born)) * YEAR; if sec < 7200.0 { let (z, v) = self.fall(w, sec as f32); if v > 0.0 || z < 1.0 { return s(Stage::Falling, z, 0.7, fresh, 0.1, self.lean * (1.0 + z / 900.0).min(3.0), v); } }
        s(Stage::Drowned, w.deep - tall, 0.0, 0.0, 0.0, 0.6 * self.lean, 0.0) }
    /// Where on the planet: longitude and latitude, rad. Without continents there are no closed gyres. Trades and westerlies press surface water together near 28 degrees; long
    /// ridges below hold eight slow eddies in each of these belts, and islands spiral into them.
    pub fn place(&self, w: &World, t: f64) -> (f64, f64) { let t = t.min(self.dies()); let up = self.born + (self.load + self.climb) as f64; if t >= up { return self.adrift(w, t); } // it breaks off the flank of the ridge, a little off its crest, and drifts from there while it climbs
        let (lo, la) = self.adrift(w, up); let g = |k: i32| frac(hash(k, 9, 3, self.id)) as f64; let l0 = lo + 0.9 * (g(1) - 0.5); let a0 = super::system::crest(w, l0) + 0.05 * (g(2) - 0.5); let u = ((t - self.born - self.load as f64) / self.climb as f64).clamp(0.0, 1.0); let u = u * u * (3.0 - 2.0 * u); (l0 + (lo - l0) * u, a0 + (la - a0) * u) }
    fn adrift(&self, w: &World, t: f64) -> (f64, f64) { use std::f64::consts::TAU; let g = |k: i32| frac(hash(k, 9, 2, self.id)) as f64; let n = (g(1) * EDDIES as f64) as u32; let (lo, la, wide) = eddy(w, self.belt, n, t); let up = self.born + (self.load + self.climb) as f64; let y = (t - up).max(0.0); let start = 0.35 + 0.95 * g(2); let r = wide * (0.16 + 0.62 * g(3) + start * (-(y.max(0.0)) / 60.0).exp() + 0.02 * (-y).max(0.0)); let speed = 0.10 + 0.10 * g(4); /* m/s */ let turns = speed * YEAR / (TAU * r.max(0.004) * w.radius as f64); let s = if self.belt == Belt::North { -1.0 } else { 1.0 }; let a = TAU * (g(5) + s * turns * y); (lo + 1.5 * r * a.cos() / la.cos(), la + r * a.sin()) }
}
/// Slow eddies in each belt.
pub const EDDIES: u32 = 8;
/// Middle and half width, rad, of a slow eddy: held by the sea floor, swaying by some degrees over tens of years.
pub fn eddy(w: &World, belt: Belt, n: u32, t: f64) -> (f64, f64, f64) { use std::f64::consts::TAU; let id = hash(n as i32, 3, if belt == Belt::North { 1 } else { 2 }, w.seed); let g = |k: i32| frac(hash(k, 1, 1, id)) as f64; let lo = TAU * (n as f64 + 0.25 + 0.5 * g(1)) / EDDIES as f64 + 0.05 * (TAU * (t / 71.0 + g(2))).sin(); let la = (28.0 + 5.0 * (g(3) - 0.5) + 1.5 * (TAU * (t / 53.0 + g(4))).sin()).to_radians(); (lo, if belt == Belt::North { la } else { -la }, 0.10 + 0.08 * g(5)) }
/// Every island that exists, in some stage, at year `t`: afloat, on its way, or fallen within the last `drowned` years.
pub fn all(w: &World, t: f64, drowned: f64) -> Vec<(Land, State)> { let now = (t / WINDOW).floor() as i64; let back = ((LONGEST + drowned) / WINDOW).ceil() as i64; let mut v = vec![]; for k in now - back..=now { for b in [Belt::North, Belt::South] { for n in 0..EACH { let l = land(w, b, k, n); if let Some(s) = l.at(w, t) { if s.stage == Stage::Drowned && t - l.dies() > drowned { continue; } v.push((l, s)); } } } } v }
#[cfg(test)] mod tests { use super::*; use crate::alien::world::world;
    fn w() -> World { world("4546B") }
    #[test] fn a_climb_takes_years_and_never_goes_back() { let w = w(); for n in 0..5 { let l = land(&w, Belt::North, 40, n); assert!(l.climb > 4.0 && l.climb < 14.0, "{}", l.climb); let mut z = f32::MAX; for i in 0..50 { let q = l.climbed(&w, l.climb * i as f32 / 49.0); assert!(q <= z); z = q; } assert!(z < 25.0, "{z}"); } }
    #[test] fn stages_follow_and_nothing_jumps() { let w = w(); for n in 0..5 { let l = land(&w, Belt::South, 11, n); let mut last = l.at(&w, l.born).unwrap(); let end = l.dies() - l.born; for i in 1..4000 { let s = l.at(&w, l.born + end * i as f64 / 4000.0).unwrap(); assert!(s.stage as u8 >= last.stage as u8); if s.stage as u8 > Stage::Climbing as u8 { assert!((s.top - last.top).abs() < 3.0, "{:?} {:?}", s, last); } last = s; } } }
    #[test] fn the_fall_is_minutes_not_years() { let w = w(); let l = land(&w, Belt::North, 3, 1); let mut s = 0.0; while l.fall(&w, s).0 < w.deep - 0.8 * l.size - 1.0 { s += 10.0; } assert!(s > 200.0 && s < 3600.0, "{s}"); }
    #[test] fn any_moment_alone_is_the_same() { let w = w(); let a = all(&w, 1234.5, 50.0); let b = all(&w, 1234.5, 50.0); assert_eq!(a.len(), b.len()); assert!(a.iter().zip(&b).all(|(x, y)| x.1.top.to_bits() == y.1.top.to_bits() && x.0.place(&w, 1234.5) == y.0.place(&w, 1234.5))); }
    #[test] fn stones_break_where_there_is_a_ridge() { let w = w(); for (l, s) in all(&w, 1000.0, 0.0) { if s.stage == Stage::Loading { let (lo, la) = l.place(&w, 1000.0); let z = super::super::system::floor(&w, lo, la); assert!(z < 4700.0, "{z}"); } } }
    #[test] fn the_drowned_stay() { let w = w(); let l = land(&w, Belt::North, 9, 2); let d = l.dies(); assert_eq!(l.place(&w, d + 1.0), l.place(&w, d + 90.0)); let (a, b) = (l.place(&w, l.born + (l.load + l.climb) as f64 - 1e-4), l.place(&w, l.born + (l.load + l.climb) as f64 + 1e-4)); assert!((a.0 - b.0).abs() < 1e-3 && (a.1 - b.1).abs() < 1e-3); }
    #[test] fn all_ages_are_there() { let w = w(); let a = all(&w, 1000.0, 200.0); for s in [Stage::Loading, Stage::Climbing, Stage::Greening, Stage::Middle, Stage::Listing, Stage::Drowned] { assert!(a.iter().any(|x| x.1.stage == s), "{s:?} missing of {}", a.len()); } }
}
