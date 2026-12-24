//! The five finished kinds. Everything a kind is stands in its record, its tracts and its paint.
use crate::bird::*;
pub mod robin;
pub mod kingfisher;
pub mod mallard;
pub mod owl;
pub mod heron;
pub fn find(n: &str) -> Box<dyn Species> { match n { "robin" => Box::new(robin::Robin), "kingfisher" => Box::new(kingfisher::Kingfisher), "mallard" => Box::new(mallard::Mallard { hen: false }), "duck" => Box::new(mallard::Mallard { hen: true }), "owl" => Box::new(owl::Owl), "heron" => Box::new(heron::Heron), x => panic!("no kind {x}") } }
pub const ALL: [&str; 6] = ["robin", "kingfisher", "mallard", "duck", "owl", "heron"];
use crate::m::*;
/// A shut wing against the flank; both sides alike. Points in trunk lengths.
pub fn shut(shoulder: V, elbow: V, wrist: V, tip: V) -> [WingAt; 2] { let w = WingAt { bone: [shoulder, elbow, wrist, tip], open: 0.0, bend: 0.0, twist: 0.0, slats: 0.0, up: V(0.0, 1.0, 0.25), up_hand: V(0.0, 1.0, 0.30) }; [w, w] }
/// Quills whose lengths run evenly between marks.
pub fn row(marks: &[f32], n: usize) -> Vec<f32> { (0..n).map(|i| crate::face::curve(marks, i as f32 / (n - 1).max(1) as f32)).collect() }
