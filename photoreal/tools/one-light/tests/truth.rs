//! The truth against answers known without it.
use one_light::{base::*, eye::*, scene::*, truth::*};

fn block(k: f32, alb: f32, g: f32) -> Scene { Scene::assemble("test", V(-1., -1., -1.), V(2., 2., 2.), [17, 17, 17], V(k, k, k), V(alb, alb, alb), g, |_| 1.) }
fn mean(sc: &Scene, spp: usize) -> [f32; 4] {
    let r = trace(sc, 16, 16, spp);
    let mut m = [0.; 4];
    for v in &r { for p in v { for i in 0..4 { m[i] += p[i].1 / 512. } } }
    m
}
#[test]
fn an_even_sky_makes_matter_that_loses_nothing_vanish() {
    for g in [0., 0.7] {
        let mut sc = block(3., 1., g);
        sc.sky = |_| V::I;
        sc.set_clock(0.);
        sc.cam = Cam { eye: V(0., -5., 0.), at: V::O, fov: 6. };
        let m = mean(&sc, 64);
        // What is turned toward the eye is just what is lost from behind: 1 - exp(-6).
        let want = 1. - (-6f32).exp();
        assert!((m[2] + m[3] - want).abs() < 0.01, "g {g}: {} for {want}", m[2] + m[3]);
    }
}
#[test]
fn white_ground_under_an_even_sky_is_as_bright_as_the_sky() {
    let mut sc = block(0., 1., 0.).solid([33, 33, 33], |p| p.len() - 0.6, |_, _| Mat { alb: V::I, glow: V::O, mirror: 0. });
    sc.sky = |_| V::I;
    sc.set_clock(0.);
    sc.cam = Cam { eye: V(0., -5., 0.), at: V::O, fov: 4. };
    let m = mean(&sc, 64);
    assert!((m[2] + m[3] - 1.).abs() < 0.01, "{m:?}"); // the grid of distances has faint hollows, so a little turns twice
}
#[test]
fn one_turn_of_a_far_light_through_a_block() {
    let mut sc = block(0.8, 0.5, 0.);
    sc.lights = vec![Light { far: true, ..Light::new(1, V(0., 0., 1.), 0.001, V::I, true) }];
    sc.set_clock(0.);
    sc.cam = Cam { eye: V(0., -500., 0.), at: V::O, fov: 0.005 };
    let m = mean(&sc, 256);
    // Along y at the middle: depth to the light .8, and 1.6 through.
    let want = 0.5 * 0.07957747 * (-0.8f32).exp() * (1. - (-1.6f32).exp());
    assert!((m[0] / want - 1.).abs() < 0.01, "{} for {want}", m[0]);
}
#[test]
fn a_lamp_over_flat_ground_falls_as_it_should() {
    for (strong, part) in [(true, 0), (false, 1)] {
        let mut sc = block(0., 1., 0.).solid([33, 33, 33], |p| p.2 + 0.5, |_, _| Mat { alb: V(0.5, 0.5, 0.5), glow: V::O, mirror: 0. });
        sc.lights = vec![Light::new(1, V(0., 0., 0.5), 0.02, V::I, strong)];
        sc.set_clock(0.);
        sc.cam = Cam { eye: V(0.001, 0., 0.9), at: V(0.5, 0., -0.5), fov: 0.5 };
        let m = mean(&sc, 64);
        let want = 0.5 / 3.14159 / 1.25f32.powf(1.5);
        assert!((m[part] / want - 1.).abs() < 0.015, "{} for {want}", m[part]);
    }
}
#[test]
fn deep_white_matter_turns_forward_light_as_fewer_even_turns_would() {
    // Similar matter: g .6 at loss 15 against g 0 at loss 6, the sky behind bright, the sky before dark.
    let m: Vec<f32> = [(15., 0.6), (6., 0.)].iter().map(|&(k, g)| { let mut sc = block(k, 1., g); sc.sky = |d| if d.1 > 0. { V::I } else { V::O }; sc.set_clock(0.); sc.cam = Cam { eye: V(0., -30., 0.), at: V::O, fov: 2. }; let m = mean(&sc, 256); m[2] + m[3] }).collect();
    assert!((m[0] / m[1] - 1.).abs() < 0.06, "{m:?}");
}
#[test]
fn a_flash_is_seen_only_when_its_light_has_arrived() {
    let mut sc = block(0.3, 0.9, 0.);
    sc.c = 1.;
    sc.cam = Cam { eye: V(0., -10., 0.), at: V::O, fov: 10. };
    let mut sum = 0.;
    for i in 0..60 { let t = 8. + 0.1 * i as f32; sc.lights = vec![Light { curve: Curve::Pulse { at: t, width: 0.2 }, ..Light::new(1, V::O, 0.1, V::I, true) }]; sc.set_clock(0.); let m = mean(&sc, 16); let s: f32 = m.iter().sum(); if t < 9.6 { assert!(s == 0.) } sum += s * 0.1 / 0.2; }
    sc.c = 0.;
    sc.lights = vec![Light::new(1, V::O, 0.1, V::I, true)];
    sc.set_clock(0.);
    let still: f32 = mean(&sc, 256).iter().sum();
    assert!((sum / still - 1.).abs() < 0.04, "{sum} {still}");
}
