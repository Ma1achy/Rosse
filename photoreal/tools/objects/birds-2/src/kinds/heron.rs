//! Grey heron. 90 to 98 cm, 1.0 to 2.1 kg (Heron Conservation, SEARCH); skull and bill: bill 105 to 141 mm (Slovenian skeletons, SEARCH); 17 neck bones, the sixth long and firmly joined to the fifth: the kink (SEARCH);
//! wing 450 mm, shank 150 mm (PRIOR).
use rosse_feathers::{pigment::*, plume::*, wing::*};
use super::*; use crate::{coat::*, face, leg, mesh::Kind};
pub struct Heron;
fn white() -> Dose { Dose { eu: 0.020, ph: 0.015, ..Default::default() } }
fn grey(k: f32) -> Dose { Dose { eu: 0.50 * k, ph: 0.02 * k, blue: 0.05, peak: 470.0, ..Default::default() } }
fn black() -> Dose { Dose { eu: 11.0, gloss: 0.12, ..Default::default() } }
impl Species for Heron {
    fn record(&self) -> Record { Record {
        name: "grey heron", mass: 1.45, L: 0.275, H: 0.078,
        trunk: vec![[0.50, -0.015, 0.0, 0.50, 0.130, 0.160, 0.0], [0.76, -0.020, 0.0, 0.24, 0.115, 0.175, 0.2], [0.24, 0.0, 0.0, 0.30, 0.100, 0.110, 0.0], [0.72, 0.055, 0.065, 0.24, 0.085, 0.095, 0.0], [-0.07, 0.02, 0.0, 0.18, 0.070, 0.018, 0.0]],
        head: vec![[-0.16, 0.010, 0.0, 0.38, 0.180, 0.200, -0.05], [0.18, -0.050, 0.0, 0.36, 0.130, 0.145, -0.02], [-0.06, -0.080, 0.05, 0.30, 0.130, 0.140, 0.0]],
        melt: [0.014, 0.0040, 0.0040], neck: vec![0.034, 0.024, 0.0175, 0.0145, 0.0130, 0.0125, 0.0125], root: V(0.86, 0.0, 0.02), occiput: V(-0.38, 0.0, -0.06),
        eye: [0.40, 0.075, 0.38, -0.05, 0.93, 0.50, 0.90, 0.10],
        bill: face::Bill { len: 1.55, base: (0.44, -0.070), ridge: vec![0.110, 0.098, 0.086, 0.068, 0.042, -0.004], edge: vec![-0.018, -0.016, -0.014, -0.013, -0.011, -0.010], keel: vec![-0.118, -0.108, -0.100, -0.080, -0.048, -0.014], wide: vec![0.100, 0.080, 0.062, 0.044, 0.024, 0.002], section: 1.75, nostril: (0.13, 0.62, 0.050, 0.10), gap: 0.0035 },
        wing: Plan { humerus: 0.180, ulna: 0.205, hand: 0.130, primaries: row(&[0.300, 0.318, 0.312, 0.296, 0.272, 0.250], 10), secondaries: row(&[0.236, 0.224, 0.214, 0.206], 18), tertials: vec![0.200, 0.186, 0.160, 0.130], slim: 0.095, lead: 0.30, cover: 0.40, rows: 6, barb: 0.00055, arm: 0.024, fringe: 0.02, blunt: 0.55 },
        tail: Tail { quills: row(&[0.165, 0.164, 0.160, 0.154], 6), slim: 0.120, barb: 0.00055, blunt: 0.55, zip: 0.95 },
        foot: leg::Foot { r: 0.0048, toes: [0.066, 0.086, 0.074, 0.048], spread: [-0.55, 0.02, 0.60, 3.10], claw: 0.012, curve: 0.7, web: 0.0, plates: 24.0, toe_r: 0.0036, joined: 0.0 },
        thigh: (V(0.44, 0.075, -0.06), V(0.60, 0.105, -0.14), [0.022, 0.0115, 0.0058]),
        press: 0.0060, gap: 0.00030, tailbase: V(0.0, 0.0, 0.03), disc: 0.0, boot: 0.0, necks: 17 } }
    fn posture(&self, how: &str) -> Posture { let pitch = 0.62f32;
        // the neck: from the breast forward and up, back at the sixth bone, then up and forward to the skull
        let s = |v: &[(f32, f32)]| v.iter().map(|p| V(p.0, 0.0, p.1)).collect::<Vec<V>>();
        let mut q = Posture { at: V(-0.130, 0.0, 0.330), yaw: 0.0, pitch, roll: 0.0, neck: s(&[(1.06, -0.02), (1.20, 0.10), (1.17, 0.28), (1.13, 0.44), (1.20, 0.63), (1.34, 0.84), (1.46, 1.00)]), head: V(1.56, 0.0, 1.03), look: (0.0, -0.06, 0.0),
            legs: [(V(-0.050, 0.036, 0.158), V(0.0, 0.040, 0.005)), (V(-0.050, -0.036, 0.158), V(-0.020, -0.040, 0.005))], ahead: V(1.0, 0.0, 0.0), perch: None, curl: 0.0, feet: true,
            wing: shut(V(0.84, 0.105, 0.075), V(0.24, 0.150, 0.120), V(0.90, 0.165, -0.010), V(0.48, 0.160, -0.030)), fan: 0.03, tail: 0.0, gape: 0.0, lids: 1.0, mood: Mood { fluff: 1.0, coarse: 1.0, ..Default::default() }, moult: None, bare: false, shared: true, core: false, naked: false };
        if how == "hunt" { q.pitch = 0.42; q.neck = s(&[(1.06, -0.02), (1.21, 0.08), (1.22, 0.25), (1.16, 0.40), (1.18, 0.57), (1.34, 0.72), (1.50, 0.80)]); q.head = V(1.62, 0.0, 0.80); q.look = (0.06, -0.38, 0.0); q.at = V(-0.140, 0.0, 0.345); q.legs = [(V(-0.030, 0.036, 0.160), V(0.040, 0.040, 0.005)), (V(-0.080, -0.036, 0.150), V(-0.075, -0.040, 0.005))]; }
        q }
    fn tract(&self, _r: &Record, s: &Site) -> Option<Tract> {
        let c = Rule { len: 0.052, space: 0.0078, coat: 0.0105, head: (0.0145, 0.0021, 0.0024), neck: (0.0260, 0.0033, 0.0032), barb: 0.00052, slim: 0.26, zip: 0.58, loose: 0.58, mess: 0.30, flank: 0.15, scap: 0.70, shaft: 0.00012 };
        let mut t = rule(&c, s)?;
        if t.id == NAPE || t.id == FORENECK { let low = smooth(0.42, 0.05, s.neck.0); t.len *= 1.0 + 1.3 * low; t.slim *= 1.0 - 0.35 * low; if t.id == FORENECK && s.neck.0 < 0.16 { t.id = PLUME; t.len *= 1.75; t.slim = 0.055; t.make.blunt = 0.0; t.make.widest = 0.35; t.make.zip = 0.2; t.tip = 0.06; } }
        if s.tag[2] > 0.5 && s.head.0 < -0.34 && s.head.2 > -0.02 && s.head.1 < 0.10 { t.id = PLUME; t.len = 0.125; t.slim = 0.020; t.space = 0.0075; t.coat = 0.030; t.make.blunt = 0.0; t.follow = 0.10; t.make.widest = 0.3; }
        if t.id == SCAPULAR { t.len *= 1.8; t.slim *= 0.42; t.make.blunt = 0.0; t.make.widest = 0.40; t.make.zip = 0.45; }
        if s.tag[3] > 0.4 && s.body.2 < -0.52 { return None; } Some(t) }
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose {
        let n = f.own(1) - 0.5; let b = f.at; let headed = b.0 > 1.0; let outer = y * -f.side; let slate = Dose { eu: 5.0, blue: 0.05, peak: 470.0, ..Default::default() };
        match f.tract {
            PRIMARY | PRIMARY_COVERT => slate.mix(black(), 0.4), ALULA => slate, SECONDARY => slate.mix(grey(1.2), smooth(5.0, 14.0, f.index as f32) * 0.9), TERTIAL => grey(1.1), TAIL => grey(1.25),
            GREATER | MEDIAN | LESSER => { let front = f.tract == LESSER && f.at.1 >= 6.0; let d = grey(0.85 + 0.3 * n).mix(grey(0.55), smooth(0.75, 1.0, y.abs().max(a)) * 0.7); if front { d.mix(white(), 0.6) } else { d } } UNDER => grey(1.0),
            PLUME if f.half < 0.030 * f.len => black(),
            _ if headed => { let h = f.head; let t = b.0 - 1.0; if h.0.abs() < 0.62 && h.2 > -0.45 && t > 0.85 { // white head with the black band from over the eye to the nape
                    let band = smooth(0.030, 0.075, h.2 + 0.03 * n) * smooth(0.16, 0.05, h.0 + 0.04 * n) * smooth(0.045, 0.080, h.1 + 0.03 * n + 0.10 * smooth(-0.25, -0.45, h.0)); return white().mix(black(), smooth(0.35, 0.65, band)); }
                let low = smooth(0.30, 0.05, t); let side = smooth(-0.90, -0.55, b.1); let tint = grey(0.42).mix(Dose { eu: 0.22, ph: 0.12, ..Default::default() }, 0.4);
                // two broken rows of black dashes down the front
                let dash = f.tract == FORENECK && (b.1 > -0.985 && b.1 < -0.80) && t < 0.86 && t > 0.10 && noise(V(t * 34.0, f.own(2) * 1.5, 3.0)) > -0.25; let d = white().mix(tint, side * (0.75 + 0.5 * low)); if dash { d.mix(black(), smooth(0.45, 0.60, a) * smooth(0.75, 0.45, y.abs())) } else if f.tract == PLUME { white().mix(grey(0.5), 0.35 * f.own(4)) } else { d } }
            SCAPULAR => grey(0.9 + 0.3 * n).mix(white(), smooth(0.35, 1.0, a) * (0.25 + 0.5 * f.own(6))),
            _ => { let r = b.2 + 0.02 * n; if r > 0.02 { grey(1.0 + 0.3 * n) } else { // black shoulder and stripe down each side, white between
                let stripe = smooth(0.030, 0.055, b.1 + 0.01 * n) * smooth(0.02, -0.03, r); if b.0 > 0.30 { white().mix(black(), smooth(0.4, 0.6, stripe * smooth(0.135, 0.115, b.1))) } else { white().mix(grey(0.5), 0.3) } } }
        } }
    fn bare(&self, k: Kind, uv: [f32; 2], at: V) -> Bare { match k {
        Kind::Bill => { let u = (at.0 - 0.44) / 1.55; let top = smooth(-0.02, 0.03, at.2 + 0.03 * u); let streak = noise(V(at.0 * 5.0, at.1 * 40.0, at.2 * 60.0)); let d = Dose { eu: 0.22 + 0.10 * streak, yellow: 1.1, ph: 0.35, red: 0.05, ..Default::default() }.mix(Dose { eu: 2.0, ph: 0.8, ..Default::default() }, (0.65 * top + 0.4 * smooth(0.75, 1.0, u)).min(0.8)).mix(Dose { eu: 0.7, yellow: 0.9, ..Default::default() }, smooth(0.06, 0.0, u) * 0.7); let hole = smooth(0.4, 0.2, V((u - 0.13) / 0.10, 0.0, (at.2 + 0.004) / 0.030).len()); Bare { dose: d.mix(Dose::eu(9.0), hole), rough: 0.40, shine: 0.65, bump: 0.0018 } }
        Kind::Mouth => Bare { dose: Dose { eu: 1.0, red: 0.8, yellow: 0.5, ..Default::default() }, rough: 0.4, shine: 0.5, bump: 0.0 }, Kind::Lid => Bare { dose: Dose { eu: 0.5, yellow: 1.1, ..Default::default() }, rough: 0.5, shine: 0.5, bump: 0.0014 },
        Kind::Leg => Bare { dose: Dose { eu: 0.95 + 0.4 * noise(V(uv[0] * 30.0, uv[1] * 6.0, 0.0)), yellow: 0.7, ph: 0.4, ..Default::default() }, rough: 0.5, shine: 0.5, bump: 0.00006 }, Kind::Claw => Bare { dose: Dose::mel(4.0, 0.8), rough: 0.30, shine: 0.9, bump: 0.0 }, _ => Bare { dose: Dose::eu(0.4), rough: 0.8, shine: 0.1, bump: 0.0 } } }
    fn iris(&self) -> Dose { Dose { eu: 0.12, yellow: 1.6, ..Default::default() } }
}
