d(){ (time timeout 100 ./draw.sh "$@") 2>&1 | grep -E "drawn|^E"; }
d p1 .1 0 --lon -71.6 --lat 5.5 --alt 6 --fov 60 --pitch 3 --head 222 --el 35 --az 300 --pages 700:1600:300,130:2400:100 --scale .4 --h 1000 --spp ${1:-2}
d s1 .1 .4 --lon -69.75 --lat 8.55 --alt 0.03 --fov 65 --pitch 16 --head 180 --el 40 --az 110 --pages 300:1200:100,60:2400:35 --scale .4 --h 1000 --spp ${1:-2} 
python3 -c "
from PIL import Image; c=Image.new('RGB',(1280,400)); a=[Image.open('$W/%s.png'%n) for n in ('p1','s1')]; c.paste(a[0],(0,0)); c.paste(a[1],(640,0)); c.resize((1920,600)).save('$W/c2.png')"
