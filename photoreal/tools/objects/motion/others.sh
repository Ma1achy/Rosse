#!/bin/sh
# Lays the bodies made on other branches side by side in film/others (ignored by git), for the OLD | NEW films only.
# The motion module itself needs none of them.
set -e; cd "$(dirname "$0")"; o=film/others; mkdir -p $o; top=$(git rev-parse --show-toplevel)
take() { b=$1; shift; for d in "$@"; do git -C "$top" archive "origin/cloud/$b" "photoreal/tools/objects/$d" | tar -x -C $o --strip-components=3; done; }
take alien-lands living-ground life-core alien-lands planet-wind planet-surfaces terrain planet-land landforms landforms-fire landforms-water planet-lava
take earth-animals animals; take alien-seas-2 planet-ocean planet-water
# the birds read an older copy of living-ground: they get their own, and share the animals above
o=film/others/b; mkdir -p $o; take birds birds living-ground; sed -i 's#"../animals"#"../../animals"#' $o/birds/Cargo.toml
