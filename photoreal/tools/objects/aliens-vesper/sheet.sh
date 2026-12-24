# Grey drawings of several creatures, all at once, on one sheet: sh sheet.sh NAME-OF-SHEET "names" [options for grey.ts]
s="$1"; n="$2"; shift 2; mkdir -p out; for q in $n; do echo $q; done | xargs -P 4 -I{} sh -c 'node grey.ts "$@" 2>&1 | cut -c1-260' _ {} out/{}.pgm "$@"; python3 montage.py "$s" $n
