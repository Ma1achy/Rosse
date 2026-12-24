"""Raw light to a plain picture for looking at grey models: gain, screen curve, nothing else. plain.py IN OUT [gain] [scale]"""
import sys, numpy as np
from PIL import Image
b = open(sys.argv[1], 'rb').read(); w, h = np.frombuffer(b[:8], '<u4'); a = np.frombuffer(b[44:], '<f4').reshape(h, w, 4)[..., :3]
g = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6; v = np.clip(a * g, 0, 1) ** (1 / 2.2); i = Image.fromarray((v * 255 + .5).astype('u1'))
if len(sys.argv) > 4: s = float(sys.argv[4]); i = i.resize((int(w * s), int(h * s)), Image.LANCZOS)
i.save(sys.argv[2])
