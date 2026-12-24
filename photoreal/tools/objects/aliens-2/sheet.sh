# Grey drawings of several creatures, two at a time: sh sheet.sh "names" [options for grey.ts]
n="$1"; shift; for q in $n; do echo $q; done | xargs -P 2 -I{} node grey.ts {} out/{}.pgm "$@"; python3 - $n <<'P'
import sys
from PIL import Image
for q in sys.argv[1:]:
    im=Image.open(f'out/{q}.pgm'); im.resize((1950,int(1950*im.height/im.width))).save(f'out/{q}.png')
P
