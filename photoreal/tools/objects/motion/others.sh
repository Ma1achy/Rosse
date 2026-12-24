#!/bin/sh
# Lays the bodies made on other branches side by side in film/others (ignored by git), for the OLD | NEW films only.
# The motion module itself needs none of them.
set -e; cd "$(dirname "$0")"; o=film/others; mkdir -p $o; top=$(git rev-parse --show-toplevel)
take() { git -C "$top" archive "origin/cloud/$1" "photoreal/tools/objects/$2" | tar -x -C $o --strip-components=3; }
take earth-animals animals; take birds birds; take alien-seas-2 planet-ocean; take alien-seas-2 planet-water; take alien-lands living-ground; take alien-lands life-core; take alien-lands alien-lands; take alien-lands planet-wind; take alien-lands planet-surfaces
