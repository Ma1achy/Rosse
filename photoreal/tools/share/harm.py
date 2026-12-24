"""Does to a picture what a service is thought to do (data/share/services.json). An imitation: nothing is uploaded.

   python3 tools/share/harm.py picture.png out-folder [profile ...]

`harm(image, profile)` returns the picture as the receiver has it, and the size of its file in bytes."""
import io, json, os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
SERVICES = json.load(open(os.path.join(HERE, '../../data/share/services.json')))
PROFILES = {p['id']: p for p in SERVICES['profiles']}
CHROMA = {'4:4:4': 0, '4:2:2': 1, '4:2:0': 2}

def step(img, s):
    w, h = img.size
    k = min(1, s['longest'] / max(w, h)) if 'longest' in s else min(1, s['shortest'] / min(w, h)) if 'shortest' in s else min(1, (s['area'] / (w * h)) ** .5) if 'area' in s else 1
    if s['format'] == 'jpeg' and img.mode != 'RGB':
        flat = Image.new('RGB', img.size, 'white' if img.mode == 'RGBA' else 'black'); flat.paste(img, mask=img.getchannel('A') if img.mode == 'RGBA' else None); img = flat
    if k < 1: img = img.resize((round(w * k), round(h * k)), Image.LANCZOS)
    if s['format'] == 'png': data = io.BytesIO(); img.save(data, 'PNG'); return img, len(data.getvalue())
    q = s['quality']
    while True:
        data = io.BytesIO()
        if s['format'] == 'jpeg': img.save(data, 'JPEG', quality=q, subsampling=CHROMA[s['chroma']])
        else: img.save(data, s['format'].upper(), quality=q)
        if len(data.getvalue()) <= s.get('bytes', 1 << 40) or q <= 25: break
        q -= 5
    return Image.open(io.BytesIO(data.getvalue())).convert('RGB'), len(data.getvalue())

def harm(img, profile):
    size = 0
    for s in profile['steps']: img, size = step(img, s)
    return img, size

if __name__ == '__main__':
    src, out, *which = sys.argv[1:]
    os.makedirs(out, exist_ok=True)
    for name in which or PROFILES:
        img, size = harm(Image.open(src), PROFILES[name])
        img.save(os.path.join(out, name + '.png')); print(f'{name:16} {img.size[0]:5} x {img.size[1]:<5} {size / 1e3:8.0f} kB')
