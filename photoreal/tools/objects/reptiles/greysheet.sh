#!/bin/sh
# greysheet.sh RECORD [fine]: every plain view of a grey model
cd "$(dirname "$0")"; mkdir -p out; ./target/release/reptiles grey:$1 out/$1.raw sheet=1 floor=0 spp=${SPP:-10} fine=${2:-1.5} > out/$1.log && head -1 out/$1.log && python3 sheet.py out/$1.raw out/$1.png
