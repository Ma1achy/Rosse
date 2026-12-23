//! From a tree of orbits to the light list of one planet, at any time: places turned into the turning planet's frame, spectra over the air tables' unit.
use crate::air::{add, dot, norm, P3, NL, V}; use crate::orbit::*; use crate::suns::{Cover, Kind, List, Source};
pub struct Home { pub tree: Node, /** the planet's id in the tree */ pub id: u32, pub spin: Spin }
/// Every star as source and as cover; other dark bodies as covers only. `unit`: the light, W/m2 per metre of wavelength, the tables call one.
pub fn list(h: &Home, t: f64, lam: &V, unit: &dyn Fn(usize) -> f64) -> List {
    let all = h.tree.places(t); let me = all.iter().find(|b| b.0.id == h.id).expect("planet").1; let mut l = List { fine: 1, ..Default::default() };
    for (b, p) in &all { if b.id == h.id { continue } let pos = h.spin.seen_from(t, add(*p, me, -1.)); if b.temp > 0. {
            // the strongest pull on it from another star shapes it
            let mut pull = None; let mut most = 1e-3; for (c, q) in &all { if c.id != b.id && c.temp > 0. { let d = add(*q, *p, -1.); let r = dot(d, d).sqrt(); let k = c.mass / b.mass; let s = pulled(b.radius, k, r); if s.0 - 1. > most { most = s.0 - 1.; pull = Some((s.0, s.1, h.spin.seen_from(t, norm(d)))) } } }
            let f = crate::star::flux(b.temp, b.radius, lam); l.suns.push(Source { id: b.id, pos, radius: b.radius, flux: std::array::from_fn(|x| (f[x] / unit(x)) as f32), limb: crate::star::limb(b.temp, lam), pull, kind: Kind::Emits }) }
        l.covers.push(Cover { pos, radius: b.radius, veil: None, skip: if b.temp > 0. { Some(b.id) } else { None } }) } l
}
fn o(a: f64, e: f64, inc: f64, node: f64, phase: f64) -> Orbit { Orbit { a: a * AU, e, inc, node, peri: 1.1 * node, phase } }
fn s(id: u32, m: f64) -> Node { let (r, t) = dwarf(m); Node::body(id, m, r * RSUN, t) }
/// Layouts used by tests and pictures. All pass the stability rules. The planet is 99.
pub fn preset(name: &str) -> Home {
    let world = Node::body(99, 3.0e-6, 6.371e6, 0.); let day = std::f64::consts::TAU / 86164.; let spin = Spin { pole: norm([0.35, 0.12, 1.]), rate: day, turn: 0. };
    let tree = match name {
        "one" => Node::pair(s(0, 1.), world, o(1., 0.017, 0., 0., 0.)),
        // planet round both of a close pair, edge on to it: they hide each other twice in every turn
        "pair" => Node::pair(Node::pair(s(0, 1.0), s(1, 0.62), o(0.055, 0., 0.004, 0.3, 0.)), world, o(1.08, 0.03, 0., 0., 0.1)),
        // planet round one star, a second one 24 AU off: a bright point that makes white nights
        "wide" => Node::pair(Node::pair(s(0, 0.95), world, o(0.93, 0.02, 0., 0., 0.)), s(1, 0.8), o(24., 0.3, 0.2, 1., 0.4)),
        // close pair, planet round it, and a third star far out
        "triple" => Node::pair(Node::pair(Node::pair(s(0, 0.95), s(1, 0.55), o(0.09, 0.05, 0.02, 0.5, 0.)), world, o(0.98, 0.02, 0., 0., 0.2)), s(2, 0.7), o(38., 0.35, 0.5, 2., 0.3)),
        // three close pairs, two of them near each other, as in Castor; the planet round the first
        "six" => Node::pair(Node::pair(Node::pair(Node::pair(s(0, 0.9), s(1, 0.5), o(0.07, 0., 0.01, 0.4, 0.)), world, o(0.86, 0.02, 0., 0., 0.2)), Node::pair(s(2, 1.1), s(3, 0.6), o(0.12, 0.1, 0.3, 1., 0.2)), o(45., 0.3, 0.2, 1., 0.3)), Node::pair(s(4, 0.6), s(5, 0.55), o(0.05, 0., 0.8, 2., 0.6)), o(900., 0.2, 0.6, 0.2, 0.2)),
        _ => panic!("no such system: {name}") }; Home { tree, id: 99, spin }
}
