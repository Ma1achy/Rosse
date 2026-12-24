python3 -c "
from PIL import Image
s=Image.new('RGB',(960,1620))
for i,n in enumerate('ABC'): s.paste(Image.open(f'out/d{n}.png'),(0,540*i))
s.save('out/d.png')"
