//! whole-weather: see README.md for the commands.
mod census; mod draw; mod kinds_sheet; mod near; mod scene;
use sky_light::state::*;
use std::collections::HashMap;
fn main() {
    let a: Vec<String> = std::env::args().skip(1).collect(); let txt: HashMap<String, String> = a.iter().filter_map(|s| s.split_once('=').map(|(k, v)| (k.to_string(), v.to_string()))).collect(); let g = |k: &str, d: f64| txt.get(k).and_then(|v| v.parse().ok()).unwrap_or(d);
    let w = WORLDS.into_iter().find(|w| Some(w.name) == txt.get("world").map(|s| s.as_str())).unwrap_or(EARTH);
    match a.first().map(|s| s.as_str()) {
        Some("census") => census::run(&w, g("step", w.day / 3600.0 / 8.0)),
        // find: where and when each kind of the sheet is at its clearest
        Some("find") => kinds_sheet::find(txt.get("only").map(|s| s.as_str())),
        // kind NAME OUT.lin w= h= spp=
        Some("kind") => kinds_sheet::draw(&a[1], &a[2], &txt),
        // pic OUT.lin site= day= hour= look= tilt= ...
        Some("pic") => draw::pic(&w, &a[1], &txt),
        Some("film") => draw::film(&w, &a[1], &txt),
        Some("say") => draw::say(&w, &txt),
        _ => println!("census | find | kind | pic | say") }
}
