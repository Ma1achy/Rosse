// The shared tracer of ../planet-rivers and ../ground-close is used as it stands. Its file opens with `//!`, which `include!` cannot take, so a copy with plain comments is made at build time;
// our own modules hang below it and so can read what a hit is made of.
use std::{env, fs, path::Path};
fn main() {
    let here = env::var("CARGO_MANIFEST_DIR").unwrap(); let out = env::var("OUT_DIR").unwrap(); let src = Path::new(&here).join("../planet-rivers/src/draw.rs"); let base = Path::new(&here).join("../ground-close/src/draw.rs");
    let t = fs::read_to_string(&src).unwrap().replace("//!", "//").replace("include!(\"../../ground-close/src/draw.rs\")", &format!("include!({:?})", base)); fs::write(Path::new(&out).join("draw.rs"), t).unwrap();
    println!("cargo:rerun-if-changed={}", src.display()); println!("cargo:rerun-if-changed={}", base.display()); println!("cargo:rerun-if-changed=build.rs");
}
