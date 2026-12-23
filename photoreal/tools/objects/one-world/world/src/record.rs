//! The shared record: the same file and rules as record.ts.
use std::collections::HashMap;
#[derive(Clone)] pub struct Rec(HashMap<String, String>);
impl Rec {
    pub fn empty() -> Rec { Rec(HashMap::new()) }
    pub fn read(p: &str) -> Rec { let mut r = Rec(HashMap::new()); r.add(p); r }
    fn add(&mut self, p: &str) { let t = std::fs::read_to_string(p).unwrap_or_else(|e| panic!("{p}: {e}")); for l in t.lines() { let q = l.split('#').next().unwrap().trim(); if let Some((k, v)) = q.split_once('=') { let (k, v) = (k.trim(), v.trim()); if k == "use" { let f = if v.starts_with('/') { v.into() } else { std::path::Path::new(p).parent().unwrap().join(v) }; self.add(f.to_str().unwrap()) } else { self.set(k, v) } } } }
    pub fn set(&mut self, k: &str, v: &str) { let w = std::env::var("W").unwrap_or("work".into()); self.0.insert(k.into(), v.replace("$W", &w)); }
    /// The record as it stands, with what the command line changed: what the other programs are given to read.
    pub fn write(&self, p: &str) { let mut v: Vec<_> = self.0.iter().map(|(k, v)| format!("{k}={v}\n")).collect(); v.sort(); std::fs::write(p, v.concat()).unwrap() }
    pub fn str(&self, k: &str) -> Option<&str> { self.0.get(k).map(|s| s.as_str()).filter(|s| !s.is_empty()) }
    pub fn num(&self, k: &str, d: f64) -> f64 { self.0.get(k).map(|v| v.parse().unwrap_or_else(|_| panic!("{k}={v}"))).unwrap_or(d) }
    pub fn must(&self, k: &str) -> f64 { self.0.get(k).unwrap_or_else(|| panic!("record lacks {k}")).parse().unwrap() }
}
