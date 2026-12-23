#!/bin/sh
# quick.sh BIN SCENES OUT_DIR SHEET.jpg "ids" [size samples]: small pictures and one sheet
T=$(cd "$(dirname "$0")" && pwd); B=$1 S=$2 O=$3 J=$4 I=$5 N=${6:-440} M=${7:-3}; mkdir -p "$O"; L=
for i in $I; do "$B" "$S" $i "$O/$i" $N $M 4 0 3.4 ${8:-128}; L="$L $O/$i.png"; python3 "$T/show.py" "$S" "$O/$i.f32"; done
python3 "$T/sheet.py" "$J" $N 4 $L
