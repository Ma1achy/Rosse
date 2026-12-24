//! Mallard, drake and duck. Wing 281 mm (drake) and 265 mm (duck), 1.27 and 1.13 kg (BTO, SEARCH); bill 44 to 61 mm, shank 41 to 48 mm (SEARCH);
//! 11 903 contour feathers on one duck (Knappen, in Wetmore 1936, SEARCH). Head and wing patch: stacks of melanin rods (Stavenga and others 2017, SEARCH).
use rosse_feathers::{pigment::*, plume::*, wing::*};
use super::*; use crate::{coat::*, face, leg, mesh::Kind};
pub struct Mallard { pub hen: bool }
fn white() -> Dose { Dose { eu: 0.015, ph: 0.015, ..Default::default() } }
fn green(peak: f32) -> Dose { Dose { eu: 14.0, film: 0.36, film_peak: peak, gloss: 0.25, ..Default::default() } }
fn chestnut() -> Dose { Dose { eu: 1.5, ph: 3.4, gloss: 0.05, ..Default::default() } }
/// Fine wavy dark lines across a pale feather: a line's place wanders with its own noise.
fn fine(f: &Feather, a: f32, y: f32, per: f32, dark: f32, pale: Dose, line: Dose) -> Dose { let x = (a * f.len) / per; let w = noise(V(y * 2.6, x * 0.35, f.own(3) * 90.0)) * 0.9 + 0.5 * y * y; let s = (6.2831853 * (x + w)).sin(); let gap = noise(V(y * 4.0, x * 0.9, f.own(4) * 90.0)); pale.mix(line, dark * smooth(-0.15 + 0.35 * gap, 0.65, s)) }
impl Species for Mallard {
    fn record(&self) -> Record { let k = if self.hen { 0.945 } else { 1.0 }; let mut r = Record {
        name: if self.hen { "duck mallard" } else { "drake mallard" }, mass: if self.hen { 1.13 } else { 1.27 }, L: 0.275 * k, H: 0.076 * k,
        trunk: vec![[0.50, -0.035, 0.0, 0.50, 0.200, 0.155, 0.0], [0.76, -0.030, 0.0, 0.24, 0.175, 0.150, 0.15], [0.26, -0.010, 0.0, 0.32, 0.165, 0.125, 0.05], [0.66, 0.060, 0.085, 0.26, 0.115, 0.085, 0.0], [-0.09, 0.030, 0.0, 0.22, 0.095, 0.026, 0.12]],
        head: vec![[-0.12, 0.020, 0.0, 0.42, 0.265, 0.315, -0.05], [0.20, -0.065, 0.0, 0.30, 0.175, 0.200, -0.25], [-0.06, -0.110, 0.095, 0.30, 0.185, 0.210, 0.0]],
        melt: [0.018, 0.011, 0.0055], neck: vec![0.046, 0.037, 0.028, 0.0245, 0.0235], root: V(0.80, 0.0, 0.045), occiput: V(-0.26, 0.0, -0.10),
        eye: [0.40, 0.082, 0.22, 0.10, 0.93, 0.56, 0.86, 0.09],
        bill: face::Bill { len: 0.74, base: (0.42, -0.110), ridge: vec![0.190, 0.140, 0.098, 0.074, 0.060, 0.016], edge: vec![-0.055, -0.052, -0.050, -0.044, -0.030, -0.022], keel: vec![-0.150, -0.135, -0.118, -0.100, -0.072, -0.040], wide: vec![0.135, 0.145, 0.150, 0.172, 0.180, 0.085], section: 2.9, nostril: (0.22, 0.62, 0.060, 0.20), gap: 0.007 },
        wing: Plan { humerus: 0.092, ulna: 0.078, hand: 0.082, primaries: row(&[0.200, 0.216, 0.209, 0.192, 0.170, 0.150], 10), secondaries: row(&[0.138, 0.134, 0.130, 0.128], 12), tertials: vec![0.150, 0.158, 0.138, 0.110], slim: 0.110, lead: 0.26, cover: 0.42, rows: 5, barb: 0.00038, arm: 0.017, fringe: 0.0, blunt: 0.55 },
        tail: Tail { quills: row(&[0.086, 0.086, 0.082, 0.076, 0.066], 10), slim: 0.130, barb: 0.00038, blunt: 0.15, zip: 0.96 },
        foot: leg::Foot { r: 0.0036, toes: [0.044, 0.054, 0.050, 0.010], spread: [-0.42, 0.0, 0.40, 2.9], claw: 0.0075, curve: 0.8, web: 0.92, plates: 16.0, toe_r: 0.0031, joined: 0.0 },
        thigh: (V(0.40, 0.11, -0.05), V(0.52, 0.17, -0.15), [0.026, 0.018, 0.0062]),
        press: 0.0030, gap: 0.00022, tailbase: V(0.0, 0.0, 0.045), disc: 0.0, boot: 0.0, necks: 16 };
        for w in [&mut r.wing.primaries, &mut r.wing.secondaries, &mut r.wing.tertials, &mut r.tail.quills] { for x in w.iter_mut() { *x *= k; } } r }
    fn posture(&self, how: &str) -> Posture { // afloat: the water's face is z = 0
        let wing = shut(V(0.80, 0.13, 0.110), V(0.44, 0.190, 0.130), V(0.76, 0.220, 0.050), V(0.48, 0.210, 0.045));
        let mut q = Posture { at: V(-0.138, 0.0, 0.016), yaw: 0.0, pitch: 0.035, roll: 0.0, neck: vec![V(0.965, 0.0, 0.130), V(0.945, 0.0, 0.265)], head: V(1.04, 0.0, 0.410), look: (0.12, -0.05, 0.0),
            legs: [(V(-0.030, 0.052, -0.055), V(-0.045, 0.056, -0.095)), (V(-0.030, -0.052, -0.055), V(0.010, -0.056, -0.092))], ahead: V(0.85, 0.0, -0.5), perch: None, curl: 0.0, feet: true,
            wing, fan: 0.12, tail: -0.10, gape: 0.0, lids: 1.0, mood: Mood { fluff: 1.0, coarse: 1.0, ..Default::default() }, moult: None, bare: false, shared: true, core: false, naked: false };
        if self.hen { q.look = (-0.25, -0.03, 0.0); q.head = V(1.03, 0.0, 0.375); }
        if how == "stand" { q.at = V(-0.140, 0.0, 0.125); q.pitch = 0.20; q.legs = [(V(-0.022, 0.050, 0.052), V(0.0, 0.050, 0.004)), (V(-0.022, -0.050, 0.052), V(0.0, -0.050, 0.004))]; q.ahead = V(1.0, 0.0, 0.0); q.head = V(1.02, 0.0, 0.42); }
        q }
    fn tract(&self, _r: &Record, s: &Site) -> Option<Tract> {
        let c = Rule { len: 0.040, space: 0.0062, coat: 0.0080, head: (0.0100, 0.00140, 0.0024), neck: (0.0150, 0.00195, 0.0044), barb: 0.00036, slim: 0.34, zip: 0.70, loose: 0.52, mess: 0.24, flank: 1.0, scap: 0.58, shaft: 0.00010 };
        let mut t = rule(&c, s)?;
        if matches!(t.id, FLANK | SCAPULAR | MANTLE) { t.space = 0.0105; t.make.zip = 0.86; } if t.id == BREAST { t.space = 0.0075; } if t.id == FLANK { t.len *= 1.10; t.make.blunt = 0.75; } if t.id == SCAPULAR { t.len *= 1.75; t.make.blunt = 0.2; t.slim *= 0.80; } if matches!(t.id, CROWN | FACE | NAPE | THROAT | LORE | FORENECK) { t.make.zip = 0.25; t.make.loose = 0.62; t.slim *= 0.85; }
        Some(t) }
    fn paint(&self, f: &Feather, a: f32, y: f32) -> Dose { if self.hen { return hen(f, a, y); }
        let n = f.own(1) - 0.5; let b = f.at; let headed = b.0 > 1.0; let outer = y * -f.side; let brown = Dose { eu: 2.0, ph: 0.55, ..Default::default() }; let grey = Dose { eu: 0.95, ph: 0.12, ..Default::default() };
        match f.tract {
            PRIMARY | PRIMARY_COVERT | ALULA => brown.mix(grey, smooth(-0.2, -0.9, outer)),
            SECONDARY => patch(a, outer, f.index),
            TERTIAL => grey.mix(Dose { eu: 1.8, ph: 1.2, ..Default::default() }, smooth(0.1, 0.8, outer)).times(1.0 + 0.4 * n),
            GREATER => { let d = grey.times(1.3); if f.index < 11 { d.mix(white(), smooth(0.74, 0.78, a) * smooth(0.93, 0.90, a)).mix(Dose::eu(10.0), smooth(0.91, 0.94, a)) } else { d } }
            MEDIAN | LESSER => grey.times(1.35 + 0.3 * n).mix(brown, 0.3), UNDER => white().mix(grey, 0.12),
            TAIL => { let x = b.0; if f.index < 1 { Dose::eu(6.0) } else { white().mix(Dose::mel(0.9, 0.25), smooth(0.75, 0.1, y.abs()) * (0.9 - 0.5 * x)) } }
            _ if headed => { // green with a violet cast behind, white ring, chestnut below
                let t = b.0 - 1.0 + 0.03 * n; let far = f.head.0.hypot(f.head.2) > 0.6; if t < 0.442 + 0.07 * b.1.max(0.0) && far { chestnut().times(1.0 + 0.4 * n) } else if t < 0.468 && far && b.1 < 0.90 { white() } else { green(548.0 + 22.0 * n - 10.0 * smooth(0.0, 0.3, f.head.2) + 12.0 * smooth(0.1, 0.4, f.head.0)) } }
            OVERTAIL | UNDERTAIL => { let mut d = Dose::eu(12.0); d.film = 0.10; d.film_peak = 520.0; d.gloss = 0.2; d }
            _ => { let r = b.2 + 0.03 * n; let x = b.0 + 0.05 * n - 0.10 * smooth(0.05, -0.15, r); let per = 0.00085 + 0.0002 * f.own(5);
                let flank = fine(f, a, y, per, 0.55, white().mix(grey, 0.04), Dose { eu: 1.1, ph: 0.2, ..Default::default() });
                if f.tract == RUMP && b.0 < 0.30 { return Dose { eu: 11.0, film: 0.08, film_peak: 520.0, gloss: 0.2, ..Default::default() }; }
                if x > 0.71 && r < 0.40 { return chestnut().times(1.0 + 0.4 * n).mix(Dose { eu: 0.8, ph: 1.0, ..Default::default() }, smooth(0.88, 1.0, a) * 0.45); }
                let bk = smooth(0.030, 0.075, r); if bk > 0.5 || f.tract == SCAPULAR { let mid = smooth(0.13, 0.05, b.1); let d = fine(f, a, y, per, 0.8, white().mix(grey, 0.35), Dose { eu: 1.9, ph: 0.4, ..Default::default() }); return d.mix(brown.times(1.2), (mid * 0.85 + 0.75 * smooth(0.085, 0.13, r) * (f.tract == SCAPULAR) as u32 as f32).min(0.95)); }
                if b.0 < 0.20 + 0.03 * n { return Dose { eu: 11.0, gloss: 0.15, ..Default::default() }; } if b.0 < 0.27 { return white(); }
                flank.mix(Dose::eu(0.5), smooth(0.35, 0.2, a)) }
        } }
    fn bare(&self, k: Kind, uv: [f32; 2], at: V) -> Bare { match k {
        Kind::Bill => { let tip = smooth(1.055, 1.075, at.0) * smooth(0.060, 0.045, at.1.abs()); let ridge = noise(at * 9.0); let mut d = if self.hen { let blot = smooth(-0.15, 0.25, fbm(at * 6.0, 3) + 0.9 * (at.2 + 0.06) + 0.10); Dose { eu: 0.35, yellow: 1.3, red: 0.45, ph: 0.3, ..Default::default() }.mix(Dose::mel(3.0, 0.8), blot * smooth(1.12, 0.95, at.0)) } else { Dose { eu: 0.15 + 0.10 * ridge, yellow: 0.85, red: 0.02, ph: 0.06, ..Default::default() }.mix(Dose { eu: 0.7, yellow: 0.8, ..Default::default() }, smooth(0.55, 0.42, at.0) * 0.4) }; d = d.mix(Dose::eu(6.0), tip); /* dark nostril */ let hole = smooth(0.017, 0.009, V((at.0 - 0.585) * 0.42, 0.0, at.2 + 0.020).len()); d = d.mix(Dose::eu(9.0), hole); Bare { dose: d, rough: 0.31, shine: 0.9, bump: 0.0024 } }
        Kind::Mouth => Bare { dose: Dose { eu: 2.0, red: 0.8, ..Default::default() }, rough: 0.4, shine: 0.5, bump: 0.0 }, Kind::Lid => Bare { dose: if self.hen { Dose::mel(1.8, 0.7) } else { Dose::eu(6.0) }, rough: 0.5, shine: 0.5, bump: 0.0010 },
        Kind::Leg | Kind::Web => Bare { dose: Dose { eu: 0.10 + 0.05 * noise(V(uv[0] * 40.0, uv[1] * 8.0, 0.0)), red: 0.8, yellow: 1.6, ..Default::default() }, rough: 0.42, shine: 0.65, bump: 0.00005 }, Kind::Claw => Bare { dose: Dose::mel(3.5, 0.8), rough: 0.30, shine: 0.9, bump: 0.0 }, _ => Bare { dose: Dose::eu(1.0), rough: 0.8, shine: 0.1, bump: 0.0 } } }
    fn iris(&self) -> Dose { Dose::mel(3.0, 2.6) }
}
/// The wing patch: blue-violet between black and white bars.
fn patch(a: f32, outer: f32, i: u16) -> Dose { let body = Dose { eu: 2.0, ph: 0.3, ..Default::default() }; if i > 10 { return body; } let shine = Dose { eu: 9.0, blue: 0.10, peak: 455.0, film: 0.60, film_peak: 485.0, gloss: 0.35, ..Default::default() }; let d = body.mix(shine, smooth(-0.35, -0.05, outer)); d.mix(Dose::eu(12.0), smooth(0.80, 0.84, a)).mix(white(), smooth(0.90, 0.93, a)) }
fn hen(f: &Feather, a: f32, y: f32) -> Dose { let n = f.own(1) - 0.5; let b = f.at; let headed = b.0 > 1.0; let outer = y * -f.side; let dark = Dose { eu: 3.6, ph: 1.0, ..Default::default() }; let buff = Dose { eu: 0.34, ph: 0.85, ..Default::default() }; let brown = Dose { eu: 2.0, ph: 0.9, ..Default::default() };
    match f.tract {
        PRIMARY | PRIMARY_COVERT | ALULA => brown, SECONDARY => patch(a, outer, f.index),
        GREATER => if f.index < 11 { brown.mix(white(), smooth(0.74, 0.78, a) * smooth(0.93, 0.90, a)).mix(Dose::eu(10.0), smooth(0.91, 0.94, a)) } else { brown.mix(buff, smooth(0.86, 0.95, a.max(y.abs()))) },
        TERTIAL | MEDIAN | LESSER => brown.mix(buff, smooth(0.84, 0.95, a.max(y.abs()))), UNDER => white().mix(buff, 0.2),
        TAIL => dark.mix(buff, smooth(0.70, 0.9, y.abs()).max(smooth(0.2, 0.6, noise(V(a * 9.0, y * 2.0, f.own(2) * 50.0))) * 0.7)),
        _ if headed => { let streak = smooth(0.42, 0.15, y.abs() + 0.15 * n); let cap = smooth(0.12, 0.22, f.head.2 + 0.05 * n); let line = smooth(0.055, 0.02, (f.head.2 - 0.02 + 0.02 * n).abs()) * smooth(0.45, 0.2, f.head.0.abs()); let throat = smooth(-0.1, -0.5, b.1) * smooth(1.55, 1.8, b.0); buff.mix(dark, (streak * (0.62 - 0.5 * throat)).max(cap * 0.8).max(line * 0.95)) }
        _ => { // each feather: dark heart, a buff chevron within, buff edge
            /* the last barbs reach to a = 1.15 */ let r = (0.85 * y * y + ((a - 0.45) / 0.70).max(0.0).powi(2)).sqrt(); let rim = smooth(0.90, 0.95, r + 0.03 * n); let v = (r - 0.74 - 0.04 * n).abs(); let mark = smooth(0.050, 0.030, v) * smooth(0.3, 0.5, a) * if matches!(f.tract, FLANK | SCAPULAR | MANTLE | BREAST) { 0.95 } else { 0.4 }; let belly = smooth(-0.11, -0.17, b.2) * smooth(0.85, 0.6, b.0); let d = dark.times(1.0 + 0.4 * n).mix(buff, rim.max(mark)); d.mix(buff.times(0.8), belly * 0.75) }
    } }
