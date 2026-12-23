//! Pictures: planet-effects shot PLACE OUT.raw [new=0|1] [pass=N] ...
use crate::{draw::{*, frame::*, light::*, screen::*}, m::*, places, scenes2::Args};
pub fn rule(a: &Args) -> Rule { Rule { least: a.f("least", 0.25), grow: a.f("grow", 0.06), rays: a.f("rays", 128.0) as usize, grid: 0, guard: true } }
pub fn shot(name: &str, out: &str, a: &Args) { let t = std::time::Instant::now(); let (r, c) = places::place(name, a); let t1 = t.elapsed().as_secs_f32(); let mut show = Show { new: a.f("new", 1.0) > 0.0, glint: true, ..Default::default() };
    if show.new && r.s.is_some() { let l = (c.look - c.eye).unit(); let lv = (r.s.as_ref().unwrap().level)(c.eye.0, c.eye.1); let hw = (c.eye.2 - lv).clamp(0.3, 6.0); let k = a.f("netat", (hw * 2.2).min(6.0)); show.nets = thrown(&r, (c.eye.0 + l.0 * k, c.eye.1 + l.1 * k), a.f("nethalf", 9.0), 1400, &[0.02, 0.08, 0.2, 0.45, 0.9, 1.8, 3.6]); }
    let f = Field::new(&r, c.eye, rule(a)); let (l, _, e) = draw(&r, &c, &f, &show, a.f("pass", 8.0) as usize, a.f("seed", 1.0) as u64); save(&r, &c, &l, &e, out); println!("{name}: made {t1:.0} s, drawn {:.0} s, {} stored points", t.elapsed().as_secs_f32() - t1, f.count()); }
