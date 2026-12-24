for k in robin kingfisher owl heron; do on=twig; case $k in heron) on=ground;; mallard) on=water;; esac; ./shot.sh $k f-$k-0 on=$on bare=1 w=640 h=560 spp=5 -- gain=.55 2>&1 | grep -E "panic|rror" | cut -c1-200;  ./shot.sh $k f-$k-1 on=$on w=640 h=560 spp=5 coarse=1.6 -- gain=.7 2>&1 | grep -E "panic|rror" | cut -c1-200; done
python3 -c "
from PIL import Image
W=Image.new('RGB',(2560,1120))
for i,k in enumerate(('robin','kingfisher','owl','heron')):
  for s in (0,1): W.paste(Image.open(f'out/f-{k}-{s}.png'),(i*640,s*560))
W.save('out/f.png')"
