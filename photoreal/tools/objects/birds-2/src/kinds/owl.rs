//! Western barn owl. Wing 268 to 296 mm, tail 107 to 126 mm, shank 58 to 78 mm (ABSA, museum sample, SEARCH); about 300 g (PRIOR).
//! Face: open white feathers let sound through to a ruff of dense stiff ones (Koch and Wagner 2002, SEARCH). Flight feathers fringed and soft.
use rosse_feathers::{pigment::*, plume::*, wing::*};
use super::*; use crate::{coat::*, face, leg, mesh::Kind};
pub struct Owl;
fn white() -> Dose { Dose { eu: 0.010, ph: 0.015, ..Default::default() } }
fn gold() -> Dose { Dose { eu: 0.18, ph: 1.00, ..Default::default() } }
fn ash(f: &Feather, a: f32, y: f32) -> Dose { let g = fbm(V(a * f.len * 900.0, y * f.half * 900.0, f.own(3) * 70.0), 3); Dose { eu: 0.35, ph: 0.25, ..Default::default() }.mix(Dose { eu: 2.4, ph: 0.5, ..Default::default() }, smooth(-0.25, 0.30, g)) }
impl Species for Owl {
    fn record(&self) -> Record { Record {
        name: "barn owl", mass: 0.30, L: 0.138, H: 0.056,
        trunk: vec![[0.52, -0.01, 0.0, 0.50, 0.255, 0.235, 0.0], [0.76, -0.02, 0.0, 0.26, 0.265, 0.235, 0.2], [0.24, -0.01, 0.0, 0.30, 0.19, 0.17, 0.0], [0.74, 0.05, 0.13, 0.22, 0.14, 0.13, 0.0], [-0.08, 0.02, 0.0, 0.18, 0.10, 0.022, 0.0]],
        head: vec![[-0.12, 0.06, 0.0, 0.46, 0.50, 0.47, 0.0], [0.05, -0.02, 0.24, 0.32, 0.36, 0.46, 0.0], [0.14, -0.26, 0.10, 0.24, 0.30, 0.30, 0.0], [0.25, -0.02, 0.0, 0.19, 0.075, 0.33, 0.25]],
        melt: [0.012, 0.012, 0.0042], neck: vec![0.034, 0.030, 0.027, 0.025], root: V(0.84, 0.0, 0.05), occiput: V(-0.20, 0.0, -0.16),
        eye: [0.40, 0.140, 1.18, -0.02, 0.96, 0.74, 0.80, 0.08],
        bill: face::Bill { len: 0.25, base: (0.45, -0.17), ridge: vec![0.10, 0.115, 0.095, 0.04, -0.07, -0.24], edge: vec![-0.06, -0.055, -0.055, -0.065, -0.10, -0.245], keel: vec![-0.13, -0.13, -0.125, -0.12, -0.13, -0.24], wide: vec![0.085, 0.075, 0.062, 0.046, 0.026, 0.004], section: 1.9, nostril: (0.20, 0.35, 0.08, 0.22), gap: 0.006 },
        wing: Plan { humerus: 0.075, ulna: 0.085, hand: 0.070, primaries: row(&[0.206, 0.214, 0.206, 0.190, 0.170, 0.152], 10), secondaries: row(&[0.146, 0.140, 0.134], 12), tertials: vec![0.122, 0.108, 0.090], slim: 0.105, lead: 0.36, cover: 0.44, rows: 5, barb: 0.00050, arm: 0.013, fringe: 0.08, blunt: 0.45 },
        tail: Tail { quills: row(&[0.108, 0.110, 0.109, 0.107], 6), slim: 0.135, barb: 0.00050, blunt: 0.75, zip: 0.86 },
        foot: leg::Foot { r: 0.0024, toes: [0.024, 0.028, 0.024, 0.016], spread: [-0.48, 0.05, 0.75, 3.0], claw: 0.017, curve: 1.2, web: 0.0, plates: 10.0, toe_r: 0.0030, joined: 0.0 },
        thigh: (V(0.36, 0.13, -0.04), V(0.52, 0.18, -0.15), [0.018, 0.014, 0.0062]),
        press: 0.0040, gap: 0.00020, tailbase: V(0.01, 0.0, 0.03), disc: 0.62, boot: 0.86, necks: 14 } }
    fn posture(&self, how: &str) -> Posture { let pitch = 1.18f32;
        let q = Posture { at: V(-0.028, 0.0, 0.030), yaw: 0.0, pitch, roll: 0.0, neck: vec![V(1.04, 0.0, 0.08)], head: V(1.40, 0.0, 0.17), look: (0.55, -0.04, 0.0),
            legs: [(V(-0.004, 0.022, 0.050), V(0.006, 0.023, 0.003)), (V(-0.004, -0.022, 0.050), V(0.006, -0.024, 0.003))], ahead: V(1.0, 0.0, 0.0), perch: Some((V(0.0, 0.0, -0.014), V(0.10, 1.0, 0.03), 0.014)), curl: 0.0, feet: true,
            wing: shut(V(0.86, 0.22, 0.08), V(0.38, 0.29, 0.11), V(0.86, 0.29, 0.01), V(0.46, 0.31, -0.02)), fan: 0.05, tail: 0.02, gape: 0.0, lids: 1.0, mood: Mood { fluff: 1.0, ..Default::default() }, moult: None, bare: false, shared: true, core: false, naked: false };
        if how == "fly" { aloft(q, vec![V(1.03, 0.0, 0.03)], V(1.36, 0.0, 0.05)) } else { q } }
    fn tract(&self, _r: &Record, s: &Site) -> Option<Tract> {
        let c = Rule { len: 0.038, space: 0.0056, coat: 0.0110, head: (0.0190, 0.0024, 0.0060), neck: (0.026, 0.0031, 0.0095), barb: 0.00048, slim: 0.34, zip: 0.45, loose: 0.62, mess: 0.30, flank: 0.1, scap: 0.64, shaft: 0.00010 };
        let mut t = rule(&c, s)?; if s.tag[2] > 0.5 { let h = s.head; let d = dish(h);
            if h.0 > 0.02 && d < 0.90 { t.id = DISC; t.len = 0.0150 * (0.55 + 0.6 * d); t.space = 0.00135; t.coat = 0.0022 + 0.0020 * d + 0.0030 * smooth(0.10, 0.03, h.1) * smooth(-0.32, -0.1, h.2); t.make.zip = 0.12; t.make.loose = 0.34; t.slim = 0.26; t.mess = 0.12; t.make.down = 0.15; }
            else if h.0 > -0.14 && d < 1.12 && !(h.2 < -0.30 && h.1 < 0.20) { t.id = RUFF; t.len = 0.0082; t.space = 0.00115; t.coat = 0.0088; t.slim = 0.24; t.make.zip = 0.92; t.make.blunt = 0.8; t.mess = 0.08; t.tip = 0.24; } }
        if t.id != SCAPULAR { t.over = 0.0; } if s.tag[3] > 0.4 { t.len *= 0.75; t.make.zip = 0.1; } Some(t) }
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose {
        let n = f.own(1) - 0.5; let b = f.at; let headed = b.0 > 1.0; let outer = y * -f.side;
        // white drop with a dark drop above it, near the tip of each upper feather
        let drops = |d: Dose, at: f32, s: f32| { let q = V((a - at) / 0.055, y / 0.10, 0.0).len() / s; let p = V((a - at + 0.10) / 0.055, y / 0.11, 0.0).len() / s; d.mix(Dose { eu: 6.0, ph: 0.5, ..Default::default() }, smooth(1.3, 0.8, p)).mix(white(), smooth(1.2, 0.8, q)) };
        let upper = |f: &Feather, k: f32| { let d = gold().times(1.0 + 0.5 * n).mix(ash(f, a, y), smooth(0.52 - 0.14 * k, 0.72 - 0.10 * k, a + 0.10 * n)); drops(d, 0.88, 1.0) };
        match f.tract {
            PRIMARY | SECONDARY | TERTIAL | TAIL | PRIMARY_COVERT | ALULA => { let bars = if f.tract == TAIL { 4.2 } else { 4.5 }; let p = (a * bars - 0.35 + 0.05 * n).fract(); let band = smooth(0.62, 0.72, p) * smooth(0.98, 0.86, p) * smooth(0.12, 0.25, a); let d = gold().times(1.05).mix(white(), smooth(0.2, 0.9, -outer) * 0.75).mix(ash(f, a, y).times(1.25), band * 0.80); let tip = smooth(0.90, 0.97, a); d.mix(ash(f, a, y), 0.75 * tip) }
            GREATER | MEDIAN | LESSER => upper(f, 0.8 - 0.5 * f.own(6)), UNDER => white(),
            DISC => { let h = f.head; let stain = smooth(0.20, 0.04, V(0.6 * (h.1 - 0.13), 0.0, h.2 + 0.10).len()) * smooth(0.27, 0.10, h.1); white().mix(Dose { eu: 0.45, ph: 1.8, ..Default::default() }, stain * 0.40) }
            RUFF => { let low = smooth(0.0, -0.4, f.head.2); gold().times(1.3).mix(white(), smooth(0.55, 0.25, a) * 0.8 + 0.2 * low).mix(Dose { eu: 2.2, ph: 2.0, ..Default::default() }, smooth(0.78, 0.92, a) * (0.85 - 0.35 * low)) }
            _ => { let up = if headed { smooth(-0.40, 0.0, b.1 + 0.2 * n).max(smooth(0.0, 0.15, f.head.2 + f.head.0 * -0.4)) } else { smooth(0.01, 0.07, b.2 + 0.03 * n) }; if up > 0.5 && f.tract != THIGH { return upper(f, if headed { 0.5 } else { 0.9 }); }
                let side = smooth(0.16, 0.30, b.1) * 0.12; let d = white().mix(gold(), side * smooth(0.4, 0.9, a)); if f.own(8) < 0.22 && !headed && f.tract != THIGH { let q = V((a - 0.90) / 0.045, y / 0.10, 0.0).len(); d.mix(Dose { eu: 5.0, ph: 0.8, ..Default::default() }, smooth(1.2, 0.8, q)) } else { d } }
        } }
    fn bare(&self, k: Kind, uv: [f32; 2], _at: V) -> Bare { match k { Kind::Bill => Bare { dose: Dose { eu: 0.10, ph: 0.26, red: 0.05, ..Default::default() }, rough: 0.35, shine: 0.8, bump: 0.0010 }, Kind::Mouth => Bare { dose: Dose { eu: 0.7, red: 1.0, ..Default::default() }, rough: 0.4, shine: 0.5, bump: 0.0 }, Kind::Lid => Bare { dose: Dose { eu: 3.5, ph: 1.8, ..Default::default() }, rough: 0.5, shine: 0.4, bump: 0.0012 },
        Kind::Leg => Bare { dose: Dose { eu: 0.22 + 0.10 * noise(V(uv[0] * 40.0, uv[1] * 8.0, 0.0)), ph: 0.35, red: 0.08, ..Default::default() }, rough: 0.5, shine: 0.5, bump: 0.00004 }, Kind::Claw => Bare { dose: Dose::mel(4.5, 0.8), rough: 0.28, shine: 0.9, bump: 0.0 }, _ => Bare { dose: Dose::eu(0.15), rough: 0.8, shine: 0.1, bump: 0.0 } } }
    fn iris(&self) -> Dose { Dose::mel(9.0, 3.0) }
}
/// How far out on the heart-shaped face: 1 at its rim. Two circles round the eyes, drawn in between them at the top and to a point at the chin.
pub fn dish(h: V) -> f32 { let (y, z) = (h.1.abs(), h.2); let c = V(0.0, 0.20, 0.0); let (dy, dz) = (y - c.1, z - 0.02); let low = smooth(0.0, -0.55, z); let ry = 0.42 - 0.20 * low; let rz = if dz > 0.0 { 0.42 } else { 0.62 }; ((dy / ry).powi(2) + (dz / rz).powi(2)).sqrt() }
