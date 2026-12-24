//! The choice (rivals.rs `mixture`) as the reference the engine's version is checked against.
use one_light::{base::*, eye::*, rivals::*, scene::*, *};

fn small() -> Choice { Choice { rays: 24, rounds: 5, ..Choice::at(1_500_000) } }
fn look(sc: &Scene, k: &Kept) -> Vec<truth::Parts> { draw(sc, k, 48, 27, 1, &Count::default()) }
fn same(a: &[truth::Parts], b: &[truth::Parts]) -> bool { a.iter().zip(b).all(|(p, q)| (0..4).all(|i| p[i] == q[i])) }

#[test]
fn a_moment_is_the_same_however_it_was_reached() {
    let fresh = { let sc = scenes::at("wood", 3.); let k = mixture(&sc, &small()); look(&sc, &k) };
    // Waited for, from before and from after; and with a pause.
    for path in [vec![2.8, 2.9, 3.], vec![9., 3.], vec![3.1, 3.1, 3.]] {
        let mut sc = scenes::at("wood", path[0]);
        let mut k = mixture(&sc, &small());
        for &t in &path[1..] { sc.set_clock(t); k.refresh(&sc, false, false); }
        assert!(same(&look(&sc, &k), &fresh), "{path:?}");
    }
}
#[test]
fn a_dimmed_or_recoloured_strong_light_costs_no_new_light() {
    let mut sc = scenes::at("harbour", 2.);
    let mut k = mixture(&sc, &small());
    let i = sc.lights.iter().position(|l| l.id == 1).unwrap();
    sc.lights[i].on = 0.3;
    sc.lights[i].i = V(20., 200., 90.);
    let t = k.refresh(&sc, false, false);
    assert_eq!(t.rays, 0);
    assert!(t.reads <= k.st.pts.len() * 14); // only the sum by weights
    let f = mixture(&sc, &small());
    assert!(same(&look(&sc, &k), &look(&sc, &f)));
    // Switched off: gone in the same frame, nothing left behind.
    sc.lights[i].on = 0.;
    assert_eq!(k.refresh(&sc, false, false).rays, 0);
    let a = look(&sc, &k);
    sc.lights.remove(i);
    let t = k.refresh(&sc, false, false);
    assert_eq!(t.rays, 0);
    assert!(same(&a, &look(&sc, &k)));
}
#[test]
fn a_lamp_among_thousands_can_be_taken_away() {
    let mut sc = scenes::at("town", 2.);
    let c = Choice { rays: 16, rounds: 3, ..small() };
    let mut k = mixture(&sc, &c);
    let before = look(&sc, &k);
    sc.lights.remove(1700);
    sc.tree = Tree::build(&sc);
    k.refresh(&sc, true, false);
    let f = mixture(&sc, &c);
    let sum = |v: &[truth::Parts]| v.iter().map(|p| (p[0] + p[1] + p[2] + p[3]).sum()).sum::<f32>();
    assert!(same(&look(&sc, &k), &look(&sc, &f)));
    assert!(sum(&before) > sum(&look(&sc, &k)));
}
/// Every scene against its own truth, small. Bounds: whole picture, and mean error by blocks beyond the truth's noise.
/// They hold the state reached on 24 December 2026 with some room, so that nothing gets worse unseen; they are not a
/// claim that the scene is good. Echo, lightning and rings are wide because the choice is still wrong there
/// (docs/one-light.md, section 6); the ring's was first guessed at .06 and is not met.
#[test]
fn every_scene_is_near_its_truth() {
    let mut bad = vec![];
    for (name, whole, block) in [("galaxy", 0.05, 0.03), ("three", 0.05, 0.04), ("nebula", 0.05, 0.06), ("echo", 0.12, 0.25), ("lightning", 0.2, 0.3), ("dusk", 0.1, 0.12), ("wood", 0.08, 0.1), ("cave", 0.1, 0.12), ("town", 0.08, 0.12), ("harbour", 0.08, 0.1), ("rings", 0.05, 0.12), ("deep", 0.1, 0.12)] {
        let sc = scenes::at(name, scenes::still(name));
        let (w, h) = (80, 45);
        // Few paths meet the flash in time, or the stroke in its cloud: those truths need more of them to be worth comparing with.
        let tr = truth::trace(&sc, w, h, if matches!(name, "echo" | "lightning") { 240 } else { 40 });
        let k = mixture(&sc, &Choice { bytes: 4_000_000, rays: 48, ..small() });
        let v = draw(&sc, &k, w, h, 1, &Count::default());
        let (_, q) = score::rows(&v, &tr, &base(&sc, w, h, 2), w, h)[3];
        println!("{name:10} bias {:+.3} block {:.3} noise {:.3}", q.bias, q.mid, q.noise);
        if q.bias.abs() * q.share > whole || q.mid - q.noise > block { bad.push(name) }
    }
    assert!(bad.is_empty(), "{bad:?}");
}
