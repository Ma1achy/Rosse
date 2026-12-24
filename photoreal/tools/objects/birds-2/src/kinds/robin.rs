//! European robin. Wing 71 to 74 mm, tail 57 to 64 mm (Polish Baltic coast, SEARCH); weight 16 to 22 g (SEARCH); shank 25 mm, bill 11 mm (PRIOR).
use rosse_feathers::{pigment::*, plume::*, wing::*};
use super::*; use crate::{coat::*, face, leg, mesh::Kind};
pub struct Robin;
fn back() -> Dose { Dose { eu: 1.35, ph: 1.0, yellow: 0.35, ..Default::default() } }
fn orange() -> Dose { Dose { eu: 0.02, ph: 1.9, yellow: 1.1, ..Default::default() } }
fn grey() -> Dose { Dose { eu: 0.75, ph: 0.08, ..Default::default() } }
fn white() -> Dose { Dose { eu: 0.02, ph: 0.02, ..Default::default() } }
impl Species for Robin {
    fn record(&self) -> Record { Record {
        name: "robin", mass: 0.018, L: 0.053, H: 0.0225,
        trunk: vec![[0.50, -0.02, 0.0, 0.46, 0.27, 0.29, 0.0], [0.70, -0.06, 0.0, 0.27, 0.27, 0.28, 0.3], [0.30, -0.02, 0.0, 0.30, 0.20, 0.20, 0.0], [0.72, 0.10, 0.12, 0.20, 0.13, 0.13, 0.0], [-0.10, 0.02, 0.0, 0.20, 0.085, 0.022, 0.05]],
        head: vec![[-0.10, 0.03, 0.0, 0.42, 0.335, 0.335, 0.0], [0.20, -0.05, 0.0, 0.25, 0.215, 0.215, -0.1], [-0.06, -0.15, 0.10, 0.27, 0.22, 0.22, 0.0], [0.24, -0.14, 0.0, 0.21, 0.13, 0.12, 0.1]],
        melt: [0.0065, 0.0070, 0.0024], neck: vec![0.0140, 0.0118, 0.0092, 0.0080], root: V(0.80, 0.0, 0.07), occiput: V(-0.26, 0.0, -0.08),
        eye: [0.52, 0.122, 0.20, 0.03, 0.93, 0.60, 0.80, 0.055],
        bill: face::Bill { len: 0.58, base: (0.45, -0.075), ridge: vec![0.090, 0.085, 0.074, 0.056, 0.032, -0.012], edge: vec![0.002, 0.000, -0.002, -0.004, -0.010, -0.026], keel: vec![-0.075, -0.068, -0.056, -0.043, -0.032, -0.028], wide: vec![0.105, 0.076, 0.055, 0.038, 0.021, 0.004], section: 1.9, nostril: (0.17, 0.42, 0.055, 0.20), gap: 0.004 },
        wing: Plan { humerus: 0.018, ulna: 0.024, hand: 0.021, primaries: row(&[0.037, 0.052, 0.0585, 0.058, 0.053, 0.048], 10), secondaries: row(&[0.0465, 0.0455, 0.044], 6), tertials: vec![0.040, 0.034, 0.027], slim: 0.105, lead: 0.30, cover: 0.42, rows: 4, barb: 0.00032, arm: 0.0050, fringe: 0.01, blunt: 0.25 },
        tail: Tail { quills: row(&[0.056, 0.057, 0.057, 0.055], 6), slim: 0.085, barb: 0.00032, blunt: 0.35, zip: 0.95 },
        foot: leg::Foot { r: 0.00062, toes: [0.0098, 0.0145, 0.0100, 0.0085], spread: [-0.42, 0.0, 0.36, 3.14], claw: 0.0050, curve: 1.15, web: 0.0, plates: 8.0, toe_r: 0.00066, joined: 0.0 },
        thigh: (V(0.42, 0.13, -0.05), V(0.60, 0.20, -0.17), [0.0065, 0.0048, 0.0011]),
        press: 0.0016, gap: 0.000070, tailbase: V(0.01, 0.0, 0.035), disc: 0.0, boot: 0.0, necks: 14 } }
    fn posture(&self, _how: &str) -> Posture { let pitch = 0.52f32; let hip = V(0.0, 0.0, 0.052); // on a twig whose top is z = 0
        Posture { at: hip + V(-0.027, 0.0, -0.010), yaw: 0.0, pitch, roll: 0.0, neck: vec![V(0.93, 0.0, 0.16)], head: V(1.08, 0.01, 0.40), look: (0.30, 0.04, 0.03),
            legs: [(V(-0.0065, 0.0090, 0.0245), V(0.0008, 0.0098, 0.0012)), (V(-0.0050, -0.0090, 0.0240), V(0.0008, -0.0102, 0.0012))], ahead: V(1.0, 0.0, 0.0), perch: Some((V(0.0, 0.0, -0.0046), V(0.10, 1.0, 0.03), 0.0046)), curl: 0.0, feet: true,
            wing: shut(V(0.80, 0.24, 0.12), V(0.44, 0.33, 0.16), V(0.90, 0.33, -0.02), V(0.50, 0.34, -0.035)), fan: 0.30, tail: -0.10, gape: 0.0, lids: 1.0, mood: Mood { fluff: 1.05, ..Default::default() }, moult: None, bare: false, shared: true, core: false, naked: false } }
    fn tract(&self, _r: &Record, s: &Site) -> Option<Tract> {
        let c = Rule { len: 0.0165, space: 0.0027, coat: 0.0044, head: (0.0066, 0.00080, 0.0021), neck: (0.0110, 0.00135, 0.0040), barb: 0.00021, slim: 0.33, zip: 0.44, loose: 0.62, mess: 0.45, flank: 0.0, scap: 0.65, shaft: 0.000045 };
        rule(&c, s) }
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose {
        let n = f.own(1) - 0.5; let down = Dose { eu: 0.75, ph: 0.05, ..Default::default() };
        let d = match f.tract {
            PRIMARY | SECONDARY | TERTIAL | PRIMARY_COVERT | ALULA => { let base = Dose { eu: 2.6, ph: 0.8, ..Default::default() }; let edge = smooth(0.62, 0.92, y * -f.side) * if f.tract == TERTIAL { 0.6 } else { 1.0 }; base.mix(Dose { eu: 0.75, ph: 0.75, yellow: 0.22, ..Default::default() }, edge) }
            GREATER | MEDIAN | LESSER => { let d = back(); let r = (y * y + ((a - 0.5) / 0.5).max(0.0).powi(2)).sqrt(); let d = d.times(1.45).mix(Dose { eu: 0.75, ph: 0.85, yellow: 0.3, ..Default::default() }, smooth(0.70, 0.95, r) * 0.85); /* small buff points on some great coverts */ if f.tract == GREATER && f.index < 5 { d.mix(Dose { ph: 0.8, eu: 0.12, ..Default::default() }, smooth(0.90, 0.99, a) * smooth(0.45, 0.1, y.abs())) } else { d } }
            TAIL => Dose { eu: 1.5, ph: 0.75, ..Default::default() }.mix(Dose { eu: 0.9, ph: 0.9, ..Default::default() }, smooth(0.6, 1.0, y.abs())),
            _ => { let (h, b) = (f.head, f.at); let headed = b.0 > 1.0; let wob = 0.10 * n;
                // orange: face to just behind the eye, throat, breast to the wing's bend
                let o = if headed { let hx = h.0 + 0.20 * n; if f.tract == NAPE && h.0 < -0.6 { smooth(0.10, -0.30, b.1 + wob) } else { smooth(-0.30, -0.10, hx + 0.55 * smooth(-0.05, -0.55, h.2)) * smooth(0.26, 0.13, h.2 - 0.10 * smooth(0.10, 0.36, h.0) + wob) } } else { let r = b.2 + 0.28 * (b.0 - 0.80) + wob * 0.8; smooth(0.54, 0.70, b.0 - 0.35 * (b.1 - 0.18).max(0.0) + wob) * smooth(0.12, 0.0, r - 0.10) * smooth(-0.44, -0.32, b.2 + wob + 0.9 * (b.0 - 0.72).max(0.0)) };
                let upper = if headed { smooth(-0.15, 0.45, b.1 + n * 0.3).max(smooth(0.05, 0.20, h.2 + wob)) } else { smooth(0.02, 0.14, b.2 + wob) };
                let belly = if headed { grey() } else { let w = smooth(-0.06, -0.26, b.2 + 0.10 * n) * smooth(0.27, 0.17, b.1 + 0.05 * n); grey().mix(Dose { eu: 0.40, ph: 0.55, ..Default::default() }, 0.35 + 0.4 * smooth(0.5, 0.2, b.0)).mix(white(), w) };
                // the soft grey that parts orange from brown
                let ring = (4.0 * o * (1.0 - o)).max(0.0); let base = belly.mix(back(), upper); let base = base.mix(grey(), (0.40 * ring * upper * if headed { smooth(0.05, -0.15, h.0) } else { 1.0 }).min(0.8)); base.mix(orange(), smooth(0.25, 0.75, o + 0.25 * n)) }
        };
        let d = d.times(1.0 + 0.30 * n); if f.tract >= CROWN { let k = if f.at.0 > 1.0 { 0.55 } else { 1.0 }; d.mix(down, k * smooth(0.46, 0.20, a / k)) } else { d } }
    fn bare(&self, k: Kind, uv: [f32; 2], at: V) -> Bare { match k { Kind::Bill => Bare { dose: Dose { eu: 5.0 - 2.4 * smooth(0.62, 0.42, at.0) * smooth(-0.05, -0.12, at.2), ph: 0.8, ..Default::default() }, rough: 0.36, shine: 0.8, bump: 0.0012 }, Kind::Mouth => Bare { dose: Dose { eu: 3.0, red: 1.0, ..Default::default() }, rough: 0.4, shine: 0.5, bump: 0.0 }, Kind::Lid => Bare { dose: Dose::mel(9.0, 2.0), rough: 0.5, shine: 0.5, bump: 0.0010 }, Kind::Leg => Bare { dose: Dose::mel(1.8 + 0.8 * noise(V(uv[0] * 40.0, uv[1] * 8.0, 0.0)), 0.9), rough: 0.42, shine: 0.7, bump: 0.00002 }, Kind::Claw => Bare { dose: Dose::mel(3.5, 0.8), rough: 0.30, shine: 0.9, bump: 0.0 }, _ => Bare { dose: Dose::eu(1.2), rough: 0.8, shine: 0.1, bump: 0.0 } } }
    fn iris(&self) -> Dose { Dose::mel(6.0, 3.0) }
}
