#!/bin/sh
# crop.sh PLACE x0,y0,x1,y1 SPP NAME [stops]: part of the 3024 wide picture at its true size, the land round it coarse
cd "$(dirname "$0")"; CROP=$2 LAND=${LAND:-.22} ./target/release/crags $1 3024 $3 out/$4.f32 ${6:-1} 2>&1 | grep -E 'rock|ray'
python3 -c "
import sys; import develop
i=develop.one('out/$4.f32',float('${5:-.75}')); w,h=i.size; c=[float(v) for v in '$2'.split(',')]; i.crop((int(c[0]*w),int(c[1]*h),int(c[2]*w),int(c[3]*h))).save('out/$4.png')"
