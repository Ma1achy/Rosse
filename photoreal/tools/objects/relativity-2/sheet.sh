#!/bin/bash
# sheet.sh OUT cols width files... : contact sheet
o=$1; c=$2; w=$3; shift 3; n=$#; python3 - "$o" "$c" "$w" "$@" <<'P'
import sys; from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); f=[Image.open(a).convert('RGB') for a in sys.argv[4:]]; h=f[0].height*w//f[0].width; r=-(-len(f)//c); s=Image.new('RGB',(c*w+(c-1)*4,r*h+(r-1)*4))
for i,a in enumerate(f): s.paste(a.resize((w,h),Image.LANCZOS),((i%c)*(w+4),(i//c)*(h+4)))
s.save(o)
P
