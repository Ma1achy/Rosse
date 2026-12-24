"""sheet.py OUT.png ids...: joins small studio pictures, each with its name. Developed by the shared step."""
import sys, os
sys.dont_write_bytecode = True; import importlib.util as U
_s = U.spec_from_file_location('print_', os.path.dirname(os.path.abspath(__file__)) + '/../space-builders/develop.py'); D = U.module_from_spec(_s); _s.loader.exec_module(D)
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.load_default(size=s)
def tile(f, w, ev=None, **k):
    out = f[:-4] + '.png'; D.show(D.read(f), out, [f'{a}={b}' for a, b in ({'ev': ev} if ev is not None else {}).items()] + [f'{a}={b}' for a, b in k.items()]); im = Image.open(out); return im.resize((w, im.height * w // im.width), Image.LANCZOS)
if __name__ == '__main__':
    ids = sys.argv[2:]; W = 480; cols = 4; t = [tile(f'out/one/{i}.f32', W) for i in ids]; h = t[0].height + 22; rows = -(-len(t) // cols); s = Image.new('RGB', (W * cols, h * rows), (16, 16, 18)); d = ImageDraw.Draw(s)
    for n, (i, a) in enumerate(zip(ids, t)): x, y = n % cols * W, n // cols * h; s.paste(a, (x, y + 22)); d.text((x + 6, y + 4), i if not i.isdigit() else f'seed {i}', font=F(14), fill=(230, 230, 230))
    s.save(sys.argv[1])
