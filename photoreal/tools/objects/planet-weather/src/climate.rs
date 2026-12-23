//! From place, season, hour, wind, moisture and height to the numbers of the weather there. A stand-in with the inputs planet-climate will give (its maps are not on origin yet): swap `Site` for a read of them.
use crate::drops::{Fluid, EARTH};
/// What a climate map says of a place: latitude deg, height m, yearly mean K and swing K, mean wind m/s, yearly rain kg/m2, relative humidity of the season 0..1.
#[derive(Clone, Copy, Debug)] pub struct Site { pub lat: f64, pub high: f64, pub mean: f64, pub swing: f64, pub wind: f64, pub rain: f64, pub damp: f64, pub fluid: Fluid }
impl Site { pub const fn earth(lat: f64, high: f64, mean: f64, swing: f64, wind: f64, rain: f64, damp: f64) -> Site { Site { lat, high, mean, swing, wind, rain, damp, fluid: EARTH } } }
#[derive(Clone, Copy, Debug)] pub struct Mood { /** air at the ground, K and its dew point */ pub t: f64, pub td: f64, /** cloud base, height where water freezes, height storms reach; m over the ground */ pub base: f64, pub ice: f64, pub top: f64, /** energy for storms, J/kg */ pub lift: f64, pub rh: f64, /** rain at the cloud's foot in the heart of what comes, mm/h, and what is left at the ground */ pub rain: f64, pub lands: f64, /** share of it that falls as snow */ pub snow: f64, /** warm layer over a freezing ground: glaze */ pub glaze: bool, pub wind: f64, pub fog: f64 }
/// day 0..1 of the year (0 = northern midwinter), hour 0..24, `stir` 0 calm high .. 1 deep low or strong heating (from the moving weather field).
pub fn mood(s: &Site, day: f64, hour: f64, stir: f64) -> Mood {
    let tau = std::f64::consts::TAU; let year = -(tau * day).cos() * s.lat.signum(); let daily = 5.0 * (1.0 - 0.55 * s.damp) * (tau * (hour - 9.0) / 24.0).sin() * (1.0 - 0.6 * stir); let t = s.mean + s.swing * year + daily; let rh = (s.damp + 0.35 * stir * (1.0 - s.damp) - 0.012 * daily).clamp(0.05, 1.0);
    // Magnus' formula turned round; the foot of cumulus 125 m a degree of spread (Espy); 6.5 K a km
    let c = t - 273.15; let g = (rh.ln()) + 17.62 * c / (243.12 + c); let td = 243.12 * g / (17.62 - g) + 273.15; let base = (125.0 * (t - td)).max(60.0); let ice = ((t - 273.15) / 6.5e-3).max(0.0); let heat = ((td - 283.0) / 12.0).clamp(0.0, 1.4); let lift = 2600.0 * heat * stir * (0.5 + 0.5 * (tau * (hour - 10.0) / 24.0).sin().max(0.0)); let top = 2500.0 + 9500.0 * (lift / 2500.0).min(1.15).sqrt() + 2500.0 * stir;
    // what falls: moisture column (about 25 mm at 15 C dew point, doubling every 10 K) used faster the more it stirs
    let column = 25.0 * ((td - 288.0) / 14.4).exp(); let rain = column * (0.06 * stir + 1.6 * (lift / 2500.0)) * stir; let lands = rain * s.fluid.left(rain.max(0.01), base, rh); let snow = if ice <= 0.0 { 1.0 } else { ((350.0 - ice) / 350.0).clamp(0.0, 1.0) }; let glaze = ice <= 0.0 && c > -4.0 && s.damp > 0.8 && stir > 0.4 && stir < 0.7; let wind = s.wind * (0.4 + 1.6 * stir); let fog = if wind < 3.0 && rh > 0.93 { (rh - 0.93) / 0.07 } else { 0.0 }; Mood { t, td, base, ice, top, lift, rh, rain, lands, snow: if glaze { 0.0 } else { snow }, glaze, wind, fog }
}
pub const MOOR: Site = Site::earth(55.0, 420.0, 280.0, 6.0, 6.5, 1500.0, 0.84);
pub const WOOD: Site = Site::earth(50.0, 120.0, 283.0, 8.5, 3.0, 850.0, 0.80);
pub const PLAIN: Site = Site::earth(39.0, 450.0, 286.0, 13.0, 5.0, 800.0, 0.62);
pub const WASH: Site = Site::earth(33.0, 700.0, 293.0, 10.0, 4.0, 220.0, 0.24);
pub const COAST: Site = Site::earth(52.0, 2.0, 284.0, 6.0, 6.0, 700.0, 0.82);
pub const PASS: Site = Site::earth(46.0, 2200.0, 273.5, 8.0, 7.5, 1700.0, 0.74);
pub const TROPIC: Site = Site::earth(15.0, 40.0, 300.0, 2.5, 4.0, 2600.0, 0.82);
