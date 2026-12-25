#!/bin/bash
# Sheets of the ships, drawn on the processor. Results in out/.
set -e; root=$PWD; mkdir -p out; cd src/made/core
cargo build --release --example sheet 2>&1 | grep -A14 '^error\|Finished' || true
B=$PWD/target/release/examples/sheet; test -x "$B"
cat > /tmp/png.py <<'P'
import sys,zlib,struct
b=open(sys.argv[1],'rb').read(); a=b.split(b'\n',3); w,h=map(int,a[1].split()); d=a[3]
r=b''.join(b'\0'+d[i*w*3:(i+1)*w*3] for i in range(h)); c=lambda t,x: struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
open(sys.argv[2],'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+c(b'IDAT',zlib.compress(r,9))+c(b'IEND',b''))
P
d() { n=$1; shift; "$B" /tmp/a.ppm "$@" 2>/tmp/log || { echo "$n FAILED"; tail -3 /tmp/log; return 0; }; python3 /tmp/png.py /tmp/a.ppm "$root/out/$n.png"; echo "$n: $(tr '\n' ' ' </tmp/log)"; }
six() { s=$1; w=$2; l=$3; shift 3
d $s-side id=$s az=-90 el=0 w=1600 h=460 spp=24 wide=$w ground=1 "$@"
d $s-front id=$s az=180 el=0 w=900 h=560 spp=24 wide=$l ground=1 "$@"
d $s-stern id=$s az=0 el=0 w=900 h=560 spp=24 wide=$l ground=1 "$@"
d $s-top id=$s az=-90 el=89 w=1600 h=900 spp=16 wide=$w
d $s-under id=$s az=-90 el=-89 w=1600 h=900 spp=16 wide=$w sunup=-50 "$@"
d $s-quarter id=$s az=-35 el=12 w=1500 h=800 spp=24 wide=$((w*6/10)) lens=60 fill=1.5 bgr=0.05
d $s-ahead id=$s az=-145 el=10 w=1500 h=800 spp=24 wide=$((w*7/10)) lens=60 fill=1.5 bgr=0.05; }
six sojourner 62 18 set.state.legs=1 person=-6,34,-4.3
six pathfinder 54 48 set.state.wheels=1 person=-9,40,-3.4
six pathfinder-carrier 84 74 set.state.wheels=1 person=-9,66,-2.6
d sail-whole id=sojourner set.state.sails=1 az=0 el=0 w=1600 h=1066 spp=24 wide=262 lens=60 fill=0.25 bgr=0.02 sunaz=-14 sunup=9
d sail-other id=sojourner set.state.sails=1 az=0 el=0 w=1600 h=1066 spp=24 wide=262 lens=60 fill=0.25 bgr=0.02 sunaz=-50 sunup=20
d sail-near id=sojourner set.state.sails=1 az=35 el=6 w=1600 h=800 spp=32 wide=48 lens=60 fill=0.25 bgr=0.02 sunaz=-30 sunup=25
d sail-back id=sojourner set.state.sails=1 az=165 el=8 w=1600 h=1066 spp=24 wide=262 lens=60 fill=0.25 bgr=0.02 sunaz=150 sunup=10
