//! Common kingfisher. Wing 76 to 82 mm, weight 34 to 47 g, length 16 to 19.5 cm (BTO, BirdForum, SEARCH); bill about 37 mm, shank 10 mm, tail 36 mm (PRIOR).
//! Orange barbs hold pigment grains; cyan and blue barbs hold a sponge of slightly different size (Stavenga and others 2011, SEARCH).
use rosse_feathers::{pigment::*, plume::*, wing::*};
use super::*; use crate::{coat::*, face, leg, mesh::Kind};
pub struct Kingfisher;
fn orange() -> Dose { Dose { eu: 0.0, ph: 1.55, yellow: 1.5, ..Default::default() } }
fn white() -> Dose { Dose { eu: 0.02, ph: 0.05, ..Default::default() } }
fn blue(peak: f32, strong: f32, dark: f32) -> Dose { Dose { eu: dark, ph: 0.0, blue: strong, peak, gloss: 0.12, ..Default::default() } }
impl Species for Kingfisher {
    fn record(&self) -> Record { Record {
        name: "kingfisher", mass: 0.039, L: 0.060, H: 0.031,
        trunk: vec![[0.52, -0.01, 0.0, 0.46, 0.225, 0.245, 0.0], [0.72, -0.04, 0.0, 0.27, 0.235, 0.25, 0.2], [0.26, -0.01, 0.0, 0.30, 0.18, 0.18, 0.0], [0.74, 0.08, 0.13, 0.20, 0.13, 0.13, 0.0], [-0.08, 0.02, 0.0, 0.18, 0.08, 0.020, 0.0]],
        head: vec![[-0.12, 0.00, 0.0, 0.44, 0.305, 0.285, 0.0], [0.22, -0.045, 0.0, 0.30, 0.185, 0.185, -0.03], [-0.10, -0.10, 0.10, 0.27, 0.19, 0.20, 0.0], [-0.34, -0.02, 0.0, 0.24, 0.23, 0.24, 0.0], [0.33, -0.125, 0.0, 0.24, 0.14, 0.125, 0.0]],
        melt: [0.0065, 0.0050, 0.0026], neck: vec![0.0165, 0.0152, 0.0135, 0.0118], root: V(0.80, 0.0, 0.06), occiput: V(-0.26, 0.0, -0.06),
        eye: [0.40, 0.108, 0.26, 0.02, 0.93, 0.62, 0.80, 0.05],
        bill: face::Bill { len: 1.20, base: (0.42, -0.060), ridge: vec![0.118, 0.100, 0.084, 0.063, 0.036, -0.008], edge: vec![-0.004, -0.004, -0.004, -0.004, -0.005, -0.012], keel: vec![-0.118, -0.108, -0.096, -0.074, -0.044, -0.014], wide: vec![0.128, 0.094, 0.072, 0.050, 0.027, 0.003], section: 1.65, nostril: (0.075, 0.42, 0.045, 0.16), gap: 0.0035 },
        wing: Plan { humerus: 0.026, ulna: 0.030, hand: 0.021, primaries: row(&[0.055, 0.0625, 0.062, 0.058, 0.052, 0.047], 10), secondaries: row(&[0.043, 0.041, 0.039], 11), tertials: vec![0.036, 0.031, 0.026], slim: 0.110, lead: 0.34, cover: 0.46, rows: 5, barb: 0.00030, arm: 0.0058, fringe: 0.01, blunt: 0.3 },
        tail: Tail { quills: row(&[0.036, 0.036, 0.034, 0.031], 6), slim: 0.115, barb: 0.00030, blunt: 0.45, zip: 0.94 },
        foot: leg::Foot { r: 0.0010, toes: [0.0070, 0.0125, 0.0110, 0.0060], spread: [-0.30, 0.02, 0.16, 3.14], claw: 0.0042, curve: 1.1, web: 0.0, plates: 6.0, toe_r: 0.00095, joined: 0.6 },
        thigh: (V(0.40, 0.11, -0.05), V(0.52, 0.16, -0.17), [0.0065, 0.0045, 0.0014]),
        press: 0.0016, gap: 0.000075, tailbase: V(0.01, 0.0, 0.03), disc: 0.0, boot: 0.0, necks: 14 } }
    fn posture(&self, how: &str) -> Posture { let pitch = 0.88f32;
        let mut q = Posture { at: V(-0.0190, 0.0, 0.0030), yaw: 0.0, pitch, roll: 0.0, neck: vec![V(0.96, 0.0, 0.18)], head: V(1.18, 0.0, 0.42), look: (0.22, -0.10, 0.0),
            legs: [(V(-0.0030, 0.0085, 0.0100), V(0.0020, 0.0090, 0.0012)), (V(-0.0030, -0.0085, 0.0100), V(0.0020, -0.0090, 0.0012))], ahead: V(1.0, 0.0, 0.0), perch: Some((V(0.0, 0.0, -0.0062), V(0.10, 1.0, 0.03), 0.0062)), curl: 0.0, feet: true,
            wing: shut(V(0.80, 0.24, 0.08), V(0.40, 0.31, 0.13), V(0.86, 0.32, -0.03), V(0.53, 0.32, -0.07)), fan: 0.05, tail: -0.10, gape: 0.0, lids: 1.0, mood: Mood { fluff: 0.92, ..Default::default() }, moult: None, bare: false, shared: true, core: false, naked: false };
        if how == "rise" { rise(&mut q); } q }
    fn tract(&self, _r: &Record, s: &Site) -> Option<Tract> {
        let c = Rule { len: 0.0165, space: 0.0026, coat: 0.0036, head: (0.0080, 0.00095, 0.0019), neck: (0.0115, 0.0014, 0.0032), barb: 0.00028, slim: 0.34, zip: 0.58, loose: 0.60, mess: 0.38, flank: 0.0, scap: 0.66, shaft: 0.00005 };
        let mut t = rule(&c, s)?; if t.id == NAPE || t.id == CROWN && s.head.0 < -0.25 { t.len *= 1.25; t.tip = 0.05; } if matches!(t.id, RUMP | OVERTAIL | MANTLE) { t.make.zip = 0.45; t.make.loose = 0.6; } Some(t) }
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose {
        let n = f.own(1) - 0.5; let (h, b) = (f.head, f.at); let headed = b.0 > 1.0; let edge = |lo: f32| smooth(lo, 0.95, y * -f.side);
        let teal = blue(498.0, 0.26, 3.8); let bar = |t: f32| teal.mix(blue(482.0, 0.80, 1.4), t);
        match f.tract {
            PRIMARY | PRIMARY_COVERT | ALULA => Dose { eu: 5.0, ph: 0.4, ..Default::default() }.mix(blue(505.0, 0.30, 3.0), edge(0.15) * smooth(0.95, 0.6, a)),
            SECONDARY | TERTIAL => Dose { eu: 5.0, ph: 0.4, ..Default::default() }.mix(blue(502.0, 0.34, 3.0), edge(-0.1)),
            GREATER => { teal.mix(blue(496.0, 0.30, 3.0), smooth(0.3, 0.9, y.abs())) }
            MEDIAN | LESSER => { // a shining spot at each tip
                let spot = smooth(0.60, 0.78, a) * smooth(0.55, 0.25, y.abs()); bar(spot) }
            UNDER => orange(),
            TAIL => blue(462.0, 0.50, 2.5),
            _ if headed => { // cap and moustache: dark blue-green, each feather barred with light blue
                let bars = smooth(0.62, 0.74, a) * smooth(0.96, 0.84, a) * smooth(0.75, 0.25, y.abs()); let cap = blue(505.0, 0.12, 4.2).mix(blue(484.0, 0.66, 1.6), bars);
                let w = 0.05 * n; let x = h.0; let z = h.2 + w;
                // measured from the head: nape and cap, moustache, white side of the neck, white chin, orange between
                let top = 0.115 - 0.10 * smooth(-0.05, -0.55, x) - 0.05 * smooth(0.2, 0.45, x); let nape = b.1 > 0.62 + 0.1 * n && x < -0.2;
                if z > top || nape { return cap; }
                let line = smooth(0.060, 0.02, (z - 0.035 * smooth(0.45, 0.2, x)).abs()) * smooth(0.14, 0.20, x); let stripe = -0.15 - 0.16 * smooth(0.3, -0.6, x);
                if z < stripe && z > stripe - 0.13 && x < 0.30 && h.1 > 0.13 { return cap; }
                if x < -0.36 + 0.10 * n && z > stripe - 0.02 && z < 0.12 { return white(); }
                if z <= stripe - 0.10 && z > -0.47 + 0.08 * n && x > 0.02 && h.1 < 0.19 + 0.05 * n { return white(); }
                orange().mix(Dose::eu(6.0), line * 0.9) }
            _ => { let r = b.2 + 0.05 * n; let back = smooth(0.05, 0.10, r); if back > 0.5 { let mid = smooth(0.21, 0.13, b.1 + 0.03 * n); if matches!(f.tract, RUMP | OVERTAIL) || mid > 0.5 { let p = 484.0 - 12.0 * smooth(0.4, 0.0, b.0); return blue(p, 0.80, 1.0).mix(Dose::eu(1.0), smooth(0.45, 0.25, a)); } let spot = smooth(0.75, 0.92, a); return blue(498.0, 0.24, 3.8).mix(blue(484.0, 0.60, 2.0), spot); }
                orange().times(1.0 - 0.25 * smooth(-0.05, -0.2, r) + 0.3 * n).mix(Dose::eu(0.5), smooth(0.40, 0.22, a)) }
        } }
    fn bare(&self, k: Kind, uv: [f32; 2], at: V) -> Bare { match k {
        Kind::Bill => { let lower = at.2 < -0.066; let red = if lower { 0.30 * smooth(1.2, 0.5, at.0) } else { 0.0 }; Bare { dose: Dose { eu: 7.5 - 6.0 * red, ph: 0.6, red: 1.5 * red, yellow: 1.5 * red, ..Default::default() }, rough: 0.27, shine: 1.0, bump: 0.0016 } }
        Kind::Mouth => Bare { dose: Dose { eu: 1.0, red: 2.0, ..Default::default() }, rough: 0.4, shine: 0.5, bump: 0.0 }, Kind::Lid => Bare { dose: Dose::mel(9.0, 2.0), rough: 0.5, shine: 0.5, bump: 0.0010 },
        Kind::Leg => Bare { dose: Dose { eu: 0.08 + 0.05 * noise(V(uv[0] * 40.0, uv[1] * 8.0, 0.0)), red: 1.5, yellow: 1.2, ..Default::default() }, rough: 0.40, shine: 0.7, bump: 0.00002 }, Kind::Claw => Bare { dose: Dose::mel(3.5, 0.8), rough: 0.30, shine: 0.9, bump: 0.0 }, _ => Bare { dose: Dose::eu(1.2), rough: 0.8, shine: 0.1, bump: 0.0 } } }
    fn iris(&self) -> Dose { Dose::mel(7.0, 3.0) }
}
/// Out of the water: trunk steep, wings at the start of the down stroke.
fn rise(q: &mut Posture) { q.at = V(0.0, 0.0, 0.050); q.pitch = 0.62; q.head = V(1.24, 0.0, 0.22); q.neck = vec![V(1.0, 0.0, 0.10)]; q.look = (0.0, 0.42, 0.0); q.feet = false; q.fan = 0.75; q.tail = -0.15; q.mood = Mood { fluff: 0.55, wet: 0.55, ..q.mood };
    let w = WingAt { bone: [V(0.78, 0.20, 0.10), V(0.55, 0.42, 0.42), V(0.82, 0.68, 0.72), V(0.78, 0.86, 1.02)], open: 1.0, bend: -0.10, twist: 0.10, slats: 0.0, up: V(0.05, -0.62, 0.55), up_hand: V(0.05, -0.80, 0.42) }; q.wing = [w, w]; }
