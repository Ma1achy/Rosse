#!/bin/sh
# shared.sh : lays the makers of other jobs beside this one, at fixed commits, in shared/ (not committed). Nothing in shared/ is changed here.
set -e; cd "$(dirname "$0")"; top=$(git rev-parse --show-toplevel); here=$PWD; mkdir -p shared
take() { # branch commit path name
  [ -f "shared/$4.at" ] && [ "$(cat "shared/$4.at")" = "$2" ] && return 0
  git -C "$top" cat-file -e "$2" 2>/dev/null || git -C "$top" fetch -q --no-tags origin "+refs/heads/$1:refs/remotes/origin/$1"
  rm -rf "shared/$4"; mkdir -p "shared/$4"; n=$(echo "$3" | tr -cd / | wc -c); git -C "$top" archive "$2" "$3" | tar -x -C "shared/$4" --strip-components=$((n + 1)); echo "$2" > "shared/$4.at"; echo "$4 from $1"; }
o=photoreal/tools/objects
take cloud/orbital-travel f49b9acd5eae5e9326e480dee7f97ec2c9ecb10b photoreal/src/journey journey
take cloud/orbital-travel f49b9acd5eae5e9326e480dee7f97ec2c9ecb10b photoreal/src/universe universe
take cloud/space-builders 4f264918f1319197f6747be43684266f5ea052c2 $o/space-builders space-builders
take cloud/creature-generator 0afb370d829c65d711c41ca9da8fd1d61d298b1d $o/body body
take cloud/creature-generator 0afb370d829c65d711c41ca9da8fd1d61d298b1d $o/motion motion
take cloud/creature-generator 0afb370d829c65d711c41ca9da8fd1d61d298b1d $o/cinematic-light cinematic-light
take cloud/settlements f57e20ac6d890804ea012e120ee481f11ac38a92 $o/settlements settlements
take cloud/creature-generator 0afb370d829c65d711c41ca9da8fd1d61d298b1d $o/living-ground living-ground
