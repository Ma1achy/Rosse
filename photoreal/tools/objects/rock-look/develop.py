# Linear floats to a picture, for looking at test output: python3 -I develop.py in.f32 width exposure out.png
import sys
import numpy as np
from PIL import Image
a = np.fromfile(sys.argv[1], np.float32).reshape(-1, int(sys.argv[2]), 3) * float(sys.argv[3]); x = np.clip(a, 0, None); t = x * x / (x + .012) * 1.06; y = np.where(t < .3, t, .3 + .7 * (1 - np.exp(-(t - .3) / .7)))
Image.fromarray((255 * np.where(y < .0031308, 12.92 * y, 1.055 * np.clip(y, 0, 1) ** (1 / 2.4) - .055)).clip(0, 255).astype(np.uint8)).save(sys.argv[4])
