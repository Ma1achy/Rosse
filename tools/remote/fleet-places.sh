#!/bin/bash
# Sheets of the ships, drawn on the processor. Results in out/.
set -e; root=$PWD; mkdir -p out; cd src/made/core
cargo build --release --example sheet --example place 2>&1 | grep -A14 '^error\|Finished' || true
B=$PWD/target/release/examples/sheet; test -x "$B"
cat > /tmp/png.py <<'P'
import sys,zlib,struct
b=open(sys.argv[1],'rb').read(); a=b.split(b'\n',3); w,h=map(int,a[1].split()); d=a[3]
r=b''.join(b'\0'+d[i*w*3:(i+1)*w*3] for i in range(h)); c=lambda t,x: struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
open(sys.argv[2],'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(r,9))+c(b'IEND',b''))
P
d() { n=$1; shift; "$B" /tmp/a.ppm "$@" 2>/tmp/log || { echo "$n FAILED"; tail -3 /tmp/log; return 0; }; python3 /tmp/png.py /tmp/a.ppm "$root/out/$n.png"; echo "$n: $(tr '\n' ' ' </tmp/log)"; }
P=$PWD/target/release/examples/place
p() { n=$1; ev=$2; shift 2; "$P" /tmp/a.ppm 1280 720 20 $ev "$*" 2>/tmp/log || { echo "$n FAILED"; tail -3 /tmp/log; return 0; }; python3 /tmp/png.py /tmp/a.ppm "$root/out/$n.png"; echo "$n: $(tr '\n' ' ' </tmp/log)"; }
d dragon-side id=sea-dragon az=-90 el=0 w=1600 h=420 spp=16 wide=165 person=-14,75,-11.5
d dragon-stern id=sea-dragon az=-25 el=10 w=1100 h=800 spp=16 wide=60 lens=60 fill=1.5 bgr=0.05
p moon-rest 1.4 craft rest
p moon-hover 1.4 craft rest up=14 az=40 el=2
p carried 0.6 craft carried
p let-go 0.6 craft carried t=2.6
p hangar 2.5 craft hangar
p from-sea 2.2 craft from-sea t=6
