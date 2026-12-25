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
p() { n=$1; ev=$2; shift 2; "$P" /tmp/a.ppm 1600 900 28 $ev "$*" 2>/tmp/log || { echo "$n FAILED"; tail -3 /tmp/log; return 0; }; python3 /tmp/png.py /tmp/a.ppm "$root/out/$n.png"; echo "$n: $(tr '\n' ' ' </tmp/log)"; }
S="id=sojourner spp=32"; L="set.state.legs=1"
d soj-model $S $L az=90 el=5 w=1800 h=640 wide=60 ground=1 sunaz=-35 sunup=48 lens=90
d soj-field $S $L az=-90 el=13 w=1800 h=760 wide=60 ground=1 sunaz=25 sunup=40 lens=120 person=-8,30,-4.3
d soj-moon $S az=33 el=-5 w=1800 h=900 wide=26 lens=60 my=-8 sunaz=70 sunup=22 fill=5
d soj-lit $S az=72 el=-7 w=1800 h=900 wide=52 lens=60 sunaz=20 sunup=35 fire=1 stage=0 fill=1
d soj-nose $S $L az=-140 el=6 w=1500 h=1000 wide=17 lens=50 my=18 mz=0 sunaz=45 sunup=30
d soj-stern $S az=-22 el=8 w=1500 h=1000 wide=17 lens=50 my=-22 sunaz=50 sunup=35
d soj-under $S $L az=-60 el=-35 w=1600 h=900 wide=50 lens=60 sunaz=30 sunup=-20 fill=6
d soj-top $S az=-90 el=89 w=1800 h=520 wide=60 sunup=35 sunaz=70
d sail-whole id=sojourner set.state.sails=1 az=0 el=0 w=1800 h=1200 spp=40 wide=262 lens=60 fill=0.02 bgr=0.02 sunaz=-14 sunup=9 white=70
d sail-near id=sojourner set.state.sails=1 az=35 el=6 w=1800 h=900 spp=40 wide=48 lens=60 fill=0.05 bgr=0.02 sunaz=60 sunup=25
d pf-model id=pathfinder set.state.wheels=1 az=-128 el=3 w=1800 h=900 spp=32 wide=44 lens=45 ground=1 sunaz=45 sunup=35
d pf-behind id=pathfinder az=-38 el=42 w=1800 h=1200 spp=32 wide=46 lens=70 sunaz=-60 sunup=45 fill=4
d pf-side id=pathfinder set.state.wheels=1 az=-90 el=2 w=1800 h=560 spp=32 wide=54 ground=1 sunaz=30 sunup=40
d dragon id=sea-dragon az=-90 el=0 w=1800 h=460 spp=28 wide=165 person=-14,75,-11.5 sunaz=40 sunup=40
d dragon-stern id=sea-dragon az=-32 el=8 w=1500 h=1000 spp=28 wide=66 lens=60 my=-52 sunaz=45 sunup=35
p moon-rest 1.6 craft rest
p moon-hover 1.6 craft rest up=14 az=40 el=2
p carried 1.0 craft carried
p let-go 1.0 craft carried t=2.6
p hangar 2.5 craft hangar
p from-sea 2.4 craft from-sea t=6
